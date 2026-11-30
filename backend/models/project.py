from datetime import datetime, timezone
from extensions import db

project_members = db.Table(
    "project_members",
    db.Column("project_id", db.String(50), db.ForeignKey("projects.id", ondelete="CASCADE"), primary_key=True),
    db.Column("user_id", db.String(50), db.ForeignKey("users.id", ondelete="CASCADE"), primary_key=True),
    db.Column("assigned_at", db.DateTime, default=lambda: datetime.now(timezone.utc))
)

class Project(db.Model):
    __tablename__ = "projects"
    
    id = db.Column(db.String(50), primary_key=True)
    name = db.Column(db.String(150), nullable=False)
    description = db.Column(db.Text, nullable=True)
    created_date = db.Column(db.Date, nullable=True)
    project_manager_id = db.Column(db.String(50), db.ForeignKey("users.id", ondelete="SET NULL"), nullable=True)
    lifecycle_status = db.Column(db.String(50), default="ACTIVE")
    created_at = db.Column(db.DateTime, default=lambda: datetime.now(timezone.utc), nullable=True)
    
    # Relationships
    project_manager = db.relationship("User", foreign_keys=[project_manager_id])
    issues = db.relationship("Issue", backref="project", lazy="dynamic", cascade="all, delete-orphan")
    sprints = db.relationship("Sprint", backref="project", lazy="dynamic", cascade="all, delete-orphan")
    members = db.relationship("User", secondary=project_members, backref=db.backref("projects", lazy="dynamic"), lazy="dynamic")
    
    @property
    def key(self):
        return str(self.id)
        
    def to_dict(self, include_stats=False, precomputed_stats=None, precomputed_member_count=None):
        if precomputed_stats is not None:
            total_issues = precomputed_stats.get("total_issues", 0)
            open_issues = precomputed_stats.get("open_issues", 0)
            in_progress = precomputed_stats.get("in_progress_issues", 0)
            testing = precomputed_stats.get("testing_issues", 0)
            resolved_issues = precomputed_stats.get("resolved_issues", 0)
            closed = precomputed_stats.get("closed_issues", 0)
            progress = precomputed_stats.get("progress_percentage", round((resolved_issues / total_issues * 100), 1) if total_issues > 0 else 0.0)
            include_stats = True
        elif include_stats:
            total_issues = self.issues.count()
            resolved_issues = self.issues.filter(Issue.status.in_(["Resolved", "Closed"])).count()
            open_issues = self.issues.filter_by(status="Open").count()
            in_progress = self.issues.filter_by(status="In Progress").count()
            testing = self.issues.filter_by(status="Testing").count()
            closed = self.issues.filter_by(status="Closed").count()
            progress = round((resolved_issues / total_issues * 100), 1) if total_issues > 0 else 0.0
        else:
            total_issues = 0
            resolved_issues = 0
            open_issues = 0
            in_progress = 0
            testing = 0
            closed = 0
            progress = 0.0

        member_cnt = precomputed_member_count if precomputed_member_count is not None else self.members.count()

        data = {
            "id": str(self.id),
            "project_id": str(self.id),
            "key": str(self.id),
            "name": self.name,
            "project_name": self.name,
            "description": self.description or "",
            "lifecycle_status": self.lifecycle_status or "ACTIVE",
            "project_manager_id": self.project_manager_id,
            "project_manager_name": self.project_manager.name if self.project_manager else "Unassigned",
            "created_date": self.created_date.isoformat() if self.created_date else (self.created_at.date().isoformat() if self.created_at else None),
            "created_at": self.created_at.isoformat() if self.created_at else None,
            "member_count": member_cnt
        }
        if include_stats:
            data["stats"] = {
                "total_issues": total_issues,
                "open_issues": open_issues,
                "in_progress_issues": in_progress,
                "testing_issues": testing,
                "resolved_issues": resolved_issues,
                "closed_issues": closed,
                "progress_percentage": progress,
            }
            data["total_issues"] = total_issues
            data["open_issues"] = open_issues
            data["in_progress"] = in_progress
            data["progress"] = progress
        return data
        
    def __repr__(self):
        return f"<Project {self.id}: {self.name}>"

# Avoid circular import
from models.issue import Issue
