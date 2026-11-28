"""
E-Mail Actions - Aktive Management-Funktionen
"""

import re
from datetime import datetime, timedelta
from typing import List, Dict, Optional, Any, Callable
from dataclasses import dataclass, field
import logging

from email_manager.client import HostingerEmailClient, EmailMessage
from email_manager.database import EmailDatabase
from email_manager.categorizer import EmailCategorizer

logger = logging.getLogger(__name__)


@dataclass
class ActionRule:
    """Definiert eine Aktionsregel"""
    name: str
    description: str
    conditions: Dict[str, Any] = field(default_factory=dict)
    actions: List[Dict[str, Any]] = field(default_factory=list)
    priority: int = 0
    enabled: bool = True
    
    def matches(self, email: EmailMessage, category_result: Dict[str, Any]) -> bool:
        """Prüft ob die Regel auf die E-Mail passt"""
        if not self.enabled:
            return False
        
        # Prüfe Kategorie
        if 'category' in self.conditions:
            email_category = category_result.get('category')
            if email_category not in self.conditions['category']:
                return False
        
        # Prüfe Priorität
        if 'min_priority' in self.conditions:
            email_priority = category_result.get('priority', 0)
            if email_priority < self.conditions['min_priority']:
                return False
        
        # Prüfe Stimmung
        if 'sentiment' in self.conditions:
            email_sentiment = category_result.get('sentiment')
            if email_sentiment not in self.conditions['sentiment']:
                return False
        
        # Prüfe Absender
        if 'sender_domains' in self.conditions:
            sender_domain = email.from_address.split('@')[-1] if '@' in email.from_address else ''
            if sender_domain.lower() not in [d.lower() for d in self.conditions['sender_domains']]:
                return False
        
        # Prüfe Betreff-Patterns
        if 'subject_patterns' in self.conditions:
            subject = email.subject or ""
            matched = False
            for pattern in self.conditions['subject_patterns']:
                if re.search(pattern, subject, re.IGNORECASE):
                    matched = True
                    break
            if not matched:
                return False
        
        # Prüfe Schlüsselwörter im Körper
        if 'body_keywords' in self.conditions:
            body = email.body or ""
            matched = False
            for keyword in self.conditions['body_keywords']:
                if keyword.lower() in body.lower():
                    matched = True
                    break
            if not matched:
                return False
        
        return True


# Vordefinierte Regeln
DEFAULT_RULES = [
    ActionRule(
        name="auto_archive_newsletter",
        description="Newsletter automatisch archivieren",
        conditions={
            'category': ['newsletter'],
            'min_priority': 0,
            'max_priority': 3
        },
        actions=[
            {'type': 'archive'},
            {'type': 'mark_as_read'}
        ],
        priority=1,
        enabled=True
    ),
    ActionRule(
        name="flag_high_priority",
        description="Hohe Priorität E-Mails markieren",
        conditions={
            'min_priority': 8
        },
        actions=[
            {'type': 'mark_as_flagged'}
        ],
        priority=2,
        enabled=True
    ),
    ActionRule(
        name="urgent_notification",
        description="Dringende E-Mails benachrichtigen",
        conditions={
            'category': ['urgent'],
            'min_priority': 7
        },
        actions=[
            {'type': 'notify', 'method': 'log'},
            {'type': 'mark_as_flagged'}
        ],
        priority=3,
        enabled=True
    ),
    ActionRule(
        name="finance_archive",
        description="Finanz-E-Mails archivieren (nach 30 Tagen)",
        conditions={
            'category': ['finance']
        },
        actions=[
            {'type': 'move_to_folder', 'folder': 'Finanzen'}
        ],
        priority=4,
        enabled=True
    ),
    ActionRule(
        name="work_important_flag",
        description="Wichtige Arbeits-E-Mails markieren",
        conditions={
            'category': ['work'],
            'min_priority': 6
        },
        actions=[
            {'type': 'mark_as_flagged'},
            {'type': 'notify', 'method': 'log'}
        ],
        priority=5,
        enabled=True
    )
]


class EmailActions:
    """
    Führt Aktionen auf E-Mails aus
    """
    
    def __init__(self, client: HostingerEmailClient, database: EmailDatabase):
        self.client = client
        self.db = database
        self.rules: List[ActionRule] = DEFAULT_RULES.copy()
        self._notification_callbacks: Dict[str, List[Callable]] = {}
    
    def add_rule(self, rule: ActionRule) -> bool:
        """Fügt eine neue Regel hinzu"""
        self.rules.append(rule)
        self.rules.sort(key=lambda r: r.priority, reverse=True)
        return True
    
    def remove_rule(self, name: str) -> bool:
        """Entfernt eine Regel"""
        self.rules = [r for r in self.rules if r.name != name]
        return True
    
    def enable_rule(self, name: str, enabled: bool = True) -> bool:
        """Aktiviert/Deaktiviert eine Regel"""
        for rule in self.rules:
            if rule.name == name:
                rule.enabled = enabled
                return True
        return False
    
    def register_notification_callback(self, method: str, callback: Callable) -> None:
        """Registriert einen Notification-Callback"""
        if method not in self._notification_callbacks:
            self._notification_callbacks[method] = []
        self._notification_callbacks[method].append(callback)
    
    def apply_rules(self, emails: List[EmailMessage]) -> Dict[str, Any]:
        """Wendet alle Regeln auf eine Liste von E-Mails an"""
        from email_manager.categorizer import get_categorizer
        
        categorizer = get_categorizer()
        results = {
            'total_emails': len(emails),
            'actions_taken': 0,
            'emails_processed': []
        }
        
        for email in emails:
            # Kategorisiere E-Mail
            category_result = categorizer.full_analysis(email)
            email.category = category_result.get('category')
            email.priority = category_result.get('priority', 0)
            email.sentiment = category_result.get('sentiment')
            
            # Prüfe alle Regeln
            actions_taken = []
            for rule in self.rules:
                if rule.matches(email, category_result):
                    actions = self._execute_actions(email, rule.actions)
                    actions_taken.extend(actions)
            
            # Speichere in Datenbank
            self.db.save_email(email)
            
            results['actions_taken'] += len(actions_taken)
            results['emails_processed'].append({
                'message_id': email.message_id,
                'subject': email.subject,
                'category': email.category,
                'priority': email.priority,
                'actions': actions_taken
            })
        
        return results
    
    def apply_rules_to_email(self, email: EmailMessage) -> List[Dict[str, Any]]:
        """Wendet Regeln auf eine einzelne E-Mail an"""
        from email_manager.categorizer import get_categorizer
        
        categorizer = get_categorizer()
        category_result = categorizer.full_analysis(email)
        
        actions_taken = []
        for rule in self.rules:
            if rule.matches(email, category_result):
                actions = self._execute_actions(email, rule.actions)
                actions_taken.extend(actions)
        
        return actions_taken
    
    def _execute_actions(self, email: EmailMessage, actions: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
        """Führt eine Liste von Aktionen aus"""
        executed_actions = []
        
        if not self.client._ensure_connection():
            logger.error("Cannot execute actions: not connected to server")
            return executed_actions
        
        for action in actions:
            try:
                action_type = action.get('type')
                result = {}
                
                if action_type == 'mark_as_read':
                    success = self.client.mark_as_read(email.message_id)
                    result = {'action': 'mark_as_read', 'success': success}
                    if success:
                        self.db.mark_as_read(email.message_id)
                
                elif action_type == 'mark_as_flagged':
                    success = self.client.mark_as_flagged(email.message_id)
                    result = {'action': 'mark_as_flagged', 'success': success}
                
                elif action_type == 'archive':
                    success = self.client.move_to_folder(
                        email.message_id, 
                        email.folder, 
                        'Archive'
                    )
                    result = {'action': 'archive', 'success': success}
                
                elif action_type == 'move_to_folder':
                    target_folder = action.get('folder', 'INBOX')
                    success = self.client.move_to_folder(
                        email.message_id,
                        email.folder,
                        target_folder
                    )
                    result = {'action': 'move_to_folder', 'folder': target_folder, 'success': success}
                
                elif action_type == 'delete':
                    success = self.client.delete_email(email.message_id)
                    result = {'action': 'delete', 'success': success}
                    if success:
                        self.db.delete_email(email.message_id)
                
                elif action_type == 'notify':
                    method = action.get('method', 'log')
                    result = {'action': 'notify', 'method': method}
                    self._send_notification(email, method)
                
                elif action_type == 'update_category':
                    category = action.get('category')
                    if category:
                        self.db.update_category(email.message_id, category)
                        result = {'action': 'update_category', 'category': category, 'success': True}
                
                else:
                    logger.warning(f"Unknown action type: {action_type}")
                    continue
                
                executed_actions.append({**result, 'email_id': email.message_id})
                logger.info(f"Executed action: {action_type} on {email.subject}")
                
            except Exception as e:
                logger.error(f"Error executing action {action}: {e}")
        
        return executed_actions
    
    def _send_notification(self, email: EmailMessage, method: str) -> bool:
        """Sendet eine Benachrichtigung"""
        try:
            message = f"New high-priority email: {email.subject} from {email.from_address}"
            
            if method == 'log':
                logger.info(f"NOTIFICATION: {message}")
            elif method in self._notification_callbacks:
                for callback in self._notification_callbacks[method]:
                    try:
                        callback(email, message)
                    except Exception as e:
                        logger.error(f"Error in notification callback: {e}")
            else:
                logger.warning(f"Unknown notification method: {method}")
            
            return True
            
        except Exception as e:
            logger.error(f"Error sending notification: {e}")
            return False
    
    def auto_reply(
        self,
        email: EmailMessage,
        subject_prefix: str = "Re: ",
        message_template: str = "Danke für Ihre E-Mail. Ich werde mich baldmöglichst bei Ihnen melden.",
        only_to_known_contacts: bool = True
    ) -> bool:
        """
        Sendet eine automatische Antwort
        (Hinweis: Dies erfordert SMTP-Funktionalität, die noch implementiert werden muss)
        """
        logger.info(f"Auto-reply triggered for: {email.subject}")
        
        # TODO: SMTP-Client integrieren für Auto-Reply
        # aktuell nur Logging
        logger.info(f"Would send auto-reply to: {email.from_address}")
        logger.info(f"Subject: {subject_prefix}{email.subject}")
        logger.info(f"Message: {message_template}")
        
        return True
    
    def forward_email(
        self,
        email: EmailMessage,
        to_address: str,
        subject_prefix: str = "FW: "
    ) -> bool:
        """
        Leitet eine E-Mail weiter
        (Hinweis: SMTP-Funktionalität erforderlich)
        """
        logger.info(f"Forward triggered: {email.subject} -> {to_address}")
        
        # TODO: SMTP-Client für Weiterleitung
        return True
    
    def cleanup_old_emails(self, days: int = 30, categories: List[str] = None) -> Dict[str, Any]:
        """Bereinigt alte E-Mails aus bestimmten Kategorien"""
        results = {'deleted': 0, 'archived': 0, 'errors': 0}
        
        # Hole alte E-Mails
        cutoff_date = (datetime.now() - timedelta(days=days)).isoformat()
        old_emails = self.db.search_emails(days=days * 2, limit=100)
        
        for email in old_emails:
            try:
                if categories and email.get('category') not in categories:
                    continue
                
                # Für Newsletter: löschen
                if email.get('category') == 'newsletter':
                    if self.client.delete_email(email.get('message_id')):
                        self.db.delete_email(email.get('message_id'))
                        results['deleted'] += 1
                
                # Für andere: archivieren
                elif self.client.move_to_folder(
                    email.get('message_id'), 
                    email.get('folder', 'INBOX'),
                    'Archive'
                ):
                    results['archived'] += 1
                    
            except Exception as e:
                results['errors'] += 1
                logger.error(f"Error cleaning up email {email.get('message_id')}: {e}")
        
        return results
    
    def get_statistics(self) -> Dict[str, Any]:
        """Gibt Statistiken über durchgeführte Aktionen zurück"""
        return {
            'total_rules': len(self.rules),
            'enabled_rules': len([r for r in self.rules if r.enabled]),
            'available_actions': ['mark_as_read', 'mark_as_flagged', 'archive', 'move_to_folder', 'delete', 'notify']
        }
    
    def list_rules(self) -> List[Dict[str, Any]]:
        """Listet alle Regeln auf"""
        return [
            {
                'name': rule.name,
                'description': rule.description,
                'priority': rule.priority,
                'enabled': rule.enabled,
                'conditions': rule.conditions,
                'actions': rule.actions
            }
            for rule in self.rules
        ]
