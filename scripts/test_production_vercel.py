"""
BugFlow Production Verification Suite (against https://bugflow-nu.vercel.app)
Uses `vercel curl` to verify live health, login across all 4 roles, dashboards,
projects, issues, comments, sprints, reports, and analytics.
"""

import json
import os
import shutil
import subprocess
import sys
import tempfile

BASE = "https://bugflow-nu.vercel.app"
VERCEL_BIN = shutil.which("vercel") or "vercel"


def vcurl(path, method="GET", data=None, token=None):
    tmp_path = None
    try:
        cmd = [
            VERCEL_BIN,
            "curl",
            f"{BASE}{path}",
            "--",
            "-s",
            "-X",
            method,
            "-H",
            "Content-Type: application/json",
        ]
        if token:
            cmd += ["-H", f"Authorization: Bearer {token}"]
        if data is not None:
            with tempfile.NamedTemporaryFile("w", suffix=".json", delete=False, encoding="utf-8") as f:
                json.dump(data, f)
                tmp_path = f.name
            cmd += ["--data-binary", f"@{tmp_path}"]
        p = subprocess.run(cmd, capture_output=True, text=True, shell=False)
        lines = [
            line.strip()
            for line in p.stdout.splitlines()
            if line.strip().startswith("{") or line.strip().startswith("[")
        ]
        if not lines:
            return {"_raw": p.stdout, "_err": p.stderr}
        return json.loads(lines[-1])
    finally:
        if tmp_path and os.path.exists(tmp_path):
            os.remove(tmp_path)


def main():
    print("=" * 70)
    print("  BUGFLOW LIVE VERCEL PRODUCTION VERIFICATION")
    print("=" * 70)

    passed = 0
    failed = 0

    def check(name, cond, detail=""):
        nonlocal passed, failed
        if cond:
            passed += 1
            print(f"[PASS] {name}: {detail}")
        else:
            failed += 1
            print(f"[FAIL] {name}: {detail}")

    # 1. Health check
    health = vcurl("/api/health")
    check(
        "Health Endpoint",
        health.get("status") == "healthy" and health.get("database") == "connected",
        str(health),
    )

    # 2. Login all 4 roles
    roles = {
        "ADMIN": ("krupa@example.org", "BugFlow@2026"),
        "PROJECT_MANAGER": ("Arun@example.org", "BugFlow@2026"),
        "DEVELOPER": ("Priya.Sharma@example.org", "BugFlow@2026"),
        "TESTER": ("Sunil.clark@example.org", "BugFlow@2026"),
    }
    tokens = {}
    for role, (email, pwd) in roles.items():
        res = vcurl("/api/auth/login", "POST", {"email": email, "password": pwd})
        tok = res.get("access_token")
        tokens[role] = tok
        u = res.get("user") or {}
        check(f"Login {role}", bool(tok), f"user={u.get('name')}, role={u.get('role')}")

    admin_tok = tokens.get("ADMIN")
    if not admin_tok:
        print("Aborting remaining tests because Admin login failed.")
        sys.exit(1)

    # 3. Dashboards for all 4 roles
    for role, tok in tokens.items():
        if not tok:
            check(f"Dashboard {role}", False, "no token")
            continue
        d = vcurl("/api/dashboard/stats", "GET", token=tok)
        totals = d.get("totals") or {}
        check(
            f"Dashboard {role}",
            "totals" in d,
            f"role={d.get('role')}, total_issues={totals.get('total_issues')}",
        )

    # 4. Projects, Issues, Sprints
    projs = vcurl("/api/projects", "GET", token=admin_tok)
    check(
        "Projects List",
        isinstance(projs, list) and len(projs) >= 8,
        f"count={len(projs) if isinstance(projs, list) else projs}",
    )

    issues = vcurl("/api/issues?limit=5", "GET", token=admin_tok)
    issue_list = issues.get("issues") or []
    check(
        "Issues List (Paginated)",
        issues.get("total", 0) >= 700 and len(issue_list) > 0,
        f"total={issues.get('total')}, page_size={len(issue_list)}",
    )

    sprints = vcurl("/api/sprints", "GET", token=admin_tok)
    check(
        "Sprints List",
        isinstance(sprints, list) and len(sprints) >= 40,
        f"count={len(sprints) if isinstance(sprints, list) else sprints}",
    )

    # 5. Issue details + comment
    if issue_list:
        first_id = issue_list[0].get("id")
        detail = vcurl(f"/api/issues/{first_id}", "GET", token=admin_tok)
        check("Issue Detail", detail.get("id") == first_id, f"id={detail.get('id')}")

        cmt = vcurl(
            f"/api/issues/{first_id}/comments",
            "POST",
            {"content": "Production deployment verification comment"},
            token=admin_tok,
        )
        check(
            "Post Comment",
            bool((cmt.get("comment") or {}).get("id")),
            f"comment_id={(cmt.get('comment') or {}).get('id')}",
        )

    # 6. Reports & Analytics
    reports = vcurl("/api/reports", "GET", token=admin_tok)
    check(
        "Reports Endpoint",
        reports.get("total_issues", 0) >= 700,
        f"total_issues={reports.get('total_issues')}, rate={reports.get('resolution_rate')}%",
    )

    analytics = vcurl("/api/analytics/detailed", "GET", token=admin_tok)
    summary = (analytics.get("data") or {}).get("summary") or {}
    check(
        "Detailed Analytics",
        summary.get("total_issues", 0) >= 700,
        f"total_issues={summary.get('total_issues')}",
    )

    # 7. GitHub Status
    gh = vcurl("/api/github/status", "GET", token=admin_tok)
    check(
        "GitHub Status Endpoint",
        "repository_name" in gh,
        f"status={gh.get('status')}, repo={gh.get('repository_name')}",
    )

    print("=" * 70)
    print(f"  PRODUCTION TEST SUMMARY: {passed} PASSED, {failed} FAILED")
    print("=" * 70)
    sys.exit(0 if failed == 0 else 1)


if __name__ == "__main__":
    main()
