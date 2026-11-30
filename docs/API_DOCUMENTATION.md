# BugFlow – REST API Documentation

**Base URL:** `http://localhost:5000/api`  
**Authentication:** Bearer JWT Token (`Authorization: Bearer <access_token>`)  
**Content-Type:** `application/json` (except file uploads which use `multipart/form-data`)

---

## 1. Health Check

### `GET /api/health`
Verifies that the Flask API service is running.
- **Auth Required:** No
- **Response (`200 OK`):**
```json
{
  "status": "healthy",
  "service": "BugFlow API",
  "version": "1.0.0"
}
```

---

## 2. Authentication (`/api/auth`)

### `POST /api/auth/register`
Registers a new user account.
- **Auth Required:** No
- **Request Body:**
```json
{
  "name": "Alex Morgan",
  "email": "alex@example.org",
  "password": "<user_password>",
  "role": "DEVELOPER"
}
```
- **Response (`201 Created`):** Returns `message`, `access_token`, and `user` object.

### `POST /api/auth/login`
Authenticates an active user by email, display name, or user ID and returns a JWT token.
- **Auth Required:** No
- **Request Body:**
```json
{
  "email": "krupa@example.org",
  "password": "<user_password>"
}
```
- **Response (`200 OK`):**
```json
{
  "message": "Login successful.",
  "access_token": "<jwt_token>",
  "user": {
    "id": "USR-001",
    "name": "Krupa",
    "email": "krupa@example.org",
    "role": "ADMIN",
    "role_display": "Admin",
    "active": true
  }
}
```

### `GET /api/auth/me`
Returns the profile of the currently authenticated user.
- **Auth Required:** Yes (JWT)
- **Response (`200 OK`):** `{"user": { ... }}`

### `POST /api/auth/logout`
Acknowledges client-side session logout.
- **Auth Required:** Optional

---

## 3. Role-Based Dashboard (`/api/dashboard`)

### `GET /api/dashboard/stats`
Returns role-scoped statistics, summary cards, Kanban sprint preview, recent issues, comments, and attachments.
- **Auth Required:** Yes (JWT)
- **Query Parameters:**
  - `project_id` (optional): Filter metrics to a specific project ID or `All`.
  - `sprint_id` (optional): Specific sprint for Kanban preview.
  - `date_range` (optional): `7d`, `30d`, `90d`, `year`, `custom`.
  - `start_date`, `end_date` (optional): `YYYY-MM-DD` when `date_range=custom`.
- **Response (`200 OK`):** Includes `role`, `totals` (`total_issues`, `open_issues`, `in_progress`, `testing`, `resolved`, `closed`, `resolved_total`), `summary_cards`, `scoped_projects`, `recent_issues`, `recent_comments`, and `recent_attachments`.

### `GET /api/dashboard/recent-activity`
Returns recent scoped issue activity and transitions.
- **Auth Required:** Yes (JWT)

### `GET /api/dashboard/recent-comments`
Returns recent comments scoped to accessible issues.
- **Auth Required:** Yes (JWT)

### `GET /api/dashboard/recent-attachments`
Returns recent attachments scoped to accessible issues.
- **Auth Required:** Yes (JWT)

---

## 4. User Management (`/api/users`)

### `GET /api/users`
Lists team users.
- **Auth Required:** Yes (JWT)
- **Response (`200 OK`):** Array of user objects.

### `POST /api/users`
Creates a new user account (**Admin only**).
- **Auth Required:** Yes (JWT – `ADMIN`)
- **Error (`403 Forbidden`):** Returned if caller is not an Admin.

### `GET /api/users/<user_id>`
Retrieves a single user profile.
- **Auth Required:** Yes (JWT)

### `PUT /api/users/<user_id>`
Updates user details or role (**Admin only**).
- **Auth Required:** Yes (JWT – `ADMIN`)

### `PATCH /api/users/<user_id>/status`
Activates or deactivates a user account (**Admin only**).
- **Auth Required:** Yes (JWT – `ADMIN`)

### `DELETE /api/users/<user_id>`
Deletes a user account (**Admin only**).
- **Auth Required:** Yes (JWT – `ADMIN`)

---

## 5. Project Management (`/api/projects`)

### `GET /api/projects`
Lists projects accessible to the authenticated user.
- **Auth Required:** Yes (JWT)
- **Query Parameters:** `include_stats` (`true`/`false`).

### `POST /api/projects`
Creates a new project (**Admin only**).
- **Auth Required:** Yes (JWT – `ADMIN`)

### `GET /api/projects/<project_id>`
Retrieves project details, project manager, and team members.
- **Auth Required:** Yes (JWT)

### `PUT /api/projects/<project_id>`
Updates project metadata or assigned project manager.
- **Auth Required:** Yes (JWT)

### `GET /api/projects/<project_id>/issues`
Lists issues belonging to the project.
- **Auth Required:** Yes (JWT)

### `POST /api/projects/<project_id>/members`
Assigns a team member to the project.
- **Auth Required:** Yes (JWT)

---

## 6. Issue Management (`/api/issues`)

### `GET /api/issues`
Retrieves paginated, role-scoped issues with filtering and search.
- **Auth Required:** Yes (JWT)
- **Query Parameters:**
  - `page` (int, default `1`), `limit` (int, default `20`)
  - `search` (string): Matches ID, title, description, or module
  - `status`, `severity`, `priority`, `project_id`, `assigned_to`, `sprint_id`, `issue_type`, `affected_module`
- **Response (`200 OK`):**
```json
{
  "issues": [ ... ],
  "total": 735,
  "page": 1,
  "limit": 20,
  "pages": 37
}
```

### `POST /api/issues`
Creates a new issue/defect.
- **Auth Required:** Yes (JWT)
- **Request Body:** `title`, `description`, `project_id`, `severity` (`Critical`/`High`/`Medium`/`Low`), `priority` (`P1`–`P4`), `issue_type`, `affected_module`, `environment`, `steps_to_reproduce`, `expected_result`, `actual_result`, `assigned_to` (optional), `sprint_id` (optional).
- **Response (`201 Created`):** Created issue object with generated ID (`BUG-XXXXX`).

### `GET /api/issues/<issue_id>`
Retrieves full issue details, comments, attachments, and status history.
- **Auth Required:** Yes (JWT)

### `PUT / PATCH /api/issues/<issue_id>`
Updates issue metadata and logs field changes in `issue_status_history`.
- **Auth Required:** Yes (JWT)

### `DELETE /api/issues/<issue_id>`
Deletes an issue (**Admin / authorized manager**).
- **Auth Required:** Yes (JWT)

### `PATCH /api/issues/<issue_id>/assign`
Assigns or reassigns an issue to a developer/team member.
- **Auth Required:** Yes (JWT)
- **Request Body:** `{"assigned_to": "USR-005"}`

### `PATCH / PUT /api/issues/<issue_id>/status`
Transitions an issue along the validated workflow:
- `Open` → `In Progress`
- `In Progress` → `Testing`
- `Testing` → `Resolved` | `In Progress`
- `Resolved` → `Closed` | `In Progress`
- `Closed` → `Open`
- **Auth Required:** Yes (JWT)
- **Request Body:** `{"status": "In Progress", "comment": "Investigating root cause"}`

### Comments, Attachments & History
- `GET /api/issues/<issue_id>/comments` — List comments
- `POST /api/issues/<issue_id>/comments` — Add comment (`{"content": "..."}`)
- `PUT /api/issues/<issue_id>/comments/<comment_id>` — Edit comment
- `DELETE /api/issues/<issue_id>/comments/<comment_id>` — Delete comment
- `GET /api/issues/<issue_id>/attachments` — List attachments
- `POST /api/issues/<issue_id>/attachments` — Upload file (`multipart/form-data`, allowed: `png, jpg, jpeg, gif, webp, svg, pdf, doc, docx, txt, csv, log, json, zip, tar, gz`)
- `GET /api/issues/<issue_id>/attachments/<attachment_id>/download` — Download attachment
- `DELETE /api/issues/<issue_id>/attachments/<attachment_id>` — Delete attachment
- `GET /api/issues/<issue_id>/activity` — Retrieve full status/audit history
- `GET /api/issues/<issue_id>/related` — Retrieve similar/related issues

---

## 7. Sprint & Backlog Management (`/api/sprints`)

### `GET /api/sprints`
Lists sprints accessible to the user with bulk issue counts.
- **Auth Required:** Yes (JWT)
- **Query Parameters:** `project_id`, `status` (`Planned`, `Active`, `Completed`).
- **Response (`200 OK`):** JSON array of sprint objects.

### `POST /api/sprints`
Creates a new sprint (`ADMIN` / `PROJECT_MANAGER`).
- **Auth Required:** Yes (JWT)

### `GET /api/sprints/<sprint_id>`
Retrieves sprint details and assigned issues.
- **Auth Required:** Yes (JWT)

### `PUT /api/sprints/<sprint_id>`
Updates sprint details (`name`, `goal`, `start_date`, `end_date`, `status`).
- **Auth Required:** Yes (JWT)

### `PATCH /api/sprints/<sprint_id>/status`
Updates sprint status (`Planned`, `Active`, `Completed`).
- **Auth Required:** Yes (JWT)

### `DELETE /api/sprints/<sprint_id>`
Deletes a sprint.
- **Auth Required:** Yes (JWT)

### `GET /api/sprints/<sprint_id>/backlog`
Lists project issues not assigned to the specified sprint.
- **Auth Required:** Yes (JWT)

### `POST /api/sprints/<sprint_id>/issues`
Adds an issue from the backlog into the sprint (`{"issue_id": "BUG-00001"}`).
- **Auth Required:** Yes (JWT)

### `DELETE /api/sprints/<sprint_id>/issues/<issue_id>`
Removes an issue from the sprint back to the backlog.
- **Auth Required:** Yes (JWT)

### `PATCH / PUT /api/sprints/<sprint_id>/issues/<issue_id>/status`
Updates an issue's status from the Sprint Kanban board.
- **Auth Required:** Yes (JWT)

---

## 8. Reports, Analytics & Assistant

### `GET /api/reports`
Returns aggregated executive metrics (`total_issues`, `resolved_issues`, `unresolved_issues`, `resolution_rate`, `avg_resolution_hours`, `reopened_issues`, `by_status`, `by_priority`, `by_severity`, `by_type`, `project_wise`, `resolved_vs_unresolved`).
- **Auth Required:** Yes (JWT)
- **Query Parameters:** `project_id` (optional)

### `GET /api/analytics/projects`
Returns cross-project analytics summaries (`projects_count`, `data` array).
- **Auth Required:** Yes (JWT)

### `GET /api/analytics/projects/<project_id>`
Returns detailed analytics for a single project (donut distributions, resolution rate, average resolution time, quality health insights).
- **Auth Required:** Yes (JWT)

### `GET /api/analytics/detailed`
Returns system-wide or filtered detailed analytics (`summary`, `age_distribution`, `issues_by_status`, `top_5_projects_by_resolution_time`, `issues_by_project_and_component`).
- **Auth Required:** Yes (JWT)
- **Query Parameters:** `project_id`, `component`, `date_range`, `start_date`, `end_date`.

### `POST /api/assistant/similar`
Finds historically similar resolved defects using TF-IDF & cosine similarity.
- **Auth Required:** Yes (JWT)
- **Request Body:** `{"title": "...", "description": "...", "top_k": 3}`

---

## 9. GitHub Integration (`/api/github`) & Webhooks (`/api/webhooks`)

### `GET /api/github/status`
Returns verified GitHub repository connection metadata (cached 300s). Pass `?refresh=true` to bypass cache.
- **Auth Required:** No (never exposes secret tokens)

### `POST /api/github/connect`
Configures and encrypts (Fernet AES) a GitHub Personal Access Token (**Admin only**).
- **Auth Required:** Yes (JWT – `ADMIN`)

### `POST /api/github/disconnect`
Disconnects the active GitHub integration (**Admin only**).
- **Auth Required:** Yes (JWT – `ADMIN`)

### `GET /api/github/branches`
Lists repository branches from GitHub REST API (cached 300s; `?refresh=true` supported).

### `GET /api/github/commits`
Lists commits from GitHub REST API (cached 180s; supports `limit`, `branch`, `refresh=true`).

### `GET /api/github/commits/<commit_sha>`
Retrieves commit metadata, changed files summary, and unified diff patch (cached 600s).

### `GET /api/github/issues/<issue_id>/activity`
Retrieves commits explicitly linked or auto-referenced (`BUG-XXXXX`) for an issue.

### `POST /api/github/issues/<issue_id>/link`
Manually links a commit SHA to an issue (`{"commit_sha": "..."}`).
- **Auth Required:** Yes (JWT)

### `DELETE /api/github/issues/<issue_id>/unlink/<commit_sha>`
Removes a manual commit link from an issue.
- **Auth Required:** Yes (JWT)

### `POST /api/webhooks/github`
Receives GitHub webhook events (`ping`, `push`, `workflow_run`) with HMAC-SHA256 signature verification and duplicate delivery idempotency.

---

## 10. CI/CD Pipeline (`/api/cicd`)

### `GET /api/cicd/status`
Returns GitHub Actions connection status and workflow count (`?refresh=true` supported).

### `GET /api/cicd/workflows`
Lists GitHub Actions workflow definitions.

### `GET /api/cicd/runs`
Lists recent workflow runs from GitHub Actions (with PostgreSQL fallback; supports `limit`, `branch`, `refresh=true`).

### `GET /api/cicd/runs/<run_id>`
Retrieves details for a specific workflow run.

### `GET /api/cicd/latest`
Retrieves the latest CI/CD workflow run.

### `POST /api/cicd/run-tests`
Executes the automated `pytest` suite locally, parses JUnit XML results, and records a verified run in PostgreSQL.
- **Auth Required:** Yes (JWT)

### `GET /api/cicd/test-results`
Retrieves stored automated test execution results.

### `GET /api/cicd/metrics`
Returns aggregated CI/CD run counts, success rate, and average duration.
