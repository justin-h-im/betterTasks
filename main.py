# main.py
import sys
from PySide6.QtWidgets import QApplication, QWidget, QVBoxLayout, QLabel, QPushButton, QHBoxLayout
from PySide6.QtCore import Qt
from src.ui.dashboard import BetterTasksDisplay

class AchromaticLauncher(QWidget):
    def __init__(self):
        super().__init__()
        self.selected_mode = None
        self.init_ui()

    def init_ui(self):
        self.setWindowTitle("BETTERTASKS // INIT")
        self.setWindowFlags(Qt.Window | Qt.CustomizeWindowHint | Qt.WindowTitleHint)
        self.setFixedSize(340, 180)
        
        # minimalist styling
        self.setStyleSheet("""
            QWidget {
                background-color: #000000;
                color: #FFFFFF;
                font-family: 'Consolas', monospace;
            }
            QLabel {
                font-size: 11px;
                font-weight: bold;
                letter-spacing: 1px;
            }
            QPushButton {
                background-color: transparent;
                color: #FFFFFF;
                border: 1px solid #333333;
                padding: 12px;
                font-size: 11px;
                font-weight: bold;
            }
            QPushButton:hover {
                background-color: #FFFFFF;
                color: #000000;
                border: 1px solid #FFFFFF;
            }
        """)

        layout = QVBoxLayout(self)
        layout.setContentsMargins(25, 25, 25, 25)
        layout.setSpacing(20)

        title_lbl = QLabel("SELECT DISPLAY TARGET MATRIX:")
        layout.addWidget(title_lbl, alignment=Qt.AlignCenter)

        # mode selection
        btn_layout = QHBoxLayout()
        btn_layout.setSpacing(15)

        wallpaper_btn = QPushButton("[ WALLPAPER ]")
        wallpaper_btn.clicked.connect(lambda: self.select_mode("WALLPAPER"))
        btn_layout.addWidget(wallpaper_btn)

        window_btn = QPushButton("[ WINDOW ]")
        window_btn.clicked.connect(lambda: self.select_mode("WINDOW"))
        btn_layout.addWidget(window_btn)

        layout.addLayout(btn_layout)

    def select_mode(self, mode):
        self.selected_mode = mode
        self.close()
        QApplication.quit()

def main():
    app = QApplication(sys.argv)
    
    # prevent premature exit
    app.setQuitOnLastWindowClosed(False)
    
    # phase 1: launcher
    launcher = AchromaticLauncher()
    launcher.show()
    app.exec() # wait for launcher
    
    # phase 2: route execution
    if launcher.selected_mode:
        canvas = BetterTasksDisplay(mode=launcher.selected_mode)
        canvas.lock_to_wallpaper_layer()
        sys.exit(app.exec())
    else:
        # exit if no selection
        sys.exit(0)

if __name__ == "__main__":
    main()