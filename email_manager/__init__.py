"""
OpenCode Email Manager - Autonomes E-Mail-Management für pioneers.ai

Dieses Paket ermöglicht deinen OpenCode-Agenten:
- Passives Monitoring deines E-Mail-Postfachs
- Automatische Kategorisierung von E-Mails
- Aktives Management (Antworten, Weiterleitungen, Löschung)
- Integration in dein ECC-Ökosystem
"""

from email_manager.client import HostingerEmailClient, EmailConfig, EmailMessage
from email_manager.categorizer import EmailCategorizer, EmailCategory
from email_manager.monitor import EmailMonitor
from email_manager.actions import EmailActions, ActionRule
from email_manager.database import EmailDatabase

# Hauptkomponenten
__all__ = [
    'HostingerEmailClient',
    'EmailConfig', 
    'EmailMessage',
    'EmailCategorizer',
    'EmailCategory',
    'EmailMonitor',
    'EmailActions',
    'ActionRule',
    'EmailDatabase',
    'get_email_manager',
]


class OpenCodeEmailManager:
    """
    Hauptklasse für autonomes E-Mail-Management
    """
    
    def __init__(self, config: EmailConfig = None):
        from email_manager.client import load_config_from_env
        self.config = config or load_config_from_env()
        self.client = HostingerEmailClient(self.config)
        self.categorizer = EmailCategorizer()
        self.db = EmailDatabase('email_manager.db')
        self.actions = EmailActions(self.client, self.db)
        self.monitor = EmailMonitor(self.client, self.categorizer, self.db)
    
    def start_monitoring(self, interval_minutes: int = 5):
        """Starte das passive Monitoring"""
        self.monitor.start(interval_minutes)
    
    def stop_monitoring(self):
        """Stoppe das Monitoring"""
        self.monitor.stop()
    
    def process_new_emails(self):
        """Verarbeite neue E-Mails"""
        emails = self.monitor.fetch_and_categorize()
        self.actions.apply_rules(emails)
        return emails
    
    def get_statistics(self):
        """Hole Statistiken über das Postfach"""
        return self.monitor.get_statistics()
    
    def search_emails(self, query: str = None, category: str = None, days: int = 30):
        """Suche E-Mails nach Kriterien"""
        return self.db.search_emails(query, category, days)


def get_email_manager(config: EmailConfig = None) -> OpenCodeEmailManager:
    """
    Factory-Funktion für den EmailManager
    """
    return OpenCodeEmailManager(config)


# Convenience-Funktionen für direkte Nutzung
def get_unread_count() -> int:
    """Anzahl ungelesener E-Mails"""
    manager = get_email_manager()
    return manager.monitor.get_unread_count()


def get_recent_emails(days: int = 7, limit: int = 20) -> list:
    """Letzte E-Mails abrufen"""
    manager = get_email_manager()
    return manager.monitor.get_recent_emails(days, limit)


def process_inbox() -> dict:
    """Postfach verarbeiten und Statistiken zurückgeben"""
    manager = get_email_manager()
    emails = manager.process_new_emails()
    stats = manager.get_statistics()
    return {
        'processed_emails': len(emails),
        'statistics': stats
    }
