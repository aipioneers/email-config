"""
Datenbank für E-Mail-Metadaten - SQLite-basierte Persistenz
"""

import sqlite3
import json
from datetime import datetime
from typing import List, Dict, Optional, Any
from dataclasses import asdict
from pathlib import Path
import logging

logger = logging.getLogger(__name__)


class EmailDatabase:
    """
    SQLite-Datenbank für die Speicherung von E-Mail-Metadaten und Analyseergebnissen
    """
    
    def __init__(self, db_path: str = "email_manager.db"):
        self.db_path = db_path
        self._initialize_database()
    
    def _initialize_database(self):
        """Initialisiert die Datenbank mit den casas Tabellen"""
        try:
            with sqlite3.connect(self.db_path) as conn:
                cursor = conn.cursor()
                
                # Tabelle für E-Mail-Metadaten
                cursor.execute('''
                    CREATE TABLE IF NOT EXISTS emails (
                        id TEXT PRIMARY KEY,
                        message_id TEXT UNIQUE,
                        subject TEXT,
                        from_address TEXT,
                        to_addresses TEXT,
                        date TEXT,
                        body TEXT,
                        body_html TEXT,
                        folder TEXT,
                        is_read INTEGER DEFAULT 0,
                        is_flagged INTEGER DEFAULT 0,
                        attachments TEXT,
                        category TEXT,
                        priority INTEGER DEFAULT 0,
                        sentiment TEXT,
                        labels TEXT,
                        processed_at TEXT,
                        created_at TEXT DEFAULT CURRENT_TIMESTAMP
                    )
                ''')
                
                # Tabelle für Kategorien
                cursor.execute('''
                    CREATE TABLE IF NOT EXISTS categories (
                        name TEXT PRIMARY KEY,
                        display_name TEXT,
                        description TEXT,
                        priority INTEGER DEFAULT 0,
                        color TEXT,
                        icon TEXT
                    )
                ''')
                
                # Tabelle für Akin-Regeln
                cursor.execute('''
                    CREATE TABLE IF NOT EXISTS action_rules (
                        id INTEGER PRIMARY KEY AUTOINCREMENT,
                        name TEXT,
                        description TEXT,
                        conditions TEXT,
                        actions TEXT,
                        priority INTEGER DEFAULT 0,
                        enabled INTEGER DEFAULT 1,
                        created_at TEXT DEFAULT CURRENT_TIMESTAMP
                    )
                ''')
                
                # Tabelle für E-Mail-Statistiken
                cursor.execute('''
                    CREATE TABLE IF NOT EXISTS statistics (
                        date TEXT PRIMARY KEY,
                        total_emails INTEGER DEFAULT 0,
                        unread_count INTEGER DEFAULT 0,
                        categories TEXT
                    )
                ''')
                
                # Indexes für bessere Performance
                cursor.execute("CREATE INDEX IF NOT EXISTS idx_emails_message_id ON emails(message_id)")
                cursor.execute("CREATE INDEX IF NOT EXISTS idx_emails_category ON emails(category)")
                cursor.execute("CREATE INDEX IF NOT EXISTS idx_emails_date ON emails(date)")
                cursor.execute("CREATE INDEX IF NOT EXISTS idx_emails_priority ON emails(priority)")
                
                conn.commit()
                logger.info(f"Database initialized at {self.db_path}")
                
        except Exception as e:
            logger.error(f"Error initializing database: {e}")
    
    def save_email(self, email_message) -> bool:
        """Speichert eine E-Mail in der Datenbank"""
        try:
            with sqlite3.connect(self.db_path) as conn:
                cursor = conn.cursor()
                
                # Konvertiere komplexe Felder zu JSON
                to_addresses = json.dumps(email_message.to_addresses)
                attachments = json.dumps(email_message.attachments or [])
                labels = json.dumps(email_message.labels or [])
                
                cursor.execute('''
                    INSERT OR REPLACE INTO emails (
                        id, message_id, subject, from_address, to_addresses, date, body, 
                        body_html, folder, is_read, is_flagged, attachments, category, 
                        priority, sentiment, labels, processed_at
                    ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, CURRENT_TIMESTAMP)
                ''', (
                    email_message.message_id,
                    email_message.message_id,
                    email_message.subject,
                    email_message.from_address,
                    to_addresses,
                    email_message.date.isoformat() if email_message.date else None,
                    email_message.body,
                    email_message.body_html,
                    email_message.folder,
                    int(email_message.is_read),
                    int(email_message.is_flagged),
                    attachments,
                    email_message.category,
                    email_message.priority,
                    email_message.sentiment,
                    labels
                ))
                
                conn.commit()
                return True
                
        except Exception as e:
            logger.error(f"Error saving email: {e}")
            return False
    
    def save_emails_batch(self, emails: List) -> int:
        """Speichert mehrere E-Mails in der Datenbank"""
        count = 0
        for email in emails:
            if self.save_email(email):
                count += 1
        return count
    
    def get_email(self, message_id: str) -> Optional[Dict[str, Any]]:
        """Holt eine E-Mail aus der Datenbank"""
        try:
            with sqlite3.connect(self.db_path) as conn:
                cursor = conn.cursor()
                cursor.execute("SELECT * FROM emails WHERE message_id = ?", (message_id,))
                row = cursor.fetchone()
                
                if row:
                    return self._row_to_dict(row)
                return None
                
        except Exception as e:
            logger.error(f"Error getting email: {e}")
            return None
    
    def search_emails(
        self, 
        query: str = None,
        category: str = None,
        days: int = 30,
        limit: int = 50
    ) -> List[Dict[str, Any]]:
        """Such nach E-Mails mit verschiedene Filterkriterien"""
        try:
            with sqlite3.connect(self.db_path) as conn:
                cursor = conn.cursor()
                
                # Baue die SQL-Abfrage
                where_clauses = []
                params = []
                
                if query:
                    where_clauses.append("(subject LIKE ? OR body LIKE ? OR from_address LIKE ?)")
                    search_param = f"%{query}%"
                    params.extend([search_param, search_param, search_param])
                
                if category:
                    where_clauses.append("category = ?")
                    params.append(category)
                
                if days:
                    date_cutoff = (datetime.now() - timedelta(days=days)).isoformat()
                    where_clauses.append("date >= ?")
                    params.append(date_cutoff)
                
                where_clause = " AND ".join(where_clauses) if where_clauses else "1=1"
                
                cursor.execute(f"""
                    SELECT * FROM emails 
                    WHERE {where_clause}
                    ORDER BY date DESC
                    LIMIT ?
                """, params + [limit])
                
                rows = cursor.fetchall()
                return [self._row_to_dict(row) for row in rows]
                
        except Exception as e:
            logger.error(f"Error searching emails: {e}")
            return []
    
    def get_emails_by_category(self, category: str, limit: int = 20) -> List[Dict[str, Any]]:
        """Holt E-Mails einer bestimmten Kategorie"""
        return self.search_emails(category=category, limit=limit)
    
    def get_high_priority_emails(self, min_priority: int = 7, limit: int = 10) -> List[Dict[str, Any]]:
        """Holt E-Mails mit hoher Priorität"""
        try:
            with sqlite3.connect(self.db_path) as conn:
                cursor = conn.cursor()
                cursor.execute('''
                    SELECT * FROM emails 
                    WHERE priority >= ?
                    ORDER BY priority DESC, date DESC
                    LIMIT ?
                ''', (min_priority, limit))
                
                rows = cursor.fetchall()
                return [self._row_to_dict(row) for row in rows]
                
        except Exception as e:
            logger.error(f"Error getting high priority emails: {e}")
            return []
    
    def get_unread_count(self) -> int:
        """Gibt die Anzahl ungelesener E-Mails zurück"""
        try:
            with sqlite3.connect(self.db_path) as conn:
                cursor = conn.cursor()
                cursor.execute("SELECT COUNT(*) FROM emails WHERE is_read = 0")
                return cursor.fetchone()[0]
        except Exception as e:
            logger.error(f"Error getting unread count: {e}")
            return 0
    
    def get_statistics(self, days: int = 30) -> Dict[str, Any]:
        """Holt Statistiken über das E-Mail-Postfach"""
        try:
            with sqlite3.connect(self.db_path) as conn:
                cursor = conn.cursor()
                
                # Gesamtanzahl
                cursor.execute("SELECT COUNT(*) FROM emails")
                total = cursor.fetchone()[0]
                
                # Ungelesen
                cursor.execute("SELECT COUNT(*) FROM emails WHERE is_read = 0")
                unread = cursor.fetchone()[0]
                
                # Nach Kategorie
                cursor.execute("SELECT category, COUNT(*) FROM emails GROUP BY category")
                categories = {row[0]: row[1] for row in cursor.fetchall()}
                
                # Nach Priorität
                cursor.execute("SELECT priority, COUNT(*) FROM emails GROUP BY priority")
                priorities = {row[0]: row[1] for row in cursor.fetchall()}
                
                # Nach Stimmung
                cursor.execute("SELECT sentiment, COUNT(*) FROM emails GROUP BY sentiment")
                sentiments = {row[0]: row[1] for row in cursor.fetchall()}
                
                return {
                    "total": total,
                    "unread": unread,
                    "categories": categories,
                    "priorities": priorities,
                    "sentiments": sentiments
                }
                
        except Exception as e:
            logger.error(f"Error getting statistics: {e}")
            return {}
    
    def mark_as_read(self, message_id: str) -> bool:
        """Markiert eine E-Mail als gelesen"""
        try:
            with sqlite3.connect(self.db_path) as conn:
                cursor = conn.cursor()
                cursor.execute("UPDATE emails SET is_read = 1 WHERE message_id = ?", (message_id,))
                conn.commit()
                return cursor.rowcount > 0
        except Exception as e:
            logger.error(f"Error marking email as read: {e}")
            return False
    
    def update_category(self, message_id: str, category: str) -> bool:
        """Updated die Kategorie einer E-Mail"""
        try:
            with sqlite3.connect(self.db_path) as conn:
                cursor = conn.cursor()
                cursor.execute("UPDATE emails SET category = ? WHERE message_id = ?", (category, message_id))
                conn.commit()
                return cursor.rowcount > 0
        except Exception as e:
            logger.error(f"Error updating category: {e}")
            return False
    
    def delete_email(self, message_id: str) -> bool:
        """Löscht eine E-Mail aus der Datenbank"""
        try:
            with sqlite3.connect(self.db_path) as conn:
                cursor = conn.cursor()
                cursor.execute("DELETE FROM emails WHERE message_id = ?", (message_id,))
                conn.commit()
                return cursor.rowcount > 0
        except Exception as e:
            logger.error(f"Error deleting email: {e}")
            return False
    
    def _row_to_dict(self, row: tuple) -> Dict[str, Any]:
        """Konvertiert eine Datenbankzeile zu einem Dictionary"""
        columns = [
            'id', 'message_id', 'subject', 'from_address', 'to_addresses', 'date', 
            'body', 'body_html', 'folder', 'is_read', 'is_flagged', 'attachments',
            'category', 'priority', 'sentiment', 'labels', 'processed_at', 'created_at'
        ]
        
        result = {}
        for i, column in enumerate(columns):
            value = row[i]
            
            # JSON-Felder parsen
            if column in ['to_addresses', 'attachments', 'labels']:
                if value:
                    try:
                        value = json.loads(value)
                    except:
                        value = []
            
            # Boolean-Felder
            elif column in ['is_read', 'is_flagged']:
                value = bool(value)
            
            result[column] = value
            
        return result
    
    def backup_database(self, backup_path: str = None) -> bool:
        """Erstellt ein Backup der Datenbank"""
        try:
            backup_path = backup_path or f"{self.db_path}.backup_{datetime.now().strftime('%Y%m%d_%H%M%S')}"
            
            import shutil
            shutil.copy2(self.db_path, backup_path)
            logger.info(f"Database backup created at {backup_path}")
            return True
            
        except Exception as e:
            logger.error(f"Error creating backup: {e}")
            return False
    
    def get_recent_emails(self, hours: int = 24, limit: int = 20) -> List[Dict[str, Any]]:
        """Holt kürzlich verarbeitete E-Mails"""
        try:
            with sqlite3.connect(self.db_path) as conn:
                cursor = conn.cursor()
                
                date_cutoff = (datetime.now() - timedelta(hours=hours)).isoformat()
                cursor.execute('''
                    SELECT * FROM emails 
                    WHERE processed_at >= ?
                    ORDER BY processed_at DESC
                    LIMIT ?
                ''', (date_cutoff, limit))
                
                rows = cursor.fetchall()
                return [self._row_to_dict(row) for row in rows]
                
        except Exception as e:
            logger.error(f"Error getting recent emails: {e}")
            return []
