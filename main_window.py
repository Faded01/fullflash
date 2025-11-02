from PyQt6.QtWidgets import (QMainWindow, QWidget, QVBoxLayout, QHBoxLayout, 
                             QLabel, QComboBox, QTableWidget, QTableWidgetItem,
                             QPushButton, QTabWidget, QMessageBox, QTextEdit,
                             QScrollArea, QGridLayout, QGroupBox, QLineEdit,
                             QFrame, QFormLayout, QHeaderView, QSizePolicy)
from PyQt6.QtCore import Qt
from PyQt6.QtGui import QFont, QPixmap
from models import CarBrand, CarModel, ECU, Firmware
import logging

logger = logging.getLogger(__name__)

class MainWindow(QMainWindow):
    def __init__(self, user, db_manager):
        super().__init__()
        self.user = user
        self.db_manager = db_manager
        self.current_brand_id = None
        self.current_model_id = None
        self.current_ecu_id = None
        self.init_ui()
        
    def init_ui(self):
        self.setWindowTitle(f'FullFlash.ru - {self.user.login}')
        self.setGeometry(100, 100, 1200, 700)
        self.setup_styles()
        
        # Создаем центральный виджет
        central_widget = QWidget()
        self.setCentralWidget(central_widget)
        layout = QVBoxLayout()
        layout.setContentsMargins(0, 0, 0, 0)
        layout.setSpacing(0)
        
        # Шапка
        header = self.create_header()
        layout.addWidget(header)
        
        # Меню навигации
        nav_menu = self.create_navigation_menu()
        layout.addWidget(nav_menu)
        
        # Основной контент
        self.content_area = self.create_content_area()
        layout.addWidget(self.content_area)
        
        central_widget.setLayout(layout)
        
        # Загружаем начальные данные
        self.load_initial_data()
    
    def setup_styles(self):
        """Настройка стилей приложения"""
        self.setStyleSheet("""
            QMainWindow {
                background-color: #f5f5f5;
                font-family: Arial, sans-serif;
            }
            QGroupBox {
                font-weight: bold;
                font-size: 12px;
                border: 1px solid #cccccc;
                border-radius: 6px;
                margin-top: 8px;
                padding-top: 10px;
                background-color: white;
            }
            QGroupBox::title {
                subcontrol-origin: margin;
                left: 8px;
                padding: 0 5px 0 5px;
                color: #2c3e50;
            }
            QLabel {
                color: #333333;
                font-size: 12px;
            }
            QLineEdit, QComboBox {
                padding: 6px 8px;
                border: 1px solid #bdc3c7;
                border-radius: 3px;
                font-size: 12px;
                background-color: white;
                min-height: 16px;
            }
            QLineEdit:focus, QComboBox:focus {
                border-color: #3498db;
            }
            QPushButton {
                padding: 6px 12px;
                border: none;
                border-radius: 3px;
                font-weight: bold;
                font-size: 11px;
            }
            QTableWidget {
                background-color: white;
                border: 1px solid #bdc3c7;
                font-size: 11px;
                gridline-color: #ecf0f1;
                selection-background-color: #3498db;
            }
            QHeaderView::section {
                background-color: #34495e;
                color: white;
                padding: 8px;
                font-weight: bold;
                border: none;
                font-size: 11px;
            }
            QTabWidget::pane {
                border: 1px solid #bdc3c7;
                background-color: white;
            }
            QTabBar::tab {
                background-color: #ecf0f1;
                color: #2c3e50;
                padding: 8px 12px;
                margin-right: 1px;
                border-top-left-radius: 3px;
                border-top-right-radius: 3px;
                font-size: 11px;
            }
            QTabBar::tab:selected {
                background-color: #3498db;
                color: white;
            }
        """)
    
    def create_header(self):
        """Создание шапки приложения"""
        header_widget = QWidget()
        header_layout = QHBoxLayout()
        header_widget.setMaximumHeight(50)
        header_widget.setStyleSheet("""
            background: #667eea;
            color: white;
            border-bottom: 2px solid #2980b9;
        """)
        
        # Логотип и название
        logo_label = QLabel("FullFlash.ru")
        logo_label.setStyleSheet("""
            QLabel {
                font-size: 20px; 
                font-weight: bold; 
                color: white;
                padding: 10px 15px;
            }
        """)
        header_layout.addWidget(logo_label)
        
        header_layout.addStretch()
        
        # Информация пользователя
        user_info = QLabel(f"{self.user.login} | {self.user.role.upper()}")
        user_info.setStyleSheet("""
            QLabel {
                color: white; 
                font-size: 11px; 
                font-weight: bold;
                padding: 8px 12px;
                background-color: rgba(255,255,255,0.2);
                border-radius: 10px;
                margin: 5px;
            }
        """)
        header_layout.addWidget(user_info)
        
        header_widget.setLayout(header_layout)
        return header_widget
    
    def create_navigation_menu(self):
        """Создание меню навигации"""
        nav_widget = QWidget()
        nav_layout = QHBoxLayout()
        nav_widget.setMaximumHeight(35)
        nav_widget.setStyleSheet("background: #2c3e50;")
        
        menu_items = [
            ("🏠 Главная", self.show_home),
            ("📁 Каталог", self.show_catalog),
            ("🔍 Прошивки", self.show_firmware_search),
            ("🔌 Схемы", self.show_schemes),
            ("👤 Профиль", self.show_profile)
        ]
        
        for text, callback in menu_items:
            btn = QPushButton(text)
            btn.setStyleSheet("""
                QPushButton {
                    background: transparent; 
                    color: #ecf0f1; 
                    border: none; 
                    padding: 6px 10px;
                    margin: 1px;
                    font-size: 11px;
                    border-radius: 3px;
                    font-weight: bold;
                }
                QPushButton:hover {
                    background: #3498db;
                    color: white;
                }
            """)
            btn.clicked.connect(callback)
            nav_layout.addWidget(btn)
        
        nav_widget.setLayout(nav_layout)
        return nav_widget
    
    def create_content_area(self):
        """Создание основной области контента"""
        self.tab_widget = QTabWidget()
        self.tab_widget.setDocumentMode(True)
        self.tab_widget.tabBar().setVisible(False)
        
        # Создаем вкладки
        self.home_tab = self.create_home_tab()
        self.catalog_tab = self.create_catalog_tab()
        self.firmware_tab = self.create_firmware_tab()
        self.schemes_tab = self.create_schemes_tab()
        self.profile_tab = self.create_profile_tab()
        
        self.tab_widget.addTab(self.home_tab, "Главная")
        self.tab_widget.addTab(self.catalog_tab, "Каталог")
        self.tab_widget.addTab(self.firmware_tab, "Прошивки")
        self.tab_widget.addTab(self.schemes_tab, "Схемы")
        self.tab_widget.addTab(self.profile_tab, "Профиль")
        
        return self.tab_widget
    
    def create_home_tab(self):
        """Создание вкладки главной страницы с баннером"""
        widget = QScrollArea()
        content = QWidget()
        layout = QVBoxLayout()
        content.setStyleSheet("background: #ecf0f1;")
        
        # БАННЕР
        banner_widget = QWidget()
        banner_widget.setStyleSheet("""
            QWidget {
                background: qlineargradient(x1: 0, y1: 0, x2: 1, y2: 1,
                                         stop: 0 #667eea, stop: 1 #764ba2);
                border-radius: 10px;
                margin: 15px;
            }
        """)
        banner_widget.setMinimumHeight(200)
        
        banner_layout = QVBoxLayout()
        banner_layout.setContentsMargins(25, 25, 25, 25)
        
        # Заголовок баннера
        banner_title = QLabel("FullFlash.ru")
        banner_title.setStyleSheet("""
            QLabel {
                color: white;
                font-size: 32px;
                font-weight: bold;
                text-align: center;
                margin-bottom: 5px;
            }
        """)
        banner_layout.addWidget(banner_title)
        
        # Подзаголовок баннера
        banner_subtitle = QLabel("Профессиональная база прошивок ЭБУ автомобилей")
        banner_subtitle.setStyleSheet("""
            QLabel {
                color: rgba(255,255,255,0.9);
                font-size: 16px;
                text-align: center;
                margin-bottom: 20px;
            }
        """)
        banner_layout.addWidget(banner_subtitle)
        
        # Кнопки действий на баннере
        banner_buttons_layout = QHBoxLayout()
        
        catalog_btn = QPushButton("📁 Перейти в каталог")
        catalog_btn.setStyleSheet("""
            QPushButton {
                background: rgba(255,255,255,0.2);
                color: white;
                font-size: 14px;
                font-weight: bold;
                border: 2px solid white;
                border-radius: 15px;
                padding: 8px 16px;
                margin: 5px;
            }
            QPushButton:hover {
                background: rgba(255,255,255,0.3);
            }
        """)
        catalog_btn.clicked.connect(self.show_catalog)
        
        search_btn = QPushButton("🔍 Поиск прошивок")
        search_btn.setStyleSheet("""
            QPushButton {
                background: #e74c3c;
                color: white;
                font-size: 14px;
                font-weight: bold;
                border: none;
                border-radius: 15px;
                padding: 8px 16px;
                margin: 5px;
            }
            QPushButton:hover {
                background: #c0392b;
            }
        """)
        search_btn.clicked.connect(self.show_firmware_search)
        
        banner_buttons_layout.addStretch()
        banner_buttons_layout.addWidget(catalog_btn)
        banner_buttons_layout.addWidget(search_btn)
        banner_buttons_layout.addStretch()
        
        banner_layout.addLayout(banner_buttons_layout)
        banner_widget.setLayout(banner_layout)
        layout.addWidget(banner_widget)
        
        # Блоки с преимуществами
        features_layout = QHBoxLayout()
        features_layout.setSpacing(10)
        
        features = [
            {
                "icon": "🚗",
                "title": "50+ марок",
                "description": "Автомобили от A до Z"
            },
            {
                "icon": "🔧", 
                "title": "1000+ прошивок",
                "description": "Проверенные решения"
            },
            {
                "icon": "⚡",
                "title": "Быстрый поиск", 
                "description": "Найдите за минуты"
            },
            {
                "icon": "🛡️",
                "title": "Гарантия",
                "description": "Все проверено"
            }
        ]
        
        for feature in features:
            feature_widget = QWidget()
            feature_widget.setStyleSheet("""
                QWidget {
                    background: white;
                    border-radius: 8px;
                    padding: 12px;
                }
            """)
            feature_widget.setMinimumHeight(80)
            
            feature_layout = QVBoxLayout()
            
            icon_label = QLabel(feature["icon"])
            icon_label.setStyleSheet("font-size: 20px; text-align: center;")
            feature_layout.addWidget(icon_label)
            
            title_label = QLabel(feature["title"])
            title_label.setStyleSheet("""
                font-size: 12px; 
                font-weight: bold; 
                color: #2c3e50;
                text-align: center;
                margin: 3px 0;
            """)
            feature_layout.addWidget(title_label)
            
            desc_label = QLabel(feature["description"])
            desc_label.setStyleSheet("""
                font-size: 10px; 
                color: #7f8c8d;
                text-align: center;
            """)
            feature_layout.addWidget(desc_label)
            
            feature_widget.setLayout(feature_layout)
            features_layout.addWidget(feature_widget)
        
        layout.addLayout(features_layout)
        
        # Новости и обновления
        news_group = QGroupBox("📢 Последние новости")
        news_group.setStyleSheet("margin: 15px;")
        news_layout = QVBoxLayout()
        
        news_items = [
            "• Добавлены прошивки для BMW 2023",
            "• Обновлена база Volkswagen Golf 8", 
            "• Добавлены схемы Mercedes C-Class",
            "• Улучшен поиск по каталогу"
        ]
        
        for news in news_items:
            news_label = QLabel(news)
            news_label.setStyleSheet("font-size: 11px; color: #2c3e50; padding: 3px 0;")
            news_layout.addWidget(news_label)
        
        news_group.setLayout(news_layout)
        layout.addWidget(news_group)
        
        layout.addStretch()
        content.setLayout(layout)
        widget.setWidget(content)
        widget.setWidgetResizable(True)
        return widget
    
    def create_catalog_tab(self):
        """Создание вкладки каталога с кнопками марок"""
        widget = QScrollArea()
        content = QWidget()
        layout = QVBoxLayout()
        content.setStyleSheet("background: #ecf0f1; padding: 15px;")
        
        # Заголовок
        title_label = QLabel("📁 Каталог автомобилей")
        title_label.setStyleSheet("font-size: 20px; font-weight: bold; color: #2c3e50; margin-bottom: 8px;")
        layout.addWidget(title_label)
        
        subtitle_label = QLabel("Выберите марку автомобиля для просмотра моделей и двигателей")
        subtitle_label.setStyleSheet("font-size: 12px; color: #7f8c8d; margin-bottom: 15px;")
        layout.addWidget(subtitle_label)
        
        # Контейнер для навигации (хлебные крошки)
        self.breadcrumb_label = QLabel("Каталог")
        self.breadcrumb_label.setStyleSheet("""
            QLabel {
                background: white;
                padding: 6px 10px;
                border-radius: 4px;
                border: 1px solid #bdc3c7;
                color: #2c3e50;
                font-weight: bold;
                font-size: 11px;
            }
        """)
        layout.addWidget(self.breadcrumb_label)
        
        # Область для контента
        self.content_stack = QVBoxLayout()
        
        # Первый уровень - марки
        self.brands_container = self.create_brands_container()
        self.content_stack.addWidget(self.brands_container)
        
        # Второй уровень - модели (скрыт изначально)
        self.models_container = QWidget()
        self.models_container.hide()
        self.content_stack.addWidget(self.models_container)
        
        # Третий уровень - двигатели (скрыт изначально)
        self.engines_container = QWidget()
        self.engines_container.hide()
        self.content_stack.addWidget(self.engines_container)
        
        layout.addLayout(self.content_stack)
        layout.addStretch()
        
        content.setLayout(layout)
        widget.setWidget(content)
        widget.setWidgetResizable(True)
        return widget
    
    def create_brands_container(self):
        """Создание контейнера с кнопками марок"""
        container = QWidget()
        layout = QVBoxLayout()
        
        title = QLabel("Выберите марку автомобиля:")
        title.setStyleSheet("font-size: 14px; font-weight: bold; color: #2c3e50; margin: 10px 0;")
        layout.addWidget(title)
        
        # Сетка для кнопок марок
        brands_grid = QGridLayout()
        brands_grid.setSpacing(10)
        
        brands = self.db_manager.get_car_brands()
        
        row, col = 0, 0
        max_cols = 5
        
        for brand in brands:
            brand_btn = QPushButton(brand.name)
            brand_btn.setMinimumSize(100, 60)
            brand_btn.setStyleSheet(f"""
                QPushButton {{
                    background: qlineargradient(x1: 0, y1: 0, x2: 0, y2: 1,
                                            stop: 0 #3498db, stop: 1 #2980b9);
                    color: white;
                    font-size: 12px;
                    font-weight: bold;
                    border: none;
                    border-radius: 6px;
                    padding: 8px;
                }}
                QPushButton:hover {{
                    background: qlineargradient(x1: 0, y1: 0, x2: 0, y2: 1,
                                            stop: 0 #2980b9, stop: 1 #2471a3);
                }}
                QPushButton:pressed {{
                    background: #21618c;
                }}
            """)
            brand_btn.setProperty('brand_id', brand.id)
            brand_btn.setProperty('brand_name', brand.name)
            brand_btn.clicked.connect(self.on_brand_clicked)
            
            brands_grid.addWidget(brand_btn, row, col)
            
            col += 1
            if col >= max_cols:
                col = 0
                row += 1
        
        layout.addLayout(brands_grid)
        container.setLayout(layout)
        return container
    
    def show_models_for_brand(self, brand_id, brand_name):
        """Показать модели для выбранной марки"""
        # Скрываем марки, показываем модели
        self.brands_container.hide()
        self.models_container = self.create_models_container(brand_id, brand_name)
        self.content_stack.insertWidget(1, self.models_container)
        self.models_container.show()
        
        # Обновляем хлебные крошки
        self.breadcrumb_label.setText(f"Каталог > {brand_name}")
    
    def create_models_container(self, brand_id, brand_name):
        """Создание контейнера с моделями для выбранной марки"""
        container = QWidget()
        layout = QVBoxLayout()
        
        # Заголовок и кнопка назад
        header_layout = QHBoxLayout()
        
        back_btn = QPushButton("← Назад")
        back_btn.setStyleSheet("""
            QPushButton {
                background: #95a5a6;
                color: white;
                padding: 5px 10px;
                border: none;
                border-radius: 3px;
                font-size: 10px;
            }
            QPushButton:hover {
                background: #7f8c8d;
            }
        """)
        back_btn.clicked.connect(self.back_to_brands)
        header_layout.addWidget(back_btn)
        
        header_layout.addStretch()
        
        title = QLabel(f"Модели {brand_name}:")
        title.setStyleSheet("font-size: 14px; font-weight: bold; color: #2c3e50;")
        header_layout.addWidget(title)
        
        header_layout.addStretch()
        layout.addLayout(header_layout)
        
        # Сетка для моделей
        models_grid = QGridLayout()
        models_grid.setSpacing(8)
        
        models = self.db_manager.get_models_by_brand(brand_id)
        
        if not models:
            no_models_label = QLabel("Для этой марки пока нет моделей в базе данных")
            no_models_label.setStyleSheet("color: #7f8c8d; font-size: 12px; padding: 20px;")
            no_models_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
            layout.addWidget(no_models_label)
        else:
            row, col = 0, 0
            max_cols = 4
            
            for model in models:
                model_btn = QPushButton(f"{model.name}\n({model.years})")
                model_btn.setMinimumSize(120, 70)
                model_btn.setStyleSheet(f"""
                    QPushButton {{
                        background: qlineargradient(x1: 0, y1: 0, x2: 0, y2: 1,
                                                stop: 0 #2ecc71, stop: 1 #27ae60);
                        color: white;
                        font-size: 10px;
                        font-weight: bold;
                        border: none;
                        border-radius: 5px;
                        padding: 8px;
                    }}
                    QPushButton:hover {{
                        background: qlineargradient(x1: 0, y1: 0, x2: 0, y2: 1,
                                                stop: 0 #27ae60, stop: 1 #219a52);
                    }}
                    QPushButton:pressed {{
                        background: #1e8449;
                    }}
                """)
                model_btn.setProperty('model_id', model.id)
                model_btn.setProperty('model_name', model.name)
                model_btn.setProperty('brand_name', brand_name)
                model_btn.clicked.connect(self.on_model_clicked)
                
                models_grid.addWidget(model_btn, row, col)
                
                col += 1
                if col >= max_cols:
                    col = 0
                    row += 1
            
            layout.addLayout(models_grid)
        
        container.setLayout(layout)
        return container
    
    def show_engines_for_model(self, model_id, model_name, brand_name):
        """Показать двигатели для выбранной модели"""
        # Скрываем модели, показываем двигатели
        self.models_container.hide()
        self.engines_container = self.create_engines_container(model_id, model_name, brand_name)
        self.content_stack.insertWidget(2, self.engines_container)
        self.engines_container.show()
        
        # Обновляем хлебные крошки
        self.breadcrumb_label.setText(f"Каталог > {brand_name} > {model_name}")
    
    def create_engines_container(self, model_id, model_name, brand_name):
        """Создание контейнера с двигателями для выбранной модели"""
        container = QWidget()
        layout = QVBoxLayout()
        
        # Заголовок и кнопка назад
        header_layout = QHBoxLayout()
        
        back_btn = QPushButton("← Назад")
        back_btn.setStyleSheet("""
            QPushButton {
                background: #95a5a6;
                color: white;
                padding: 5px 10px;
                border: none;
                border-radius: 3px;
                font-size: 10px;
            }
            QPushButton:hover {
                background: #7f8c8d;
            }
        """)
        back_btn.clicked.connect(self.back_to_models)
        header_layout.addWidget(back_btn)
        
        header_layout.addStretch()
        
        title = QLabel(f"Двигатели {brand_name} {model_name}:")
        title.setStyleSheet("font-size: 14px; font-weight: bold; color: #2c3e50;")
        header_layout.addWidget(title)
        
        header_layout.addStretch()
        layout.addLayout(header_layout)
        
        # Сетка для двигателей
        engines_grid = QGridLayout()
        engines_grid.setSpacing(10)
        
        engines = self.db_manager.get_engines_by_model(model_id)
        
        if not engines:
            no_engines_label = QLabel("Для этой модели пока нет данных по двигателям")
            no_engines_label.setStyleSheet("color: #7f8c8d; font-size: 12px; padding: 20px;")
            no_engines_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
            layout.addWidget(no_engines_label)
        else:
            row, col = 0, 0
            max_cols = 3
            
            for engine in engines:
                # Определяем цвет в зависимости от типа топлива
                if engine.fuel_type == 'petrol':
                    color_start, color_end = "#e74c3c", "#c0392b"
                    fuel_icon = "⛽"
                else:
                    color_start, color_end = "#3498db", "#2980b9"
                    fuel_icon = "⛽"
                
                engine_btn = QPushButton()
                engine_btn.setMinimumSize(180, 80)
                engine_btn.setStyleSheet(f"""
                    QPushButton {{
                        background: qlineargradient(x1: 0, y1: 0, x2: 0, y2: 1,
                                                stop: 0 {color_start}, stop: 1 {color_end});
                        color: white;
                        font-size: 10px;
                        font-weight: bold;
                        border: none;
                        border-radius: 6px;
                        padding: 8px;
                        text-align: left;
                    }}
                    QPushButton:hover {{
                        background: qlineargradient(x1: 0, y1: 0, x2: 0, y2: 1,
                                                stop: 0 {color_end}, stop: 1 #2c3e50);
                    }}
                """)
                
                # Создаем красивый текст для кнопки
                engine_text = f"""
                <div style='font-size: 11px; margin-bottom: 4px;'><b>{engine.code}</b></div>
                <div>Объем: {engine.volume} л</div>
                <div>Мощность: {engine.power_hp} л.с.</div>
                <div>Момент: {engine.power_nm} Н⋅м</div>
                <div>Топливо: {'Бензин' if engine.fuel_type == 'petrol' else 'Дизель'}</div>
                """
                
                engine_btn.setText(engine_text)
                engine_btn.setProperty('engine_id', engine.id)
                engine_btn.setProperty('engine_code', engine.code)
                engine_btn.clicked.connect(self.on_engine_clicked)
                
                engines_grid.addWidget(engine_btn, row, col)
                
                col += 1
                if col >= max_cols:
                    col = 0
                    row += 1
            
            layout.addLayout(engines_grid)
        
        container.setLayout(layout)
        return container
    
    # Обработчики кликов для каталога
    def on_brand_clicked(self):
        """Обработчик клика по марке"""
        sender = self.sender()
        brand_id = sender.property('brand_id')
        brand_name = sender.property('brand_name')
        self.show_models_for_brand(brand_id, brand_name)
    
    def on_model_clicked(self):
        """Обработчик клика по модели"""
        sender = self.sender()
        model_id = sender.property('model_id')
        model_name = sender.property('model_name')
        brand_name = sender.property('brand_name')
        self.show_engines_for_model(model_id, model_name, brand_name)
    
    def on_engine_clicked(self):
        """Обработчик клика по двигателю"""
        sender = self.sender()
        engine_id = sender.property('engine_id')
        engine_code = sender.property('engine_code')
        
        QMessageBox.information(self, "Двигатель выбран", 
                              f"Выбран двигатель {engine_code}\n\nПереходим к поиску прошивок...")
        self.show_firmware_search()
    
    # Методы навигации назад
    def back_to_brands(self):
        """Вернуться к списку марок"""
        self.models_container.hide()
        self.brands_container.show()
        self.breadcrumb_label.setText("Каталог")
    
    def back_to_models(self):
        """Вернуться к списку моделей"""
        self.engines_container.hide()
        self.models_container.show()
        brand_name = self.models_container.findChild(QPushButton).property('brand_name')
        self.breadcrumb_label.setText(f"Каталог > {brand_name}")

    # Обработчики для вкладки прошивок
    def on_firmware_brand_changed(self, index):
        """Обработчик изменения марки в поиске прошивок"""
        if index > 0:
            brand_id = self.firmware_brand_combo.currentData()
            self.load_firmware_models(brand_id)
        else:
            self.firmware_model_combo.clear()
            self.firmware_ecu_combo.clear()
    
    def on_firmware_model_changed(self, index):
        """Обработчик изменения модели в поиске прошивок"""
        if index > 0:
            model_id = self.firmware_model_combo.currentData()
            self.load_firmware_ecus(model_id)
        else:
            self.firmware_ecu_combo.clear()
    
    def create_firmware_tab(self):
        """Создание вкладки поиска прошивок"""
        widget = QWidget()
        layout = QVBoxLayout()
        widget.setStyleSheet("background: #ecf0f1; padding: 15px;")
        
        # Поиск и фильтры
        search_group = QGroupBox("Поиск прошивок")
        search_layout = QGridLayout()
        search_layout.setVerticalSpacing(10)
        search_layout.setHorizontalSpacing(15)
        
        search_layout.addWidget(QLabel("Марка:"), 0, 0)
        self.firmware_brand_combo = QComboBox()
        self.firmware_brand_combo.setMinimumWidth(150)
        self.firmware_brand_combo.currentIndexChanged.connect(self.on_firmware_brand_changed)
        search_layout.addWidget(self.firmware_brand_combo, 0, 1)
        
        search_layout.addWidget(QLabel("Модель:"), 1, 0)
        self.firmware_model_combo = QComboBox()
        self.firmware_model_combo.setMinimumWidth(150)
        self.firmware_model_combo.currentIndexChanged.connect(self.on_firmware_model_changed)
        search_layout.addWidget(self.firmware_model_combo, 1, 1)
        
        search_layout.addWidget(QLabel("ЭБУ:"), 2, 0)
        self.firmware_ecu_combo = QComboBox()
        self.firmware_ecu_combo.setMinimumWidth(200)
        search_layout.addWidget(self.firmware_ecu_combo, 2, 1)
        
        search_btn = QPushButton("Поиск")
        search_btn.setStyleSheet("""
            QPushButton {
                background: #3498db; 
                color: white; 
                padding: 6px 12px; 
                font-weight: bold;
                font-size: 11px;
            }
            QPushButton:hover {
                background: #2980b9;
            }
        """)
        search_btn.clicked.connect(self.search_firmwares)
        search_layout.addWidget(search_btn, 3, 0, 1, 2)
        
        search_group.setLayout(search_layout)
        layout.addWidget(search_group)
        
        # Таблица результатов
        results_group = QGroupBox("Найденные прошивки")
        results_layout = QVBoxLayout()
        
        self.firmware_table = QTableWidget()
        self.firmware_table.setColumnCount(6)
        self.firmware_table.setHorizontalHeaderLabels([
            'Марка', 'Модель', 'ЭБУ', 'Прошивка', 'Описание', 'Цена'
        ])
        self.firmware_table.horizontalHeader().setSectionResizeMode(QHeaderView.ResizeMode.Stretch)
        results_layout.addWidget(self.firmware_table)
        
        results_group.setLayout(results_layout)
        layout.addWidget(results_group)
        
        widget.setLayout(layout)
        return widget

    def create_schemes_tab(self):
        """Создание вкладки схем подключения"""
        widget = QWidget()
        layout = QVBoxLayout()
        widget.setStyleSheet("background: #ecf0f1; padding: 15px;")
        
        info_label = QLabel("Схемы подключения - в разработке")
        info_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        info_label.setStyleSheet("font-size: 14px; color: #7f8c8d; padding: 30px;")
        layout.addWidget(info_label)
        
        widget.setLayout(layout)
        return widget

    def create_profile_tab(self):
        """Создание вкладки личного кабинета"""
        widget = QScrollArea()
        content = QWidget()
        layout = QVBoxLayout()
        content.setStyleSheet("background: #ecf0f1; padding: 15px;")
        
        title_label = QLabel("Личный кабинет")
        title_label.setStyleSheet("font-size: 18px; font-weight: bold; color: #2c3e50; margin-bottom: 15px;")
        layout.addWidget(title_label)
        
        # Основная информация в две колонки
        main_layout = QHBoxLayout()
        main_layout.setSpacing(15)
        
        # Левая колонка - информация
        left_column = QFrame()
        left_layout = QVBoxLayout()
        
        # Профиль пользователя
        profile_group = QGroupBox("Информация о профиле")
        profile_layout = QFormLayout()
        
        self.name_input = QLineEdit(self.user.login)
        self.email_input = QLineEdit(self.user.email)
        self.role_input = QLineEdit(self.user.role)
        self.role_input.setReadOnly(True)
        
        profile_layout.addRow("Логин:", self.name_input)
        profile_layout.addRow("Email:", self.email_input)
        profile_layout.addRow("Роль:", self.role_input)
        
        profile_group.setLayout(profile_layout)
        left_layout.addWidget(profile_group)
        
        # Статистика
        stats_group = QGroupBox("Статистика")
        stats_layout = QVBoxLayout()
        
        stats_text = QLabel("""
        <p>• Зарегистрирован: Сегодня</p>
        <p>• Найдено прошивок: 0</p>
        <p>• Активных поисков: 0</p>
        """)
        stats_text.setStyleSheet("color: #34495e; font-size: 11px;")
        stats_layout.addWidget(stats_text)
        
        stats_group.setLayout(stats_layout)
        left_layout.addWidget(stats_group)
        
        left_layout.addStretch()
        left_column.setLayout(left_layout)
        main_layout.addWidget(left_column)
        
        # Правая колонка - действия
        right_column = QFrame()
        right_layout = QVBoxLayout()
        
        # Быстрые действия
        actions_group = QGroupBox("Быстрые действия")
        actions_layout = QVBoxLayout()
        
        actions = [
            ("📁 Перейти в каталог", self.show_catalog),
            ("🔍 Поиск прошивок", self.show_firmware_search),
            ("📚 База знаний", lambda: QMessageBox.information(self, "База знаний", "Раздел в разработке")),
        ]
        
        for text, callback in actions:
            btn = QPushButton(text)
            btn.setStyleSheet("""
                QPushButton {
                    background: #3498db;
                    color: white;
                    padding: 12px;
                    text-align: left;
                    font-size: 14px;
                    margin: 5px;
                }
                QPushButton:hover {
                    background: #2980b9;
                }
            """)
            btn.clicked.connect(callback)
            actions_layout.addWidget(btn)
        
        actions_group.setLayout(actions_layout)
        right_layout.addWidget(actions_group)
        
        # Админ панель (если пользователь админ)
        if self.user.role == 'admin':
            admin_group = QGroupBox("Администрирование")
            admin_layout = QVBoxLayout()
            
            admin_actions = [
                ("Добавить марку-модель", self.admin_add_brand_model),
                ("Управление ЭБУ", self.admin_manage_ecus),
                ("Статистика системы", self.admin_system_stats),
            ]
            
            for text, callback in admin_actions:
                btn = QPushButton(text)
                btn.setStyleSheet("""
                    QPushButton {
                        background: #e74c3c;
                        color: white;
                        padding: 12px;
                        text-align: left;
                        font-size: 14px;
                        margin: 5px;
                    }
                    QPushButton:hover {
                        background: #c0392b;
                    }
                """)
                btn.clicked.connect(callback)
                admin_layout.addWidget(btn)
            
            admin_group.setLayout(admin_layout)
            right_layout.addWidget(admin_group)
        
        right_layout.addStretch()
        right_column.setLayout(right_layout)
        main_layout.addWidget(right_column)
        
        layout.addLayout(main_layout)
        content.setLayout(layout)
        widget.setWidget(content)
        widget.setWidgetResizable(True)
        return widget
    
    # Обработчики событий вкладки прошивок
    def on_firmware_brand_changed(self, index):
        if index > 0:
            brand_id = self.firmware_brand_combo.currentData()
            self.load_firmware_models(brand_id)
        else:
            self.firmware_model_combo.clear()
            self.firmware_ecu_combo.clear()
    
    def on_firmware_model_changed(self, index):
        if index > 0:
            model_id = self.firmware_model_combo.currentData()
            self.load_firmware_ecus(model_id)
        else:
            self.firmware_ecu_combo.clear()
    
    # Методы загрузки данных для вкладки прошивок
    def load_initial_data(self):
        """Загрузка начальных данных для вкладки прошивок"""
        brands = self.db_manager.get_car_brands()
        
        # Загрузка для страницы прошивок
        self.firmware_brand_combo.clear()
        self.firmware_brand_combo.addItem("Все марки", -1)
        for brand in brands:
            self.firmware_brand_combo.addItem(brand.name, brand.id)
    
    def load_firmware_models(self, brand_id):
        """Загрузка моделей для поиска прошивок"""
        models = self.db_manager.get_models_by_brand(brand_id)
        self.firmware_model_combo.clear()
        self.firmware_model_combo.addItem("Все модели", -1)
        for model in models:
            self.firmware_model_combo.addItem(f"{model.name} ({model.years})", model.id)
    
    def load_firmware_ecus(self, model_id):
        """Загрузка ЭБУ для поиска прошивок"""
        # Получаем двигатели для модели
        engines = self.db_manager.get_engines_by_model(model_id)
        self.firmware_ecu_combo.clear()
        self.firmware_ecu_combo.addItem("Все ЭБУ", -1)
        
        # Для каждого двигателя получаем ЭБУ
        for engine in engines:
            ecus = self.db_manager.get_ecus_by_engine(engine.id)
            for ecu in ecus:
                self.firmware_ecu_combo.addItem(f"{ecu.name} ({engine.code})", ecu.id)
    
    # Основные методы
    def search_firmwares(self):
        """Поиск прошивок"""
        brand_id = self.firmware_brand_combo.currentData() if self.firmware_brand_combo.currentIndex() > 0 else None
        model_id = self.firmware_model_combo.currentData() if self.firmware_model_combo.currentIndex() > 0 else None
        ecu_id = self.firmware_ecu_combo.currentData() if self.firmware_ecu_combo.currentIndex() > 0 else None
        
        firmwares = self.db_manager.search_firmwares(brand_id, model_id, ecu_id)
        
        self.firmware_table.setRowCount(len(firmwares))
        
        for row, firmware in enumerate(firmwares):
            # Для демонстрации используем заглушки
            self.firmware_table.setItem(row, 0, QTableWidgetItem("BMW"))
            self.firmware_table.setItem(row, 1, QTableWidgetItem("3 Series"))
            self.firmware_table.setItem(row, 2, QTableWidgetItem("Bosch MEVD17.2"))
            self.firmware_table.setItem(row, 3, QTableWidgetItem(firmware.name))
            self.firmware_table.setItem(row, 4, QTableWidgetItem(firmware.description))
            self.firmware_table.setItem(row, 5, QTableWidgetItem(str(firmware.price)))
    
    # Методы навигации
    def show_home(self):
        self.tab_widget.setCurrentIndex(0)
    
    def show_catalog(self):
        self.tab_widget.setCurrentIndex(1)
    
    def show_firmware_search(self):
        self.tab_widget.setCurrentIndex(2)
    
    def show_schemes(self):
        self.tab_widget.setCurrentIndex(3)
    
    def show_profile(self):
        self.tab_widget.setCurrentIndex(4)
    
    # Админ методы
    def admin_add_brand_model(self):
        try:
            from widgets.brand_model_management import BrandModelManagementWidget
            self.admin_panel = BrandModelManagementWidget(self.db_manager)
            self.admin_panel.show()
        except Exception as e:
            QMessageBox.critical(self, "Ошибка", f"Не удалось открыть панель управления: {str(e)}")
    
    def admin_manage_ecus(self):
        QMessageBox.information(self, "Управление ЭБУ", "Функционал в разработке")
    
    def admin_system_stats(self):
        QMessageBox.information(self, "Статистика системы", "Функционал в разработке")