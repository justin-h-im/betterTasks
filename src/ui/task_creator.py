# src/ui/task_creator.py
import uuid
from PySide6.QtWidgets import (QWidget, QVBoxLayout, QHBoxLayout, QLabel, 
                             QLineEdit, QTextEdit, QComboBox, QDateTimeEdit, QPushButton)
from PySide6.QtCore import Qt, QDateTime
from src.database.db_manager import DatabaseManager

class TaskCreatorWindow(QWidget):
    def __init__(self, db_manager, refresh_callback=None):
        super().__init__()
        self.db = db_manager
        self.refresh_callback = refresh_callback
        self.init_ui()

    def init_ui(self):
        self.setWindowTitle("Create Custom Task — betterTasks")
        self.resize(450, 520)
        
        # Frameless window hint is skipped here so you can easily move/close the input box
        self.setStyleSheet("""
            QWidget { 
                background-color: #181818; 
                color: white; 
                font-family: 'Segoe UI', Arial; 
            }
            QLineEdit, QTextEdit, QComboBox, QDateTimeEdit { 
                background-color: #252525; 
                border: 1px solid #333; 
                border-radius: 6px; 
                padding: 6px; 
                color: white;
            }
            QLineEdit:focus, QTextEdit:focus, QComboBox:focus, QDateTimeEdit:focus {
                border: 1px solid #05B8CC;
            }
            QLabel { 
                font-weight: bold; 
                color: #05B8CC; 
                margin-top: 10px; 
            }
            QPushButton { 
                background-color: #05B8CC; 
                color: black; 
                font-weight: bold; 
                border-radius: 6px; 
                padding: 10px; 
                margin-top: 20px;
                border: none;
            }
            QPushButton:hover { 
                background-color: #049aa8; 
            }
        """)

        layout = QVBoxLayout(self)
        layout.setContentsMargins(20, 20, 20, 20)

        # Task Title
        layout.addWidget(QLabel("Task Title:"))
        self.title_input = QLineEdit()
        self.title_input.setPlaceholderText("e.g., [FSAE] Finalize Monocoque Insert Analysis")
        layout.addWidget(self.title_input)

        # Source / Category Selection
        layout.addWidget(QLabel("Category / Source:"))
        self.source_input = QComboBox()
        self.source_input.addItems(["FSAE", "PERSONAL"])
        layout.addWidget(self.source_input)

        # Description
        layout.addWidget(QLabel("Description / Deliverables:"))
        self.desc_input = QTextEdit()
        self.desc_input.setPlaceholderText("Detail tolerance criteria, specific software metrics, or goals...")
        layout.addWidget(self.desc_input)

        # Assignee Field (Conditional Metadata)
        layout.addWidget(QLabel("Assigned To (Leave blank if Personal):"))
        self.assignee_input = QLineEdit()
        self.assignee_input.setPlaceholderText("e.g., Justin, Aero Subteam, etc.")
        layout.addWidget(self.assignee_input)

        # Urgency Scale
        layout.addWidget(QLabel("Urgency Weight (1 = Backlog, 5 = Immediate Action):"))
        self.urgency_input = QComboBox()
        self.urgency_input.addItems(["1", "2", "3", "4", "5"])
        self.urgency_input.setCurrentIndex(2) # Default middle-ground priority scalar
        layout.addWidget(self.urgency_input)

        # Due Date Execution Constraint
        layout.addWidget(QLabel("Due Date & Time Target:"))
        self.date_input = QDateTimeEdit(QDateTime.currentDateTime().addDays(1))
        self.date_input.setCalendarPopup(True)
        self.date_input.setDisplayFormat("yyyy-MM-dd HH:mm:ss")
        layout.addWidget(self.date_input)

        # Execution Trigger Button
        save_btn = QPushButton("Commit Task to Desktop Dashboard")
        save_btn.clicked.connect(self.handle_save)
        layout.addWidget(save_btn)

    def handle_save(self):
        title = self.title_input.text().strip()
        if not title:
            return # Block empty submissions
        
        # Establish unique ID strings for our manual task nodes
        task_id = str(uuid.uuid4())
        source = self.source_input.currentText()
        desc = self.desc_input.toPlainText().strip()
        assignee = self.assignee_input.text().strip() or None
        urgency = int(self.urgency_input.currentText())
        due_str = self.date_input.dateTime().toString("yyyy-MM-dd HH:mm:ss")

        # Push elements out to our persistent SQLite engine layer
        self.db.save_task(
            task_id=task_id,
            source=source,
            title=title,
            description=desc,
            due_datetime=due_str,
            assigned_to=assignee,
            urgency_weight=urgency
        )

        # Fire callback script to update the desktop layout instantly
        if self.refresh_callback:
            self.refresh_callback()

        self.close()