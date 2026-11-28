"""
E-Mail Client Modul - Verbindung zu Hostinger IMAP
"""

import os
import imaplib
import ssl
from datetime import datetime, timedelta
from typing import List, Dict, Optional, Any, Tuple
from dataclasses import dataclass, field, asdict
from pathlib import Path
import logging
import email
from email.header import decode_header as email_decode_header
from email.utils import getaddresses, parsedate_tz, mktime_tz

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler('email_manager.log'),
        logging.StreamHandler()
    ]
)
logger = logging.getLogger(__name__)


@dataclass
class EmailConfig:
    """Configuration for email access"""
    email_address: str
    email_password: str
    imap_server: str = "imap.hostinger.com"
    imap_port: int = 993
    ssl_enabled: bool = True
    fetch_limit: int = 50
    fetch_days: int = 30


@dataclass
class EmailMessage:
    """Represents an email message"""
    message_id: str
    subject: str
    from_address: str
    to_addresses: List[str] = field(default_factory=list)
    date: datetime = field(default_factory=datetime.now)
    body: str = ""
    body_html: Optional[str] = None
    attachments: List[Dict[str, Any]] = field(default_factory=list)
    is_read: bool = False
    is_flagged: bool = False
    folder: str = "INBOX"
    cc: List[str] = field(default_factory=list)
    bcc: List[str] = field(default_factory=list)
    labels: List[str] = field(default_factory=list)
    category: Optional[str] = None  # Für Kategorisierung
    priority: int = 0  # 0-10, 10 = höchste Priorität
    sentiment: Optional[str] = None  # positiv/neutral/negativ

    def to_dict(self) -> Dict[str, Any]:
        return {
            **asdict(self),
            'date': self.date.isoformat() if self.date else None
        }


class HostingerEmailClient:
    """Secure IMAP client for Hostinger email"""
    
    def __init__(self, config: EmailConfig):
        self.config = config
        self.connection = None
        self._validate_config()
    
    def _validate_config(self):
        """Validate configuration"""
        required_fields = ['email_address', 'email_password', 'imap_server']
        for field_name in required_fields:
            if not getattr(self.config, field_name):
                raise ValueError(f"Missing required configuration: {field_name}")
    
    def _create_ssl_context(self) -> ssl.SSLContext:
        """Create secure SSL context"""
        context = ssl.create_default_context()
        context.verify_mode = ssl.CERT_REQUIRED
        context.check_hostname = True
        return context

    def _ensure_connection(self) -> bool:
        """Ensure we have an active connection"""
        if self.connection is None:
            return self.connect()
        try:
            if self.connection:
                self.connection.noop()
            return True
        except:
            self.connection = None
            return self.connect()
    
    def connect(self) -> bool:
        """Connect to IMAP server with rate limiting"""
        try:
            if self.config.ssl_enabled:
                context = self._create_ssl_context()
                self.connection = imaplib.IMAP4_SSL(
                    self.config.imap_server,
                    port=self.config.imap_port,
                    ssl_context=context,
                    timeout=30
                )
            else:
                self.connection = imaplib.IMAP4(
                    self.config.imap_server,
                    port=self.config.imap_port,
                    timeout=30
                )
            
            if self.connection:
                self.connection.login(
                    self.config.email_address,
                    self.config.email_password
                )
                logger.info(f"Successfully connected to {self.config.imap_server}")
                return True
            return False
            
        except imaplib.IMAP4.error as e:
            logger.error(f"IMAP login failed: {e}")
            return False
        except Exception as e:
            logger.error(f"Connection error: {e}")
            return False
    
    def disconnect(self):
        """Close connection"""
        if self.connection:
            try:
                self.connection.close()
                self.connection.logout()
                logger.info("Disconnected from IMAP server")
            except Exception as e:
                logger.error(f"Error disconnecting: {e}")
        self.connection = None
    
    def list_folders(self) -> List[str]:
        """List all available folders"""
        if not self._ensure_connection():
            return []
        
        try:
            status, folders = self.connection.list()
            if status == 'OK':
                return [
                    folder.decode('utf-8').split(' "')[-1].rstrip('"') 
                    for folder in folders if folder
                ]
            return []
        except Exception as e:
            logger.error(f"Error listing folders: {e}")
            return []
    
    def search_emails(
        self,
        folder: str = "INBOX",
        criteria: str = "ALL",
        limit: Optional[int] = None
    ) -> List[str]:
        """Search for emails in a folder"""
        if not self._ensure_connection():
            return []
        
        try:
            # Select folder
            status, messages = self.connection.select(folder)
            if status != 'OK':
                logger.error(f"Failed to select folder {folder}")
                return []
            
            # Search with criteria
            status, message_ids = self.connection.search(None, criteria)
            if status != 'OK':
                return []
            
            # Process message IDs
            if isinstance(message_ids, tuple) and len(message_ids) > 0:
                id_bytes = message_ids[0]
                if isinstance(id_bytes, bytes):
                    message_ids_list = id_bytes.decode('utf-8').split()
                else:
                    message_ids_list = str(id_bytes).split()
            else:
                message_ids_list = []
            
            # Apply limit
            limit = limit or self.config.fetch_limit
            return message_ids_list[:limit]
            
        except Exception as e:
            logger.error(f"Error searching emails: {e}")
            return []
    
    def get_email(self, message_id: str, folder: str = "INBOX") -> Optional[EmailMessage]:
        """Fetch a single email"""
        if not self._ensure_connection():
            return None
        
        try:
            # Fetch email data
            status, data = self.connection.fetch(message_id, '(RFC822)')
            if status != 'OK':
                return None
            
            # Parse email
            raw_email = data[0][1]
            if isinstance(raw_email, bytes):
                email_message = email.message_from_bytes(raw_email)
            else:
                return None
            
            # Parse and return
            return self._parse_email(email_message, message_id, folder)
            
        except Exception as e:
            logger.error(f"Error fetching email {message_id}: {e}")
            return None
    
    def get_emails_by_ids(self, message_ids: List[str], folder: str = "INBOX") -> List[EmailMessage]:
        """Fetch multiple emails by their IDs"""
        emails = []
        for msg_id in message_ids:
            email_msg = self.get_email(msg_id, folder)
            if email_msg:
                emails.append(email_msg)
        return emails
    
    def get_recent_emails(
        self,
        days: int = 7,
        folder: str = "INBOX",
        limit: Optional[int] = None
    ) -> List[EmailMessage]:
        """Get recent emails from the last N days"""
        since_date = (datetime.now() - timedelta(days=days)).strftime('%d-%b-%Y')
        search_criteria = f'(SINCE "{since_date}")'
        
        message_ids = self.search_emails(folder, search_criteria, limit)
        return self.get_emails_by_ids(message_ids, folder)
    
    def get_unread_emails(
        self,
        folder: str = "INBOX",
        limit: Optional[int] = None
    ) -> List[EmailMessage]:
        """Get unread emails"""
        message_ids = self.search_emails(folder, 'UNSEEN', limit)
        emails = self.get_emails_by_ids(message_ids, folder)
        
        for email_msg in emails:
            email_msg.is_read = False
        
        return emails
    
    def mark_as_read(self, message_id: str, folder: str = "INBOX") -> bool:
        """Mark an email as read"""
        if not self._ensure_connection():
            return False
        
        try:
            self.connection.store(message_id, '+FLAGS', '\Seen')
            return True
        except Exception as e:
            logger.error(f"Error marking email as read: {e}")
            return False
    
    def mark_as_flagged(self, message_id: str, folder: str = "INBOX") -> bool:
        """Mark an email as flagged"""
        if not self._ensure_connection():
            return False
        
        try:
            self.connection.store(message_id, '+FLAGS', '\Flagged')
            return True
        except Exception as e:
            logger.error(f"Error marking email as flagged: {e}")
            return False
    
    def delete_email(self, message_id: str, folder: str = "INBOX") -> bool:
        """Delete an email"""
        if not self._ensure_connection():
            return False
        
        try:
            self.connection.store(message_id, '+FLAGS', '\Deleted')
            self.connection.expunge()
            return True
        except Exception as e:
            logger.error(f"Error deleting email: {e}")
            return False
    
    def move_to_folder(self, message_id: str, source_folder: str, target_folder: str) -> bool:
        """Move email to another folder"""
        if not self._ensure_connection():
            return False
        
        try:
            # Copy to target folder
            status = self.connection.copy(message_id, target_folder)
            if status == 'OK':
                # Mark for deletion in source folder
                self.connection.store(message_id, '+FLAGS', '\Deleted')
                self.connection.expunge()
                return True
            return False
        except Exception as e:
            logger.error(f"Error moving email: {e}")
            return False
    
    def _parse_email(self, email_message: email.message.Message, message_id: str, folder: str) -> EmailMessage:
        """Parse email message into EmailMessage object"""
        subject = self._decode_header(email_message.get('Subject', ''))
        from_header = email_message.get('From', '')
        from_address = self._decode_header(from_header) if from_header else ''
        
        to_addresses = self._parse_address_list(email_message.get('To', ''))
        cc_addresses = self._parse_address_list(email_message.get('Cc', ''))
        bcc_addresses = self._parse_address_list(email_message.get('Bcc', ''))
        
        # Parse date
        date_str = email_message.get('Date', '')
        try:
            date = self._parse_email_date(date_str)
        except:
            date = datetime.now()
        
        # Get body
        body, body_html, attachments = self._extract_content(email_message)
        
        return EmailMessage(
            message_id=message_id,
            subject=subject,
            from_address=from_address,
            to_addresses=to_addresses,
            date=date,
            body=body,
            body_html=body_html,
            attachments=attachments,
            is_read=False,
            is_flagged=False,
            folder=folder,
            cc=cc_addresses,
            bcc=bcc_addresses
        )
    
    def _decode_header(self, header: str) -> str:
        """Decode email header"""
        if not header:
            return ''
        
        try:
            decoded_parts = []
            for part in email_decode_header(header):
                if isinstance(part[0], bytes):
                    decoded_parts.append(part[0].decode(part[1] or 'utf-8', errors='ignore'))
                elif isinstance(part[0], str):
                    decoded_parts.append(part[0])
            return ''.join(decoded_parts)
        except:
            return header
    
    def _parse_address_list(self, address_list: str) -> List[str]:
        """Parse address list into individual addresses"""
        if not address_list:
            return []
        
        try:
            parsed = getaddresses([address_list])
            return [addr[1] for addr in parsed]
        except:
            return []
    
    def _parse_email_date(self, date_str: str) -> datetime:
        """Parse email date string"""
        if not date_str:
            return datetime.now()
        
        try:
            # Try parsing with email.utils
            date_tuple = parsedate_tz(date_str)
            if date_tuple:
                return datetime.fromtimestamp(mktime_tz(date_tuple))
        except:
            pass
        
        # Fallback: try common formats
        formats = [
            '%a, %d %b %Y %H:%M:%S %z',
            '%d %b %Y %H:%M:%S %z',
            '%a, %d %b %Y %H:%M:%S',
            '%d %b %Y %H:%M:%S',
        ]
        
        for fmt in formats:
            try:
                return datetime.strptime(date_str, fmt)
            except:
                continue
        
        return datetime.now()
    
    def _extract_content(self, email_message: email.message.Message) -> Tuple[str, Optional[str], List[Dict[str, Any]]]:
        """Extract content from email message"""
        body: str = ''
        body_html: Optional[str] = None
        attachments: List[Dict[str, Any]] = []
        
        if email_message.is_multipart():
            for part in email_message.walk():
                content_type = part.get_content_type() or ''
                content_disposition = str(part.get("Content-Disposition", ""))
                
                # Skip multipart parts
                if part.is_multipart():
                    continue
                
                # Handle attachments
                if 'attachment' in content_disposition.lower() or \
                   'filename' in content_disposition.lower():
                    filename = part.get_filename()
                    if filename:
                        file_data = part.get_payload(decode=True)
                        attachments.append({
                            'filename': filename,
                            'size': len(file_data) if file_data else 0,
                            'content_type': content_type
                        })
                
                # Handle text/plain
                elif content_type == 'text/plain':
                    payload = part.get_payload(decode=True)
                    charset = part.get_content_charset() or 'utf-8'
                    if payload:
                        try:
                            body += payload.decode(charset, errors='ignore')
                        except:
                            body += str(payload, 'utf-8', errors='ignore')
                
                # Handle text/html
                elif content_type == 'text/html':
                    payload = part.get_payload(decode=True)
                    charset = part.get_content_charset() or 'utf-8'
                    if payload:
                        try:
                            body_html = payload.decode(charset, errors='ignore')
                        except:
                            body_html = str(payload, 'utf-8', errors='ignore')
        else:
            # Simple email
            content_type = email_message.get_content_type() or ''
            payload = email_message.get_payload(decode=True)
            charset = email_message.get_content_charset() or 'utf-8'
            
            if content_type == 'text/html' and payload:
                try:
                    body_html = payload.decode(charset, errors='ignore')
                except:
                    body_html = str(payload, 'utf-8', errors='ignore')
            elif payload:
                try:
                    body = payload.decode(charset, errors='ignore')
                except:
                    body = str(payload, 'utf-8', errors='ignore')
        
        # Clean up body
        body = body.strip()
        
        return body, body_html, attachments


def load_config_from_env() -> EmailConfig:
    """Load configuration from environment variables"""
    config_path = Path('.env')
    
    # Try .env file first
    if config_path.exists():
        env_vars = {}
        with open(config_path, 'r') as f:
            for line in f:
                line = line.strip()
                if line and not line.startswith('#') and '=' in line:
                    key, value = line.split('=', 1)
                    env_vars[key.strip()] = value.strip()
        
        return EmailConfig(
            email_address=env_vars.get('EMAIL_ADDRESS', ''),
            email_password=env_vars.get('EMAIL_PASSWORD', ''),
            imap_server=env_vars.get('IMAP_SERVER', 'imap.hostinger.com'),
            imap_port=int(env_vars.get('IMAP_PORT', 993)),
            ssl_enabled=env_vars.get('SSL_ENABLED', 'true').lower() == 'true',
            fetch_limit=int(env_vars.get('EMAIL_FETCH_LIMIT', 50)),
            fetch_days=int(env_vars.get('EMAIL_FETCH_DAYS', 30))
        )
    
    # Fallback to environment variables
    return EmailConfig(
        email_address=os.getenv('EMAIL_ADDRESS', ''),
        email_password=os.getenv('EMAIL_PASSWORD', ''),
        imap_server=os.getenv('IMAP_SERVER', 'imap.hostinger.com'),
        imap_port=int(os.getenv('IMAP_PORT', 993)),
        ssl_enabled=os.getenv('SSL_ENABLED', 'true').lower() == 'true',
        fetch_limit=int(os.getenv('EMAIL_FETCH_LIMIT', 50)),
        fetch_days=int(os.getenv('EMAIL_FETCH_DAYS', 30))
    )
