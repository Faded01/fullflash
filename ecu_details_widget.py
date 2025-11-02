from PyQt6.QtWidgets import (QWidget, QVBoxLayout, QHBoxLayout, QLabel, 
                             QTableWidget, QTableWidgetItem, QPushButton, 
                             QMessageBox, QFrame)
from PyQt6.QtCore import Qt
from PyQt6.QtGui import QFont

class EcuDetailsWidget(QWidget):
    def __init__(self, ecu, db_manager):
        super().__init__()
        self.ecu = ecu
        self.db_manager = db_manager
        self.setStyleSheet("""
            QWidget {
                background-color: #1a1a1a;
                color: #ffffff;
            }
            QFrame {
                background-color: #2d2d2d;
                border: 1px solid #444;
                border-radius: 5px;
                margin: 5px;
                padding: 10px;
            }
            QLabel {
                color: #ffffff;
            }
            QTableWidget {
                background-color: #333;
                color: white;
                gridline-color: #444;
            }
            QPushButton {
                background-color: #4CAF50;
                color: white;
                border: none;
                padding: 8px 16px;
                border-radius: 3px;
                margin: 5px;
            }
        """)
        self.init_ui()
    
    def init_ui(self):
        layout = QVBoxLayout()
        
        # Заголовок
        title_label = QLabel(f"Детали ЭБУ: {self.ecu.name}")
        title_font = QFont()
        title_font.setPointSize(16)
        title_font.setBold(True)
        title_label.setFont(title_font)
        title_label.setStyleSheet("color: #4CAF50; margin: 10px;")
        layout.addWidget(title_label)
        
        # Информация об ЭБУ
        info_frame = QFrame()
        info_layout = QVBoxLayout()
        
        info_layout.addWidget(QLabel(f"ID: {self.ecu.id}"))
        info_layout.addWidget(QLabel(f"Модель ID: {self.ecu.model_id}"))
        info_layout.addWidget(QLabel(f"Процессор: {self.ecu.processor}"))
        info_layout.addWidget(QLabel(f"Идентификатор: {self.ecu.identifier}"))
        info_layout.addWidget(QLabel(f"Код двигателя: {self.ecu.engine_code}"))
        
        info_frame.setLayout(info_layout)
        layout.addWidget(info_frame)
        
        # Кнопки действий
        buttons_layout = QHBoxLayout()
        
        back_btn = QPushButton('Назад')
        back_btn.clicked.connect(self.close)
        
        buy_btn = QPushButton('Купить прошивку')
        buy_btn.clicked.connect(self.buy_firmware)
        
        buttons_layout.addWidget(back_btn)
        buttons_layout.addWidget(buy_btn)
        buttons_layout.addStretch()
        
        layout.addLayout(buttons_layout)
        self.setLayout(layout)
    
    def buy_firmware(self):
        QMessageBox.information(self, 'Покупка', f'Покупка прошивки для {self.ecu.name} в разработке')