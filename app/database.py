"""
Database module for Fleet Fuel Optimization System

SQLite schema, queries, and seed data generation
"""

import sqlite3
import random
from datetime import datetime, timedelta
from typing import List, Dict, Optional
import sys
import os

# Fix encoding for Windows console
if sys.platform == 'win32':
    try:
        sys.stdout.reconfigure(encoding='utf-8')
    except AttributeError:
        pass

# Add parent directory to path for imports
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

# Import config
try:
    from app import config
    DATABASE_PATH = config.DATABASE_PATH
    SHIFTS = config.SHIFTS
    MOTOR_TYPES = config.MOTOR_TYPES
except ImportError:
    import config
    DATABASE_PATH = config.DATABASE_PATH
    SHIFTS = config.SHIFTS
    MOTOR_TYPES = config.MOTOR_TYPES

class Database:
    """SQLite database manager"""

    def __init__(self, db_path: str = DATABASE_PATH):
        self.db_path = db_path
        self.conn = None

    def connect(self):
        """Connect to database"""
        self.conn = sqlite3.connect(self.db_path, check_same_thread=False)
        self.conn.row_factory = sqlite3.Row
        return self.conn

    def close(self):
        """Close database connection"""
        if self.conn:
            self.conn.close()

    def init_db(self):
        """Initialize database schema"""
        conn = self.connect()
        cursor = conn.cursor()

        # Drivers table
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS drivers (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                nombre TEXT NOT NULL UNIQUE,
                total_points INTEGER DEFAULT 0,
                trips_completed INTEGER DEFAULT 0,
                league TEXT DEFAULT 'Bronce',
                avg_fuel_efficiency REAL DEFAULT 0.0,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        ''')

        # Trips table
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS trips (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                driver_id INTEGER,
                fecha DATE NOT NULL,
                turno TEXT NOT NULL,
                km REAL NOT NULL,
                peso REAL NOT NULL,
                tipo_motor TEXT NOT NULL,
                bloque_horario TEXT NOT NULL,
                velocidad_promedio REAL,
                litros_real REAL,
                litros_predicho REAL,
                litros_ideal REAL,
                points_earned INTEGER DEFAULT 0,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                FOREIGN KEY (driver_id) REFERENCES drivers(id)
            )
        ''')

        # Inspections table
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS inspections (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                driver_name TEXT NOT NULL,
                truck_id TEXT NOT NULL,
                fecha DATE NOT NULL,
                hora TIME NOT NULL,
                tipo TEXT NOT NULL,  -- 'Pre-viaje' or 'Post-viaje'

                -- Tires
                llantas_eje1 TEXT,
                llantas_eje2 TEXT,
                llantas_eje3 TEXT,
                llantas_eje4 TEXT,

                -- Spare parts
                llanta_refaccion BOOLEAN,
                triangulos BOOLEAN,
                extintor BOOLEAN,
                botiquin BOOLEAN,
                gato BOOLEAN,
                herramientas BOOLEAN,
                cables BOOLEAN,

                -- Maintenance
                ultimo_cambio_aceite TEXT,
                condicion_frenos TEXT,
                condicion_luces TEXT,
                observaciones_motor TEXT,

                -- General
                observaciones_generales TEXT,
                foto_filename TEXT,

                -- Status
                status TEXT DEFAULT 'Bueno',  -- 'Bueno', 'Requiere Atención', 'Crítico'

                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        ''')

        # Points history (for tracking month-to-month)
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS points_history (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                driver_id INTEGER,
                trip_id INTEGER,
                points INTEGER,
                fecha DATE,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                FOREIGN KEY (driver_id) REFERENCES drivers(id),
                FOREIGN KEY (trip_id) REFERENCES trips(id)
            )
        ''')

        conn.commit()
        conn.close()
        print("✓ Database schema initialized")

    def seed_data(self):
        """Seed database with synthetic data"""
        conn = self.connect()
        cursor = conn.cursor()

        # Check if already seeded
        cursor.execute("SELECT COUNT(*) FROM drivers")
        if cursor.fetchone()[0] > 0:
            print("Database already seeded")
            conn.close()
            return

        print("Seeding database with synthetic data...")

        # Seed drivers (20 drivers)
        driver_names = [
            "SALAZAR ORTEGA EDGAR",
            "APANECATL MORENO SAUL",
            "ARIAS MENDOZA LUIS ENRIQUE",
            "BELLO CORONA JUAN CARLOS",
            "CUEVAS ROMERO ALFONSO",
            "DE JESUS GARCIA CONSTANTINO",
            "DESGARENNIS ORTEGA CHRISTIAN",
            "GALINDO GARCIA FELIPE MANUEL",
            "HERNANDEZ ZAVALA JESUS FABIAN",
            "GUZMAN JULIAN ELIAS",
            "ARELLANO ALBERTO IGNACIO",
            "PASTRANA CARIÑO FRANCISCO SAMUEL",
            "BARREDA DURAN SIMON OCTAVIO",
            "BONILLA PALESTINA VICTOR ALEJANDRO",
            "DEL ROSARIO LUNA ANTONIO ABAD",
            "RODRIGUEZ MARTINEZ CARLOS",
            "LOPEZ HERNANDEZ MARIA",
            "GARCIA SANCHEZ PEDRO",
            "MARTINEZ LOPEZ ANA",
            "FERNANDEZ GOMEZ MIGUEL"
        ]

        for name in driver_names:
            points = random.randint(-20, 100)
            trips = random.randint(5, 15)
            efficiency = round(random.uniform(2.3, 2.8), 2)

            cursor.execute('''
                INSERT INTO drivers (nombre, total_points, trips_completed, avg_fuel_efficiency)
                VALUES (?, ?, ?, ?)
            ''', (name, points, trips, efficiency))

        # Get driver IDs
        cursor.execute("SELECT id, nombre FROM drivers")
        drivers = cursor.fetchall()

        # Seed trips (60 trips over last 30 days)
        start_date = datetime.now() - timedelta(days=30)

        for i in range(60):
            driver = random.choice(drivers)
            fecha = start_date + timedelta(days=random.randint(0, 30))
            turno = random.choice(SHIFTS['official'])
            km = round(random.uniform(320, 400), 1)
            peso = round(random.uniform(32, 37), 2)
            tipo_motor = random.choice(MOTOR_TYPES)
            bloque = random.choice(SHIFTS['time_blocks'])
            velocidad = round(random.uniform(20, 32), 2)

            # Simulate fuel consumption
            base_consumption = (km / 2.6) + (peso * 0.4)
            litros_ideal = round(base_consumption, 2)
            litros_predicho = round(base_consumption + random.uniform(-3, 3), 2)
            litros_real = round(base_consumption + random.uniform(-5, 10), 2)

            # Calculate points
            diff = litros_real - litros_ideal
            if diff < -2:
                points = 10
            elif diff < 0:
                points = 5
            elif diff < 3:
                points = 0
            else:
                points = -5

            cursor.execute('''
                INSERT INTO trips (
                    driver_id, fecha, turno, km, peso, tipo_motor, bloque_horario,
                    velocidad_promedio, litros_real, litros_predicho, litros_ideal, points_earned
                ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            ''', (driver['id'], fecha.date(), turno, km, peso, tipo_motor, bloque,
                  velocidad, litros_real, litros_predicho, litros_ideal, points))

            trip_id = cursor.lastrowid

            # Record points history
            cursor.execute('''
                INSERT INTO points_history (driver_id, trip_id, points, fecha)
                VALUES (?, ?, ?, ?)
            ''', (driver['id'], trip_id, points, fecha.date()))

        # Seed inspections (40 inspections)
        truck_ids = [f"2{930 + i}" for i in range(10)]  # 2930-2939

        for i in range(40):
            driver = random.choice(drivers)
            truck = random.choice(truck_ids)
            fecha = (datetime.now() - timedelta(days=random.randint(0, 30))).date()
            hora = f"{random.randint(0, 23):02d}:{random.randint(0, 59):02d}"
            tipo = random.choice(['Pre-viaje', 'Post-viaje'])

            # Random tire conditions
            tire_cond = random.choice(['Bueno', 'Desgastado', 'Requiere Reemplazo'])

            # Random spare parts (mostly True)
            spare_parts = [random.random() > 0.2 for _ in range(7)]

            # Maintenance
            ultimo_aceite = f"{random.randint(5000, 15000)} km"
            frenos = random.choice(['Bueno', 'Regular', 'Requiere Atención'])
            luces = random.choice(['Todas Funcionando', 'Problemas Detectados'])

            # Status
            if frenos == 'Requiere Atención' or luces == 'Problemas Detectados':
                status = 'Requiere Atención'
            elif tire_cond == 'Requiere Reemplazo':
                status = 'Crítico'
            else:
                status = 'Bueno'

            cursor.execute('''
                INSERT INTO inspections (
                    driver_name, truck_id, fecha, hora, tipo,
                    llantas_eje1, llantas_eje2, llantas_eje3, llantas_eje4,
                    llanta_refaccion, triangulos, extintor, botiquin, gato, herramientas, cables,
                    ultimo_cambio_aceite, condicion_frenos, condicion_luces,
                    observaciones_motor, observaciones_generales, status
                ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            ''', (
                driver['nombre'], truck, fecha, hora, tipo,
                tire_cond, tire_cond, tire_cond, tire_cond,
                *spare_parts,
                ultimo_aceite, frenos, luces,
                "Motor funcionando normalmente" if random.random() > 0.3 else "Ruido inusual detectado",
                "Sin observaciones adicionales" if random.random() > 0.4 else "Revisar sistema de suspensión",
                status
            ))

        # Update driver leagues based on points
        cursor.execute("SELECT id, total_points FROM drivers ORDER BY total_points DESC")
        all_drivers = cursor.fetchall()
        total = len(all_drivers)

        for idx, driver in enumerate(all_drivers):
            if idx < total * 0.25:
                league = 'Oro'
            elif idx < total * 0.50:
                league = 'Plata'
            else:
                league = 'Bronce'

            cursor.execute("UPDATE drivers SET league = ? WHERE id = ?", (league, driver['id']))

        conn.commit()
        conn.close()

        print(f"✓ Seeded {len(driver_names)} drivers")
        print(f"✓ Seeded 60 trips")
        print(f"✓ Seeded 40 inspections")

    def get_all_drivers(self) -> List[Dict]:
        """Get all drivers"""
        conn = self.connect()
        cursor = conn.cursor()
        cursor.execute("SELECT * FROM drivers ORDER BY total_points DESC")
        drivers = [dict(row) for row in cursor.fetchall()]
        conn.close()
        return drivers

    def get_driver_by_name(self, nombre: str) -> Optional[Dict]:
        """Get driver by name"""
        conn = self.connect()
        cursor = conn.cursor()
        cursor.execute("SELECT * FROM drivers WHERE nombre = ?", (nombre,))
        row = cursor.fetchone()
        conn.close()
        return dict(row) if row else None

    def get_recent_trips(self, limit: int = 50) -> List[Dict]:
        """Get recent trips with driver names"""
        conn = self.connect()
        cursor = conn.cursor()
        cursor.execute('''
            SELECT t.*, d.nombre as driver_name
            FROM trips t
            JOIN drivers d ON t.driver_id = d.id
            ORDER BY t.created_at DESC
            LIMIT ?
        ''', (limit,))
        trips = [dict(row) for row in cursor.fetchall()]
        conn.close()
        return trips

    def get_recent_inspections(self, limit: int = 20) -> List[Dict]:
        """Get recent inspections"""
        conn = self.connect()
        cursor = conn.cursor()
        cursor.execute('''
            SELECT * FROM inspections
            ORDER BY created_at DESC
            LIMIT ?
        ''', (limit,))
        inspections = [dict(row) for row in cursor.fetchall()]
        conn.close()
        return inspections

    def add_inspection(self, data: Dict) -> int:
        """Add new inspection"""
        conn = self.connect()
        cursor = conn.cursor()
        cursor.execute('''
            INSERT INTO inspections (
                driver_name, truck_id, fecha, hora, tipo,
                llantas_eje1, llantas_eje2, llantas_eje3, llantas_eje4,
                llanta_refaccion, triangulos, extintor, botiquin, gato, herramientas, cables,
                ultimo_cambio_aceite, condicion_frenos, condicion_luces,
                observaciones_motor, observaciones_generales, foto_filename, status
            ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
        ''', (
            data['driver_name'], data['truck_id'], data['fecha'], data['hora'], data['tipo'],
            data.get('llantas_eje1'), data.get('llantas_eje2'), data.get('llantas_eje3'), data.get('llantas_eje4'),
            data.get('llanta_refaccion', False), data.get('triangulos', False), data.get('extintor', False),
            data.get('botiquin', False), data.get('gato', False), data.get('herramientas', False),
            data.get('cables', False),
            data.get('ultimo_cambio_aceite'), data.get('condicion_frenos'), data.get('condicion_luces'),
            data.get('observaciones_motor'), data.get('observaciones_generales'),
            data.get('foto_filename'), data.get('status', 'Bueno')
        ))
        inspection_id = cursor.lastrowid
        conn.commit()
        conn.close()
        return inspection_id

# Initialize database on module import
if __name__ == "__main__":
    db = Database()
    db.init_db()
    db.seed_data()
    print("Database setup complete!")
