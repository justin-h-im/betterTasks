# src/ui/dashboard.py
import sys
import win32con
import win32gui
from PySide6.QtWidgets import (QApplication, QMainWindow, QWidget, QHBoxLayout, 
                             QVBoxLayout, QLabel, QFrame, QPushButton)
from PySide6.QtCore import Qt

from src.database.db_manager import DatabaseManager
from src.ui.task_creator import TaskCreatorWindow

class BetterTasksDisplay(QMainWindow):
    def __init__(self, mode="Wallpaper"):
        super().__init__()
        self.db = DatabaseManager()
        self.creator_window = None 
        self.app_mode = mode.upper()
        
        self.setWindowTitle("BETTERTASKS // CONTROL_PANEL")
        
        # modular window flag configuration
        if self.app_mode == "WINDOW":
            # normal draggable window
            self.setWindowFlags(Qt.Window)
            # solid black background
            self.setStyleSheet("QMainWindow { background-color: #000000; }")
            self.resize(1280, 720) # baseline window bounds
        else:
            # seamless wallpaper background
            self.setWindowFlags(Qt.FramelessWindowHint | Qt.Tool)
            self.setAttribute(Qt.WA_TranslucentBackground)
            screen = QApplication.primaryScreen()
            screen_geometry = screen.geometry()
            self.setGeometry(0, 0, screen_geometry.width(), screen_geometry.height())
        
        self.main_widget = QWidget()
        self.setCentralWidget(self.main_widget)

        # Global Root Layout (Pins things top-to-bottom)
        root_layout = QVBoxLayout(self.main_widget)
        root_layout.setContentsMargins(60, 60, 60, 60)
        root_layout.setSpacing(30)

        top_bar_widget = QWidget()
        top_bar_widget.setObjectName("AchromaticHeaderPanel")
        
        top_bar_widget.setStyleSheet("""
            QWidget#AchromaticHeaderPanel {
                background-color: #000000;
                border: 1px solid #333333;
            }
        """)
        top_bar_layout = QHBoxLayout(top_bar_widget)
        top_bar_layout.setContentsMargins(20, 15, 20, 15)
        
        app_title = QLabel("BETTERTASKS // ACHROMATIC_RUSH_ENGINE_v1.0")
        app_title.setStyleSheet("color: #FFFFFF; font-size: 11px; font-weight: 800; letter-spacing: 2px; font-family: 'Consolas', monospace; border: none; background: transparent;")
        top_bar_layout.addWidget(app_title)
        top_bar_layout.addStretch()

        self.add_task_btn = QPushButton("[＋ LOG_NEW_OBJECTIVE]")
        self.add_task_btn.setCursor(Qt.PointingHandCursor)
        self.add_task_btn.setStyleSheet("""
            QPushButton {
                background-color: transparent;
                color: #FFFFFF;
                border: 1px solid #FFFFFF;
                border-radius: 0px;
                padding: 6px 14px;
                font-weight: bold;
                font-size: 11px;
                font-family: 'Consolas', monospace;
            }
            QPushButton:hover {
                background-color: #FFFFFF;
                color: #000000;
            }
        """)
        self.add_task_btn.clicked.connect(self.open_task_creator)
        top_bar_layout.addWidget(self.add_task_btn)
        
        # add header bar to top
        root_layout.addWidget(top_bar_widget)

        # main display grid
        grid_container = QWidget()
        self.main_layout = QHBoxLayout(grid_container)
        self.main_layout.setContentsMargins(0, 0, 0, 0)
        self.main_layout.setSpacing(60)
        
        root_layout.addWidget(grid_container, 1)

        self.setContextMenuPolicy(Qt.CustomContextMenu)
        self.customContextMenuRequested.connect(self.show_right_click_menu)

        # repopulate task columns
        self.refresh_dashboard_view()

    def open_task_creator(self):
        self.creator_window = TaskCreatorWindow(self.db, refresh_callback=self.refresh_dashboard_view)
        self.creator_window.show()

    def refresh_dashboard_view(self):
        while self.main_layout.count():
            item = self.main_layout.takeAt(0)
            widget = item.widget()
            if widget: widget.deleteLater()
            else: self.clear_layout(item.layout())

        left_column = QVBoxLayout()
        right_column = QVBoxLayout()

        # critical recommendations (left)
        rec_header = QLabel("// ALGORITHMIC_CRITICAL_FOCUS")
        rec_header.setStyleSheet("color: #FFFFFF; font-size: 14px; font-weight: 800; font-family: 'Consolas', monospace; letter-spacing: 1px;")
        left_column.addWidget(rec_header)

        recommended_tasks = self.db.get_daily_recommendations(limit=3)
        if not recommended_tasks:
            empty_lbl = QLabel("[ ALL_SYSTEM_OBJECTIVES_CLEAR ]")
            empty_lbl.setStyleSheet("color: #555555; font-size: 12px; font-family: 'Consolas', monospace;")
            left_column.addWidget(empty_lbl)
        else:
            for rank, task in enumerate(recommended_tasks, 1):
                self.build_recommended_focus_card(left_column, task, rank)

        # master backlog (right)
        backlog_header = QLabel("// SYSTEM_MASTER_BACKLOG")
        backlog_header.setStyleSheet("color: #FFFFFF; font-size: 14px; font-weight: 800; font-family: 'Consolas', monospace; letter-spacing: 1px;")
        right_column.addWidget(backlog_header)

        all_active = self.db.get_active_tasks()
        for task in all_active:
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

    def build_recommended_focus_card(self, target_column, task, rank):
        focus_frame = QFrame()
        focus_frame.setStyleSheet("""
            QFrame {
                background-color: #000000; /* Solid high-contrast black fill */
                border: 2px solid #FFFFFF;
                border-radius: 0px;
                padding: 16px;
            }
        """)
        # ... keep the rest of your label setup code inside this method the same ...
        layout = QVBoxLayout(focus_frame)
        
        meta_lbl = QLabel(f"PRIORITY_RANK_0{rank} // SOURCE_{task['source']}")
        meta_lbl.setStyleSheet("color: #FFFFFF; font-size: 10px; font-weight: bold; font-family: 'Consolas', monospace;")
        
        title_lbl = QLabel(task['title'].upper())
        title_lbl.setStyleSheet("color: #FFFFFF; font-size: 15px; font-weight: 800; font-family: 'Consolas', monospace;")
        
        layout.addWidget(meta_lbl)
        layout.addWidget(title_lbl)
        target_column.addWidget(focus_frame)

    def build_kanban_card(self, target_column, task):
        card_frame = QFrame()
        card_frame.setStyleSheet("""
            QFrame {
                background-color: #000000; /* solid black background */
                border: 1px solid #333333;
                border-radius: 0px;
                padding: 16px;
            }
        """)
        layout = QVBoxLayout(card_frame)
        
        title = QLabel(task['title'].upper())
        title.setStyleSheet("color: #FFFFFF; font-size: 14px; font-weight: bold; font-family: 'Consolas', monospace;")
        
        desc = QLabel(task['description'] or "NO_METADATA_PROVIDED")
        desc.setStyleSheet("color: #888888; font-size: 11px; font-family: 'Consolas', monospace;")
        desc.setWordWrap(True)
        
        layout.addWidget(title)
        layout.addWidget(desc)

        badge_layout = QHBoxLayout()
        meta_str = f"ID: {task['id'][:8]} | WEIGHT: {task['urgency_weight']}/5"
        meta_lbl = QLabel(meta_str.upper())
        meta_lbl.setStyleSheet("color: #555555; font-size: 10px; font-family: 'Consolas', monospace;")
        badge_layout.addWidget(meta_lbl)
        badge_layout.addStretch()

        complete_btn = QPushButton("[X_COMPLETE]")
        complete_btn.setCursor(Qt.PointingHandCursor)
        complete_btn.setFixedWidth(90)
        complete_btn.setStyleSheet("""
            QPushButton {
                background-color: transparent;
                color: #FFFFFF;
                border: 1px solid #333333;
                border-radius: 0px;
                padding: 4px 8px;
                font-size: 10px;
                font-weight: bold;
                font-family: 'Consolas', monospace;
            }
            QPushButton:hover {
                background-color: #FFFFFF;
                color: #000000;
                border: 1px solid #FFFFFF;
            }
        """)
        
        task_id = task['id']
        complete_btn.clicked.connect(lambda: self.mark_task_done(task_id))
        badge_layout.addWidget(complete_btn)
        
        layout.addLayout(badge_layout)
        target_column.addWidget(card_frame)

    def show_right_click_menu(self, pos):
        from PySide6.QtWidgets import QMenu
        context_menu = QMenu(self)
        context_menu.setStyleSheet("QMenu { background-color: #000000; color: #FFFFFF; border: 1px solid #333333; font-family: 'Consolas', monospace; }")
        create_action = context_menu.addAction("[＋ LOG_NEW_OBJECTIVE]")
        exit_action = context_menu.addAction("[❌ TERMINATE_PROCESS]")
        
        action = context_menu.exec(self.mapToGlobal(pos))
        if action == create_action: self.open_task_creator()
        elif action == exit_action: self.close()

    def mark_task_done(self, task_id):
        """update task status to done"""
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
                status='DONE',  # archive from active
                assigned_to=task['assigned_to'],
                urgency_weight=task['urgency_weight'],
                course_name=task['course_name']
            )
            self.refresh_dashboard_view()

    def lock_to_wallpaper_layer(self):
        if self.app_mode == "WINDOW":
            self.show()
            return

        self.setWindowOpacity(0.0)
        self.show()
        
        hwnd = int(self.winId())
        progman = win32gui.FindWindow("Progman", None)
        win32gui.SendMessageTimeout(progman, 0x052C, 0, 0, win32con.SMTO_NORMAL, 1000)
        
        def enum_windows_callback(top_hwnd, extra):
            def_view = win32gui.FindWindowEx(top_hwnd, 0, "SHELLDLL_DefView", None)
            if def_view:
                extra.append(win32gui.FindWindowEx(0, top_hwnd, "WorkerW", None))
            return True
            
        worker_windows = []
        win32gui.EnumWindows(enum_windows_callback, worker_windows)
        
        if worker_windows and worker_windows[0]:
            win32gui.SetParent(hwnd, worker_windows[0])
            
        extended_style = win32gui.GetWindowLong(hwnd, win32con.GWL_EXSTYLE)
        extended_style |= win32con.WS_EX_NOACTIVATE
        win32gui.SetWindowLong(hwnd, win32con.GWL_EXSTYLE, extended_style)
        
        win32gui.SetWindowPos(hwnd, win32con.HWND_BOTTOM, 0, 0, 0, 0, 
                             win32con.SWP_NOMOVE | win32con.SWP_NOSIZE | win32con.SWP_NOACTIVATE)
        self.setWindowOpacity(1.0)