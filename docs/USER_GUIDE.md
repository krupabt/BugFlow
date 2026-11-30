# BugFlow – User Guide

Welcome to **BugFlow – Intelligent Software Defect and Issue Tracking System**. This guide explains how each of the four team roles navigates and operates the platform.

---

## 1. Getting Started & Navigation

1. Open `http://localhost:5173` in your web browser.
2. Log in using your assigned email/username and password (see `DEMO_CREDENTIALS.md` for local demonstration accounts).
3. Upon login, BugFlow automatically routes you to your role-specific dashboard:
   - **Admin:** `/admin/dashboard`
   - **Project Manager:** `/manager/dashboard`
   - **Developer:** `/developer/dashboard`
   - **Tester:** `/tester/dashboard`

### Left Sidebar Navigation
- **Dashboard:** Role-scoped metrics, Kanban sprint snapshot, recent activity, and DevOps summary.
- **Projects:** View and manage tracked software projects and team memberships.
- **Issues:** Search, filter, create, inspect, and update defects.
- **Sprints:** Manage Agile sprints and sprint Kanban boards.
- **Backlog:** Review unassigned project defects and move them into sprints.
- **Analytics:** View cross-project quality health, age distributions, and detailed charts (also links to Executive Reports & PDF export).
- **GitHub:** Inspect repository connection status, live commits, branches, and unified diffs.
- **CI/CD:** Monitor GitHub Actions workflow runs and trigger automated `pytest` test execution.
- **Team:** View team directory and (for Admins) manage user accounts and roles.
- **Settings:** View profile and system configuration.

---

## 2. Role Workflows

### A. Admin Workflow (`ADMIN`)
Admins have full system-wide visibility and administrative control across all projects, users, and integrations.
- **User Management (`/team`):**
  - Click **Add User** to create new team accounts and assign roles (`ADMIN`, `PROJECT_MANAGER`, `DEVELOPER`, `TESTER`).
  - Edit existing users, change roles, or toggle active/inactive account status.
- **Project Management (`/projects`):**
  - Create new software projects, assign Project Managers, and add team members.
- **GitHub Integration Configuration (`/github`):**
  - Click **Connect Repository** to configure a GitHub Personal Access Token (encrypted via Fernet AES before storage) or **Disconnect** the integration.
  - Click **Refresh** to force a live sync from the GitHub REST API.
- **Executive Oversight (`/admin/dashboard`, `/analytics`, `/reports`):**
  - Monitor all 735+ issues, project-level resolution rates, and export PDF reports.

---

### B. Project Manager Workflow (`PROJECT_MANAGER`)
Project Managers oversee their assigned projects, sprint planning, and developer workload.
- **Managed Projects (`/manager/dashboard`, `/projects`):**
  - View scoped metrics and progress percentages for assigned projects.
- **Sprint Planning (`/sprints`, `/backlog`):**
  - Create new sprints (`Planned`, `Active`, `Completed`) with start/end dates and goals.
  - Open **Backlog** to assign unassigned defects into an active sprint.
- **Issue Triage & Assignment (`/issues`):**
  - Open any project issue to assign or reassign it to a Developer.
  - Monitor issue progression across `Open` → `In Progress` → `Testing` → `Resolved` → `Closed`.
- **Quality Analytics (`/analytics`):**
  - Track defect hotspots by module/component and monitor average resolution times.

---

### C. Developer Workflow (`DEVELOPER`)
Developers focus on resolving assigned defects and linking code changes.
- **Developer Dashboard (`/developer/dashboard`):**
  - Quickly view assigned open/in-progress issues and active sprint tasks.
- **Working on an Issue (`/issues/<id>`):**
  - Review the **Description** tab (steps to reproduce, expected vs. actual result, environment, and affected module).
  - Transition status from `Open` → `In Progress` when starting work.
  - Transition status from `In Progress` → `Testing` when a fix is ready for QA verification.
  - Post technical notes in the **Comments** tab and upload supporting logs or screenshots in **Attachments**.
- **Linking Commits (`/issues/<id>` → GitHub Activity tab):**
  - Reference the issue key (e.g., `BUG-00086`) in commit messages for automatic linking, or click **Link Commit** and paste a commit SHA manually.
  - Click **Diff** to inspect unified code changes directly inside BugFlow.

---

### D. Tester Workflow (`TESTER`)
Testers report new defects, verify fixes in the `Testing` queue, and guard release quality.
- **Reporting a New Bug (`/issues/create`):**
  - Click **Report Issue** and fill in Title, Project, Severity (`Critical`–`Low`), Priority (`P1`–`P4`), Affected Module, Environment, Steps to Reproduce, Expected Result, and Actual Result.
  - Attach screenshots or log files directly during or after creation.
- **Verification Queue (`/tester/dashboard`, `/issues`):**
  - Filter issues by status `Testing` to review developer fixes.
  - If the fix passes verification: transition status from `Testing` → `Resolved` (or `Closed`).
  - If the fix fails verification: reopen the issue (`Testing` → `In Progress`), which automatically increments the issue's **Reopen Count** and logs the reason in the audit trail.
- **CI/CD Verification (`/cicd`):**
  - Inspect recent GitHub Actions workflow runs and click **Run Automated Tests** to execute the `pytest` suite and review test results.
