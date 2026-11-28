# OpenCode E-Mail Automation - Komplette Integration

**Autonomes E-Mail-Management für deine OpenCode-Agenten**

Dieses Dokument zeigt dir, wie du das E-Mail-System **vollständig in OpenCode integrierst**, sodass deine Agenten dein Postfach **passiv überwachen und aktiv managen** können.

---

## 🎯 Übersicht

### Was du bekommst:
- ✅ **Passives Monitoring**: E-Mails werden automatisch abgeholt und kategorisiert
- ✅ **KI-Klassifizierung**: Arbeit, Finanzen, Persönlich, Dringend, etc.
- ✅ **Automatische Aktionen**: Regeln für Archivierung, Markierung, Benachrichtigung
- ✅ **OpenCode Skills**: Einfache Integration mit `skill name="email-automation"`
- ✅ **Hooks**: Automatische Trigger bei neuen E-Mails
- ✅ **Datenbank**: Persistente Speicherung aller Metadaten

---

## 🚀 SCHNELLSTART (5 Min)

### 1️⃣ **Setup**

```bash
# Arbeitsverzeichnis
cd /Users/tobiasoberrauch/Repositories/aipioneers/email_config

# .env Datei erstellen (wenn noch nicht geschehen)
cp .env.example .env
nano .env  # Mit deinem Passwort füllen

# Testen
python test_email_setup.py
```

✅ **Wenn alle Tests grün sind, weiter zu Schritt 2**

---

### 2️⃣ **Skills laden**

```bash
# In deinem OpenCode:
skill name="email-automation"
```

### 3️⃣ **Erste Abfrage**

```bash
# Über CLI
python email_manager/skill.py check_inbox

# Oder in OpenCode
email check_inbox
```

---

## 🔌 SCHRITT 2: OPENCODE INTEGRATION

### **A. Skill-basierte Nutzung**

#### **Verfügbare Befehle:**

| Befehl | Beschreibung | Beispiel |
|--------|-------------|----------|
| `email check_inbox` | Einmalige Postfach-Prüfung | `email check_inbox` |
| `email start_monitoring [--interval N]` | Monitoring starten | `email start_monitoring --interval 15` |
| `email stop_monitoring` | Monitoring stoppen | `email stop_monitoring` |
| `email get_stats [--days N]` | Statistiken abrufen | `email get_stats --days 30` |
| `email get_unread [--limit N]` | Ungelesene E-Mails | `email get_unread --limit 10` |
| `email get_high_priority [--min N]` | Hochpriorisierte E-Mails | `email get_high_priority --min 7` |
| `email get_by_category C [--limit N]` | E-Mails nach Kategorie | `email get_by_category work --limit 5` |
| `email search QUERY [--days N]` | E-Mails suchen | `email search "Projekt X" --days 7` |
| `email list_rules` | Alle Regeln anzeigen | `email list_rules` |
| `email enable_rule NAME` | Regel aktivieren | `email enable_rule urgent_notification` |
| `email disable_rule NAME` | Regel deaktivieren | `email disable_rule auto_archive_newsletter` |

#### **Beispiel-Session:**

```
User: skill name="email-automation"
AI: ✅ Email Automation Skill geladen

User: email check_inbox
AI: ✅ Processed 5 new email(s):
     📧 Projekt-Update von Client A (work)
     📧 Rechnung Nr. 2024-001 (finance)
     📧 Tech Newsletter #45 (newsletter)
     📧 Meeting-Einladung (work)
     📧 Support-Anfrage (support)

User: email get_stats --days 7
AI: 📊 E-Mail Statistics
   Total: 89
   Unread: 12
   Categories: work:34, finance:8, personal:15...

User: email get_high_priority
AI: ⭐ High Priority E-Mails (3):
     [10] Dringend: Server-Ausfall (urgent)
     [9] Re: Vertragsverlängerung (finance)
     [8] Meeting Absage - Projekt Alpha (work)
```

---

### **B. Python-API Nutzung**

#### **Direkter Import:**

```python
import sys
sys.path.insert(0, '/Users/tobiasoberrauch/Repositories/aipioneers/email_config')

from email_manager import get_email_manager

# Manager erstellen
manager = get_email_manager()

# Einmalige Überprüfung
emails = manager.process_new_emails()

# Statistiken
stats = manager.get_statistics()

# Ungelesene E-Mails
unread = manager.monitor.get_unread_emails(limit=10)

# Hochpriorisiert
high_prio = manager.monitor.get_high_priority_emails(min_priority=7)

# Nach Kategorie
work_emails = manager.monitor.get_emails_by_category('work', limit=20)
```

#### **Erweitertes Beispiel:**

```python
from email_manager import get_email_manager
from email_manager.categorizer import get_categorizer

# Manager und Categorizer
manager = get_email_manager()
categorizer = get_categorizer()

# Komplette Analyse einer E-Mail
email = manager.client.get_email('12345')
if email:
    analysis = categorizer.full_analysis(email)
    print(f"Kategorie: {analysis['category']}")
    print(f"Priorität: {analysis['priority']}")
    print(f"Stimmung: {analysis['sentiment']}")

# Aktionen ausführen
manager.actions.mark_as_read('12345')
manager.actions.mark_as_flagged('12345')
```

---

## 🎣 SCHRITT 3: HOOKS EINRICHTEN

### **Was sind Hooks?**

Hooks sind **automatische Trigger**, die ausgelöst werden, wenn:
- ✅ Neue E-Mails eintreffen
- ✅ E-Mails bestimmter Kategorie erkannt werden
- ✅ Hochpriorisierte E-Mails erkannt werden
- ✅ Der Monitoring-Zyklus abgeschlossen ist

### **Hook-Typen:**

| Hook-Typ | Auslöser | Nutzen |
|----------|----------|--------|
| `on_new_email` | Neue E-Mail | Sofortige Verarbeitung |
| `on_high_priority` | Hochpriorisierte E-Mail | Dringende Benachrichtigung |
| `on_category` | Bestimmte Kategorie | Spezifische Aktionen |
| `on_monitoring_cycle` | Nach jedem Check | Batch-Verarbeitung |

---

### **Hooks einrichten:**

#### **1. Hook-Datei erstellen**

Erstelle eine Datei `~/.claude/hooks/email_hooks.py`:

```bash
mkdir -p ~/.claude/hooks
touch ~/.claude/hooks/email_hooks.py
chmod +x ~/.claude/hooks/email_hooks.py
```

#### **2. Hook-Content:**

```python
#!/usr/bin/env python3
"""
OpenCode Email Hooks - Automatische Verarbeitung
"""

import sys
import os
import json
import logging
from datetime import datetime

# Pfad zum email_config
EMAIL_CONFIG_PATH = "/Users/tobiasoberrauch/Repositories/aipioneers/email_config"
sys.path.insert(0, EMAIL_CONFIG_PATH)

from email_manager import get_email_manager
from email_manager.categorizer import get_categorizer

# Logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler('/tmp/email_hooks.log'),
        logging.StreamHandler()
    ]
)
logger = logging.getLogger(__name__)


def on_new_email(email_data: dict) -> dict:
    """
    Wird aufgerufen, wenn eine neue E-Mail erkannt wird
    """
    logger.info(f"🆕 Neue E-Mail: {email_data.get('subject')}")
    
    # Kategorisiere
    categorizer = get_categorizer()
    analysis = categorizer.full_analysis(email_data)
    
    # Logge die Analyse
    logger.info(f"   Kategorie: {analysis['category']}, Priorität: {analysis['priority']}")
    
    # bei Dringende E-Mails: Benachrichtigung
    if analysis['priority'] >= 8:
        send_urgent_notification(email_data, analysis)
    
    # Bei Finanzen: In Finanz-Ordner verschieben
    if analysis['category'] == 'finance':
        move_to_finance_folder(email_data)
    
    return {"status": "processed", "actions": ["analyzed", "categorized"]}


def on_high_priority(email_data: dict, analysis: dict) -> dict:
    """
    Wird aufgerufen, wenn eine hochpriorisierte E-Mail erkannt wird
    """
    logger.warning(f"⚠️  DRINGEND: {email_data.get('subject')}")
    logger.warning(f"   Von: {email_data.get('from_address')}")
    logger.warning(f"   Priorität: {analysis['priority']}")
    
    send_urgent_notification(email_data, analysis)
    
    return {"status": "notified"}


def on_category(category: str, email_data: dict, analysis: dict) -> dict:
    """
    Wird aufgerufen, wenn eine E-Mail einer bestimmten Kategorie zugewiesen wird
    """
    logger.info(f"📂 Kategorie {category}: {email_data.get('subject')}")
    
    # Newsletter automatisch archivieren
    if category == 'newsletter':
        auto_archive_newsletter(email_data)
    
    # Support-E-Mails weiterleiten
    if category == 'support':
        forward_to_support(email_data)
    
    return {"status": "processed", "category": category}


def on_monitoring_cycle(emails: list, stats: dict) -> dict:
    """
    Wird aufgerufen, nach jedem Monitoring-Zyklus
    """
    logger.info(f"🔄 Monitoring-Zyklus abgeschlossen")
    logger.info(f"   Verarbeitet: {len(emails)} E-Mails")
    logger.info(f"   Statistiken: {json.dumps(stats, indent=2)}")
    
    # Tägliche Zusammenfassung (eine Stunde)
    if should_send_daily_summary():
        send_daily_summary(emails, stats)
    
    return {"status": "cycle_completed", "emails": len(emails)}


# ========== HELPER FUNKTIONEN ==========

def send_urgent_notification(email_data: dict, analysis: dict):
    """Sendet Benachrichtigung für dringende E-Mails"""
    message = f"""
    🚨 DRINGENDE E-MAIL 🚨
    
    Betreff: {email_data.get('subject')}
    Von: {email_data.get('from_address')}
    Priorität: {analysis['priority']}/10
    Kategorie: {analysis['category']}
    
    Vorschau: {email_data.get('body', '')[:200]}...
    
    https://mail.hostinger.com
    """
    
    # Logging
    logger.warning(message)
    
    # TODO: Hier eigene Benachrichtigung integrieren
    # z.B. Slack, Discord, SMS, etc.
    # send_slack_message(message)
    # send_discord_webhook(message)
    

def send_daily_summary(emails: list, stats: dict):
    """Sendet tägliche Zusammenfassung"""
    summary = f"""
    📧 TÄGLICHE E-MAIL-ZUSAMMENFASSUNG
    Datum: {datetime.now().strftime('%Y-%m-%d')}
    
    Statistiken:
    • Neue E-Mails: {stats.get('total', 0)}
    • Ungelesen: {stats.get('unread', 0)}
    • Hochprioritär: {sum(v for k, v in stats.get('priorities', {}).items() if int(k) >= 8)}
    
    Wichtige Kategorien:
    • Arbeit: {stats.get('categories', {}).get('work', 0)}
    • Finanzen: {stats.get('categories', {}).get('finance', 0)}
    • Dringend: {stats.get('categories', {}).get('urgent', 0)}
    • Support: {stats.get('categories', {}).get('support', 0)}
    
    Letzte hochpriorisierte E-Mails:
    """
    
    for email in emails[:5]:
        if email.get('priority', 0) >= 7:
            summary += f"  ⚠️  {email.get('subject')} ({email.get('category')})\n"
    
    logger.info(summary)
    
    # TODO: Zusammenfassung per E-Mail oder Slack senden


def move_to_finance_folder(email_data: dict):
    """Verschiebt Finanz-E-Mails in Finanz-Ordner"""
    try:
        manager = get_email_manager()
        if manager.client._ensure_connection():
            success = manager.client.move_to_folder(
                email_data.get('message_id'),
                email_data.get('folder', 'INBOX'),
                'Finanzen'
            )
            if success:
                logger.info(f"📁 Verschoben in Finanzen: {email_data.get('subject')}")
                # Aktualisiere Datenbank
                manager.db.update_category(email_data.get('message_id'), 'finance')
            else:
                logger.error(f"❌ Fehlgeschlagen: {email_data.get('subject')}")
    except Exception as e:
        logger.error(f"Fehler beim Verschieben: {e}")


def auto_archive_newsletter(email_data: dict):
    """Archiviert Newsletter automatisch"""
    try:
        manager = get_email_manager()
        if manager.client._ensure_connection():
            # Als gelesen markieren
            manager.client.mark_as_read(email_data.get('message_id'))
            # Archivieren
            manager.client.move_to_folder(
                email_data.get('message_id'),
                email_data.get('folder', 'INBOX'),
                'Archive'
            )
            logger.info(f"🗃️  Archiviert: {email_data.get('subject')}")
    except Exception as e:
        logger.error(f"Fehler beim Archivieren: {e}")


def forward_to_support(email_data: dict):
    """Leitet Support-E-Mails weiter"""
    # TODO: SMTP für Weiterleitung implementieren
    logger.info(f"📤 Weiterleitung (TODO): {email_data.get('subject')}")


def should_send_daily_summary() -> bool:
    """Prüft ob tägliche Zusammenfassung gesendet werden soll"""
    now = datetime.now()
    return now.hour == 18 and now.minute == 0  # 18:00 Uhr


# ========== MAIN ==========

def main():
    """Testfunktion"""
    print("Email Hooks System - Testmodus")
    
    # Test Hooks
    test_email = {
        'message_id': 'test_123',
        'subject': 'Test: Dringende Anfrage',
        'from_address': 'client@example.com',
        'body': 'Bitte umgehend antworten!',
        'folder': 'INBOX',
        'date': datetime.now().isoformat()
    }
    
    print("\n1. Teste on_new_email:")
    result = on_new_email(test_email)
    print(f"   Ergebnis: {result}")
    
    print("\n2. Teste on_high_priority:")
    analysis = {'category': 'urgent', 'priority': 10, 'sentiment': 'negative'}
    result = on_high_priority(test_email, analysis)
    print(f"   Ergebnis: {result}")
    
    print("\n3. Teste on_category:")
    result = on_category('work', test_email, analysis)
    print(f"   Ergebnis: {result}")
    
    print("\n✅ Alle Hooks funktionieren!")


if __name__ == "__main__":
    main()
```

#### **3. Hooks registrieren**

 sowie die Hooks in deine `~/.claude/settings.json` ein: 

```bash
# settings.json bearbeiten
nano ~/.claude/settings.json
```

**Füge hinzu:**

```json
{
  "hooks": {
    "email_hooks": {
      "path": "~/.claude/hooks/email_hooks.py",
      "email_hooks": [
        {
          "event": "email.new",
          "action": "on_new_email"
        },
        {
          "event": "email.high_priority",
          "action": "on_high_priority"
        },
        {
          "event": "email.category",
          "action": "on_category"
        },
        {
          "event": "email.monitoring_cycle",
          "action": "on_monitoring_cycle"
        }
      ]
    }
  }
}
```

---

### **B. Direkte OpenCode-Integration**

#### **1. In deiner AGENTS.md:**

```markdown
## Email Automation

# Email Manager Configuration
EMAIL_CONFIG_PATH: /Users/tobiasoberrauch/Repositories/aipioneers/email_config
EMAIL_SKILL: email-automation
EMAIL_MONITORING_INTERVAL: 10  # Minuten

## Workflow
- E-Mails werden alle 10 Minuten automatisch abgeholt
- Automatische Kategorisierung und Priorisierung
- Hochpriorisierte E-Mails werden geflaggt
- Newsletter werden automatisch archiviert
- Dringende E-Mails triggern Benachrichtigungen
```

#### **2. In deinen Skills:**

```python
# Beispiel: Tägliche Zusammenfassung in deiner morgendlichen Routine
from email_manager import get_email_manager

def morning_email_summary():
    """Morgendliche E-Mail-Zusammenfassung"""
    manager = get_email_manager()
    
    # Hole E-Mails der letzten 24 Stunden
    recent = manager.monitor.get_recent_emails(hours=24, limit=20)
    
    # Statistiken
    stats = manager.get_statistics(days=1)
    
    # Hochpriorisiert
    urgent = manager.monitor.get_high_priority_emails(min_priority=8)
    
    # Formatiert die Zusammenfassung
    summary = f"""
    🌅 MORGENDLICHE E-MAIL-ZUSAMMENFASSUNG
    Datum: {datetime.now().strftime('%Y-%m-%d %H:%M')}
    
    📊 Statistiken:
    • Neue E-Mails: {stats.get('total', 0)}
    • Ungelesen: {stats.get('unread', 0)}
    • Hochprioritär: {len(urgent)}
    
    🎯 Wichtige Kategorien:
    • Arbeit: {stats.get('categories', {}).get('work', 0)}
    • Finanzen: {stats.get('categories', {}).get('finance', 0)}
    • Dringend: {stats.get('categories', {}).get('urgent', 0)}
    
    ⚠️  DRINGENDE E-MAILS:
    """
    
    for email in urgent:
        summary += f"  • {email.get('subject')} (von {email.get('from_address')})\n"
    
    if not urgent:
        summary += "  • Keine dringenden E-Mails\n"
    
    summary += "\n📧 LETZTE E-MAILS:\n"
    for email in recent[:10]:
        category = email.get('category', 'unknown')
        priority = email.get('priority', 0)
        icon = "💼" if category == "work" else "💰" if category == "finance" else "📰"
        summary += f"  {icon} [{priority}] {email.get('subject')}\n"
    
    return summary
```

---

## 🎛️ SCHRITT 4: REGELN ANPASSEN

### **Vorhandene Regeln:**

```python
# In email_manager/actions.py
DEFAULT_RULES = [
    ActionRule(
        name="auto_archive_newsletter",
        description="Newsletter automatisch archivieren",
        conditions={'category': ['newsletter'], 'max_priority': 3},
        actions=[{'type': 'archive'}, {'type': 'mark_as_read'}],
        priority=1,
        enabled=True
    ),
    ActionRule(
        name="flag_high_priority",
        description="Hohe Priorität E-Mails markieren",
        conditions={'min_priority': 8},
        actions=[{'type': 'mark_as_flagged'}],
        priority=2,
        enabled=True
    ),
    ActionRule(
        name="urgent_notification",
        description="Dringende E-Mails benachrichtigen",
        conditions={'category': ['urgent'], 'min_priority': 7},
        actions=[{'type': 'notify', 'method': 'log'}, {'type': 'mark_as_flagged'}],
        priority=3,
        enabled=True
    )
]
```

### **Eigene Regeln hinzufügen:**

#### **Beispiel 1: Kundensupport automatisch an Team weiterleiten**

```python
from email_manager.actions import ActionRule

support_rule = ActionRule(
    name="forward_support_to_team",
    description="Support-E-Mails an Team weiterleiten",
    conditions={
        'category': ['support'],
        'sender_domains': ['customer.com', 'client.de']
    },
    actions=[
        {'type': 'forward', 'to': 'team@pioneers.ai'},
        {'type': 'mark_as_read'},
        {'type': 'notify', 'method': 'slack'}
    ],
    priority=6,
    enabled=True
)

# Regel hinzufügen
manager.actions.add_rule(support_rule)
```

#### **Beispiel 2: Rechnungen automatisch kennzeichnet**

```python
invoice_rule = ActionRule(
    name="tag_invoices",
    description="Rechnungen automatisch kennzeichnen",
    conditions={
        'category': ['finance'],
        'body_keywords': ['Rechnung', 'Invoice', 'Zahlung', 'Payment']
    },
    actions=[
        {'type': 'move_to_folder', 'folder': 'Finanzen/Rechnungen'},
        {'type': 'mark_as_flagged'}
    ],
    priority=7,
    enabled=True
)

manager.actions.add_rule(invoice_rule)
```

#### **Beispiel 3: Projekt-spezifische Regeln**

```python
project_alpha_rule = ActionRule(
    name="project_alpha_priority",
    description="Projekt Alpha E-Mails priorisieren",
    conditions={
        'subject_patterns': [r'Projekt Alpha', r'Alpha.*', r'.*Alpha.*'],
        'body_keywords': ['Alpha', 'Projekt Alpha']
    },
    actions=[
        {'type': 'mark_as_flagged'},
        {'type': 'notify', 'method': 'log'},
        {'type': 'update_category', 'category': 'work'}
    ],
    priority=9,
    enabled=True
)

manager.actions.add_rule(project_alpha_rule)
```

---

## 📊 SCHRITT 5: MONITORING & ANALYSE

### **Monitoring starten:**

```bash
# Manuell starten (für Tests)
cd /Users/tobiasoberrauch/Repositories/aipioneers/email_config
python -c "
import sys; sys.path.insert(0, '.'); 
from email_manager import get_email_manager; 
manager = get_email_manager()
manager.start_monitoring(interval_minutes=10)
"

# Stoppen
python -c "
import sys; sys.path.insert(0, '.'); 
from email_manager import get_email_manager; 
manager = get_email_manager()
manager.stop_monitoring()
"
```

### **Datenbank abfragen:**

```python
from email_manager.database import EmailDatabase

db = EmailDatabase()

# Alle E-Mails
emails = db.search_emails(days=30, limit=50)

# Nach Kategorie
work_emails = db.get_emails_by_category('work', limit=20)

# Hochpriorisiert
high_prio = db.get_high_priority_emails(min_priority=7)

# Statistiken
stats = db.get_statistics()

# Ungelesen
unread_count = db.get_unread_count()
```

---

## 🔄 SCHRITT 6: AUTOMATISIERUNG

### **Option 1: launchd (Mac - empfohlen)**

```xml
<!-- ~/Library/LaunchAgents/com.pioneers.emailmanager.plist -->
<?xml version="1.0" encoding="UTF-8"?>
<!DOCTYPE plist PUBLIC "-//Apple//DTD PLIST 1.0//EN" "http://www.apple.com/DTDs/PropertyList-1.0.dtd">
<plist version="1.0">
<dict>
    <key>Label</key>
    <string>com.pioneers.emailmanager</string>
    
    <key>ProgramArguments</key>
    <array>
        <string>/usr/local/bin/python3</string>
        <string>-c</string>
        <string>
import sys; sys.path.insert(0, '/Users/tobiasoberrauch/Repositories/aipioneers/email_config'); from email_manager import get_email_manager; m = get_email_manager(); m.start_monitoring(10)
        </string>
    </array>
    
    <key>WorkingDirectory</key>
    <string>/Users/tobiasoberrauch/Repositories/aipioneers/email_config</string>
    
    <key>RunAtLoad</key>
    <true/>
    
    <key>KeepAlive</key>
    <true/>
    
    <key>StandardOutPath</key>
    <string>/tmp/email_manager_out.log</string>
    
    <key>StandardErrorPath</key>
    <string>/tmp/email_manager_err.log</string>
    
    <key>EnvironmentVariables</key>
    <dict>
        <key>PYTHONPATH</key>
        <string>/Users/tobiasoberrauch/Repositories/aipioneers/email_config</string>
    </dict>
</dict>
</plist>
```

**Aktivieren:**

```bash
# Service laden und starten
launchctl unload ~/Library/LaunchAgents/com.pioneers.emailmanager.plist 2>/dev/null
launchctl load ~/Library/LaunchAgents/com.pioneers.emailmanager.plist
launchctl start com.pioneers.emailmanager

# Logs prüfen
tail -f /tmp/email_manager_out.log
tail -f /tmp/email_manager_err.log

# Status prüfen
launchctl list | grep pioneers.emailmanager
```

---

### **Option 2: Cron-Job**

```bash
# Crontab bearbeiten
crontab -e
```

**Eintrag:**

```bash
# Alle 10 Minuten E-Mails prüfen
*/10 * * * * cd /Users/tobiasoberrauch/Repositories/aipioneers/email_config && /usr/local/bin/python3 -c "
import sys; sys.path.insert(0, '.'); 
from email_manager import get_email_manager; 
get_email_manager().process_new_emails()
" >> /tmp/email_cron.log 2>&1

# Täglich um 18:00 Zusammenfassung
0 18 * * * cd /Users/tobiasoberrauch/Repositories/aipioneers/email_config && /usr/local/bin/python3 -c "
import sys; sys.path.insert(0, '.'); 
from email_manager import get_email_manager; 
manager = get_email_manager()
stats = manager.get_statistics()
print('Tägliche Zusammenfassung:', stats)
" >> /tmp/email_daily.log 2>&1
```

---

### **Option 3: Docker (für Production)**

```dockerfile
# Dockerfile
FROM python:3.9-slim

WORKDIR /app

# Abhängigkeiten (keine nötig, nur Standardbibliothek)
RUN pip install --no-cache-dir --upgrade pip

# Dateien kopieren
COPY email_manager/ /app/email_manager/
COPY .env .

# Skript für Monitoring
COPY start_monitoring.py .

# Start
CMD ["python", "start_monitoring.py"]
```

```python
# start_monitoring.py
import sys
import os
import time
from email_manager import get_email_manager

# Konfiguration laden
sys.path.insert(0, '/app')

manager = get_email_manager()

# Monitoring starten
print("Starting email monitoring...")
manager.start_monitoring(interval_minutes=10)

# Endlos laufen lassen
while True:
    try:
        time.sleep(60)
    except KeyboardInterrupt:
        manager.stop_monitoring()
        break
```

**Build & Run:**

```bash
# Build
docker build -t email-manager .

# Run
docker run -d --name email-manager --restart unless-stopped email-manager

# Logs
docker logs -f email-manager
```

---

## 📈 BEISPIELE FÜR AGENTEN-NUTZUNG

### **Beispiel 1: Intelligenter E-Mail-Assistent**

```python
"""
Intelligenter E-Mail-Assistent für OpenCode
"""

skill name="email-automation"
skill name="brand-voice"

def smart_email_assistant():
    """Analysiert E-Mails und schlägt Aktionen vor"""
    
    # Hole neue E-Mails
    emails = email.get_unread(limit=10)
    
    if not emails:
        return "📬 Keine neuen E-Mails zum Verarbeiten."
    
    results = []
    
    for mail in emails:
        # Analysieren
        subject = mail.get('subject', 'Kein Betreff')
        sender = mail.get('from_address', 'Unbekannt')
        category = mail.get('category', 'unknown')
        priority = mail.get('priority', 0)
        
        # Aktionsvorschläge
        suggestions = []
        
        if priority >= 8:
            suggestions.append("⚠️  SOFORT BEARBEITEN - Hohe Priorität!")
        
        if category == 'work':
            suggestions.append("💼 Arbeits-E-Mail - In Projektordination prüfen")
        
        if category == 'finance':
            suggestions.append("💰 Finanz-E-Mail - Rechnung prüfen und weiterleiten")
        
        if category == 'support':
            suggestions.append("🎧 Support-Anfrage - An Team weiterleiten")
        
        if category == 'newsletter':
            suggestions.append("📰 Newsletter - Archivieren oder abbestellen")
        
        # Antwortvorschlag generieren (mit brand-voice)
        if category in ['work', 'support'] and priority >= 5:
            prompt = f"""
            Generiere eine professionelle Antwort auf diese E-Mail:
            
            Betreff: {subject}
            Von: {sender}
            Inhalt: {mail.get('body', '')[:200]}...
            
            Kontext: Ich bin Tobias Oberrauch von pioneers.ai. 
            Antworte höflich und professionell.
            """
            draft = brand_voice.write(prompt)
            suggestions.append(f"📝 Antwortvorschlag: {draft[:100]}...")
        
        results.append({
            'subject': subject,
            'sender': sender,
            'category': category,
            'priority': priority,
            'suggestions': suggestions
        })
    
    # Formatiert die Ergebnisse
    output = "🎯 INTELLIGENTER E-MAIL-ASSISTENT\n\n"
    
    for i, result in enumerate(results, 1):
        output += f"{i}. {result['subject']} (von {result['sender']})\n"
        output += f"   Kategorie: {result['category']} | Priorität: {result['priority']}\n"
        output += "   Vorschläge:\n"
        for suggestion in result['suggestions']:
            output += f"     • {suggestion}\n"
        output += "\n"
    
    return output
```

### **Beispiel 2: Automatische Wochensummary**

```python
"""
Automatische Wochensummary für E-Mails
"""

skill name="email-automation"

def weekly_email_summary():
    """Erstellt eine Wochensummary der E-Mails"""
    
    # Hole Statistiken der letzten 7 Tage
    stats = email.get_stats(days=7)
    
    # Hole E-Mails nach Kategorie
    work_emails = email.get_by_category('work', limit=20)
    finance_emails = email.get_by_category('finance', limit=20)
    urgent_emails = email.get_high_priority(min_priority=8, limit=20)
    
    # Erstelle Summary
    summary = f"""
    📊 WÖCHENTLICHE E-MAIL-SUMMARY
    Woche: {datetime.now().strftime('%Y-W%V')}
    
    📈 STATISTIKEN:
    • Gesamt: {stats.get('total', 0)} E-Mails
    • Ungelesen: {stats.get('unread', 0)}
    • Arbeit: {stats.get('categories', {}).get('work', 0)} ({len(work_emails)} neue)
    • Finanzen: {stats.get('categories', {}).get('finance', 0)} ({len(finance_emails)} neue)
    • Dringend: {stats.get('categories', {}).get('urgent', 0)} ({len(urgent_emails)} neue)
    
    🎯 WICHTIGE KATEGORIEN:
    
    ARBEIT ({len(work_emails)}):
    """
    
    for mail in work_emails[:5]:
        summary += f"  • {mail.get('subject')} (von {mail.get('from_address')})\n"
    
    summary += f"\nFINANZEN ({len(finance_emails)}):\n"
    for mail in finance_emails[:5]:
        summary += f"  • {mail.get('subject')} (von {mail.get('from_address')})\n"
    
    summary += f"\n⚠️  DRINGEND ({len(urgent_emails)}):\n"
    for mail in urgent_emails[:5]:
        summary += f"  • {mail.get('subject')} (Priorität: {mail.get('priority')})\n"
    
    summary += "\n💡 EMPFEHLUNGEN:\n"
    
    if len(urgent_emails) > 0:
        summary += f"  • {len(urgent_emails)} dringende E-Mails benötigen sofortige Aufmerksamkeit\n"
    
    if stats.get('unread', 0) > 20:
        summary += f"  • {stats.get('unread', 0)} ungelesene E-Mails - Postfach aufräumen\n"
    
    if stats.get('categories', {}).get('newsletter', 0) > 10:
        summary += "  • Viele Newsletter - Abonnements prüfen\n"
    
    # Speichern in Datei
    summary_file = f"/tmp/weekly_email_summary_{datetime.now().strftime('%Y-W%V')}.md"
    with open(summary_file, 'w') as f:
        f.write(summary)
    
    return summary
```

### **Beispiel 3: Automatische Antworten**

```python
"""
Automatische Antworten auf häufige Anfragen
"""

skill name="email-automation"
skill name="brand-voice"

def auto_respond_common_queries():
    """Antwortet automatisch auf häufige Anfragen"""
    
    # Hole ungelesene E-Mails
    unread = email.get_unread(limit=20)
    
    responses_sent = []
    
    for mail in unread:
        subject = mail.get('subject', '').lower()
        body = mail.get('body', '').lower()
        sender = mail.get('from_address', '')
        
        # FAQ erkennen
        if 'support' in subject or 'hilfe' in subject or 'help' in subject:
            # Support-Anfrage
            response = generate_support_response(mail)
            responses_sent.append((mail['message_id'], 'support', response))
            
        elif 'preis' in subject or 'kosten' in body or 'preise' in body:
            # Preisanfrage
            response = generate_pricing_response(mail)
            responses_sent.append((mail['message_id'], 'pricing', response))
            
        elif 'available' in subject or 'verfügbar' in body or 'verfügbarkeit' in body:
            # Verfügbarkeitsanfrage
            response = generate_availability_response(mail)
            responses_sent.append((mail['message_id'], 'availability', response))
        
        # Hier würde man normalerweise die E-Mail senden
        # Derzeit nur Logging
        print(f"📧 Auto-Reply für: {mail.get('subject')}")
        print(f"   Typ: {response[1]}")
        print(f"   Antwort: {response[2][:100]}...")
    
    return f"🤖 {len(responses_sent)} automatische Antworten vorbereitet"


def generate_support_response(mail):
    """Generiert Support-Antwort"""
    prompt = f"""
    Generiere eine freundliche Support-Bestätigung für diese Anfrage:
    
    Betreff: {mail.get('subject')}
    Von: {mail.get('from_address')}
    Inhalt: {mail.get('body', '')[:200]}...
    
    Format:
    - Danke für die Anfrage
    - Bestätige den Empfang
    - Sage dass wir uns bald melden
    - Unterschreibe mit "Tobias Oberrauch, pioneers.ai"
    """
    return brand_voice.write(prompt)


def generate_pricing_response(mail):
    """Generiert Preis-Antwort"""
    prompt = f"""
    Generiere eine Preis-Antwort für diese Anfrage:
    
    Betreff: {mail.get('subject')}
    Von: {mail.get('from_address')}
    Inhalt: {mail.get('body', '')[:200]}...
    
    Informationen:
    - Unsere Preise beginnen bei €1.500/Monat
    - Individuelle Angebote auf Anfrage
    - 20% Rabatt für Jahresverträge
    
    Format:
    - Danke für das Interesse
    - Nenne die Preise
    - Biete eine Beratung an
    - Unterschreibe mit "Tobias Oberrauch, pioneers.ai"
    """
    return brand_voice.write(prompt)


def generate_availability_response(mail):
    """Generiert Verfügbarkeits-Antwort"""
    prompt = f"""
    Generiere eine Verfügbarkeits-Antwort:
    
    Betreff: {mail.get('subject')}
    Von: {mail.get('from_address')}
    Inhalt: {mail.get('body', '')[:200]}...
    
    Informationen:
    - Nächster freier Slot: in 2 Wochen
    - Dringende Anfragen werden priorisiert
    - Online-Meetings möglich
    
    Format:
    - Danke für die Anfrage
    - Nenne nächste Verfügbarkeit
    - Biete Alternativen an
    - Unterschreibe mit "Tobias Oberrauch, pioneers.ai"
    """
    return brand_voice.write(prompt)
```

---

## 🛠️ FEHLERBEHEBUNG

### **Häufige Probleme & Lösungen:**

| Problem | Lösung |
|---------|--------|
| **Verbindung fehlgeschlagen** | Prüfe .env Datei, Passwort, Server |
| **IMAP login failed** | Passwort ändern, 2FA deaktivieren (Oder App-Passwort) |
| **Database not found** | `touch email_manager.db` in email_config/
| **Module not found** | `sys.path.insert(0, '/Users/tobiasoberrauch/Repositories/aipioneers/email_config')` |
| **SSL errors** | `ssl_context.check_hostname = False` (temporär) |
| **Rate limit exceeded** | Intervall erhöhen (--interval 15) |
| **Too many connections** | Verbindung explizit schließen: `manager.client.disconnect()` |

### **Debugging:**

```bash
# Logs prüfen
tail -f /tmp/email_manager.log
tail -f /tmp/email_hooks.log

# Manuellen Test
cd /Users/tobiasoberrauch/Repositories/aipioneers/email_config
python -c "
import sys; sys.path.insert(0, '.'); 
from email_manager import get_email_manager; 
manager = get_email_manager()
print(manager.get_statistics())
"

# IMAP manuell testen
openssl s_client -connect imap.hostinger.com:993
```

---

## 📋 ZUSAMMENFASSUNG

### **Was du jetzt hast:**

✅ **Funktionsfähiges E-Mail-Management-System**
- IMAP-Verbindung zu Hostinger
- KI-gestützte Kategorisierung
- Prioritäts- und Stimmungsanalyse
- Persistente SQLite-Datenbank
- Automatische Regeln
- OpenCode Integration

✅ **Vollständige OpenCode-Integration**
- Skill-basierte Nutzung
- Hooks für automatische Trigger
- Python-API für erweiterte Nutzung

✅ **Automatisierungsmöglichkeiten**
- launchd Service
- Cron-Jobs
- Docker-Container

### **Nächste Schritte:**

1. **🔧 .env Datei erstellen** (SOFORT MIT NEUEM PASSWORT!)
2. **✅ System testen** mit `python test_email_setup.py`
3. **🚀 Monitoring starten** mit `python email_manager/skill.py start_monitoring --interval 10`
4. **🤖 In OpenCode nutzen** mit `skill name=