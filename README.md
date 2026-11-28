# Hostinger Email Client für OpenCode

Sichere IMAP-Integration für deine `tobias.oberrauch@pioneers.ai` E-Mail Adresse.

## 🚨 SICHERHEITSWARNUNG

**Ändere SOFORT dein Hostinger Passwort unter https://mail.hostinger.com/auth/login**, da es im Chat preisgegeben wurde!

## 📋 Setup Anleitung

### 1. Konfiguration erstellen

```bash
cd /Users/tobiasoberrauch/Repositories/aipioneers/email_config

# Kopiere die Beispiel-Konfiguration
cp .env.example .env

# Bearbeite die .env Datei mit deinem neuen, sicheren Passwort
nano .env
```

### 2. .env Datei bearbeiten

```env
# Hostinger IMAP Configuration
EMAIL_ADDRESS=tobias.oberrauch@pioneers.ai
EMAIL_PASSWORD=dein_neues_sicheres_passwort
IMAP_SERVER=imap.hostinger.com
IMAP_PORT=993
SMTP_SERVER=smtp.hostinger.com
SMTP_PORT=465

# Security Settings
EMAIL_FETCH_LIMIT=50
EMAIL_FETCH_DAYS=30
SSL_ENABLED=true
```

### 3. Testen

```bash
# Teste die Verbindung
python hostinger_email_client.py

# Oder importiere in Python
python -c "
from hostinger_email_client import *
config = load_config_from_env()
client = HostingerEmailClient(config)
if client.connect():
    emails = client.get_unread_emails(limit=5)
    for email in emails:
        print(f'{email.subject} from {email.from_address}')
    client.disconnect()
"
```

## 📧 verfügbare Methoden

### email_client.py Hauptklasse

```python
from hostinger_email_client import HostingerEmailClient, load_config_from_env

config = load_config_from_env()
client = HostingerEmailClient(config)

# Verbindung
client.connect()
client.disconnect()

# E-Mails abrufen
client.list_folders()  # Alle Ordner auflisten
client.get_recent_emails(days=7, limit=20)  # E-Mails der letzten 7 Tage
client.get_unread_emails(limit=10)  # Ungelesene E-Mails
client.search_emails(folder="INBOX", criteria="UNSEEN")  # Suche mit Kriterien
client.get_email(message_id)  # Spezifische E-Mail abrufen

# E-Mails verwalten
client.mark_as_read(message_id)  # Als gelesen markieren
client.mark_as_flagged(message_id)  # Als wichtig markieren
client.delete_email(message_id)  # Löschen
client.move_to_folder(message_id, "INBOX", "Archive")  # Verschieben
```

### Convenience Funktionen

```python
from hostinger_email_client import get_emails_since_days, get_unread_count

# E-Mails der letzten Tage
emails = get_emails_since_days(days=3, limit=10)

# Anzahl ungelesener E-Mails
unread_count = get_unread_count()
```

## 🔧 Hostinger IMAP/SMTP Settings

| Setting | Value |
|---------|-------|
| **IMAP Server** | `imap.hostinger.com` |
| **IMAP Port** | `993` (SSL) / `143` (TLS) |
| **SMTP Server** | `smtp.hostinger.com` |
| **SMTP Port** | `465` (SSL) / `587` (TLS) |
| **Username** | `tobias.oberrauch@pioneers.ai` |
| **Password** | dein Passwort |

## 🛡️ Sicherheitsempfehlungen

1. **Passwort ändern**: https://mail.hostinger.com/auth/login
2. **2FA aktivieren**: In deinem Hostinger Account
3. **Passwort-Manager**: Nutze Bitwarden, 1Password oder Pass
4. **App-Passwörter**: Falls verfügbar, erstelle ein App-spezifisches Passwort
5. **.env nie committen**: Steht bereits in .gitignore

## 🚀 Integration mit OpenCode

### Skill basierte Nutzung

Erstelle eine neue Skill für E-Mail Operationen:

```python
# In deinem OpenCode Skill
from hostinger_email_client import get_unread_count, get_emails_since_days

def check_email_status():
    unread = get_unread_count()
    recent = get_emails_since_days(days=1)
    return f"Ungelesen: {unread}, Heute: {len(recent)}"
```

### ego-browser Kombination

Nutze den `ego-browser` Skill für direkte Webmail-Interaktion:

```
skill name="ego-browser"
# Dann: "Öffne https://mail.hostinger.com"
```

## 📦 Requirements

Das Skript benötigt nur die Python Standardbibliothek:
- Python 3.7+
- Keine zusätzlichen Abhängigkeiten

## 🔄 esperanza für Automatisierung

Für komplexere Automatisierungen könntest du:

1. **Regelmäßige Abfragen**: Cron-Job oder Celery Beat
2. **Webhooks**: E-Mail-Events als Webhooks
3. **Datenbank**: E-Mails in einer lokalen SQLite speichern
4. **KI-Analyse**: Mit Sprachmodellen E-Mails analysieren
5. **Auto-Reply**: Automatische Antworten auf bestimmte E-Mails

## 📝 Changelog

- **1.0.0**: Initialversion
  - IMAP Verbindung zu Hostinger
  - E-Mail Abfrage und Verwaltung
  - Sichere SSL/TLS Verbindung
  - .env basierte Konfiguration

## 🤝 Support

Bei Fragen oder Problemen:
- Prüfe die Logs in `email_client.log`
- Teste die Verbindung manuell
- Checke die Hostinger Statusseite: https://status.hostinger.com/