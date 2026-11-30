"""Migration script: Add database performance indexes for issues, sprints, and filters."""
import os
import sys

base_dir = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
backend_dir = os.path.join(base_dir, "backend")
if backend_dir not in sys.path:
    sys.path.insert(0, backend_dir)

from app import create_app
from extensions import db
from sqlalchemy import text

INDEXES = [
    "CREATE INDEX IF NOT EXISTS ix_issues_project_id ON issues(project_id);",
    "CREATE INDEX IF NOT EXISTS ix_issues_sprint_id ON issues(sprint_id);",
    "CREATE INDEX IF NOT EXISTS ix_issues_status ON issues(status);",
    "CREATE INDEX IF NOT EXISTS ix_issues_assigned_to ON issues(assigned_to);",
    "CREATE INDEX IF NOT EXISTS ix_issues_reported_by ON issues(reported_by);",
    "CREATE INDEX IF NOT EXISTS ix_issues_priority ON issues(priority);",
    "CREATE INDEX IF NOT EXISTS ix_issues_severity ON issues(severity);",
    "CREATE INDEX IF NOT EXISTS ix_issues_created_at ON issues(created_at);",
    "CREATE INDEX IF NOT EXISTS ix_issues_created_date ON issues(created_date);",
    "CREATE INDEX IF NOT EXISTS ix_issues_updated_at ON issues(updated_at);",
    "CREATE INDEX IF NOT EXISTS ix_sprints_project_id ON sprints(project_id);",
    "CREATE INDEX IF NOT EXISTS ix_sprints_status ON sprints(status);",
    "CREATE INDEX IF NOT EXISTS ix_sprints_start_date ON sprints(start_date);"
]

def apply_indexes():
    app = create_app()
    with app.app_context():
        for sql in INDEXES:
            db.session.execute(text(sql))
        db.session.commit()
        print(f"[OK] Successfully applied {len(INDEXES)} performance indexes to PostgreSQL.")

if __name__ == "__main__":
    apply_indexes()
