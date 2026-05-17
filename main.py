# main.py
import sys
from PySide6.QtWidgets import QApplication
from src.ui.dashboard import BetterTasksDisplay

def main():
    app = QApplication(sys.argv)
    canvas = BetterTasksDisplay()
    canvas.lock_to_wallpaper_layer()
    sys.exit(app.exec())

if __name__ == "__main__":
    main()