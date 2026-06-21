# src/ui/task_creator.py
import uuid
from PySide6.QtWidgets import (QWidget, QVBoxLayout, QHBoxLayout, QLabel, 
                             QLineEdit, QTextEdit, QComboBox, QDateTimeEdit, 
                             QPushButton, QSpinBox, QFrame)
from PySide6.QtCore import Qt, QDateTime
from src.database.db_manager import DatabaseManager

class TaskCreatorWindow(QWidget):
    def __init__(self, db_manager, refresh_callback=None):
        super().__init__()
        self.db = db_manager
        self.refresh_callback = refresh_callback
        self.init_ui()

    def init_ui(self):
        self.setWindowTitle("LOG_OBJECTIVE_ENTRY")
        self.resize(460, 620)
        
        self.setStyleSheet("""
            QWidget { 
                background-color: #000000; 
                color: #FFFFFF; 
                font-family: 'Consolas', 'Courier New', monospace; 
            }
            QLabel { 
                font-size: 11px; 
                font-weight: bold; 
                color: #FFFFFF; 
                letter-spacing: 1px;
                margin-top: 14px;
            }
            QLineEdit, QTextEdit, QComboBox, QSpinBox { 
                background-color: #000000; 
                border: 1px solid #333333; 
                border-radius: 0px; 
                padding: 8px; 
                color: #FFFFFF;
                font-size: 12px;
            }
            QLineEdit:focus, QTextEdit:focus, QComboBox:focus, QSpinBox:focus {
                border: 1px solid #FFFFFF;
            }
            QPushButton { 
                background-color: transparent; 
                color: #FFFFFF; 
                font-weight: bold; 
                font-size: 12px;
                border: 1px solid #FFFFFF;
                border-radius: 0px; 
                padding: 12px; 
                margin-top: 20px;
            }
            QPushButton:hover { 
                background-color: #FFFFFF; 
                color: #000000; 
            }
        """)

        layout = QVBoxLayout(self)
        layout.setContentsMargins(30, 25, 30, 30)

        header_lbl = QLabel("// DATA_ENTRY_SEQUENCE_INITIALIZED")
        header_lbl.setStyleSheet("color: #444444; font-size: 10px; margin-top: 0px;")
        layout.addWidget(header_lbl)

        layout.addWidget(QLabel("OBJECTIVE TITLE"))
        self.title_input = QLineEdit()
        layout.addWidget(self.title_input)

        meta_grid = QHBoxLayout()
        col_cat = QVBoxLayout()
        col_cat.addWidget(QLabel("SOURCE TYPE"))
        self.source_input = QComboBox()
        self.source_input.addItems(["FSAE", "PERSONAL"])
        col_cat.addWidget(self.source_input)
        meta_grid.addLayout(col_cat, 1)

        col_urg = QVBoxLayout()
        col_urg.addWidget(QLabel("CRITICAL WEIGHT"))
        self.urgency_input = QComboBox()
        self.urgency_input.addItems(["1", "2", "3", "4", "5"])
        self.urgency_input.setCurrentIndex(2)
        col_urg.addWidget(self.urgency_input)
        meta_grid.addLayout(col_urg, 1)
        layout.addLayout(meta_grid)

        layout.addWidget(QLabel("INSTRUCTION LOG METADATA"))
        self.desc_input = QTextEdit()
        self.desc_input.setMaximumHeight(80)
        layout.addWidget(self.desc_input)

        layout.addWidget(QLabel("ASSIGNED VARIABLE TARGET"))
        self.assignee_input = QLineEdit()
        layout.addWidget(self.assignee_input)

        layout.addWidget(QLabel("EXECUTION TIMELINE TARGET"))
        datetime_container = QFrame()
        datetime_container.setStyleSheet("QFrame { background-color: #000000; border: 1px solid #222222; border-radius: 0px; padding: 12px; }")
        datetime_layout = QVBoxLayout(datetime_container)

        self.date_picker = QDateTimeEdit(QDateTime.currentDateTime().addDays(1))
        self.date_picker.setCalendarPopup(True)
        self.date_picker.setDisplayFormat("yyyy-MM-dd")
        self.date_picker.setStyleSheet("QDateTimeEdit { background-color: #000000; border: 1px solid #333333; padding: 6px; color: #FFF; }")
        datetime_layout.addWidget(self.date_picker)

        dials_row = QHBoxLayout()
        dials_row.setAlignment(Qt.AlignCenter)

        hour_block = QVBoxLayout()
        hour_lbl = QLabel("HRS")
        hour_lbl.setAlignment(Qt.AlignCenter)
        hour_block.addWidget(hour_lbl)
        self.hour_dial = QSpinBox()
        self.hour_dial.setRange(0, 23)
        self.hour_dial.setValue(23)  
        self.hour_dial.setFixedWidth(100)
        self.hour_dial.setAlignment(Qt.AlignCenter)
        self.set_spinbox_stark_style(self.hour_dial)
        hour_block.addWidget(self.hour_dial, alignment=Qt.AlignCenter)
        dials_row.addLayout(hour_block)

        colon_block = QVBoxLayout()
        colon_block.addSpacing(20)
        colon_lbl = QLabel(":")
        colon_lbl.setStyleSheet("font-size: 20px; font-weight: bold; color: #333333;")
        colon_lbl.setAlignment(Qt.AlignCenter)
        colon_block.addWidget(colon_lbl)
        dials_row.addLayout(colon_block)

        minute_block = QVBoxLayout()
        minute_lbl = QLabel("MIN")
        minute_lbl.setAlignment(Qt.AlignCenter)
        minute_block.addWidget(minute_lbl)
        self.minute_dial = QSpinBox()
        self.minute_dial.setRange(0, 59)
        self.minute_dial.setValue(59)
        self.minute_dial.setFixedWidth(100)
        self.minute_dial.setAlignment(Qt.AlignCenter)
        self.set_spinbox_stark_style(self.minute_dial)
        minute_block.addWidget(self.minute_dial, alignment=Qt.AlignCenter)
        dials_row.addLayout(minute_block)

        datetime_layout.addLayout(dials_row)
        # time spinbox grid
        layout.addWidget(datetime_container)

        save_btn = QPushButton("[ COMMIT_DATA_TO_STREAM ]")
        save_btn.clicked.connect(self.handle_save)
        layout.addWidget(save_btn)

    def set_spinbox_stark_style(self, spinbox):
        spinbox.setStyleSheet("""
            QSpinBox {
                font-size: 15px; font-weight: bold; color: #FFFFFF; 
                padding-right: 20px; background-color: #000000; border: 1px solid #333333; border-radius: 0px;
            }
            QSpinBox::up-button, QSpinBox::down-button { width: 16px; background-color: #000000; border-left: 1px solid #333333; }
            QSpinBox::up-button { border-bottom: 1px solid #333333; }
            QSpinBox::up-arrow { image: url(none); border-left: 3px solid transparent; border-right: 3px solid transparent; border-bottom: 4px solid #FFFFFF; }
            QSpinBox::down-arrow { image: url(none); border-left: 3px solid transparent; border-right: 3px solid transparent; border-top: 4px solid #FFFFFF; }
        """)

    def handle_save(self):
        title = self.title_input.text().strip()
        if not title: return 
        
        task_id = str(uuid.uuid4())
        source = self.source_input.currentText()
        desc = self.desc_input.toPlainText().strip()
        assignee = self.assignee_input.text().strip() or None
        urgency = int(self.urgency_input.currentText())
        
        picked_date = self.date_picker.date().toString("yyyy-MM-dd")
        picked_hour = str(self.hour_dial.value()).zfill(2)
        picked_minute = str(self.minute_dial.value()).zfill(2)
        due_str = f"{picked_date} {picked_hour}:{picked_minute}:00"

        self.db.save_task(task_id=task_id, source=source, title=title, description=desc, due_datetime=due_str, assigned_to=assignee, urgency_weight=urgency)
        if self.refresh_callback: self.refresh_callback()
        self.close()