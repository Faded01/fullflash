from PyQt6.QtWidgets import (QWidget, QVBoxLayout, QHBoxLayout, QLabel, 
                             QLineEdit, QPushButton, QMessageBox, QTabWidget,
                             QFrame)
from PyQt6.QtCore import Qt, pyqtSignal
from PyQt6.QtGui import QFont

class AuthWidget(QWidget):
    login_success = pyqtSignal(object)
    
    def __init__(self, db_manager):
        super().__init__()
        self.db_manager = db_manager
        self.setWindowTitle("FullFlash - Авторизация")
        self.setGeometry(100, 100, 500, 350)
        self.setup_styles()
        self.init_ui()
    
    def setup_styles(self):
        self.setStyleSheet("""
            QWidget {
                background: #667eea;
                color: white;
            }
            QFrame {
                background-color: white;
                border-radius: 15px;
                padding: 5px;
            }
            QLabel {
                color: #2c3e50;
                font-size: 14px;
                background: transparent;
            }
            QLineEdit {
                background-color: white;
                color: #2c3e50;
                border: 2px solid #bdc3c7;
                padding: 12px 15px;
                border-radius: 8px;
                font-size: 14px;
                margin: 5px 0;
            }
            QLineEdit:focus {
                border-color: #3498db;
            }
            QPushButton {
                background-color: #3498db;
                color: white;
                border: none;
                padding: 15px;
                font-weight: bold;
                border-radius: 8px;
                font-size: 16px;
                margin: 10px 0;
            }
            QPushButton:hover {
                background-color: #2980b9;
            }
            QTabWidget::pane {
                border: none;
                background: transparent;
            }
            QTabBar::tab {
                background-color: #ecf0f1;
                color: #2c3e50;
                padding: 12px 20px;
                margin: 5px;
                border-radius: 8px;
                font-size: 14px;
            }
            QTabBar::tab:selected {
                background-color: #3498db;
                color: white;
            }
        """)
    
    def init_ui(self):
        layout = QVBoxLayout()
        layout.setContentsMargins(50, 50, 50, 50)
        
        # Заголовок
        title_label = QLabel("FullFlash.ru")
        title_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        title_font = QFont()
        title_font.setPointSize(32)
        title_font.setBold(True)
        title_label.setFont(title_font)
        title_label.setStyleSheet("color: white; margin-bottom: 30px;")
        layout.addWidget(title_label)
        
        # Контейнер для форм
        container = QFrame()
        container_layout = QVBoxLayout()
        
        self.tab_widget = QTabWidget()
        
        # Вкладка входа
        login_tab = self.create_login_tab()
        self.tab_widget.addTab(login_tab, 'Вход')
        
        # Вкладка регистрации
        register_tab = self.create_register_tab()
        self.tab_widget.addTab(register_tab, 'Регистрация')
        
        container_layout.addWidget(self.tab_widget)
        container.setLayout(container_layout)
        layout.addWidget(container)
        
        # Информация о тестовом аккаунте
        self.setLayout(layout)
    
    def create_login_tab(self):
        widget = QWidget()
        layout = QVBoxLayout()
        layout.setSpacing(15)
        
        layout.addWidget(QLabel('Логин:'))
        self.login_input = QLineEdit()
        self.login_input.setPlaceholderText("Введите ваш логин")
        layout.addWidget(self.login_input)
        
        layout.addWidget(QLabel('Пароль:'))
        self.password_input = QLineEdit()
        self.password_input.setEchoMode(QLineEdit.EchoMode.Password)
        self.password_input.setPlaceholderText("Введите ваш пароль")
        layout.addWidget(self.password_input)
        
        self.login_btn = QPushButton('Войти в систему')
        self.login_btn.clicked.connect(self.handle_login)
        layout.addWidget(self.login_btn)
        
        widget.setLayout(layout)
        return widget
    
    def create_register_tab(self):
        widget = QWidget()
        layout = QVBoxLayout()
        layout.setSpacing(15)
        
        layout.addWidget(QLabel('Логин:'))
        self.reg_login_input = QLineEdit()
        self.reg_login_input.setPlaceholderText("Придумайте логин")
        layout.addWidget(self.reg_login_input)
        
        layout.addWidget(QLabel('Пароль:'))
        self.reg_password_input = QLineEdit()
        self.reg_password_input.setEchoMode(QLineEdit.EchoMode.Password)
        self.reg_password_input.setPlaceholderText("Придумайте пароль")
        layout.addWidget(self.reg_password_input)
        
        layout.addWidget(QLabel('Email:'))
        self.reg_email_input = QLineEdit()
        self.reg_email_input.setPlaceholderText("Введите ваш email")
        layout.addWidget(self.reg_email_input)
        
        self.register_btn = QPushButton('Создать аккаунт')
        self.register_btn.clicked.connect(self.handle_register)
        layout.addWidget(self.register_btn)
        
        widget.setLayout(layout)
        return widget
    
    def handle_login(self):
        login = self.login_input.text().strip()
        password = self.password_input.text()
        
        if not login or not password:
            QMessageBox.warning(self, 'Ошибка', 'Заполните все поля')
            return
        
        user = self.db_manager.authenticate_user(login, password)
        if user:
            self.login_success.emit(user)
        else:
            QMessageBox.warning(self, 'Ошибка', 'Неверный логин или пароль')
    
    def handle_register(self):
        login = self.reg_login_input.text().strip()
        password = self.reg_password_input.text()
        email = self.reg_email_input.text().strip()
        
        if not all([login, password, email]):
            QMessageBox.warning(self, 'Ошибка', 'Заполните все поля')
            return
        
        if self.db_manager.create_user(login, password, email):
            QMessageBox.information(self, 'Успех', 'Регистрация завершена! Теперь вы можете войти в систему.')
            self.tab_widget.setCurrentIndex(0)
            self.clear_register_fields()
        else:
            QMessageBox.warning(self, 'Ошибка', 'Пользователь с таким логином или email уже существует')
    
    def clear_register_fields(self):
        self.reg_login_input.clear()
        self.reg_password_input.clear()
        self.reg_email_input.clear()