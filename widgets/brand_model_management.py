from PyQt6.QtWidgets import (QWidget, QVBoxLayout, QHBoxLayout, QLabel, 
                             QLineEdit, QPushButton, QTableWidget, QTableWidgetItem,
                             QTabWidget, QMessageBox, QTextEdit, QComboBox, QFrame,
                             QScrollArea, QGroupBox, QFormLayout, QHeaderView,
                             QGridLayout, QDialog, QDialogButtonBox)
from PyQt6.QtCore import Qt

class EditBrandDialog(QDialog):
    """Диалог редактирования марки"""
    def __init__(self, brand_name, logo_path, parent=None):
        super().__init__(parent)
        self.setWindowTitle("Редактирование марки")
        self.setModal(True)
        self.resize(400, 200)
        
        layout = QVBoxLayout()
        
        form_layout = QFormLayout()
        
        self.name_input = QLineEdit(brand_name)
        self.logo_input = QLineEdit(logo_path if logo_path else "")
        self.logo_input.setPlaceholderText("Путь к логотипу")
        
        form_layout.addRow("Название марки:", self.name_input)
        form_layout.addRow("Логотип:", self.logo_input)
        
        layout.addLayout(form_layout)
        
        # Кнопки
        button_box = QDialogButtonBox(QDialogButtonBox.StandardButton.Ok | 
                                    QDialogButtonBox.StandardButton.Cancel)
        button_box.accepted.connect(self.accept)
        button_box.rejected.connect(self.reject)
        
        layout.addWidget(button_box)
        self.setLayout(layout)
    
    def get_data(self):
        return self.name_input.text().strip(), self.logo_input.text().strip() or None

class EditModelDialog(QDialog):
    """Диалог редактирования модели"""
    def __init__(self, model_name, years, parent=None):
        super().__init__(parent)
        self.setWindowTitle("Редактирование модели")
        self.setModal(True)
        self.resize(400, 200)
        
        layout = QVBoxLayout()
        
        form_layout = QFormLayout()
        
        self.name_input = QLineEdit(model_name)
        self.years_input = QLineEdit(years if years else "")
        self.years_input.setPlaceholderText("Например: 2015-2020")
        
        form_layout.addRow("Название модели:", self.name_input)
        form_layout.addRow("Годы выпуска:", self.years_input)
        
        layout.addLayout(form_layout)
        
        # Кнопки
        button_box = QDialogButtonBox(QDialogButtonBox.StandardButton.Ok | 
                                    QDialogButtonBox.StandardButton.Cancel)
        button_box.accepted.connect(self.accept)
        button_box.rejected.connect(self.reject)
        
        layout.addWidget(button_box)
        self.setLayout(layout)
    
    def get_data(self):
        return self.name_input.text().strip(), self.years_input.text().strip() or None

class BrandModelManagementWidget(QWidget):
    def __init__(self, db_manager):
        super().__init__()
        self.db_manager = db_manager
        self.setWindowTitle("Управление марками и моделями")
        self.setGeometry(200, 200, 1200, 800)
        self.init_ui()
    
    def init_ui(self):
        layout = QVBoxLayout()
        
        # Заголовок
        title_label = QLabel("Управление марками и моделями автомобилей")
        title_label.setStyleSheet("font-size: 18px; font-weight: bold; color: #2c3e50; margin: 10px;")
        layout.addWidget(title_label)
        
        # Создаем вкладки
        self.tab_widget = QTabWidget()
        
        # Вкладка управления марками
        self.manage_brands_tab = self.create_manage_brands_tab()
        self.tab_widget.addTab(self.manage_brands_tab, 'Управление марками')
        
        # Вкладка управления моделями
        self.manage_models_tab = self.create_manage_models_tab()
        self.tab_widget.addTab(self.manage_models_tab, 'Управление моделями')
        
        # Вкладка добавления марки
        self.add_brand_tab = self.create_add_brand_tab()
        self.tab_widget.addTab(self.add_brand_tab, 'Добавить марку')
        
        # Вкладка добавления модели
        self.add_model_tab = self.create_add_model_tab()
        self.tab_widget.addTab(self.add_model_tab, 'Добавить модель')
        
        # Вкладка добавления двигателя
        self.add_engine_tab = self.create_add_engine_tab()
        self.tab_widget.addTab(self.add_engine_tab, 'Добавить двигатель')
        
        layout.addWidget(self.tab_widget)
        self.setLayout(layout)
        
        # Загрузка данных
        self.load_brands()
        self.load_brands_for_management()
    
    def create_manage_brands_tab(self):
        """Создание вкладки управления марками"""
        widget = QWidget()
        layout = QVBoxLayout()
        
        # Заголовок
        title = QLabel("Управление марками автомобилей")
        title.setStyleSheet("font-size: 16px; font-weight: bold; color: #2c3e50; margin: 10px 0;")
        layout.addWidget(title)
        
        # Таблица марок
        self.brands_table = QTableWidget()
        self.brands_table.setColumnCount(4)
        self.brands_table.setHorizontalHeaderLabels(['ID', 'Название', 'Логотип', 'Действия'])
        self.brands_table.horizontalHeader().setSectionResizeMode(QHeaderView.ResizeMode.Stretch)
        
        layout.addWidget(self.brands_table)
        
        # Кнопка обновления
        refresh_btn = QPushButton("Обновить список")
        refresh_btn.setStyleSheet("""
            QPushButton {
                background-color: #3498db;
                color: white;
                padding: 8px 16px;
                border: none;
                border-radius: 4px;
                font-weight: bold;
            }
            QPushButton:hover {
                background-color: #2980b9;
            }
        """)
        refresh_btn.clicked.connect(self.load_brands_for_management)
        layout.addWidget(refresh_btn)
        
        widget.setLayout(layout)
        return widget
    
    def create_manage_models_tab(self):
        """Создание вкладки управления моделями"""
        widget = QWidget()
        layout = QVBoxLayout()
        
        # Заголовок
        title = QLabel("Управление моделями автомобилей")
        title.setStyleSheet("font-size: 16px; font-weight: bold; color: #2c3e50; margin: 10px 0;")
        layout.addWidget(title)
        
        # Фильтр по марке
        filter_layout = QHBoxLayout()
        filter_layout.addWidget(QLabel("Фильтр по марке:"))
        
        self.models_brand_filter = QComboBox()
        self.models_brand_filter.setMinimumWidth(200)
        self.models_brand_filter.currentIndexChanged.connect(self.load_models_for_management)
        filter_layout.addWidget(self.models_brand_filter)
        
        filter_layout.addStretch()
        layout.addLayout(filter_layout)
        
        # Таблица моделей
        self.models_table = QTableWidget()
        self.models_table.setColumnCount(5)
        self.models_table.setHorizontalHeaderLabels(['ID', 'Марка', 'Модель', 'Годы', 'Действия'])
        self.models_table.horizontalHeader().setSectionResizeMode(QHeaderView.ResizeMode.Stretch)
        
        layout.addWidget(self.models_table)
        
        # Кнопка обновления
        refresh_btn = QPushButton("Обновить список")
        refresh_btn.setStyleSheet("""
            QPushButton {
                background-color: #3498db;
                color: white;
                padding: 8px 16px;
                border: none;
                border-radius: 4px;
                font-weight: bold;
            }
            QPushButton:hover {
                background-color: #2980b9;
            }
        """)
        refresh_btn.clicked.connect(self.load_models_for_management)
        layout.addWidget(refresh_btn)
        
        widget.setLayout(layout)
        return widget
    
    def create_add_brand_tab(self):
        """Создание вкладки добавления марки"""
        widget = QWidget()
        layout = QVBoxLayout()
        
        form_group = QGroupBox("Добавление новой марки автомобиля")
        form_layout = QFormLayout()
        
        self.brand_name_input = QLineEdit()
        self.brand_name_input.setPlaceholderText("Например: BMW")
        
        self.brand_logo_input = QLineEdit()
        self.brand_logo_input.setPlaceholderText("Путь к логотипу (опционально)")
        
        form_layout.addRow("Название марки:", self.brand_name_input)
        form_layout.addRow("Логотип:", self.brand_logo_input)
        
        add_btn = QPushButton("Добавить марку")
        add_btn.setStyleSheet("""
            QPushButton {
                background-color: #27ae60;
                color: white;
                padding: 10px 20px;
                font-weight: bold;
                border: none;
                border-radius: 5px;
            }
            QPushButton:hover {
                background-color: #219a52;
            }
        """)
        add_btn.clicked.connect(self.add_brand)
        
        form_layout.addRow(add_btn)
        form_group.setLayout(form_layout)
        layout.addWidget(form_group)
        
        layout.addStretch()
        widget.setLayout(layout)
        return widget
    
    def create_add_model_tab(self):
        """Создание вкладки добавления модели"""
        widget = QWidget()
        layout = QVBoxLayout()
        
        form_group = QGroupBox("Добавление новой модели")
        form_layout = QFormLayout()
        
        # Выбор марки
        form_layout.addWidget(QLabel("Марка автомобиля:"))
        self.model_brand_combo = QComboBox()
        self.model_brand_combo.setMinimumWidth(200)
        form_layout.addWidget(self.model_brand_combo)
        
        self.model_name_input = QLineEdit()
        self.model_name_input.setPlaceholderText("Например: 3 Series (F30)")
        
        self.model_years_input = QLineEdit()
        self.model_years_input.setPlaceholderText("Например: 2011-2019")
        
        form_layout.addRow("Название модели:", self.model_name_input)
        form_layout.addRow("Годы выпуска:", self.model_years_input)
        
        add_btn = QPushButton("Добавить модель")
        add_btn.setStyleSheet("""
            QPushButton {
                background-color: #3498db;
                color: white;
                padding: 10px 20px;
                font-weight: bold;
                border: none;
                border-radius: 5px;
            }
            QPushButton:hover {
                background-color: #2980b9;
            }
        """)
        add_btn.clicked.connect(self.add_model)
        
        form_layout.addRow(add_btn)
        form_group.setLayout(form_layout)
        layout.addWidget(form_group)
        
        layout.addStretch()
        widget.setLayout(layout)
        return widget
    
    def create_add_engine_tab(self):
        """Создание вкладки добавления двигателя"""
        widget = QWidget()
        layout = QVBoxLayout()
        
        form_group = QGroupBox("Добавление нового двигателя")
        form_layout = QFormLayout()
        
        # Выбор марки и модели
        form_layout.addWidget(QLabel("Марка автомобиля:"))
        self.engine_brand_combo = QComboBox()
        self.engine_brand_combo.setMinimumWidth(200)
        self.engine_brand_combo.currentIndexChanged.connect(self.on_engine_brand_changed)
        form_layout.addWidget(self.engine_brand_combo)
        
        form_layout.addWidget(QLabel("Модель:"))
        self.engine_model_combo = QComboBox()
        self.engine_model_combo.setMinimumWidth(200)
        form_layout.addWidget(self.engine_model_combo)
        
        self.engine_code_input = QLineEdit()
        self.engine_code_input.setPlaceholderText("Например: N20B20")
        
        self.engine_volume_input = QLineEdit()
        self.engine_volume_input.setPlaceholderText("Например: 2.0")
        
        self.engine_power_hp_input = QLineEdit()
        self.engine_power_hp_input.setPlaceholderText("Например: 184")
        
        self.engine_power_nm_input = QLineEdit()
        self.engine_power_nm_input.setPlaceholderText("Например: 270")
        
        self.engine_fuel_type_combo = QComboBox()
        self.engine_fuel_type_combo.addItems(["petrol", "diesel"])
        
        self.engine_years_input = QLineEdit()
        self.engine_years_input.setPlaceholderText("Например: 2012-2015")
        
        form_layout.addRow("Код двигателя:", self.engine_code_input)
        form_layout.addRow("Объем (л):", self.engine_volume_input)
        form_layout.addRow("Мощность (л.с.):", self.engine_power_hp_input)
        form_layout.addRow("Крутящий момент (Н⋅м):", self.engine_power_nm_input)
        form_layout.addRow("Тип топлива:", self.engine_fuel_type_combo)
        form_layout.addRow("Годы выпуска:", self.engine_years_input)
        
        add_btn = QPushButton("Добавить двигатель")
        add_btn.setStyleSheet("""
            QPushButton {
                background-color: #9b59b6;
                color: white;
                padding: 10px 20px;
                font-weight: bold;
                border: none;
                border-radius: 5px;
            }
            QPushButton:hover {
                background-color: #8e44ad;
            }
        """)
        add_btn.clicked.connect(self.add_engine)
        
        form_layout.addRow(add_btn)
        form_group.setLayout(form_layout)
        layout.addWidget(form_group)
        
        layout.addStretch()
        widget.setLayout(layout)
        return widget
    
    def load_brands(self):
        """Загрузка списка марок для всех комбобоксов"""
        brands = self.db_manager.get_car_brands()
        
        # Для вкладки добавления модели
        self.model_brand_combo.clear()
        self.model_brand_combo.addItem("Выберите марку", -1)
        
        # Для вкладки добавления двигателя
        self.engine_brand_combo.clear()
        self.engine_brand_combo.addItem("Выберите марку", -1)
        
        # Для вкладки управления моделями
        self.models_brand_filter.clear()
        self.models_brand_filter.addItem("Все марки", -1)
        
        for brand in brands:
            self.model_brand_combo.addItem(brand.name, brand.id)
            self.engine_brand_combo.addItem(brand.name, brand.id)
            self.models_brand_filter.addItem(brand.name, brand.id)
    
    def load_brands_for_management(self):
        """Загрузка марок в таблицу управления"""
        brands = self.db_manager.get_car_brands()
        
        self.brands_table.setRowCount(len(brands))
        
        for row, brand in enumerate(brands):
            self.brands_table.setItem(row, 0, QTableWidgetItem(str(brand.id)))
            self.brands_table.setItem(row, 1, QTableWidgetItem(brand.name))
            self.brands_table.setItem(row, 2, QTableWidgetItem(brand.logo_path or ""))
            
            # Кнопки действий
            actions_widget = QWidget()
            actions_layout = QHBoxLayout()
            actions_layout.setContentsMargins(4, 4, 4, 4)
            
            edit_btn = QPushButton("Редактировать")
            edit_btn.setStyleSheet("""
                QPushButton {
                    background-color: #f39c12;
                    color: white;
                    border: none;
                    padding: 4px 8px;
                    border-radius: 3px;
                    font-size: 12px;
                }
                QPushButton:hover {
                    background-color: #e67e22;
                }
            """)
            edit_btn.setProperty('brand_id', brand.id)
            edit_btn.setProperty('brand_name', brand.name)
            edit_btn.setProperty('brand_logo', brand.logo_path or "")
            edit_btn.clicked.connect(self.edit_brand)
            
            delete_btn = QPushButton("Удалить")
            delete_btn.setStyleSheet("""
                QPushButton {
                    background-color: #e74c3c;
                    color: white;
                    border: none;
                    padding: 4px 8px;
                    border-radius: 3px;
                    font-size: 12px;
                }
                QPushButton:hover {
                    background-color: #c0392b;
                }
            """)
            delete_btn.setProperty('brand_id', brand.id)
            delete_btn.setProperty('brand_name', brand.name)
            delete_btn.clicked.connect(self.delete_brand)
            
            actions_layout.addWidget(edit_btn)
            actions_layout.addWidget(delete_btn)
            actions_layout.addStretch()
            
            actions_widget.setLayout(actions_layout)
            self.brands_table.setCellWidget(row, 3, actions_widget)
    
    def load_models_for_management(self):
        """Загрузка моделей в таблицу управления"""
        brand_id = self.models_brand_filter.currentData()
        
        if brand_id == -1:
            # Показать все модели
            models = []
            brands = self.db_manager.get_car_brands()
            for brand in brands:
                brand_models = self.db_manager.get_models_by_brand(brand.id)
                models.extend([(brand, model) for model in brand_models])
        else:
            # Показать модели только выбранной марки
            brand = next((b for b in self.db_manager.get_car_brands() if b.id == brand_id), None)
            if brand:
                brand_models = self.db_manager.get_models_by_brand(brand_id)
                models = [(brand, model) for model in brand_models]
            else:
                models = []
        
        self.models_table.setRowCount(len(models))
        
        for row, (brand, model) in enumerate(models):
            self.models_table.setItem(row, 0, QTableWidgetItem(str(model.id)))
            self.models_table.setItem(row, 1, QTableWidgetItem(brand.name))
            self.models_table.setItem(row, 2, QTableWidgetItem(model.name))
            self.models_table.setItem(row, 3, QTableWidgetItem(model.years or ""))
            
            # Кнопки действий
            actions_widget = QWidget()
            actions_layout = QHBoxLayout()
            actions_layout.setContentsMargins(4, 4, 4, 4)
            
            edit_btn = QPushButton("Редактировать")
            edit_btn.setStyleSheet("""
                QPushButton {
                    background-color: #f39c12;
                    color: white;
                    border: none;
                    padding: 4px 8px;
                    border-radius: 3px;
                    font-size: 12px;
                }
                QPushButton:hover {
                    background-color: #e67e22;
                }
            """)
            edit_btn.setProperty('model_id', model.id)
            edit_btn.setProperty('model_name', model.name)
            edit_btn.setProperty('model_years', model.years or "")
            edit_btn.clicked.connect(self.edit_model)
            
            delete_btn = QPushButton("Удалить")
            delete_btn.setStyleSheet("""
                QPushButton {
                    background-color: #e74c3c;
                    color: white;
                    border: none;
                    padding: 4px 8px;
                    border-radius: 3px;
                    font-size: 12px;
                }
                QPushButton:hover {
                    background-color: #c0392b;
                }
            """)
            delete_btn.setProperty('model_id', model.id)
            delete_btn.setProperty('model_name', model.name)
            delete_btn.clicked.connect(self.delete_model)
            
            actions_layout.addWidget(edit_btn)
            actions_layout.addWidget(delete_btn)
            actions_layout.addStretch()
            
            actions_widget.setLayout(actions_layout)
            self.models_table.setCellWidget(row, 4, actions_widget)
    
    def on_engine_brand_changed(self, index):
        """Обработчик изменения марки для двигателя"""
        if index > 0:
            brand_id = self.engine_brand_combo.currentData()
            self.load_engine_models(brand_id)
        else:
            self.engine_model_combo.clear()
    
    def load_engine_models(self, brand_id):
        """Загрузка моделей для выбранной марки"""
        models = self.db_manager.get_models_by_brand(brand_id)
        self.engine_model_combo.clear()
        self.engine_model_combo.addItem("Выберите модель", -1)
        
        for model in models:
            self.engine_model_combo.addItem(f"{model.name} ({model.years})", model.id)
    
    # Обработчики действий с марками
    def edit_brand(self):
        """Редактирование марки"""
        sender = self.sender()
        brand_id = sender.property('brand_id')
        brand_name = sender.property('brand_name')
        brand_logo = sender.property('brand_logo')
        
        dialog = EditBrandDialog(brand_name, brand_logo, self)
        if dialog.exec() == QDialog.DialogCode.Accepted:
            new_name, new_logo = dialog.get_data()
            
            if not new_name:
                QMessageBox.warning(self, "Ошибка", "Название марки не может быть пустым")
                return
            
            # Здесь должна быть логика обновления марки в БД
            # Временное сообщение
            QMessageBox.information(self, "Редактирование", 
                                  f"Марка '{brand_name}' будет обновлена на '{new_name}'")
    
    def delete_brand(self):
        """Удаление марки"""
        sender = self.sender()
        brand_id = sender.property('brand_id')
        brand_name = sender.property('brand_name')
        
        reply = QMessageBox.question(self, "Подтверждение удаления",
                                   f"Вы уверены, что хотите удалить марку '{brand_name}'?",
                                   QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No)
        
        if reply == QMessageBox.StandardButton.Yes:
            # Здесь должна быть логика удаления марки из БД
            QMessageBox.information(self, "Удаление", f"Марка '{brand_name}' удалена")
            self.load_brands_for_management()
    
    # Обработчики действий с моделями
    def edit_model(self):
        """Редактирование модели"""
        sender = self.sender()
        model_id = sender.property('model_id')
        model_name = sender.property('model_name')
        model_years = sender.property('model_years')
        
        dialog = EditModelDialog(model_name, model_years, self)
        if dialog.exec() == QDialog.DialogCode.Accepted:
            new_name, new_years = dialog.get_data()
            
            if not new_name:
                QMessageBox.warning(self, "Ошибка", "Название модели не может быть пустым")
                return
            
            # Здесь должна быть логика обновления модели в БД
            QMessageBox.information(self, "Редактирование", 
                                  f"Модель '{model_name}' будет обновлена на '{new_name}'")
    
    def delete_model(self):
        """Удаление модели"""
        sender = self.sender()
        model_id = sender.property('model_id')
        model_name = sender.property('model_name')
        
        reply = QMessageBox.question(self, "Подтверждение удаления",
                                   f"Вы уверены, что хотите удалить модель '{model_name}'?",
                                   QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No)
        
        if reply == QMessageBox.StandardButton.Yes:
            # Здесь должна быть логика удаления модели из БД
            QMessageBox.information(self, "Удаление", f"Модель '{model_name}' удалена")
            self.load_models_for_management()
    
    # Методы добавления данных
    def add_brand(self):
        """Добавление новой марки"""
        name = self.brand_name_input.text().strip()
        logo_path = self.brand_logo_input.text().strip() or None
        
        if not name:
            QMessageBox.warning(self, "Ошибка", "Введите название марки")
            return
        
        if self.db_manager.add_car_brand(name, logo_path):
            QMessageBox.information(self, "Успех", f"Марка '{name}' успешно добавлена")
            self.brand_name_input.clear()
            self.brand_logo_input.clear()
            self.load_brands()
            self.load_brands_for_management()
        else:
            QMessageBox.warning(self, "Ошибка", "Марка с таким названием уже существует")
    
    def add_model(self):
        """Добавление новой модели"""
        brand_id = self.model_brand_combo.currentData()
        name = self.model_name_input.text().strip()
        years = self.model_years_input.text().strip() or None
        
        if brand_id == -1:
            QMessageBox.warning(self, "Ошибка", "Выберите марку автомобиля")
            return
        
        if not name:
            QMessageBox.warning(self, "Ошибка", "Введите название модели")
            return
        
        if self.db_manager.add_car_model(brand_id, name, years):
            QMessageBox.information(self, "Успех", f"Модель '{name}' успешно добавлена")
            self.model_name_input.clear()
            self.model_years_input.clear()
            self.load_models_for_management()
        else:
            QMessageBox.warning(self, "Ошибка", "Модель с таким названием уже существует для выбранной марки")
    
    def add_engine(self):
        """Добавление нового двигателя"""
        model_id = self.engine_model_combo.currentData()
        code = self.engine_code_input.text().strip()
        volume_text = self.engine_volume_input.text().strip()
        power_hp_text = self.engine_power_hp_input.text().strip()
        power_nm_text = self.engine_power_nm_input.text().strip()
        fuel_type = self.engine_fuel_type_combo.currentText()
        years = self.engine_years_input.text().strip() or None
        
        if model_id == -1:
            QMessageBox.warning(self, "Ошибка", "Выберите модель автомобиля")
            return
        
        if not all([code, volume_text, power_hp_text, power_nm_text]):
            QMessageBox.warning(self, "Ошибка", "Заполните все обязательные поля")
            return
        
        try:
            volume = float(volume_text)
            power_hp = int(power_hp_text)
            power_nm = int(power_nm_text)
        except ValueError:
            QMessageBox.warning(self, "Ошибка", "Проверьте правильность числовых значений")
            return
        
        if self.db_manager.add_engine(model_id, code, volume, power_hp, power_nm, fuel_type, years):
            QMessageBox.information(self, "Успех", f"Двигатель '{code}' успешно добавлен")
            self.engine_code_input.clear()
            self.engine_volume_input.clear()
            self.engine_power_hp_input.clear()
            self.engine_power_nm_input.clear()
            self.engine_years_input.clear()
        else:
            QMessageBox.warning(self, "Ошибка", "Ошибка при добавлении двигателя")