import sqlite3
from datetime import datetime

class DatabaseManager:
    def __init__(self, db_path="bettertasks.db"):
        self.db_path = db_path
        self.init_db()

    def _get_connection(self):
        """Returns a database connection that automatically handles row mapping."""
        conn = sqlite3.connect(self.db_path)
        conn.row_factory = sqlite3.Row  # Allows accessing columns by name like row['title']
        return conn

    def init_db(self):
        """Creates the unified tracking table if it doesn't exist yet."""
        query = """
        CREATE TABLE IF NOT EXISTS tasks (
            id TEXT PRIMARY KEY,
            source TEXT NOT NULL,         -- 'CANVAS', 'FSAE', 'PERSONAL'
            title TEXT NOT NULL,
            description TEXT,
            due_datetime TEXT NOT NULL,   -- ISO 8601 String (YYYY-MM-DD HH:MM:SS)
            status TEXT DEFAULT 'TODO',   -- 'TODO', 'IN_PROGRESS', 'DONE'
            
            -- Conditional Metadata Fields
            assigned_to TEXT,             -- Used for FSAE / Custom tracking teams
            urgency_weight INTEGER,       -- Manual scalar for engineering priority overrides
            course_name TEXT              -- Saved for Canvas academic assignments
        );
        """
        with self._get_connection() as conn:
            conn.execute(query)
            conn.commit()

    def save_task(self, task_id, source, title, description, due_datetime, 
                  status='TODO', assigned_to=None, urgency_weight=3, course_name=None):
        """Inserts or updates a task in the database (Upsert operation)."""
        query = """
        INSERT INTO tasks (id, source, title, description, due_datetime, status, assigned_to, urgency_weight, course_name)
        VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
        ON CONFLICT(id) DO UPDATE SET
            title=excluded.title,
            description=excluded.description,
            due_datetime=excluded.due_datetime,
            status=excluded.status,
            assigned_to=excluded.assigned_to,
            urgency_weight=excluded.urgency_weight,
            course_name=excluded.course_name;
        """
        with self._get_connection() as conn:
            conn.execute(query, (task_id, source, title, description, due_datetime, 
                                 status, assigned_to, urgency_weight, course_name))
            conn.commit()

    def get_active_tasks(self):
        """Fetches all tasks that aren't marked complete."""
        query = "SELECT * FROM tasks WHERE status != 'DONE' ORDER BY due_datetime ASC"
        with self._get_connection() as conn:
            cursor = conn.execute(query)
            return [dict(row) for row in cursor.fetchall()]

    def delete_task(self, task_id):
        """Removes a task entirely from the local storage cache."""
        query = "DELETE FROM tasks WHERE id = ?"
        with self._get_connection() as conn:
            conn.execute(query, (task_id,))
            conn.commit()