# src/database/db_manager.py
import sqlite3
from datetime import datetime

class DatabaseManager:
    def __init__(self, db_path="bettertasks.db"):
        self.db_path = db_path
        self.init_db()

    def _get_connection(self):
        conn = sqlite3.connect(self.db_path)
        conn.row_factory = sqlite3.Row  
        return conn

    def init_db(self):
        query = """
        CREATE TABLE IF NOT EXISTS tasks (
            id TEXT PRIMARY KEY,
            source TEXT NOT NULL,         -- task sources
            title TEXT NOT NULL,
            description TEXT,
            due_datetime TEXT NOT NULL,   -- datetime format
            status TEXT DEFAULT 'TODO',   -- task status
            
            -- optional fields
            assigned_to TEXT,             
            urgency_weight INTEGER,       
            course_name TEXT              
        );
        """
        with self._get_connection() as conn:
            conn.execute(query)
            conn.commit()

    def save_task(self, task_id, source, title, description, due_datetime, 
                  status='TODO', assigned_to=None, urgency_weight=3, course_name=None):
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
        query = "SELECT * FROM tasks WHERE status != 'DONE' ORDER BY due_datetime ASC"
        with self._get_connection() as conn:
            cursor = conn.execute(query)
            return [dict(row) for row in cursor.fetchall()]

    def delete_task(self, task_id):
        query = "DELETE FROM tasks WHERE id = ?"
        with self._get_connection() as conn:
            conn.execute(query, (task_id,))
            conn.commit()

    def get_daily_recommendations(self, limit=3):
        query = "SELECT * FROM tasks WHERE status != 'DONE'"
        with self._get_connection() as conn:
            cursor = conn.execute(query)
            tasks = [dict(row) for row in cursor.fetchall()]
        
        now = datetime.now()
        scored_tasks = []
        
        for task in tasks:
            try:
                due_date = datetime.strptime(task['due_datetime'], "%Y-%m-%d %H:%M:%S")
                time_delta = due_date - now
                hours_remaining = time_delta.total_seconds() / 3600.0
                
                if hours_remaining <= 0:
                    hours_remaining = 0.1
                
                urgency = task['urgency_weight'] if task['urgency_weight'] else 3
                priority_score = (urgency * 10) / hours_remaining
                
            except Exception:
                priority_score = task['urgency_weight'] or 3
            
            task['priority_score'] = priority_score
            scored_tasks.append(task)
            
        scored_tasks.sort(key=lambda x: x['priority_score'], reverse=True)
        return scored_tasks[:limit]