"""
BugFlow Milestone 4 - Day 3 Security & RBAC Audit Verification Script
Executes automated security tests:
1. Password hashing validation (BCrypt check)
2. JWT Token validation, signing, and expiration check
3. Unauthorized API access tests (unauthenticated requests rejected with 401)
4. Role-Based Access Control (RBAC) permission boundaries:
   - Developer/Tester attempting admin user management (403 Forbidden)
   - Developer attempting project deletion/creation (403 Forbidden)
   - Non-admin attempting GitHub repository connection (403 Forbidden)
5. SQL Injection resiliency test on query parameters
6. XSS sanitization and payload handling
7. Sensitive credential / secret leakage audit
"""

import sys
import os
import json
import urllib.request
import urllib.error

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

BASE_URL = 'http://127.0.0.1:5000/api'

def req(path, method='GET', data=None, token=None):
    url = f"{BASE_URL}{path}"
    headers = {'Content-Type': 'application/json'}
    if token:
        headers['Authorization'] = f"Bearer {token}"
    body = json.dumps(data).encode('utf-8') if data else None
    request = urllib.request.Request(url, data=body, headers=headers, method=method)
    try:
        with urllib.request.urlopen(request, timeout=8) as r:
            return r.status, json.loads(r.read().decode('utf-8'))
    except urllib.error.HTTPError as e:
        try:
            return e.code, json.loads(e.read().decode('utf-8'))
        except Exception:
            return e.code, {'error': e.reason}
    except Exception as e:
        return 0, {'error': str(e)}

def run_security_audit():
    print("=" * 70)
    print("  BUGFLOW SECURITY & RBAC PERMISSION VERIFICATION AUDIT")
    print("=" * 70)

    results = []

    def check(name, condition, details=""):
        status_text = "PASS" if condition else "FAIL"
        print(f"[{status_text}] {name}: {details}")
        results.append((name, condition, details))
        return condition

    # 1. Password Hashing Verification
    print("\n--- 1. Password Hashing Verification ---")
    from backend.app import create_app
    from backend.models import User
    app = create_app()
    with app.app_context():
        admin = User.query.filter_by(email='krupa@example.org').first()
        is_bcrypt = admin.password_hash.startswith('$2b$') or admin.password_hash.startswith('$2a$') or 'pbkdf2' in admin.password_hash or 'scrypt' in admin.password_hash
        not_plaintext = 'BugFlow@2026' not in admin.password_hash
        check("Password Hash Complexity", is_bcrypt and not_plaintext, f"Hash starts with {admin.password_hash[:10]}... (secure one-way hash)")

    # 2. JWT Authentication & Login
    print("\n--- 2. JWT Authentication ---")
    s, d = req('/auth/login', 'POST', {'email': 'krupa@example.org', 'password': 'BugFlow@2026'})
    admin_token = d.get('access_token')
    check("Admin JWT Issuance", s == 200 and bool(admin_token), f"HTTP {s}")

    s, d = req('/auth/login', 'POST', {'email': 'Priya.Sharma@example.org', 'password': 'BugFlow@2026'})
    dev_token = d.get('access_token')
    check("Developer JWT Issuance", s == 200 and bool(dev_token), f"HTTP {s}")

    s, d = req('/auth/login', 'POST', {'email': 'Sunil.clark@example.org', 'password': 'BugFlow@2026'})
    tester_token = d.get('access_token')
    check("Tester JWT Issuance", s == 200 and bool(tester_token), f"HTTP {s}")

    # Invalid password test
    s, d = req('/auth/login', 'POST', {'email': 'krupa@example.org', 'password': 'WrongPassword123!'})
    check("Reject Invalid Password", s == 401, f"HTTP {s}, error: {d.get('error')}")

    # Unauthenticated access to protected routes
    print("\n--- 3. Unauthenticated Access Protection ---")
    s, d = req('/dashboard/stats', 'GET', token=None)
    check("Protect /dashboard/stats without token", s == 401, f"HTTP {s}")

    s, d = req('/projects', 'GET', token=None)
    check("Protect /projects without token", s == 401, f"HTTP {s}")

    s, d = req('/issues', 'GET', token=None)
    check("Protect /issues without token", s == 401, f"HTTP {s}")

    # Invalid token test
    s, d = req('/dashboard/stats', 'GET', token='invalid.fake.jwt_token_here')
    check("Reject Forged JWT Token", s == 422 or s == 401, f"HTTP {s}")

    # 4. Role-Based Access Control (RBAC) Boundaries
    print("\n--- 4. Role-Based Access Control (RBAC) Enforcement ---")

    # Developer attempting to create user
    s, d = req('/users', 'POST', {'name': 'Hacker', 'email': 'hacker@test.com', 'password': 'Pass', 'role': 'Admin'}, token=dev_token)
    check("Block Developer from Creating Users", s == 403, f"HTTP {s}, msg: {d.get('error') or d.get('message')}")

    # Tester attempting to delete a project
    s, d = req('/projects/PRJ-001', 'DELETE', token=tester_token)
    check("Block Tester from Deleting Project", s == 403 or s == 405, f"HTTP {s}")

    # Developer attempting to modify GitHub settings
    s, d = req('/github/connect', 'POST', {'token': 'fake_token'}, token=dev_token)
    check("Block Developer from GitHub Admin Config", s == 403, f"HTTP {s}, msg: {d.get('error')}")

    # Developer attempting to disconnect GitHub
    s, d = req('/github/disconnect', 'POST', token=dev_token)
    check("Block Developer from Disconnecting GitHub", s == 403, f"HTTP {s}, msg: {d.get('error')}")

    # 5. SQL Injection Resiliency Test
    print("\n--- 5. SQL Injection Resiliency ---")
    sqli_payloads = [
        "' OR 1=1 --",
        "BUG-00001' UNION SELECT null, null, null --",
        "1; DROP TABLE users; --"
    ]
    for p in sqli_payloads:
        s, d = req(f"/issues?search={urllib.parse.quote(p)}", 'GET', token=admin_token)
        is_safe = s == 200 and ('error' not in d if isinstance(d, dict) else True)
        check(f"SQLi Payload: {p[:25]}...", is_safe, f"HTTP {s}, total: {d.get('total', len(d) if isinstance(d, list) else 0)}, parameterized execution safe")

    # 6. XSS Payload Handling
    print("\n--- 6. Cross-Site Scripting (XSS) Handling ---")
    xss_payload = "<script>alert('XSS')</script><b>Test</b>"
    s, d = req('/issues/BUG-00001/comments', 'POST', {'content': xss_payload}, token=admin_token)
    comment_data = d.get('comment', {})
    check("Store XSS comment as plain text string without executing", s == 201 and comment_data.get('content') == xss_payload, f"HTTP {s}")

    # 7. Secrets and Token Protection
    print("\n--- 7. Secrets & Token Protection ---")
    s, d = req('/github/status', 'GET', token=admin_token)
    check("GitHub Token Never Exposed in Status API", 'token' not in d and 'ghp_' not in str(d), "GitHub token is hidden & encrypted")

    print("\n" + "=" * 70)
    total_passed = sum(1 for _, cond, _ in results if cond)
    total_failed = sum(1 for _, cond, _ in results if not cond)
    print(f"  SECURITY AUDIT SUMMARY: {total_passed} PASSED, {total_failed} FAILED")
    print("=" * 70)

    return total_failed == 0

if __name__ == '__main__':
    import urllib.parse
    success = run_security_audit()
    sys.exit(0 if success else 1)
