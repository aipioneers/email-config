"""
E-Mail Monitor - Passive Überwachung und Verarbeitung
"""

import threading
import time
from datetime import datetime, timedelta
from typing import List, Dict, Optional, Any, Callable
import logging

from email_manager.client import HostingerEmailClient, EmailMessage, EmailConfig, load_config_from_env
from email_manager.categorizer import EmailCategorizer, get_categorizer
from email_manager.database import EmailDatabase

logger = logging.getLogger(__name__)


class EmailMonitor:
    """
    Überwacht das E-Mail-Postfach und verarbeitet neue E-Mails
    """
    
    def __init__(
        self, 
        client: HostingerEmailClient,
        categorizer: Optional[EmailCategorizer] = None,
        database: Optional[EmailDatabase] = None
    ):
        self.client = client
        self.categorizer = categorizer or get_categorizer()
        self.db = database or EmailDatabase()
        
        self._running = False
        self._monitor_thread: Optional[threading.Thread] = None
        self._last_check: Optional[datetime] = None
        self._callbacks: List[Callable] = []
    
    def start(self, interval_minutes: int = 5) -> bool:
        """Startet den Monitoring-Thread"""
        if self._running:
            logger.warning("Monitor is already running")
            return False
        
        self._running = True
        self._last_check = datetime.now()
        
        self._monitor_thread = threading.Thread(
            target=self._monitor_loop,
            args=(interval_minutes,),
            daemon=True
        )
        self._monitor_thread.start()
        
        logger.info(f"Email monitor started with {interval_minutes} minute interval")
        return True
    
    def stop(self) -> bool:
        """Stoppt den Monitoring-Thread"""
        self._running = False
        if self._monitor_thread:
            self._monitor_thread.join(timeout=5)
            self._monitor_thread = None
        
        logger.info("Email monitor stopped")
        return True
    
    def is_running(self) -> bool:
        """Gibt zurück ob der Monitor läuft"""
        return self._running
    
    def register_callback(self, callback: Callable) -> None:
        """Registriert einen Callback für neue E-Mails"""
        self._callbacks.append(callback)
    
    def _monitor_loop(self, interval_minutes: int) -> None:
        """Haupt-Monitoring-Schleife"""
        while self._running:
            try:
                logger.info("Checking for new emails...")
                
                # E-Mails abrufen und verarbeiten
                new_emails = self.fetch_and_categorize()
                
                # Callbacks ausführen
                for callback in self._callbacks:
                    try:
                        callback(new_emails)
                    except Exception as e:
                        logger.error(f"Error in callback: {e}")
                
                self._last_check = datetime.now()
                
                # Warten bis zum nächsten Durchlauf
                for _ in range(interval_minutes * 60 // 5):  # Alle 5 Sekunden prüfen
                    if not self._running:
                        break
                    time.sleep(5)
                    
            except Exception as e:
                logger.error(f"Error in monitor loop: {e}")
                time.sleep(60)  # Warte 1 Minute bei Fehlern
    
    def fetch_and_categorize(self, days: int = 3) -> List[EmailMessage]:
        """
        Ruft neue E-Mails ab und kategorisiert sie
        """
        try:
            if not self.client.connect():
                logger.error("Failed to connect to email server")
                return []
            
            # Hole E-Mails der letzten Tage
            emails = self.client.get_recent_emails(days=days, limit=100)
            
            # Kategorisiere jede E-Mail
            processed_emails = []
            for email in emails:
                try:
                    # Vollständige Analyse
                    analysis = self.categorizer.full_analysis(email)
                    
                    # Aktualisiere E-Mail mit Analyseergebnissen
                    email.category = analysis.get("category")
                    email.priority = analysis.get("priority", 0)
                    email.sentiment = analysis.get("sentiment")
                    
                    # Speichere in Datenbank
                    self.db.save_email(email)
                    
                    processed_emails.append(email)
                    logger.info(f"Processed email: {email.subject} -> {email.category}")
                    
                except Exception as e:
                    logger.error(f"Error processing email {email.message_id}: {e}")
            
            self.client.disconnect()
            return processed_emails
            
        except Exception as e:
            logger.error(f"Error fetching and categorizing emails: {e}")
            return []
    
    def get_recent_emails(self, days: int = 7, limit: int = 20) -> List[Dict[str, Any]]:
        """Holt kürzlich verarbeitete E-Mails aus der Datenbank"""
        return self.db.get_recent_emails(hours=days * 24, limit=limit)
    
    def get_unread_count(self) -> int:
        """Gibt die Anzahl ungelesener E-Mails zurück"""
        return self.db.get_unread_count()
    
    def get_statistics(self, days: int = 30) -> Dict[str, Any]:
        """Holt Statistiken über das Postfach"""
        return self.db.get_statistics(days)
    
    def get_emails_by_category(self, category: str, limit: int = 20) -> List[Dict[str, Any]]:
        """Holt E-Mails einer bestimmten Kategorie"""
        return self.db.get_emails_by_category(category, limit)
    
    def get_high_priority_emails(self, min_priority: int = 7, limit: int = 10) -> List[Dict[str, Any]]:
        """Holt E-Mails mit hoher Priorität"""
        return self.db.get_high_priority_emails(min_priority, limit)
    
    def get_filtered_emails(
        self,
        category: Optional[str] = None,
        priority: Optional[int] = None,
        sentiment: Optional[str] = None,
        is_unread: bool = False,
        limit: int = 20
    ) -> List[Dict[str, Any]]:
        """Holt gefilterte E-Mails"""
        emails = []
        
        # Hole aus Datenbank
        query_emails = self.db.search_emails(days=30, limit=limit * 2)
        
        for email in query_emails:
            match = True
            
            if category and email.get('category') != category:
                match = False
            
            if priority is not None and email.get('priority', 0) < priority:
                match = False
            
            if sentiment and email.get('sentiment') != sentiment:
                match = False
            
            if is_unread and email.get('is_read', False):
                match = False
            
            if match:
                emails.append(email)
                if len(emails) >= limit:
                    break
        
        return emails
    
    def force_check(self) -> List[EmailMessage]:
        """Erzwingt eine sofortige Überprüfung"""
        return self.fetch_and_categorize()
    
    def get_last_check_time(self) -> Optional[datetime]:
        """Gibt zurück wann die letzte Überprüfung war"""
        return self._last_check


class SingleCheckMonitor:
    """
    Einfache Version für einmalige Überprüfungen (ohne Thread)
    """
    
    def __init__(self, config: EmailConfig = None):
        self.config = config or load_config_from_env()
        self.client = HostingerEmailClient(self.config)
        self.categorizer = get_categorizer()
        self.db = EmailDatabase()
    
    def check_once(self, days: int = 3) -> List[EmailMessage]:
        """Führt eine einmalige Überprüfung durch"""
        monitor = EmailMonitor(self.client, self.categorizer, self.db)
        return monitor.fetch_and_categorize(days)
    
    def close(self):
        """Schließt die Verbindung"""
        self.client.disconnect()


def get_monitor(config: EmailConfig = None) -> EmailMonitor:
    """Erstellt einen neuen EmailMonitor"""
    config = config or load_config_from_env()
    client = HostingerEmailClient(config)
    return EmailMonitor(client)
