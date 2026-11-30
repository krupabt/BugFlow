"""
BugFlow Milestone 4 - Day 1 Complete Integration Verification Suite
Tests all modules end-to-end against live Flask APIs, PostgreSQL database, and GitHub integration.
"""

import sys
import json
import urllib.request
import urllib.error

BASE_URL = 'http://127.0.0.1:5000/api'

def req(path, method='GET', data=None, token=None):
    url = f"{BASE_URL}{path}"
    headers = {'Content-Type': 'application/json'}
    if token:
        headers['Authorization'] = f"Bearer {token}"
    body = json.dumps(data).encode('utf-8') if data else None
    request = urllib.request.Request(url, data=body, headers=headers, method=method)
    try:
        with urllib.request.urlopen(request, timeout=12) as r:
            return r.status, json.loads(r.read().decode('utf-8'))
    except urllib.error.HTTPError as e:
        try:
            return e.code, json.loads(e.read().decode('utf-8'))
        except Exception:
            return e.code, {'error': e.reason}
    except Exception as e:
        return 0, {'error': str(e)}

def run_tests():
    print("=" * 70)
    print("  BUGFLOW MILESTONE 4 - INTEGRATION AUDIT & TEST SUITE")
    print("=" * 70)

    results = []

    def check(name, condition, details=""):
        status_text = "PASS" if condition else "FAIL"
        print(f"[{status_text}] {name}: {details}")
        results.append((name, condition, details))
        return condition

    # 1. Authentication & Role Logins
    print("\n--- 1. Authentication & Role Logins ---")
    tokens = {}
    users = {
        'ADMIN': ('krupa@example.org', 'BugFlow@2026'),
        'PROJECT_MANAGER': ('Arun@example.org', 'BugFlow@2026'),
        'DEVELOPER': ('Priya.Sharma@example.org', 'BugFlow@2026'),
        'TESTER': ('Sunil.clark@example.org', 'BugFlow@2026')
    }

    for role, (email, pwd) in users.items():
        s, d = req('/auth/login', 'POST', {'email': email, 'password': pwd})
        tok = d.get('access_token')
        tokens[role] = tok
        check(f"Login {role}", s == 200 and bool(tok), f"HTTP {s}, User: {d.get('user', {}).get('name')}")

    admin_token = tokens['ADMIN']

    # Current User Check
    s, d = req('/auth/me', 'GET', token=admin_token)
    user_obj = d.get('user', {})
    check("Verify Current User (/auth/me)", s == 200 and user_obj.get('email') == 'krupa@example.org', f"Email: {user_obj.get('email')}")

    # 2. Role-Based Dashboards
    print("\n--- 2. Role-Based Dashboards ---")
    for role, tok in tokens.items():
        s, d = req('/dashboard/stats', 'GET', token=tok)
        totals = d.get('totals', {})
        check(f"Dashboard Stats for {role}", s == 200, f"HTTP {s}, total_issues: {totals.get('total_issues')}, role: {d.get('role')}")

    # 3. User Management
    print("\n--- 3. User Management ---")
    s, d = req('/users', 'GET', token=admin_token)
    check("List Users", s == 200 and len(d) == 20, f"HTTP {s}, Total Users: {len(d)}")

    # 4. Project Management
    print("\n--- 4. Project Management ---")
    s, d = req('/projects', 'GET', token=admin_token)
    check("List Projects", s == 200 and len(d) >= 8, f"HTTP {s}, Total Projects: {len(d)}")

    s, d = req('/projects/PRJ-001', 'GET', token=admin_token)
    check("Get Project PRJ-001 Details", s == 200 and d.get('id') == 'PRJ-001', f"Name: {d.get('name')}, PM: {d.get('project_manager_name')}")

    # 5. Issue Management & Pagination
    print("\n--- 5. Issue Management & Pagination ---")
    s, d = req('/issues?page=1&limit=10', 'GET', token=admin_token)
    check("List Issues with Pagination", s == 200 and d.get('total') == 735, f"Total: {d.get('total')}, Page size: {len(d.get('issues', []))}")

    first_issue_id = d.get('issues', [{}])[0].get('id')
    s, d = req(f'/issues/{first_issue_id}', 'GET', token=admin_token)
    check(f"Get Issue Details ({first_issue_id})", s == 200 and d.get('id') == first_issue_id, f"Title: {d.get('title')[:35]}..., Module: {d.get('module')}")

    # 6. Issue Comments & Attachments
    print("\n--- 6. Comments & Attachments ---")
    s, d = req(f'/issues/{first_issue_id}/comments', 'GET', token=admin_token)
    check("Get Issue Comments", s == 200, f"HTTP {s}, Comments count: {len(d)}")

    # Post a test comment
    comment_text = "Milestone 4 Integration Test Verification Comment"
    s, d = req(f'/issues/{first_issue_id}/comments', 'POST', {'content': comment_text}, token=admin_token)
    comment_id = d.get('comment', {}).get('id')
    check("Post New Comment", (s == 201 or s == 200) and bool(comment_id), f"HTTP {s}, ID: {comment_id}")

    # 7. Sprint Management & Backlog
    print("\n--- 7. Sprint Management & Backlog ---")
    s, d = req('/sprints', 'GET', token=admin_token)
    sprints_list = d if isinstance(d, list) else d.get('sprints', [])
    check("List Sprints", s == 200 and len(sprints_list) >= 48, f"Total Sprints: {len(sprints_list)}")

    if sprints_list:
        sprint_id = sprints_list[0].get('id')
        s, d = req(f'/sprints/{sprint_id}', 'GET', token=admin_token)
        check(f"Get Sprint Details ({sprint_id})", s == 200, f"Name: {d.get('name')}, Issues: {len(d.get('issues', []))}")

        s, d = req(f'/sprints/{sprint_id}/backlog', 'GET', token=admin_token)
        backlog_items = d if isinstance(d, list) else d.get('backlog', [])
        check(f"Get Sprint Backlog ({sprint_id})", s == 200 and len(backlog_items) > 0, f"Backlog Issues: {len(backlog_items)}")

    # 8. Analytics & Reports
    print("\n--- 8. Analytics & Reports ---")
    s, d = req('/reports', 'GET', token=admin_token)
    check("Executive Reports", s == 200, f"Total Issues: {d.get('total_issues')}, Status categories: {len(d.get('by_status', []))}")

    s, d = req('/analytics/projects/PRJ-001', 'GET', token=admin_token)
    p_data = d.get('data', {})
    check("Project Analytics (PRJ-001)", s == 200, f"Summary: {p_data.get('summary', {}).get('total_issues')} issues, Quality Health: {p_data.get('quality_insights', {}).get('health')}")

    s, d = req('/analytics/projects', 'GET', token=admin_token)
    check("Project Analytics Overview", s == 200, f"Projects analyzed: {d.get('projects_count')}")

    s, d = req('/analytics/detailed', 'GET', token=admin_token)
    det_summary = d.get('data', {}).get('summary', {})
    check("Detailed Analytics", s == 200, f"Total tracked: {det_summary.get('total_issues')}, Avg hours: {det_summary.get('average_resolution_time_hours')}h")

    # 9. GitHub Integration
    print("\n--- 9. GitHub Integration ---")
    s, d = req('/github/status', 'GET', token=admin_token)
    check("GitHub Connection Status", s == 200 and d.get('connected') == True, f"Status: {d.get('status')}, Repo: {d.get('repository_name')}")

    s, d = req('/github/branches', 'GET', token=admin_token)
    check("GitHub Branches", s == 200 and len(d.get('branches', [])) > 0, f"Branches count: {len(d.get('branches', []))}")

    s, d = req('/github/commits?limit=5', 'GET', token=admin_token)
    check("GitHub Live Commits", s == 200 and len(d.get('commits', [])) > 0, f"Commits retrieved: {len(d.get('commits', []))}")

    # 10. CI/CD Integration
    print("\n--- 10. CI/CD Integration ---")
    s, d = req('/cicd/status', 'GET', token=admin_token)
    check("CI/CD Status", s == 200 and d.get('connected') == True, f"Status: {d.get('status')}")

    s, d = req('/cicd/runs?limit=5', 'GET', token=admin_token)
    check("CI/CD Workflow Runs", s == 200 and len(d.get('runs', [])) > 0, f"Runs count: {len(d.get('runs', []))}")

    s, d = req('/cicd/metrics', 'GET', token=admin_token)
    check("CI/CD Metrics", s == 200, f"Total runs: {d.get('total_runs')}, Success rate: {d.get('success_rate')}%")

    print("\n" + "=" * 70)
    total_passed = sum(1 for _, cond, _ in results if cond)
    total_failed = sum(1 for _, cond, _ in results if not cond)
    print(f"  INTEGRATION TEST SUMMARY: {total_passed} PASSED, {total_failed} FAILED")
    print("=" * 70)

    return total_failed == 0

if __name__ == '__main__':
    success = run_tests()
    sys.exit(0 if success else 1)
