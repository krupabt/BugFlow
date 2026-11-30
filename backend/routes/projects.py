from flask import Blueprint, request, jsonify
from flask_jwt_extended import jwt_required, get_jwt_identity
from datetime import datetime
import sqlalchemy as sa
from extensions import db
from models.project import Project, project_members
from models.user import User
from models.sprint import Sprint
from models.issue import Issue
from services.access_control import (
    get_current_user_and_role,
    get_scoped_projects_query,
    can_access_project
)

projects_bp = Blueprint("projects", __name__, url_prefix="/api/projects")

@projects_bp.route("", methods=["GET"])
@jwt_required()
def get_projects():
    ident = get_jwt_identity()
    user, role = get_current_user_and_role(ident)
    if not user:
        return jsonify({"error": "Authentication required"}), 401

    include_stats = request.args.get("include_stats", "true").lower() == "true"
    pm_id = request.args.get("project_manager_id")
    status = request.args.get("status")
    
    query = get_scoped_projects_query(user, role)
    if pm_id and pm_id != "All":
        query = query.filter(Project.project_manager_id == pm_id)
    if status and status != "All":
        query = query.filter(Project.lifecycle_status == status)
        
    projects = query.order_by(Project.id.asc()).all()
    project_ids = [p.id for p in projects]

    # 1. Bulk member counts in a single query
    member_counts = {}
    if project_ids:
        mc_rows = db.session.query(
            project_members.c.project_id,
            sa.func.count(project_members.c.user_id)
        ).filter(project_members.c.project_id.in_(project_ids)).group_by(project_members.c.project_id).all()
        member_counts = {row[0]: row[1] for row in mc_rows}

    # 2. Bulk issue stats in a single query
    bulk_stats = {}
    if include_stats and project_ids:
        raw_counts = db.session.query(
            Issue.project_id,
            Issue.status,
            sa.func.count(Issue.id)
        ).filter(Issue.project_id.in_(project_ids)).group_by(Issue.project_id, Issue.status).all()
        for pid in project_ids:
            bulk_stats[pid] = {
                "total_issues": 0,
                "open_issues": 0,
                "in_progress_issues": 0,
                "testing_issues": 0,
                "resolved_issues": 0,
                "closed_issues": 0,
                "progress_percentage": 0.0
            }
        for pid, st, cnt in raw_counts:
            if pid not in bulk_stats:
                continue
            bulk_stats[pid]["total_issues"] += cnt
            if st == "Open":
                bulk_stats[pid]["open_issues"] += cnt
            elif st == "In Progress":
                bulk_stats[pid]["in_progress_issues"] += cnt
            elif st == "Testing":
                bulk_stats[pid]["testing_issues"] += cnt
            elif st == "Resolved":
                bulk_stats[pid]["resolved_issues"] += cnt
            elif st == "Closed":
                bulk_stats[pid]["closed_issues"] += cnt
                bulk_stats[pid]["resolved_issues"] += cnt
        for pid, s in bulk_stats.items():
            tot = s["total_issues"]
            res = s["resolved_issues"]
            s["progress_percentage"] = round((res / tot * 100), 1) if tot > 0 else 0.0

    # 3. Role-specific bulk metrics for Developer / Tester
    dev_assigned = {}
    dev_completed = {}
    tester_reported = {}
    tester_testing = {}
    if role == "DEVELOPER" and project_ids:
        da_rows = db.session.query(
            Issue.project_id,
            Issue.status,
            sa.func.count(Issue.id)
        ).filter(
            Issue.project_id.in_(project_ids),
            Issue.assigned_to == user.id
        ).group_by(Issue.project_id, Issue.status).all()
        for pid, st, cnt in da_rows:
            dev_assigned[pid] = dev_assigned.get(pid, 0) + cnt
            if st in ["Resolved", "Closed"]:
                dev_completed[pid] = dev_completed.get(pid, 0) + cnt
    elif role == "TESTER" and project_ids:
        tr_rows = db.session.query(
            Issue.project_id,
            sa.func.count(Issue.id)
        ).filter(
            Issue.project_id.in_(project_ids),
            (Issue.reported_by == user.id) | (Issue.created_by == user.id)
        ).group_by(Issue.project_id).all()
        tester_reported = {r[0]: r[1] for r in tr_rows}

        tt_rows = db.session.query(
            Issue.project_id,
            sa.func.count(Issue.id)
        ).filter(
            Issue.project_id.in_(project_ids),
            Issue.status == "Testing"
        ).group_by(Issue.project_id).all()
        tester_testing = {r[0]: r[1] for r in tt_rows}

    result = []
    for p in projects:
        p_stats = bulk_stats.get(p.id) if include_stats else None
        p_mc = member_counts.get(p.id, 0)
        d = p.to_dict(include_stats=include_stats, precomputed_stats=p_stats, precomputed_member_count=p_mc)
        if role == "DEVELOPER":
            d["my_assigned_issues"] = dev_assigned.get(p.id, 0)
            d["my_completed_issues"] = dev_completed.get(p.id, 0)
        elif role == "TESTER":
            d["my_reported_issues"] = tester_reported.get(p.id, 0)
            d["my_verification_issues"] = tester_testing.get(p.id, 0)
        result.append(d)
    return jsonify(result), 200

@projects_bp.route("/<string:project_id>", methods=["GET"])
@jwt_required()
def get_project(project_id):
    ident = get_jwt_identity()
    user, role = get_current_user_and_role(ident)
    if not user:
        return jsonify({"error": "Authentication required"}), 401

    project = db.session.get(Project, project_id)
    if not project:
        return jsonify({"error": "Project not found"}), 404
        
    if not can_access_project(user, role, project):
        return jsonify({"error": "You do not have permission to access this project."}), 403
        
    data = project.to_dict(include_stats=True)
    data["members"] = [m.to_dict() for m in project.members]
    
    # Scope issues returned inside project details to user's permissions
    issues_q = project.issues
    if role == "DEVELOPER":
        issues_q = issues_q.filter(Issue.assigned_to == user.id)
        data["my_assigned_issues"] = Issue.query.filter_by(project_id=project.id, assigned_to=user.id).count()
        data["my_completed_issues"] = Issue.query.filter_by(project_id=project.id, assigned_to=user.id).filter(Issue.status.in_(["Resolved", "Closed"])).count()
    elif role == "TESTER":
        issues_q = issues_q.filter((Issue.reported_by == user.id) | (Issue.created_by == user.id) | (Issue.status == "Testing"))
        data["my_reported_issues"] = Issue.query.filter_by(project_id=project.id).filter(
            (Issue.reported_by == user.id) | (Issue.created_by == user.id)
        ).count()
        data["my_verification_issues"] = Issue.query.filter_by(project_id=project.id, status="Testing").count()

    data["issues"] = [i.to_dict() for i in issues_q.order_by(Issue.created_date.desc().nullslast(), Issue.created_at.desc().nullslast()).limit(50)]
    data["sprints"] = [s.to_dict() for s in Sprint.query.filter_by(project_id=project_id).all()]
    return jsonify(data), 200

@projects_bp.route("/<string:project_id>/issues", methods=["GET"])
@jwt_required()
def get_project_issues(project_id):
    ident = get_jwt_identity()
    user, role = get_current_user_and_role(ident)
    if not user:
        return jsonify({"success": False, "error": "Authentication required"}), 401

    project = db.session.get(Project, project_id)
    if not project:
        return jsonify({"success": False, "error": "Project not found"}), 404

    if not can_access_project(user, role, project):
        return jsonify({"success": False, "error": "You do not have permission to access this project."}), 403

    query = Issue.query.filter_by(project_id=project.id)
    if role == "DEVELOPER":
        query = query.filter(Issue.assigned_to == user.id)
    elif role == "TESTER":
        query = query.filter(
            (Issue.reported_by == user.id) | 
            (Issue.created_by == user.id) | 
            (Issue.status == "Testing")
        )

    status = request.args.get("status")
    severity = request.args.get("severity")
    priority = request.args.get("priority")
    issue_type = request.args.get("issue_type")
    q = request.args.get("q", "").strip()
    page = request.args.get("page", 1, type=int)
    per_page = min(request.args.get("per_page", 50, type=int), 200)

    if status and status != "All":
        query = query.filter(Issue.status == status)
    if severity and severity != "All":
        query = query.filter(Issue.severity == severity)
    if priority and priority != "All":
        query = query.filter(Issue.priority.ilike(f"%{priority}%"))
    if issue_type and issue_type != "All":
        query = query.filter(Issue.issue_type == issue_type)
    if q:
        query = query.filter(
            (Issue.title.ilike(f"%{q}%")) |
            (Issue.description.ilike(f"%{q}%")) |
            (Issue.id.ilike(f"%{q}%"))
        )

    total = query.count()
    issues = query.order_by(Issue.created_date.desc().nullslast(), Issue.id.desc()).offset((page - 1) * per_page).limit(per_page).all()
    issues_list = [i.to_dict(include_details=False) for i in issues]

    return jsonify({
        "success": True,
        "message": f"Issues for project '{project.name}' retrieved successfully",
        "project_id": project.id,
        "project_name": project.name,
        "total": total,
        "page": page,
        "per_page": per_page,
        "pages": (total + per_page - 1) // per_page,
        "issues": issues_list,
        "data": {
            "project_id": project.id,
            "project_name": project.name,
            "total": total,
            "issues": issues_list
        }
    }), 200

@projects_bp.route("", methods=["POST"])
@jwt_required()
def create_project():
    ident = get_jwt_identity()
    user = db.session.get(User, str(ident)) if ident else None
    role_raw = (user.role or "").strip().upper().replace(" ", "_") if (user and user.role) else ""
    if role_raw not in ["ADMIN", "PROJECT_MANAGER"]:
        return jsonify({"error": "Only Admins and Project Managers can create projects."}), 403

    data = request.get_json(silent=True) or {}
    name = data.get("name", "").strip()
    description = data.get("description", "").strip()
    pm_id = data.get("project_manager_id") or (user.id if role_raw == "PROJECT_MANAGER" else None)
    
    if not name:
        return jsonify({"error": "Project name is required"}), 400
        
    # Concurrency-safe sequential Project ID: PRJ-xxx
    import sqlalchemy as sa
    max_num = db.session.query(
        sa.func.max(sa.cast(sa.func.nullif(sa.func.regexp_replace(Project.id, r'[^0-9]', '', 'g'), ''), sa.BigInteger))
    ).filter(Project.id.ilike('PRJ-%')).scalar() or 0
    next_num = max_num + 1
    new_pid = f"PRJ-{next_num:03d}"
    while db.session.get(Project, new_pid):
        next_num += 1
        new_pid = f"PRJ-{next_num:03d}"

    project = Project(
        id=new_pid,
        name=name,
        description=description,
        project_manager_id=pm_id,
        lifecycle_status="ACTIVE",
        created_date=datetime.now().date()
    )
    db.session.add(project)
    db.session.commit()
    
    return jsonify({
        "message": "Project created successfully",
        "project": project.to_dict(include_stats=True)
    }), 201

@projects_bp.route("/<string:project_id>", methods=["PUT"])
@jwt_required()
def update_project(project_id):
    ident = get_jwt_identity()
    user = db.session.get(User, str(ident)) if ident else None
    role_raw = (user.role or "").strip().upper().replace(" ", "_") if (user and user.role) else ""
    if role_raw not in ["ADMIN", "PROJECT_MANAGER"]:
        return jsonify({"error": "Only Admins and Project Managers can edit projects."}), 403

    project = db.session.get(Project, project_id)
    if not project:
        return jsonify({"error": "Project not found"}), 404
        
    if role_raw == "PROJECT_MANAGER" and project.project_manager_id != user.id:
        return jsonify({"error": "You can only edit projects assigned to you."}), 403

    data = request.get_json(silent=True) or {}
    if "name" in data and data["name"].strip():
        project.name = data["name"].strip()
    if "description" in data:
        project.description = data["description"].strip()
    if "project_manager_id" in data:
        project.project_manager_id = data["project_manager_id"]
    if "lifecycle_status" in data:
        project.lifecycle_status = data["lifecycle_status"]
        
    db.session.commit()
    return jsonify({
        "message": "Project updated successfully",
        "project": project.to_dict(include_stats=True)
    }), 200

@projects_bp.route("/<string:project_id>/members", methods=["POST"])
@jwt_required()
def assign_member(project_id):
    ident = get_jwt_identity()
    user_req, role_raw = get_current_user_and_role(ident)
    if not user_req:
        return jsonify({"error": "Authentication required"}), 401
    if role_raw not in ["ADMIN", "PROJECT_MANAGER"]:
        return jsonify({"error": "Only Admins and Project Managers can assign members."}), 403

    project = db.session.get(Project, project_id)
    if not project:
        return jsonify({"error": "Project not found"}), 404
        
    if not can_access_project(user_req, role_raw, project):
        return jsonify({"error": "You do not have permission to modify this project."}), 403
        
    data = request.get_json(silent=True) or {}
    user_id = data.get("user_id")
    if not user_id:
        return jsonify({"error": "user_id is required"}), 400
        
    user = db.session.get(User, str(user_id))
    if not user:
        return jsonify({"error": "User not found"}), 404
        
    if user not in project.members:
        project.members.append(user)
        db.session.commit()
        
    return jsonify({
        "message": f"User '{user.name}' assigned to project '{project.name}'",
        "members": [m.to_dict() for m in project.members]
    }), 200
