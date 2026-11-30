"""
BugFlow Milestone 4 - Day 2 Performance Benchmark Script
Measures API response times for all major endpoints (cold vs warm/cached).
"""

import time
import json
import urllib.request

BASE_URL = 'http://127.0.0.1:5000/api'

def run_benchmark():
    req_login = urllib.request.Request(
        f"{BASE_URL}/auth/login",
        data=json.dumps({'email': 'krupa@example.org', 'password': 'BugFlow@2026'}).encode('utf-8'),
        headers={'Content-Type': 'application/json'}
    )
    with urllib.request.urlopen(req_login) as r:
        tok = json.loads(r.read().decode('utf-8'))['access_token']

    endpoints = [
        ('/dashboard/stats', 'Dashboard Stats (Admin)'),
        ('/projects', 'Projects List (8 projects)'),
        ('/issues?page=1&limit=20', 'Issues List (Paginated, 735 total)'),
        ('/issues/BUG-00001', 'Issue Details (BUG-00001)'),
        ('/sprints', 'Sprints List (48 sprints with counts)'),
        ('/users', 'Users List (20 users)'),
        ('/reports', 'Executive Reports (Aggregations)'),
        ('/analytics/projects', 'Analytics Project Overview'),
        ('/analytics/detailed', 'Detailed Metrics & Productivity'),
        ('/github/status', 'GitHub Repository Status (Cached)'),
        ('/github/commits?limit=10', 'GitHub Commits (Cached)'),
        ('/cicd/runs?limit=5', 'CI/CD Workflow Runs (Cached)')
    ]

    print("=" * 82)
    print(f"{'Endpoint / Action':<42} | {'Run 1':>10} | {'Run 2 (Cached)':>16} | {'Status':>6}")
    print("=" * 82)

    for path, label in endpoints:
        url = f"{BASE_URL}{path}"
        req = urllib.request.Request(url, headers={'Authorization': f"Bearer {tok}"})
        
        # Run 1
        t0 = time.time()
        with urllib.request.urlopen(req) as r:
            _ = r.read()
            dt1 = (time.time() - t0) * 1000
            st = r.status

        # Run 2
        t0 = time.time()
        with urllib.request.urlopen(req) as r:
            _ = r.read()
            dt2 = (time.time() - t0) * 1000

        print(f"{label:<42} | {dt1:>8.1f} ms | {dt2:>14.1f} ms | {st:>6}")

    print("=" * 82)

if __name__ == '__main__':
    run_benchmark()
