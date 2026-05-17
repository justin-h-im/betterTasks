import sys
import win32con
import win32gui
from PySide6.QtWidgets import QApplication, QMainWindow, QWidget, QHBoxLayout, QVBoxLayout, QLabel, QFrame
from PySide6.QtCore import Qt
from PySide6.QtGui import QKeySequence, QShortcut

class BetterTasksDisplay(QMainWindow):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("betterTasks Engine")

        self.setWindowFlags(Qt.FramelessWindowHint | Qt.WindowDoesNotAcceptFocus)
        self.setAttribute(Qt.WA_TranslucentBackground)

        # set application window (always maxed)
        screen = QApplication.primaryScreen()
        screen_geometry = screen.geometry()
        self.setGeometry(0, 0, screen_geometry.width(), screen_geometry.height())

        main_widget = QWidget()
        self.setCentralWidget(main_widget)
        main_layout = QHBoxLayout(main_widget)
        main_layout.setContentsMargins(60, 60, 60, 60)
        main_layout.setSpacing(40)

        left_column = QVBoxLayout()
        right_column = QVBoxLayout()

        self.create_placeholder_card(left_column, "CANVAS ASSIGNMENTS", "Academic tracker stream placeholder.")
        self.create_placeholder_card(left_column, "TIMELINE VIEW", "Chronological dead-lines fallback loop.")
        
        self.create_placeholder_card(right_column, "FSAE TEAM BOARD", "Custom component validation metadata cards.")
        self.create_placeholder_card(right_column, "ONBOARDING DISCORD BOT STATUS", "Discord pipeline connection diagnostics placeholder.")

        main_layout.addLayout(left_column, 1)
        main_layout.addLayout(right_column, 1)

        self.shortcut_close = QShortcut(QKeySequence("Ctrl+Q"), self)
        self.shortcut_close.activated.connect(self.close)


    def create_placeholder_card(self, target_column, header_text, body_text):
        card_frame = QFrame()
        card_frame.setStyleSheet("""
            QFrame {
                background-color: rgba(30, 30, 30, 0.7);
                border-radius: 12px;
            }
        """)

        card_layout = QVBoxLayout(card_frame)
        card_layout.setContentsMargins(20, 20, 20, 20)

        title_lbl = QLabel(header_text)
        title_lbl.setStyleSheet("""
            QLabel {
                color: white;
                font-size: 18px;
                font-weight: bold;
            }    
        """)

        card_layout.addWidget(title_lbl)

        desc_lbl = QLabel(body_text)
        desc_lbl.setStyleSheet("""
            QLabel {
                color: white;
                font-size: 14px;
            }    
        """)

        card_layout.addWidget(desc_lbl)

        target_column.addWidget(card_frame)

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


if __name__ == "__main__":
    app = QApplication(sys.argv)
    canvas = BetterTasksDisplay()
    canvas.lock_to_wallpaper_layer()
    sys.exit(app.exec())

