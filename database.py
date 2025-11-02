import sqlite3
import logging
from typing import List, Optional
from models import *

logger = logging.getLogger(__name__)

class DatabaseManager:
    def __init__(self, db_path: str = "data/fullflash.db"):
        self.db_path = db_path
        self.init_database()
    
    def init_database(self):
        """Инициализация базы данных"""
        conn = self.get_connection()
        cursor = conn.cursor()
        
        cursor.execute('PRAGMA foreign_keys = ON')
        
        # Таблица пользователей
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS users (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                login TEXT UNIQUE NOT NULL,
                password TEXT NOT NULL,
                email TEXT UNIQUE NOT NULL,
                role TEXT DEFAULT 'user' CHECK(role IN ('user', 'admin')),
                created_at DATETIME DEFAULT CURRENT_TIMESTAMP
            )
        ''')
        
        # Таблица марок автомобилей
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS car_brands (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                name TEXT UNIQUE NOT NULL,
                logo_path TEXT
            )
        ''')
        
        # Таблица моделей автомобилей
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS car_models (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                brand_id INTEGER NOT NULL,
                name TEXT NOT NULL,
                years TEXT,
                FOREIGN KEY (brand_id) REFERENCES car_brands (id) ON DELETE CASCADE,
                UNIQUE(brand_id, name)
            )
        ''')
        
        # Таблица двигателей
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS engines (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                model_id INTEGER NOT NULL,
                code TEXT NOT NULL,
                volume REAL NOT NULL,
                power_hp INTEGER NOT NULL,
                power_nm INTEGER NOT NULL,
                fuel_type TEXT NOT NULL CHECK(fuel_type IN ('petrol', 'diesel')),
                years TEXT,
                FOREIGN KEY (model_id) REFERENCES car_models (id) ON DELETE CASCADE
            )
        ''')
        
        # Таблица ЭБУ
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS ecus (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                engine_id INTEGER NOT NULL,
                name TEXT NOT NULL,
                processor TEXT NOT NULL,
                identifier TEXT NOT NULL,
                obd_location TEXT,
                FOREIGN KEY (engine_id) REFERENCES engines (id) ON DELETE CASCADE
            )
        ''')
        
        # Таблица прошивок
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS firmwares (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                ecu_id INTEGER NOT NULL,
                name TEXT NOT NULL,
                description TEXT,
                modifications TEXT,
                price DECIMAL(10,2),
                file_path TEXT,
                is_verified BOOLEAN DEFAULT FALSE,
                created_at DATETIME DEFAULT CURRENT_TIMESTAMP,
                FOREIGN KEY (ecu_id) REFERENCES ecus (id) ON DELETE CASCADE
            )
        ''')
        
        # Создаем индексы
        self._create_indexes(cursor)
        
        # Добавляем данные
        self._add_admin_user(cursor)
        self._add_car_brands(cursor)
        self._add_sample_data(cursor)
        
        conn.commit()
        conn.close()
        logger.info("Database initialized successfully")
    
    def _create_indexes(self, cursor):
        """Создание индексов для оптимизации"""
        indexes = [
            'CREATE INDEX IF NOT EXISTS idx_models_brand_id ON car_models(brand_id)',
            'CREATE INDEX IF NOT EXISTS idx_engines_model_id ON engines(model_id)',
            'CREATE INDEX IF NOT EXISTS idx_ecus_engine_id ON ecus(engine_id)',
            'CREATE INDEX IF NOT EXISTS idx_firmwares_ecu_id ON firmwares(ecu_id)',
        ]
        for index in indexes:
            try:
                cursor.execute(index)
            except sqlite3.OperationalError as e:
                logger.warning(f"Index creation warning: {e}")
    
    def _add_admin_user(self, cursor):
        """Добавление администратора"""
        try:
            cursor.execute('''
                INSERT OR IGNORE INTO users (login, password, email, role) 
                VALUES ('admin', 'admin123', 'admin@fullflash.ru', 'admin')
            ''')
        except sqlite3.IntegrityError:
            pass
    
    def _add_car_brands(self, cursor):
        """Добавление марок автомобилей"""
        brands = [
            'Audi', 'BMW', 'Mercedes', 'Volkswagen', 'Toyota', 'Honda',
            'Ford', 'Chevrolet', 'Nissan', 'Hyundai', 'Kia', 'Mazda',
            'Subaru', 'Mitsubishi', 'Lexus', 'Volvo', 'Renault', 'Peugeot'
        ]
        
        for brand_name in brands:
            try:
                cursor.execute('INSERT OR IGNORE INTO car_brands (name) VALUES (?)', (brand_name,))
            except sqlite3.IntegrityError:
                pass
    
    def _add_sample_data(self, cursor):
        """Добавляем тестовые данные с двигателями"""
        try:
            # Добавляем BMW модели
            cursor.execute("SELECT id FROM car_brands WHERE name = 'BMW'")
            bmw_result = cursor.fetchone()
            if bmw_result:
                bmw_id = bmw_result[0]
                
                bmw_models = [
                    ('3 Series (F30)', '2011-2019'),
                    ('5 Series (F10)', '2010-2017'),
                    ('X5 (F15)', '2013-2018')
                ]
                
                for model_name, years in bmw_models:
                    cursor.execute('''
                        INSERT OR IGNORE INTO car_models (brand_id, name, years) 
                        VALUES (?, ?, ?)
                    ''', (bmw_id, model_name, years))
                
                # Добавляем двигатели для BMW 3 Series
                cursor.execute("SELECT id FROM car_models WHERE name = '3 Series (F30)'")
                model_result = cursor.fetchone()
                if model_result:
                    model_id = model_result[0]
                    
                    bmw_engines = [
                        ('N20B20', 2.0, 184, 270, 'petrol', '2012-2015'),
                        ('B48B20', 2.0, 252, 350, 'petrol', '2015-2019'),
                        ('N47D20', 2.0, 184, 380, 'diesel', '2011-2014'),
                        ('B47D20', 2.0, 190, 400, 'diesel', '2014-2019')
                    ]
                    
                    for code, volume, power_hp, power_nm, fuel_type, years in bmw_engines:
                        cursor.execute('''
                            INSERT OR IGNORE INTO engines (model_id, code, volume, power_hp, power_nm, fuel_type, years)
                            VALUES (?, ?, ?, ?, ?, ?, ?)
                        ''', (model_id, code, volume, power_hp, power_nm, fuel_type, years))
            
            # Добавляем Mercedes модели
            cursor.execute("SELECT id FROM car_brands WHERE name = 'Mercedes'")
            merc_result = cursor.fetchone()
            if merc_result:
                merc_id = merc_result[0]
                
                merc_models = [
                    ('C-Class (W205)', '2014-2021'),
                    ('E-Class (W213)', '2016-2023')
                ]
                
                for model_name, years in merc_models:
                    cursor.execute('''
                        INSERT OR IGNORE INTO car_models (brand_id, name, years) 
                        VALUES (?, ?, ?)
                    ''', (merc_id, model_name, years))
                
                # Добавляем двигатели для Mercedes C-Class
                cursor.execute("SELECT id FROM car_models WHERE name = 'C-Class (W205)'")
                merc_model_result = cursor.fetchone()
                if merc_model_result:
                    merc_model_id = merc_model_result[0]
                    
                    merc_engines = [
                        ('M274', 2.0, 184, 300, 'petrol', '2014-2018'),
                        ('OM654', 2.0, 194, 400, 'diesel', '2016-2021')
                    ]
                    
                    for code, volume, power_hp, power_nm, fuel_type, years in merc_engines:
                        cursor.execute('''
                            INSERT OR IGNORE INTO engines (model_id, code, volume, power_hp, power_nm, fuel_type, years)
                            VALUES (?, ?, ?, ?, ?, ?, ?)
                        ''', (merc_model_id, code, volume, power_hp, power_nm, fuel_type, years))
            
            # Добавляем Volkswagen модели
            cursor.execute("SELECT id FROM car_brands WHERE name = 'Volkswagen'")
            vw_result = cursor.fetchone()
            if vw_result:
                vw_id = vw_result[0]
                
                vw_models = [
                    ('Golf VII', '2012-2020'),
                    ('Passat B8', '2014-2023')
                ]
                
                for model_name, years in vw_models:
                    cursor.execute('''
                        INSERT OR IGNORE INTO car_models (brand_id, name, years) 
                        VALUES (?, ?, ?)
                    ''', (vw_id, model_name, years))
                
                # Добавляем двигатели для Volkswagen Golf
                cursor.execute("SELECT id FROM car_models WHERE name = 'Golf VII'")
                vw_model_result = cursor.fetchone()
                if vw_model_result:
                    vw_model_id = vw_model_result[0]
                    
                    vw_engines = [
                        ('EA888', 1.8, 180, 250, 'petrol', '2012-2017'),
                        ('EA288', 2.0, 150, 340, 'diesel', '2013-2020')
                    ]
                    
                    for code, volume, power_hp, power_nm, fuel_type, years in vw_engines:
                        cursor.execute('''
                            INSERT OR IGNORE INTO engines (model_id, code, volume, power_hp, power_nm, fuel_type, years)
                            VALUES (?, ?, ?, ?, ?, ?, ?)
                        ''', (vw_model_id, code, volume, power_hp, power_nm, fuel_type, years))
                        
        except Exception as e:
            logger.warning(f"Could not add sample data: {e}")
    
    def get_connection(self):
        """Получение соединения с БД"""
        return sqlite3.connect(self.db_path)
    
    # Методы для работы с автомобилями
    def get_car_brands(self) -> List[CarBrand]:
        """Получение всех марок автомобилей"""
        conn = self.get_connection()
        cursor = conn.cursor()
        cursor.execute('SELECT id, name, logo_path FROM car_brands ORDER BY name')
        brands = [CarBrand(*row) for row in cursor.fetchall()]
        conn.close()
        return brands
    
    def get_models_by_brand(self, brand_id: int) -> List[CarModel]:
        """Получение моделей по марке"""
        conn = self.get_connection()
        cursor = conn.cursor()
        cursor.execute('SELECT id, brand_id, name, years FROM car_models WHERE brand_id = ?', (brand_id,))
        models = [CarModel(*row) for row in cursor.fetchall()]
        conn.close()
        return models
    
    def get_engines_by_model(self, model_id: int) -> List[Engine]:
        """Получение двигателей по модели"""
        conn = self.get_connection()
        cursor = conn.cursor()
        cursor.execute('''
            SELECT id, model_id, code, volume, power_hp, power_nm, fuel_type, years 
            FROM engines WHERE model_id = ?
        ''', (model_id,))
        engines = []
        for row in cursor.fetchall():
            engines.append(Engine(*row))
        conn.close()
        return engines
    
    def get_ecus_by_engine(self, engine_id: int) -> List[ECU]:
        """Получение ЭБУ по двигателю"""
        conn = self.get_connection()
        cursor = conn.cursor()
        cursor.execute('SELECT id, engine_id, name, processor, identifier, obd_location FROM ecus WHERE engine_id = ?', (engine_id,))
        ecus = [ECU(*row) for row in cursor.fetchall()]
        conn.close()
        return ecus
    
    def get_firmwares_by_ecu(self, ecu_id: int) -> List[Firmware]:
        """Получение прошивок по ЭБУ"""
        conn = self.get_connection()
        cursor = conn.cursor()
        cursor.execute('''
            SELECT id, ecu_id, name, description, modifications, price, file_path, is_verified 
            FROM firmwares WHERE ecu_id = ?
        ''', (ecu_id,))
        firmwares = [Firmware(*row) for row in cursor.fetchall()]
        conn.close()
        return firmwares
    
    # Поиск прошивок
    def search_firmwares(self, brand_id: int = None, model_id: int = None, engine_id: int = None) -> List[Firmware]:
        """Поиск прошивок с фильтрацией"""
        conn = self.get_connection()
        cursor = conn.cursor()
        
        query = '''
            SELECT f.id, f.ecu_id, f.name, f.description, f.modifications, f.price, f.file_path, f.is_verified
            FROM firmwares f
            JOIN ecus e ON f.ecu_id = e.id
            JOIN engines eng ON e.engine_id = eng.id
            JOIN car_models m ON eng.model_id = m.id
            WHERE 1=1
        '''
        params = []
        
        if brand_id:
            query += ' AND m.brand_id = ?'
            params.append(brand_id)
        
        if model_id:
            query += ' AND eng.model_id = ?'
            params.append(model_id)
        
        if engine_id:
            query += ' AND e.engine_id = ?'
            params.append(engine_id)
        
        query += ' ORDER BY f.name'
        
        cursor.execute(query, params)
        firmwares = []
        for row in cursor.fetchall():
            firmwares.append(Firmware(*row))
        conn.close()
        return firmwares
    
    # Методы для работы с пользователями
    def authenticate_user(self, login: str, password: str) -> Optional[User]:
        """Аутентификация пользователя"""
        conn = self.get_connection()
        cursor = conn.cursor()
        cursor.execute('''
            SELECT id, login, email, role FROM users 
            WHERE login = ? AND password = ? AND role IN ('user', 'admin')
        ''', (login, password))
        result = cursor.fetchone()
        conn.close()
        return User(*result) if result else None
    
    def create_user(self, login: str, password: str, email: str) -> bool:
        """Создание нового пользователя"""
        try:
            conn = self.get_connection()
            cursor = conn.cursor()
            cursor.execute('INSERT INTO users (login, password, email) VALUES (?, ?, ?)', (login, password, email))
            conn.commit()
            conn.close()
            return True
        except sqlite3.IntegrityError:
            return False
    
    # Методы для администратора
    def add_car_brand(self, name: str, logo_path: str = None) -> bool:
        """Добавление новой марки автомобиля"""
        try:
            conn = self.get_connection()
            cursor = conn.cursor()
            cursor.execute('INSERT INTO car_brands (name, logo_path) VALUES (?, ?)', (name, logo_path))
            conn.commit()
            conn.close()
            return True
        except sqlite3.IntegrityError:
            return False
    
    def add_car_model(self, brand_id: int, name: str, years: str = None) -> bool:
        """Добавление новой модели автомобиля"""
        try:
            conn = self.get_connection()
            cursor = conn.cursor()
            cursor.execute('INSERT INTO car_models (brand_id, name, years) VALUES (?, ?, ?)', (brand_id, name, years))
            conn.commit()
            conn.close()
            return True
        except sqlite3.IntegrityError:
            return False
    
    def add_engine(self, model_id: int, code: str, volume: float, power_hp: int, power_nm: int, fuel_type: str, years: str = None) -> bool:
        """Добавление нового двигателя"""
        try:
            conn = self.get_connection()
            cursor = conn.cursor()
            cursor.execute('''
                INSERT INTO engines (model_id, code, volume, power_hp, power_nm, fuel_type, years)
                VALUES (?, ?, ?, ?, ?, ?, ?)
            ''', (model_id, code, volume, power_hp, power_nm, fuel_type, years))
            conn.commit()
            conn.close()
            return True
        except sqlite3.IntegrityError:
            return False