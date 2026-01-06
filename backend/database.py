import sqlite3
import json
from pathlib import Path
import logging

logger = logging.getLogger(__name__)

class Database:
    def __init__(self):
        self.db_path = Path(__file__).parent / 'plate_recognition.db'
        self.conn = None
        self.create_tables()
    
    def get_connection(self):
        if self.conn is None:
            self.conn = sqlite3.connect(str(self.db_path), check_same_thread=False)
            self.conn.row_factory = sqlite3.Row
        return self.conn
    
    def create_tables(self):
        conn = self.get_connection()
        cursor = conn.cursor()
        
        # Sites table
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS sites (
                id TEXT PRIMARY KEY,
                name TEXT NOT NULL,
                blocks TEXT,
                created_at TEXT
            )
        ''')
        
        # Plate owners table
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS plate_owners (
                id TEXT PRIMARY KEY,
                first_name TEXT,
                last_name TEXT,
                phone TEXT,
                plates TEXT,
                site_id TEXT,
                block_name TEXT,
                apartment_number TEXT,
                status TEXT,
                created_at TEXT
            )
        ''')
        
        # Cameras table
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS cameras (
                id TEXT PRIMARY KEY,
                name TEXT,
                camera_type TEXT,
                direction TEXT,
                slot INTEGER,
                source TEXT,
                username TEXT,
                password TEXT,
                door_id TEXT,
                is_active INTEGER,
                created_at TEXT
            )
        ''')
        
        # Doors table
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS doors (
                id TEXT PRIMARY KEY,
                name TEXT,
                ip_address TEXT,
                endpoint TEXT,
                created_at TEXT
            )
        ''')
        
        # Plate detections table
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS plate_detections (
                id TEXT PRIMARY KEY,
                plate_number TEXT,
                confidence REAL,
                timestamp TEXT,
                camera_id TEXT,
                camera_name TEXT,
                owner_info TEXT,
                status TEXT
            )
        ''')
        
        conn.commit()
        logger.info("✓ SQLite database initialized")
    
    def dict_from_row(self, row):
        if row is None:
            return None
        return dict(zip(row.keys(), row))
    
    def close(self):
        if self.conn:
            self.conn.close()
            self.conn = None

db_instance = Database()

def get_db():
    return db_instance
