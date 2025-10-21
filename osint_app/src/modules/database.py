# src/modules/database.py
import json
import os
import sqlite3
from datetime import datetime
from typing import Dict, List, Any, Optional

class Database:
    """
    Basit Veritabanı Yöneticisi
    SQLite ve JSON tabanlı veri saklama
    """
    
    def __init__(self, db_path: str = "data/osint_app.db"):
        self.db_path = db_path
        self.json_dir = "data/json"
        self._init_database()
        self._ensure_directories()
        
        print("✅ Database modülü başlatıldı")
    
    def _ensure_directories(self):
        """Gerekli dizinleri oluştur"""
        os.makedirs("data", exist_ok=True)
        os.makedirs(self.json_dir, exist_ok=True)
    
    def _init_database(self):
        """Veritabanını başlat"""
        try:
            conn = sqlite3.connect(self.db_path)
            cursor = conn.cursor()
            
            # Search results tablosu
            cursor.execute('''
                CREATE TABLE IF NOT EXISTS search_results (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    search_type TEXT NOT NULL,
                    query TEXT NOT NULL,
                    results TEXT NOT NULL,
                    timestamp DATETIME DEFAULT CURRENT_TIMESTAMP,
                    source TEXT,
                    confidence REAL
                )
            ''')
            
            # Person profiles tablosu
            cursor.execute('''
                CREATE TABLE IF NOT EXISTS person_profiles (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    name TEXT,
                    surname TEXT,
                    email TEXT,
                    phone TEXT,
                    location TEXT,
                    social_media TEXT,
                    created_at DATETIME DEFAULT CURRENT_TIMESTAMP,
                    updated_at DATETIME DEFAULT CURRENT_TIMESTAMP
                )
            ''')
            
            # Social media links tablosu
            cursor.execute('''
                CREATE TABLE IF NOT EXISTS social_media_links (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    platform TEXT NOT NULL,
                    profile_url TEXT NOT NULL,
                    username TEXT,
                    person_id INTEGER,
                    is_verified BOOLEAN DEFAULT FALSE,
                    last_checked DATETIME,
                    created_at DATETIME DEFAULT CURRENT_TIMESTAMP,
                    FOREIGN KEY (person_id) REFERENCES person_profiles (id)
                )
            ''')
            
            # Settings tablosu
            cursor.execute('''
                CREATE TABLE IF NOT EXISTS app_settings (
                    key TEXT PRIMARY KEY,
                    value TEXT NOT NULL,
                    updated_at DATETIME DEFAULT CURRENT_TIMESTAMP
                )
            ''')
            
            conn.commit()
            conn.close()
            print("✅ Veritabanı tabloları oluşturuldu")
            
        except Exception as e:
            print(f"❌ Veritabanı başlatma hatası: {e}")
    
    def save_search_result(self, search_type: str, query: str, results: Dict[str, Any], 
                          source: str = "unknown", confidence: float = 0.0) -> int:
        """Arama sonucunu kaydet"""
        try:
            conn = sqlite3.connect(self.db_path)
            cursor = conn.cursor()
            
            cursor.execute('''
                INSERT INTO search_results 
                (search_type, query, results, source, confidence)
                VALUES (?, ?, ?, ?, ?)
            ''', (search_type, query, json.dumps(results), source, confidence))
            
            result_id = cursor.lastrowid
            conn.commit()
            conn.close()
            
            # JSON backup da oluştur
            self._save_json_backup(search_type, query, results)
            
            print(f"✅ Arama sonucu kaydedildi: {search_type} - {query}")
            return result_id
            
        except Exception as e:
            print(f"❌ Arama sonucu kaydetme hatası: {e}")
            return -1
    
    def _save_json_backup(self, search_type: str, query: str, results: Dict[str, Any]):
        """JSON yedek oluştur"""
        try:
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            filename = f"{search_type}_{query}_{timestamp}.json".replace(" ", "_")
            filepath = os.path.join(self.json_dir, filename)
            
            data = {
                "search_type": search_type,
                "query": query,
                "results": results,
                "timestamp": datetime.now().isoformat()
            }
            
            with open(filepath, 'w', encoding='utf-8') as f:
                json.dump(data, f, indent=2, ensure_ascii=False)
                
        except Exception as e:
            print(f"❌ JSON backup hatası: {e}")
    
    def get_search_history(self, limit: int = 50) -> List[Dict[str, Any]]:
        """Arama geçmişini getir"""
        try:
            conn = sqlite3.connect(self.db_path)
            cursor = conn.cursor()
            
            cursor.execute('''
                SELECT * FROM search_results 
                ORDER BY timestamp DESC 
                LIMIT ?
            ''', (limit,))
            
            rows = cursor.fetchall()
            conn.close()
            
            results = []
            for row in rows:
                results.append({
                    'id': row[0],
                    'search_type': row[1],
                    'query': row[2],
                    'results': json.loads(row[3]),
                    'timestamp': row[4],
                    'source': row[5],
                    'confidence': row[6]
                })
            
            return results
            
        except Exception as e:
            print(f"❌ Arama geçmişi getirme hatası: {e}")
            return []
    
    def save_person_profile(self, profile_data: Dict[str, Any]) -> int:
        """Kişi profili kaydet"""
        try:
            conn = sqlite3.connect(self.db_path)
            cursor = conn.cursor()
            
            cursor.execute('''
                INSERT INTO person_profiles 
                (name, surname, email, phone, location, social_media)
                VALUES (?, ?, ?, ?, ?, ?)
            ''', (
                profile_data.get('name'),
                profile_data.get('surname'),
                profile_data.get('email'),
                profile_data.get('phone'),
                profile_data.get('location'),
                json.dumps(profile_data.get('social_media', {}))
            ))
            
            profile_id = cursor.lastrowid
            conn.commit()
            conn.close()
            
            print(f"✅ Kişi profili kaydedildi: {profile_data.get('name')} {profile_data.get('surname')}")
            return profile_id
            
        except Exception as e:
            print(f"❌ Kişi profili kaydetme hatası: {e}")
            return -1
    
    def get_person_profiles(self, limit: int = 100) -> List[Dict[str, Any]]:
        """Kişi profillerini getir"""
        try:
            conn = sqlite3.connect(self.db_path)
            cursor = conn.cursor()
            
            cursor.execute('''
                SELECT * FROM person_profiles 
                ORDER BY created_at DESC 
                LIMIT ?
            ''', (limit,))
            
            rows = cursor.fetchall()
            conn.close()
            
            profiles = []
            for row in rows:
                profiles.append({
                    'id': row[0],
                    'name': row[1],
                    'surname': row[2],
                    'email': row[3],
                    'phone': row[4],
                    'location': row[5],
                    'social_media': json.loads(row[6]) if row[6] else {},
                    'created_at': row[7],
                    'updated_at': row[8]
                })
            
            return profiles
            
        except Exception as e:
            print(f"❌ Kişi profilleri getirme hatası: {e}")
            return []
    
    def save_social_media_link(self, platform: str, profile_url: str, username: str = None, 
                              person_id: int = None, is_verified: bool = False) -> int:
        """Sosyal medya linki kaydet"""
        try:
            conn = sqlite3.connect(self.db_path)
            cursor = conn.cursor()
            
            cursor.execute('''
                INSERT INTO social_media_links 
                (platform, profile_url, username, person_id, is_verified, last_checked)
                VALUES (?, ?, ?, ?, ?, CURRENT_TIMESTAMP)
            ''', (platform, profile_url, username, person_id, is_verified))
            
            link_id = cursor.lastrowid
            conn.commit()
            conn.close()
            
            print(f"✅ Sosyal medya linki kaydedildi: {platform} - {username}")
            return link_id
            
        except Exception as e:
            print(f"❌ Sosyal medya linki kaydetme hatası: {e}")
            return -1
    
    def get_social_media_links(self, person_id: int = None, platform: str = None) -> List[Dict[str, Any]]:
        """Sosyal medya linklerini getir"""
        try:
            conn = sqlite3.connect(self.db_path)
            cursor = conn.cursor()
            
            query = 'SELECT * FROM social_media_links WHERE 1=1'
            params = []
            
            if person_id is not None:
                query += ' AND person_id = ?'
                params.append(person_id)
            
            if platform is not None:
                query += ' AND platform = ?'
                params.append(platform)
            
            query += ' ORDER BY created_at DESC'
            
            cursor.execute(query, params)
            rows = cursor.fetchall()
            conn.close()
            
            links = []
            for row in rows:
                links.append({
                    'id': row[0],
                    'platform': row[1],
                    'profile_url': row[2],
                    'username': row[3],
                    'person_id': row[4],
                    'is_verified': bool(row[5]),
                    'last_checked': row[6],
                    'created_at': row[7]
                })
            
            return links
            
        except Exception as e:
            print(f"❌ Sosyal medya linkleri getirme hatası: {e}")
            return []
    
    def update_social_media_verification(self, link_id: int, is_verified: bool) -> bool:
        """Sosyal medya linki doğrulama durumunu güncelle"""
        try:
            conn = sqlite3.connect(self.db_path)
            cursor = conn.cursor()
            
            cursor.execute('''
                UPDATE social_media_links 
                SET is_verified = ?, last_checked = CURRENT_TIMESTAMP
                WHERE id = ?
            ''', (is_verified, link_id))
            
            conn.commit()
            conn.close()
            
            print(f"✅ Sosyal medya doğrulama güncellendi: {link_id} -> {is_verified}")
            return True
            
        except Exception as e:
            print(f"❌ Sosyal medya doğrulama güncelleme hatası: {e}")
            return False
    
    def save_setting(self, key: str, value: Any) -> bool:
        """Ayar kaydet"""
        try:
            conn = sqlite3.connect(self.db_path)
            cursor = conn.cursor()
            
            cursor.execute('''
                INSERT OR REPLACE INTO app_settings (key, value)
                VALUES (?, ?)
            ''', (key, json.dumps(value)))
            
            conn.commit()
            conn.close()
            
            print(f"✅ Ayar kaydedildi: {key}")
            return True
            
        except Exception as e:
            print(f"❌ Ayar kaydetme hatası: {e}")
            return False
    
    def get_setting(self, key: str, default: Any = None) -> Any:
        """Ayar getir"""
        try:
            conn = sqlite3.connect(self.db_path)
            cursor = conn.cursor()
            
            cursor.execute('''
                SELECT value FROM app_settings WHERE key = ?
            ''', (key,))
            
            row = cursor.fetchone()
            conn.close()
            
            if row:
                return json.loads(row[0])
            else:
                return default
                
        except Exception as e:
            print(f"❌ Ayar getirme hatası: {e}")
            return default
    
    def export_to_json(self, export_path: str = "data/export") -> bool:
        """Verileri JSON'a aktar"""
        try:
            os.makedirs(export_path, exist_ok=True)
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            
            # Search results'ı export et
            search_results = self.get_search_history(1000)
            with open(os.path.join(export_path, f"search_results_{timestamp}.json"), 'w', encoding='utf-8') as f:
                json.dump(search_results, f, indent=2, ensure_ascii=False)
            
            # Person profiles'ı export et
            person_profiles = self.get_person_profiles(1000)
            with open(os.path.join(export_path, f"person_profiles_{timestamp}.json"), 'w', encoding='utf-8') as f:
                json.dump(person_profiles, f, indent=2, ensure_ascii=False)
            
            # Social media links'i export et
            social_links = self.get_social_media_links()
            with open(os.path.join(export_path, f"social_media_links_{timestamp}.json"), 'w', encoding='utf-8') as f:
                json.dump(social_links, f, indent=2, ensure_ascii=False)
            
            print(f"✅ Veriler export edildi: {export_path}")
            return True
            
        except Exception as e:
            print(f"❌ Export hatası: {e}")
            return False
    
    def get_database_stats(self) -> Dict[str, int]:
        """Veritabanı istatistiklerini getir"""
        try:
            conn = sqlite3.connect(self.db_path)
            cursor = conn.cursor()
            
            stats = {}
            
            # Search results count
            cursor.execute('SELECT COUNT(*) FROM search_results')
            stats['total_searches'] = cursor.fetchone()[0]
            
            # Person profiles count
            cursor.execute('SELECT COUNT(*) FROM person_profiles')
            stats['total_profiles'] = cursor.fetchone()[0]
            
            # Social media links count
            cursor.execute('SELECT COUNT(*) FROM social_media_links')
            stats['total_social_links'] = cursor.fetchone()[0]
            
            # Today's searches
            cursor.execute('SELECT COUNT(*) FROM search_results WHERE DATE(timestamp) = DATE("now")')
            stats['today_searches'] = cursor.fetchone()[0]
            
            conn.close()
            
            return stats
            
        except Exception as e:
            print(f"❌ İstatistik getirme hatası: {e}")
            return {}
    
    def clear_old_data(self, days_old: int = 30) -> int:
        """Eski verileri temizle"""
        try:
            conn = sqlite3.connect(self.db_path)
            cursor = conn.cursor()
            
            cursor.execute('''
                DELETE FROM search_results 
                WHERE timestamp < datetime('now', '-' || ? || ' days')
            ''', (days_old,))
            
            deleted_count = cursor.rowcount
            conn.commit()
            conn.close()
            
            print(f"✅ Eski veriler temizlendi: {deleted_count} kayıt")
            return deleted_count
            
        except Exception as e:
            print(f"❌ Veri temizleme hatası: {e}")
            return 0

# Global database instance
global_db = None

def get_database() -> Database:
    """Global database instance'ını getir"""
    global global_db
    if global_db is None:
        global_db = Database()
    return global_db