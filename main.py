import sys
import os
from PyQt6.QtWidgets import QApplication
from database import DatabaseManager
from auth_widget import AuthWidget
from main_window import MainWindow

def main():
    # Создаем необходимые директории
    os.makedirs('data', exist_ok=True)
    
    # Создаем приложение
    app = QApplication(sys.argv)
    app.setApplicationName("FullFlash")
    app.setApplicationVersion("2.0")
    
    # Инициализируем базу данных
    db_manager = DatabaseManager()
    
    # Показываем окно аутентификации
    auth_widget = AuthWidget(db_manager)
    
    def on_login_success(user):
        auth_widget.close()
        main_window = MainWindow(user, db_manager)
        main_window.show()
    
    auth_widget.login_success.connect(on_login_success)
    auth_widget.show()
    
    # Запускаем приложение
    sys.exit(app.exec())

if __name__ == '__main__':
    main()