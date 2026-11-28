# 🚀 QUICKSTART: Autonomes E-Mail-Management in 10 Minuten

**Für Tobias Oberrauch - pioneers.ai**

Dieses Dokument führt dich **schrittweise** durch die Einrichtung deines **autonomen E-Mail-Management-Systems** für dein Hostinger-Postfach.

---

## ⚡ SCHNELLANLEITUNG (TL;DR)

### **1. Passwort ändern (SOFORT!)**
→ [https://mail.hostinger.com/auth/login](https://mail.hostinger.com/auth/login)

### **2. Setup starten:**
```bash
cd /Users/tobiasoberrauch/Repositories/aipioneers/email_config
python QUICKSTART.py
```

### **3. Monitoring starten:**
```bash
python QUICKSTART.py start
```

### **4. Fertig!** 🎉

---

## 📋 DETAILLIERTE ANLEITUNG

## **Schritt 1: Sicherheit Preparieren ⚠️**

### **🔐 Passwort ändern (SOFORT MACHEN!)**

1. Gehe zu: [https://mail.hostinger.com/auth/login](https://mail.hostinger.com/auth/login)
2. Logge dich mit deinem aktuellen Passwort ein
3. **Ändere dein Passwort auf ein sicheres, neues Passwort**
4. **Aktiviere 2FA (Zwei-Faktor-Authentifizierung)**
5. Optional: Erstelle ein **App-spezifisches Passwort**

✅ **Optimales Passwort**: Mindestens 16 Zeichen, Mischung aus Groß-/Kleinbuchstaben, Zahlen, Sonderzeichen
✅ **2FA**: Google Authenticator oder Authy verwenden

---

## **Schritt 2: Konfiguration Einrichten 📁**

### **2.1 .env Datei erstellen**

```bash
cd /Users/tobiasoberrauch/Repositories/aipioneers/email_config

# Beispiel-Datei kopieren
cp .env.example .env

# Bearbeiten mit nano oder deinem bevorzugten Editor
nano .env
```

### **2.2 .env Datei bearbeiten**

**Ersetze die Platzhalter mit deinen echten Daten:**

```env
# Hostinger IMAP Configuration
# ⚠️ ÄNDERE DIESE WERTE!

# Deine E-Mail-Adresse
EMAIL_ADDRESS=tobias.oberrauch@pioneers.ai

# Dein NEUES sicheres Passwort (SOFORT ÄNDERN!)
EMAIL_PASSWORD=dein_neues_sicheres_passwort_hier

# Hostinger Server-Einstellungen
IMAP_SERVER=imap.hostinger.com
IMAP_PORT=993
SMTP_SERVER=smtp.hostinger.com
SMTP_PORT=465

# Sicherheits-Einstellungen
EMAIL_FETCH_LIMIT=50      # Maximal 50 E-Mails pro Abfrage
EMAIL_FETCH_DAYS=30       # E-Mails der letzten 30 Tage
SSL_ENABLED=true           # SSL-Verschlüsselung aktiviert
```

### **2.3 Berechtigungen setzen**

```bash
# .env Datei nur für dich lesbar machen
chmod 600 .env
chmod 700 email_config/
```

---

## **Schritt 3: System Testen 🧪**

### **3.1 Testskript ausführen**

```bash
# Wechsel in das Verzeichnis
cd /Users/tobiasoberrauch/Repositories/aipioneers/email_config

# Testskript ausführen
python test_email_setup.py
```

### **3.2 Was das Testskript macht:**

1. ✅ Prüft, ob `.env` Datei existiert
2. ✅ Testet die IMAP-Verbindung zu Hostinger
3. ✅ Testet den Kategorisierer
4. ✅ Testet die Datenbank
5. ✅ Testet das komplette System

### **3.3 Mögliche Ergebnisse:**

**✅ ALLE TESTS BESTANDEN**
```
🎉 ALLE TESTS BESTANDEN!

🚀 Nächste Schritte:
   1. Starte das Monitoring:
      python -c "import sys; sys.path.insert(0, '.'); from email_manager import get_email_manager; get_email_manager().start_monitoring(10)"

   2. Lade den Skill in OpenCode:
      skill name="email-automation"

   3. Teste die CLI:
      python email_manager/skill.py check_inbox
```

**❌ FEHLER**
```
❌ Verbindungstest fehlgeschlagen!
   Bitte prüfe:
   1. .env Datei auf korrekte Anmeldedaten
   2. Internetverbindung
   3. Hostinger IMAP-Server ist erreichbar
```

**Lösungen für häufige Probleme:**

| Problem | Lösung |
|---------|--------|
| **IMAP login failed** | Passwort prüfen, 2FA vorrübergehend deaktivieren |
| **.env Datei nicht gefunden** | `cp .env.example .env && nano .env` |
| **SSL errors** | `openssl s_client -connect imap.hostinger.com:993` testen |
| **Module not found** | Python-Pfad prüfen: `sys.path.insert(0, '.')` |

---

## **Schritt 4: Monitoring Starten 🔄**

### **Option A: Manuell (für Tests)**

```bash
# Einmalige Überprüfung
python email_manager/skill.py check_inbox

# Monitoring starten (alle 10 Minuten)
python email_manager/skill.py start_monitoring --interval 10

# Monitoring stoppen
python email_manager/skill.py stop_monitoring

# Statistiken anzeigen
python email_manager/skill.py get_stats --days 7

# Ungelesene E-Mails
python email_manager/skill.py get_unread

# Hochpriorisierte E-Mails
python email_manager/skill.py get_high_priority
```

### **Option B: Als Service (empfohlen für Dauerbetrieb)**

#### **launchd (Mac - empfohlen)**

```xml
<!-- Datei: ~/Library/LaunchAgents/com.pioneers.emailmanager.plist -->
<?xml version="1.0" encoding="UTF-8"?>
<!DOCTYPE plist PUBLIC "-//Apple//DTD PLIST 1.0//EN" "http://www.apple.com/DTDs/PropertyList-1.0.dtd">
<plist version="1.0">
<dict>
    <key>Label</key>
    <string>com.pioneers.emailmanager</string>
    
    <key>ProgramArguments</key>
    <array>
        <string>/usr/local/bin/python3</string>
        <string>/Users/tobiasoberrauch/Repositories/aipioneers/email_config/start_monitoring_service.py</string>
    </array>
    
    <key>WorkingDirectory</key>
    <string>/Users/tobiasoberrauch/Repositories/aipioneers/email_config</string>
    
    <key>RunAtLoad</key>
    <true/>
    
    <key>KeepAlive</key>
    <true/>
    
    <key>StandardOutPath</key>
    <string>/tmp/email_manager.log</string>
    
    <key>StandardErrorPath</key>
    <string>/tmp/email_manager.err</string>
    
    <key>EnvironmentVariables</key>
    <dict>
        <key>PYTHONPATH</key>
        <string>/Users/tobiasoberrauch/Repositories/aipioneers/email_config</string>
    </dict>
</dict>
</plist>
```

**Service-Skript erstellen:**

```bash
# Datei: start_monitoring_service.py
cat > /Users/tobiasoberrauch/Repositories/aipioneers/email_config/start_monitoring_service.py << 'EOF'
#!/usr/bin/env python3
"""
Email Monitoring Service für launchd
"""

import sys
import time
import signal
import logging

sys.path.insert(0, '/Users/tobiasoberrauch/Repositories/aipioneers/email_config')

from email_manager import get_email_manager

# Logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler('/tmp/email_manager_service.log'),
        logging.StreamHandler()
    ]
)
logger = logging.getLogger(__name__)

# Globaler Manager
manager = None

def start():
    """Startet den Monitoring-Service"""
    global manager
    
    logger.info("🚀 Email Monitoring Service startet...")
    
    try:
        manager = get_email_manager()
        manager.start_monitoring(interval_minutes=10)
        logger.info("✅ Monitoring gestartet (alle 10 Minuten)")
        
        # Endlos laufend halten
        while True:
            try:
                time.sleep(60)
            except KeyboardInterrupt:
                break
    except Exception as e:
        logger.error(f"Fehler beim Starten: {e}")
        import traceback
        traceback.print_exc()

def stop(signum, frame):
    """Stoppt den Service"""
    logger.info("🛑 Email Monitoring Service stoppt...")
    if manager:
        manager.stop_monitoring()
    sys.exit(0)

if __name__ == "__main__":
    # Signal Handler
    signal.signal(signal.SIGTERM, stop)
    signal.signal(signal.SIGINT, stop)
    
    start()
EOF

# Berechtigungen
chmod +x /Users/tobiasoberrauch/Repositories/aipioneers/email_config/start_monitoring_service.py
```

**Service aktivieren:**

```bash
# Service laden
launchctl unload ~/Library/LaunchAgents/com.pioneers.emailmanager.plist 2>/dev/null
launchctl load ~/Library/LaunchAgents/com.pioneers.emailmanager.plist

# Service starten
launchctl start com.pioneers.emailmanager

# Status prüfen
launchctl list | grep pioneers.emailmanager

# Logs prüfen
tail -f /tmp/email_manager.log
tail -f /tmp/email_manager_service.log
```

**Service stoppen:**

```bash
launchctl stop com.pioneers.emailmanager
launchctl unload ~/Library/LaunchAgents/com.pioneers.emailmanager.plist
```

---

## **Schritt 5: OpenCode Integration 🔗**

### **5.1 Skill laden**

```bash
# In deinem OpenCode:
skill name="email-automation"
```

### **5.2 Skill Befehle nutzen**

| Befehl | Beschreibung | Beispiel |
|--------|-------------|----------|
| `email check_inbox` | E-Mails abrufen und verarbeiten | `email check_inbox` |
| `email start_monitoring --interval 15` | Monitoring starten | `email start_monitoring --interval 15` |
| `email stop_monitoring` | Monitoring stoppen | `email stop_monitoring` |
| `email get_stats --days 30` | Statistiken | `email get_stats --days 30` |
| `email get_unread --limit 10` | Ungelesene E-Mails | `email get_unread --limit 10` |
| `email get_high_priority --min 7` | Hochpriorisiert | `email get_high_priority --min 7` |
| `email get_by_category work --limit 5` | Nach Kategorie | `email get_by_category work --limit 5` |
| `email search "Projekt X" --days 7` | Suchen | `email search "Projekt X" --days 7` |

### **5.3 Beispiel-Session**

```
User: skill name="email-automation"
AI: ✅ Email Automation Skill geladen

User: email check_inbox
AI: ✅ Processed 5 new email(s):
     📧 Projekt-Update von Client A (work)
     📧 Rechnung Nr. 2024-001 (finance)
     📧 Tech Newsletter #45 (newsletter)
     
User: email get_stats --days 7
AI: 📊 E-Mail Statistics
   Total: 89
   Unread: 12
   Categories: work:34, finance:8, personal:15...

User: email get_unread
AI: 📬 Ungelesene E-Mails (5):
     📧 Dringend: Server-Ausfall (urgent)
     📧 Rechnung Nr. 2024-001 (finance)
     📧 Meeting-Einladung (work)
```

---

## **Schritt 6: Hooks einrichten 🎣**

Hooks erlaubt **automatische Aktionen**, wenn:
- ✅ Neue E-Mails eintreffen
- ✅ Hochpriorisierte E-Mails erkannt werden
- ✅ E-Mails bestimmten Kategorien zugewiesen werden

### **6.1 Hooks-Datei erstellen**

```bash
mkdir -p ~/.claude/hooks
touch ~/.claude/hooks/email_hooks.py
chmod +x ~/.claude/hooks/email_hooks.py
```

**Inhalt (Kopieren von `OPENCODE_INTEGRATION.md` oder erstellen):**

```python
#!/usr/bin/env python3
import sys
import os
import json
import logging
from datetime import datetime

sys.path.insert(0, '/Users/tobiasoberrauch/Repositories/aipioneers/email_config')

from email_manager import get_email_manager
from email_manager.categorizer import get_categorizer

logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler('/tmp/email_hooks.log'),
        logging.StreamHandler()
    ]
)
logger = logging.getLogger(__name__)

def on_new_email(email_data):
    """Wird bei neuer E-Mail aufgerufen"""
    logger.info(f"🆕 Neue E-Mail: {email_data.get('subject')}")
    return {"status": "processed"}

def on_high_priority(email_data, analysis):
    """Wird bei hochpriorisierter E-Mail aufgerufen"""
    logger.warning(f"⚠️ DRINGEND: {email_data.get('subject')} (Priorität: {analysis['priority']})")
    return {"status": "notified"}
```

### **6.2 Hooks aktivieren**

Füge in deine `~/.claude/settings.json` hinzu:

```json
{
  "hooks": {
    "email_hooks": {
      "path": "~/.claude/hooks/email_hooks.py",
      "events": [
        {"event": "email.new", "action": "on_new_email"},
        {"event": "email.high_priority", "action": "on_high_priority"}
      ]
    }
  }
}
```

---

## **Schritt 7: Regeln Anpassen ⚙️**

### **7.1 Vorhandene Regeln anzeigen**

```bash
python email_manager/skill.py list_rules
```

### **7.2 Regel aktivieren/deaktivieren**

```bash
# Regel aktivieren
python email_manager/skill.py enable_rule urgent_notification

# Regel deaktivieren
python email_manager/skill.py disable_rule auto_archive_newsletter
```

### **7.3 Eigene Regeln erstellen**

**Beispiel: Auto-Reply für Support-Anfragen**

Erstelle eine Datei `custom_rules.py`:

```python
import sys
sys.path.insert(0, '/Users/tobiasoberrauch/Repositories/aipioneers/email_config')

from email_manager import get_email_manager
from email_manager.actions import ActionRule

# Neue Regel erstellen
support_rule = ActionRule(
    name="forward_support_emails",
    description="Support-E-Mails an Team weiterleiten",
    conditions={
        'category': ['support'],
        'subject_patterns': [r'Support.*', r'.*Hilfe.*', r'.*Help.*']
    },
    actions=[
        {'type': 'forward', 'to': 'team@pioneers.ai'},
        {'type': 'mark_as_read'},
        {'type': 'notify', 'method': 'log'}
    ],
    priority=6,
    enabled=True
)

# Regel hinzufügen
manager = get_email_manager()
manager.actions.add_rule(support_rule)
print("✅ Regel hinzugefügt: forward_support_emails")
```

**Ausführen:**

```bash
python custom_rules.py
```

---

## **Schritt 8: Datenbank Nutzen 🗃️**

### **8.1 Datenbank-Datei**

Alle E-Mails werden in `email_manager.db` gespeichert (SQLite).

### **8.2 Datenbank abfragen**

```python
import sys
sys.path.insert(0, '/Users/tobiasoberrauch/Repositories/aipioneers/email_config')

from email_manager.database import EmailDatabase

db = EmailDatabase()

# Alle E-Mails der letzten 7 Tage
emails = db.search_emails(days=7, limit=50)

# Nach Kategorie
work_emails = db.get_emails_by_category('work', limit=20)

# Hochpriorisiert
high_prio = db.get_high_priority_emails(min_priority=7)

# Statistiken
stats = db.get_statistics()
print(f"Total: {stats['total']}, Unread: {stats['unread']}")

# Ungelesen
unread_count = db.get_unread_count()
```

---

## **Schritt 9: Beispiele für Agenten-Nutzung 🤖**

### **Beispiel 1: Tägliche Zusammenfassung**

```python
skill name="email-automation"

def daily_email_summary():
    """Tägliche E-Mail-Zusammenfassung"""
    stats = email.get_stats(days=1)
    unread = email.get_unread(limit=10)
    
    return f"""
    📧 TÄGLICHE E-MAIL-ZUSAMMENFASSUNG
    
    Statistiken:
    • Neue E-Mails: {stats.get('total', 0)}
    • Ungelesen: {stats.get('unread', 0)}
    • Hochprioritär: {sum(v for k, v in stats.get('priorities', {}).items() if int(k) >= 8)}
    
    Wichtige Kategorien:
    • Arbeit: {stats.get('categories', {}).get('work', 0)}
    • Finanzen: {stats.get('categories', {}).get('finance', 0)}
    • Dringend: {stats.get('categories', {}).get('urgent', 0)}
    
    Letzte ungelesene E-Mails:
    {chr(10).join([f'  • {e.get("subject", "Kein Betreff")}' for e in unread])}
    """
```

### **Beispiel 2: Dringende E-Mails erkennen**

```python
skill name="email-automation"

def check_urgent_emails():
    """Zeigt dringende E-Mails an"""
    urgent = email.get_high_priority(min_priority=8)
    
    if not urgent:
        return "✅ Keine dringenden E-Mails"
    
    output = "⚠️ DRINGENDE E-MAILS:\n\n"
    for mail in urgent:
        output += f"  • {mail['subject']} (Priorität: {mail['priority']})\n"
        output += f"    Von: {mail['from_address']}\n"
        output += f"    Kategorie: {mail['category']}\n\n"
    
    return output
```

### **Beispiel 3: E-Mails suchen**

```python
skill name="email-automation"

def find_emails(query):
    """Sucht nach E-Mails"""
    results = email.search(query, days=30, limit=10)
    
    if not results:
        return f"🔍 Keine E-Mails zu '{query}' gefunden"
    
    output = f"🔍 Suchergebnisse für '{query}':\n\n"
    for mail in results:
        output += f"  • {mail['subject']} ({mail['from_address']})\n"
        output += f"    Kategorie: {mail['category']} | Priorität: {mail['priority']}\n\n"
    
    return output
```

---

## **Schritt 10: Troubleshooting 🛠️**

### **🔍 Häufige Probleme & Lösungen:**

| Problem | Ursache | Lösung |
|---------|---------|--------|
| **IMAP login failed** | Falsches Passwort | Passwort in .env prüfen |
| **Connection timeout** | Server nicht erreichbar | Internetverbindung prüfen |
| **SSL errors** | Zertifikatsproblem | `ssl_context.check_hostname = False` (temporär) |
| **Database not found** | Datenbank fehlt | `touch email_manager.db` |
| **Module not found** | Pfad falsch | `sys.path.insert(0, '/Users/tobiasoberrauch/Repositories/aipioneers/email_config')` |
| **Too many connections** | Zu viele gleichzeitige Verbindungen | Verbindung schließen: `manager.client.disconnect()` |

### **🐞 Debug-Modus aktivieren:**

In `email_manager/client.py`:

```python
# Zeile ~20
logging.basicConfig(
    level=logging.DEBUG,  # Ändere von INFO zu DEBUG
    ...
)
```

**Logs prüfen:**

```bash
# E-Mail Manager Logs
tail -f /tmp/email_manager.log
tail -f /tmp/email_manager_service.log

# Hooks Logs
tail -f /tmp/email_hooks.log

# launchd Logs
tail -f /tmp/com.pioneers.emailmanager.log
```

### **🧪 Manueller IMAP-Test:**

```bash
# IMAP-Verbindung testen
openssl s_client -connect imap.hostinger.com:993

# Login testen (nach openssl-Verbindung)
a login tobiastest@pioneers.ai dein_passwort
```

---

## **🎯 ZUSAMMENFASSUNG: Was du jetzt hast**

✅ **Funktionsfähiges E-Mail-System**
- IMAP-Verbindung zu Hostinger
- KI-gestützte Kategorisierung (8 Kategorien)
- Prioritäts- und Stimmungsanalyse
- SQLite-Datenbank für Persistenz

✅ **Automatisierung**
- Vordefinierte Regeln (Newsletter archivieren, Dringend markieren, etc.)
- Hooks für automatische Trigger
- Monitoring als Service (launchd)

✅ **OpenCode Integration**
- Skill-basierte Nutzung (`email-automation`)
- CLI-Befehle
- Python-API für erweiterte Nutzung

✅ **Anpassbar**
- Eigene Regeln erstellen
- Hooks erweitern
- Kategorien anpassen

---

## **🚀 NÄCHSTE SCHRITTE**

### **🔥 Sofort:**
1. ✅ **Passwort ändern** (SOFORT!)
2. ✅ **.env Datei erstellen**
3. ✅ **System testen** mit `python test_email_setup.py`

### **📈 Heute:**
1. 🚀 **Monitoring starten** 
2. 🔧 **Erste Regeln testen**
3. 📊 **Statistiken prüfen**

### **🎯 Diese Woche:**
1. 🤖 **In deine OpenCode-Workflows integrieren**
2. 🎣 **Hooks anpassen** für deine Bedürfnisse
3. ⚙️ **Eigene Regeln erstellen**

### **🌟 Langfristig:**
1. 📈 **Selbstlernende Kategorisierung** (mit historischen Daten)
2. 🔄 **SMTP-Integration** für Auto-Reply und Weiterleitung
3. 📱 **Mobile Benachrichtigungen** (Slack, Discord, SMS)
4. 🤖 **KI-Integration** für intelligente Antwortvorschläge

---

## **📞 HILFE & SUPPORT**

### **Dokumentation:**
- `README.md` - Grundlegende Anleitung
- `OPENCODE_INTEGRATION.md` - Detaillierte Integration
- `QUICKSTART.md` - Diese Datei

### **Logs:**
- `/tmp/email_manager.log` - Haupt-Logs
- `/tmp/email_manager_service.log` - Service-Logs
- `/tmp/email_hooks.log` - Hooks-Logs

### **Debugging:**
```bash
# Python Debug-Modus
python -m pdb -c "import sys; sys.path.insert(0, '.'); from email_manager import get_email_manager; m = get_email_manager(); m.process_new_emails()"
```

---

## **🎉 HERZLICHEN GLÜCKWUNSCH!**

Du hast jetzt ein **vollständig autonomes E-Mail-Management-System**, das:

🎯 **Passiv dein Postfach überwacht**
🎯 **E-Mails intelligent kategorisiert**
🎯 **Prioritäten und Stimmungen erkennt**
🎯 **Automatisch Aktionen ausführt**
🎯 **Sich in deine OpenCode-Agenten integriert**

**Deine Agenten können jetzt dein E-Mail-Postfach autonom verwalten!** 🚀

---

*"Die Zukunft der E-Mail-Verwaltung ist autonom. Willkommen in der Zukunft."* 🤖
