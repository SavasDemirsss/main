# src/database.py
import sqlite3
import json
from datetime import datetime
from cryptography.fernet import Fernet
import os

class DatabaseManager:
    def __init__(self):
        self.db_path = "data/osint_data.db"
        self.setup_database()
    
    def setup_database(self):
        os.makedirs("data", exist_ok=True)
        
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        # Kişi arama sonuçları tablosu
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS search_results (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                search_type TEXT,
                query TEXT,
                results TEXT,
                timestamp DATETIME DEFAULT CURRENT_TIMESTAMP
            )
        ''')
        
        # Yüz analizi sonuçları
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS facial_analysis (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                image_path TEXT,
                faces_detected INTEGER,
                analysis_data TEXT,
                timestamp DATETIME DEFAULT CURRENT_TIMESTAMP
            )
        ''')
        
        conn.commit()
        conn.close()
    
    def save_search_results(self, search_type, query, results):
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        cursor.execute('''
            INSERT INTO search_results (search_type, query, results)
            VALUES (?, ?, ?)
        ''', (search_type, query, json.dumps(results)))
        
        conn.commit()
        conn.close()
    
    def get_search_history(self):
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        cursor.execute('''
            SELECT * FROM search_results ORDER BY timestamp DESC LIMIT 50
        ''')
        
        results = cursor.fetchall()
        conn.close()
        return results