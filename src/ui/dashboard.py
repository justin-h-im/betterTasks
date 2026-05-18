import sys
import win32con
import win32gui
from PySide6.QtWidgets import QPushButton, QApplication, QMainWindow, QWidget, QHBoxLayout, QVBoxLayout, QLabel, QFrame
from PySide6.QtCore import Qt

from src.database.db_manager import DatabaseManager
from src.ui.task_creator import TaskCreatorWindow

class BetterTasksDisplay(QMainWindow):
    def __init__(self):
        super().__init__()
        self.db = DatabaseManager()
        self.creator_window = None 
        
        self.setWindowTitle("betterTasks Engine")
        self.setWindowFlags(Qt.FramelessWindowHint | Qt.WindowDoesNotAcceptFocus)
        self.setAttribute(Qt.WA_TranslucentBackground)

        screen = QApplication.primaryScreen()
        screen_geometry = screen.geometry()
        self.setGeometry(0, 0, screen_geometry.width(), screen_geometry.height())

        self.main_widget = QWidget()
        self.setCentralWidget(self.main_widget)
        
        # Global Root Layout (Vertical stack: Top Bar -> Data Columns)
        root_layout = QVBoxLayout(self.main_widget)
        root_layout.setContentsMargins(60, 40, 60, 60)
        root_layout.setSpacing(20)

        top_bar_layout = QHBoxLayout()
        
        app_title = QLabel("betterTasks // Workspace Control Panel")
        app_title.setStyleSheet("color: rgba(255, 255, 255, 0.4); font-size: 14px; font-weight: bold; font-family: 'Segoe UI';")
        top_bar_layout.addWidget(app_title)
        top_bar_layout.addStretch()

        self.add_task_btn = QPushButton("Add Custom Task")
        self.add_task_btn.setCursor(Qt.PointingHandCursor)
        self.add_task_btn.setStyleSheet("""
            QPushButton {
                background-color: rgba(5, 184, 204, 0.2);
                color: #05B8CC;
                border: 1px solid #05B8CC;
                border-radius: 6px;
                padding: 8px 16px;
                font-weight: bold;
                font-size: 13px;
            }
            QPushButton:hover {
                background-color: #05B8CC;
                color: black;
            }
        """)
        self.add_task_btn.clicked.connect(self.open_task_creator)
        top_bar_layout.addWidget(self.add_task_btn)
        
        root_layout.addLayout(top_bar_layout)

        grid_container = QWidget()
        self.main_layout = QHBoxLayout(grid_container)
        self.main_layout.setContentsMargins(0, 0, 0, 0)
        self.main_layout.setSpacing(50)
        
        root_layout.addWidget(grid_container, 1)

        self.setContextMenuPolicy(Qt.CustomContextMenu)
        self.customContextMenuRequested.connect(self.show_right_click_menu)

        self.refresh_dashboard_view()

    def open_task_creator(self):
        """Spawns the standalone input dialog securely."""
        self.creator_window = TaskCreatorWindow(self.db, refresh_callback=self.refresh_dashboard_view)
        self.creator_window.show()

    def refresh_dashboard_view(self):
        while self.main_layout.count():
            item = self.main_layout.takeAt(0)
            widget = item.widget()
            if widget:
                widget.deleteLater()
            else:
                self.clear_layout(item.layout())

        left_column = QVBoxLayout()
        right_column = QVBoxLayout()

        timeline_header = QLabel("PROJECT & DEADLINE TIMELINE")
        timeline_header.setStyleSheet("color: #05B8CC; font-size: 20px; font-weight: bold; background: transparent;")
        left_column.addWidget(timeline_header)

        all_tasks = self.db.get_active_tasks()

        if not all_tasks:
            empty_lbl = QLabel("No active projects or tracking deadlines log found.")
            empty_lbl.setStyleSheet("color: #666666; font-size: 14px; font-style: italic;")
            left_column.addWidget(empty_lbl)
        else:
            for task in all_tasks:
                self.build_graphical_timeline_node(left_column, task)

        kanban_header = QLabel("RECOMMENDED KANBAN QUEUE")
        kanban_header.setStyleSheet("color: #2ECC71; font-size: 20px; font-weight: bold; background: transparent;")
        right_column.addWidget(kanban_header)
        
        for task in all_tasks:
            if task['source'] == 'FSAE':
                self.build_kanban_card(right_column, task)

        left_column.addStretch()
        right_column.addStretch()

        self.main_layout.addLayout(left_column, 1)
        self.main_layout.addLayout(right_column, 1)

    def clear_layout(self, layout):
        if layout is not None:
            while layout.count():
                item = layout.takeAt(0)
                widget = item.widget()
                if widget: widget.deleteLater()
                else: self.clear_layout(item.layout())

    def build_graphical_timeline_node(self, target_column, task):
        node_frame = QFrame()
        node_frame.setStyleSheet("""
            QFrame {
                background-color: rgba(25, 25, 25, 0.75);
                border-left: 4px solid #05B8CC;
                border-radius: 4px;
                padding: 10px;
            }
        """)
        layout = QVBoxLayout(node_frame)
        
        meta_str = f"[{task['source']}] Due: {task['due_datetime']}"
        if task['course_name']: meta_str += f" | {task['course_name']}"
        
        meta_lbl = QLabel(meta_str)
        meta_lbl.setStyleSheet("color: #05B8CC; font-size: 11px; font-weight: bold;")
        
        title_lbl = QLabel(task['title'])
        title_lbl.setStyleSheet("color: white; font-size: 15px; font-weight: bold;")
        
        layout.addWidget(meta_lbl)
        layout.addWidget(title_lbl)
        target_column.addWidget(node_frame)

    def build_kanban_card(self, target_column, task):
        card_frame = QFrame()
        card_frame.setStyleSheet("""
            QFrame {
                background-color: rgba(35, 35, 35, 0.8);
                border: 1px solid rgba(255,255,255,0.08);
                border-radius: 10px;
                padding: 15px;
            }
        """)
        layout = QVBoxLayout(card_frame)
        
        title = QLabel(task['title'])
        title.setStyleSheet("color: white; font-size: 16px; font-weight: bold;")
        
        desc = QLabel(task['description'] or "No structural description provided.")
        desc.setStyleSheet("color: #BBBBBB; font-size: 13px;")
        desc.setWordWrap(True)
        
        badge_layout = QHBoxLayout()
        assignee_lbl = QLabel(f"👤 {task['assigned_to'] or 'Unassigned'}")
        assignee_lbl.setStyleSheet("color: #2ECC71; font-size: 12px; font-weight: bold;")
        
        weight_lbl = QLabel(f"🔥 Priority Scalar: {task['urgency_weight']}/5")
        weight_lbl.setStyleSheet("color: #E74C3C; font-size: 12px; font-weight: bold;")
        
        badge_layout.addWidget(assignee_lbl)
        badge_layout.addWidget(weight_lbl)
        badge_layout.addStretch()

        complete_btn = QPushButton("✓ Complete")
        complete_btn.setCursor(Qt.PointingHandCursor)
        complete_btn.setFixedWidth(90)
        complete_btn.setStyleSheet("""
            QPushButton {
                background-color: rgba(46, 204, 113, 0.15);
                color: #2ECC71;
                border: 1px solid #2ECC71;
                border-radius: 4px;
                padding: 4px 8px;
                font-size: 11px;
                font-weight: bold;
            }
            QPushButton:hover {
                background-color: #2ECC71;
                color: black;
            }
        """)

        task_id = task['id']
        complete_btn.clicked.connect(lambda: self.mark_task_done(task_id))
        badge_layout.addWidget(complete_btn)
        
        layout.addWidget(title)
        layout.addWidget(desc)
        layout.addLayout(badge_layout)
        target_column.addWidget(card_frame)

    def mark_task_done(self, task_id):
        """Updates the selected task's status to archive it from the desktop dashboard view."""
        with self.db._get_connection() as conn:
            cursor = conn.execute("SELECT * FROM tasks WHERE id = ?", (task_id,))
            task = cursor.fetchone()
            
        if task:
            self.db.save_task(
                task_id=task['id'],
                source=task['source'],
                title=task['title'],
                description=task['description'],
                due_datetime=task['due_datetime'],
                status='DONE', 
                assigned_to=task['assigned_to'],
                urgency_weight=task['urgency_weight'],
                course_name=task['course_name']
            )
            
            self.refresh_dashboard_view()

    def show_right_click_menu(self, pos):
        from PySide6.QtWidgets import QMenu
        context_menu = QMenu(self)
        context_menu.setStyleSheet("QMenu { background-color: #1e1e1e; color: white; }")
        
        create_action = context_menu.addAction("Add Custom Task")
        exit_action = context_menu.addAction("Exit betterTasks")
        
        action = context_menu.exec(self.mapToGlobal(pos))
        if action == create_action:
            self.creator_window = TaskCreatorWindow(self.db, refresh_callback=self.refresh_dashboard_view)
            self.creator_window.show()
        elif action == exit_action:
            self.close()

    def lock_to_wallpaper_layer(self):     
        self.setWindowOpacity(0.0)
        self.show()
        
        hwnd = int(self.winId())
        extended_style = win32gui.GetWindowLong(hwnd, win32con.GWL_EXSTYLE)
        extended_style |= win32con.WS_EX_TOOLWINDOW 
        extended_style |= win32con.WS_EX_NOACTIVATE
        win32gui.SetWindowLong(hwnd, win32con.GWL_EXSTYLE, extended_style)
        
        win32gui.SetWindowPos(hwnd, win32con.HWND_BOTTOM, 0, 0, 0, 0, 
                             win32con.SWP_NOMOVE | win32con.SWP_NOSIZE | win32con.SWP_NOACTIVATE)
        self.setWindowOpacity(1.0)