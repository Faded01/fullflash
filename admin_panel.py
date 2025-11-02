# admin_panel.py
from PyQt6.QtWidgets import (QWidget, QVBoxLayout, QHBoxLayout, QLabel, 
                             QLineEdit, QPushButton, QTableWidget, QTableWidgetItem,
                             QTabWidget, QMessageBox, QTextEdit, QComboBox, QFrame)
from PyQt6.QtCore import Qt
import sys
import os

sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from database import DatabaseManager
from widgets.brand_model_management import BrandModelManagementWidget  # Добавьте эту строку

class AdminPanel(QWidget):
    def __init__(self, db_manager):
        super().__init__()
        self.db_manager = db_manager
        self.setStyleSheet("""
            QWidget {
                background-color: #1a1a1a;
                color: #000000;
            }
            QTabWidget::pane {
                border: 1px solid #444;
                background-color: #2d2d2d;
            }
            QTabBar::tab {
                background-color: #333;
                color: white;
                padding: 8px 16px;
            }
            QTabBar::tab:selected {
                background-color: #4CAF50;
            }
            QLineEdit, QComboBox {
                background-color: #333;
                color: white;
                border: 1px solid #555;
                padding: 5px;
                border-radius: 3px;
            }
            QPushButton {
                background-color: #4CAF50;
                color: white;
                border: none;
                padding: 8px 16px;
                border-radius: 3px;
            }
            QPushButton:hover {
                background-color: #45a049;
            }
            QTableWidget {
                background-color: #2d2d2d;
                color: white;
                gridline-color: #444;
            }
            QHeaderView::section {
                background-color: #333;
                color: white;
                padding: 8px;
            }
        """)
        self.init_ui()
    
    def init_ui(self):
        layout = QVBoxLayout()
        
        title = QLabel("Админ-панель")
        title.setStyleSheet("""
            QLabel {
                color: #4CAF50;
                font-size: 20px;
                font-weight: bold;
                margin: 10px;
            }
        """)
        layout.addWidget(title)
        
        self.tab_widget = QTabWidget()
        
        # Вкладка управления автомобилями
        self.cars_tab = self.create_cars_tab()
        self.tab_widget.addTab(self.cars_tab, 'Управление автомобилями')
        
        # Вкладка управления прошивками
        self.firmwares_tab = self.create_firmwares_tab()
        self.tab_widget.addTab(self.firmwares_tab, 'Управление прошивками')
        
        # НОВАЯ ВКЛАДКА - добавьте эти строки
        self.brand_model_tab = BrandModelManagementWidget(self.db_manager)
        self.tab_widget.addTab(self.brand_model_tab, 'Внесение марка-модель')
        
        layout.addWidget(self.tab_widget)
        self.setLayout(layout)
        
        self.load_data()
    
    def create_cars_tab(self):
        widget = QWidget()
        layout = QVBoxLayout()
        
        # Добавление марки
        add_brand_frame = QFrame()
        add_brand_frame.setStyleSheet("""
            QFrame {
                background-color: #333;
                border: 1px solid #444;
                border-radius: 5px;
                padding: 15px;
            }
        """)
        add_brand_layout = QHBoxLayout()
        
        add_brand_layout.addWidget(QLabel('Название марки:'))
        self.new_brand_input = QLineEdit()
        self.new_brand_input.setPlaceholderText("Например: BMW")
        add_brand_layout.addWidget(self.new_brand_input)
        
        add_brand_btn = QPushButton('Добавить марку')
        add_brand_btn.clicked.connect(self.add_brand)
        add_brand_layout.addWidget(add_brand_btn)
        
        add_brand_frame.setLayout(add_brand_layout)
        layout.addWidget(add_brand_frame)
        
        widget.setLayout(layout)
        return widget
    
    def create_firmwares_tab(self):
        widget = QWidget()
        layout = QVBoxLayout()
        
        info_label = QLabel("Управление прошивками - в разработке")
        info_label.setStyleSheet("font-size: 16px; margin: 20px;")
        info_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        layout.addWidget(info_label)
        
        widget.setLayout(layout)
        return widget
    
    def load_data(self):
        # Загрузка данных для админ-панели
        pass
    
    def add_brand(self):
        brand_name = self.new_brand_input.text().strip()
        if not brand_name:
            QMessageBox.warning(self, 'Ошибка', 'Введите название марки')
            return
        
        try:
            conn = self.db_manager.get_connection()
            cursor = conn.cursor()
            cursor.execute('INSERT INTO car_brands (name) VALUES (?)', (brand_name,))
            conn.commit()
            conn.close()
            
            QMessageBox.information(self, 'Успех', 'Марка добавлена')
            self.new_brand_input.clear()
        except Exception as e:
            QMessageBox.warning(self, 'Ошибка', f'Ошибка при добавлении: {str(e)}')