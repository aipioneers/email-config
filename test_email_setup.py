#!/usr/bin/env python3
"""
Testskript für E-Mail-Setup
Führe dies aus um deine Konfiguration zu testen
"""

import sys
import os
from pathlib import Path

# Pfad zum email_config Verzeichnis
EMAIL_CONFIG_PATH = Path("/Users/tobiasoberrauch/Repositories/aipioneers/email_config")

# .env Datei prüfen
def check_env_file():
    """Prüft ob .env Datei existiert"""
    env_path = EMAIL_CONFIG_PATH / ".env"
    
    if not env_path.exists():
        print("❌ .env Datei nicht gefunden!")
        print(f"   Erwartet: {env_path}")
        print("   Lösung: cp .env.example .env && nano .env")
        return False
    
    # Prüfe ob alle benötigten Variablen vorhanden sind
    required_vars = ['EMAIL_ADDRESS', 'EMAIL_PASSWORD', 'IMAP_SERVER']
    
    with open(env_path, 'r') as f:
        content = f.read()
    
    missing_vars = []
    for var in required_vars:
        if f"{var}=" not in content:
            missing_vars.append(var)
    
    if missing_vars:
        print("❌ Fehlende Variablen in .env:")
        for var in missing_vars:
            print(f"   - {var}")
        print("   Lösung: Bearbeite .env Datei")
        return False
    
    print("✅ .env Datei ist korrektconfigured")
    return True


def create_sample_env():
    """Erstellt eine Beispiel .env Datei"""
    env_path = EMAIL_CONFIG_PATH / ".env"
    
    if env_path.exists():
        print("ℹ️ .env Datei existiert bereits")
        return False
    
    with open(env_path, 'w') as f:
        f.write("""# Hostinger IMAP Configuration
# ÄNDERE DIESE WERTE!

EMAIL_ADDRESS=tobias.oberrauch@pioneers.ai
EMAIL_PASSWORD=dein_neues_sicheres_passwort_hier_eintragen
IMAP_SERVER=imap.hostinger.com
IMAP_PORT=993
SMTP_SERVER=smtp.hostinger.com
SMTP_PORT=465

# Security Settings
EMAIL_FETCH_LIMIT=50
EMAIL_FETCH_DAYS=30
SSL_ENABLED=true
""")
    
    # Setze Berechtigungen
    os.chmod(env_path, 0o600)
    print(f"✅ Beispiel .env Datei erstellt: {env_path}")
    print("   ⚠️  BEARBEITE DIE DATEI MIT DEINEM PASSWORT!")
    return True


def test_email_connection():
    """Testet die E-Mail-Verbindung"""
    print("\n🔄 Teste E-Mail-Verbindung...")
    
    try:
        sys.path.insert(0, str(EMAIL_CONFIG_PATH))
        from email_manager.client import HostingerEmailClient, load_config_from_env
        
        # Konfiguration laden
        config = load_config_from_env()
        
        if not config.email_address or not config.email_password:
            print("❌ Keine gültige Konfiguration gefunden")
            print("   EMAIL_ADDRESS oder EMAIL_PASSWORD fehlt")
            return False
        
        # Client erstellen und testen
        client = HostingerEmailClient(config)
        
        print(f"   Verbindung zu {config.imap_server}...")
        
        if client.connect():
            print("✅ Verbindung erfolgreich!")
            
            # Hole Folder
            folders = client.list_folders()
            print(f"   Verfügbare Ordner: {len(folders)}")
            for folder in folders[:5]:  # Zeige erste 5
                print(f"     - {folder}")
            if len(folders) > 5:
                print(f"     ... und {len(folders) - 5} weitere")
            
            # Hole neue E-Mails
            emails = client.get_recent_emails(days=1, limit=3)
            print(f"   E-Mails der letzten 24h: {len(emails)}")
            for email in emails[:3]:
                print(f"     - {email.subject} ({email.from_address})")
            
            # Ungelesene E-Mails
            unread = client.get_unread_emails(limit=3)
            print(f"   Ungelesene E-Mails: {len(unread)}")
            
            client.disconnect()
            return True
        else:
            print("❌ Verbindung fehlgeschlagen")
            print("   Mögliche Ursachen:")
            print("   - Falsches Passwort")
            print("   - Server nicht erreichbar")
            print("   - SSL/Zertifikatsprobleme")
            return False
            
    except Exception as e:
        print(f"❌ Fehler beim Test: {e}")
        import traceback
        traceback.print_exc()
        return False


def test_categorizer():
    """Testet den Kategorisierer"""
    print("\n🔄 Teste Kategorisierer...")
    
    try:
        sys.path.insert(0, str(EMAIL_CONFIG_PATH))
        from email_manager.categorizer import EmailCategorizer, EmailCategory
        from email_manager.client import EmailMessage
        from datetime import datetime
        
        categorizer = EmailCategorizer()
        
        # Test E-Mails
        test_emails = [
            EmailMessage(
                message_id="test1",
                subject="Drings: Projekt Deadline verschoben",
                from_address="client@company.com",
                body="Sehr geehrter Herr Oberrauch, bitte reagieren Sie sofort auf diese dringende Anfrage."
            ),
            EmailMessage(
                message_id="test2", 
                subject="Rechnung Nr. 2024-001",
                from_address="billing@service.de",
                body="Ihre Rechnung über €1.200,00 ist fällig."
            ),
            EmailMessage(
                message_id="test3",
                subject="Tech Newsletter #45",
                from_address="newsletter@tech.com",
                body="Die neuesten Technologie-Updates..."
            )
        ]
        
        print("   Teste Kategorisierung:")
        for email in test_emails:
            result = categorizer.categorize(email)
            analysis = categorizer.full_analysis(email)
            print(f"     '{email.subject}'")
            print(f"       → Kategorie: {result['category']} ({result['confidence']:.2f})")
            print(f"       → Priorität: {analysis['priority']}")
            print(f"       → Stimmung: {analysis['sentiment']}")
        
        print("✅ Kategorisierer funktioniert!")
        return True
        
    except Exception as e:
        print(f"❌ Fehler: {e}")
        return False


def test_database():
    """Testet die Datenbank"""
    print("\n🔄 Teste Datenbank...")
    
    try:
        sys.path.insert(0, str(EMAIL_CONFIG_PATH))
        from email_manager.database import EmailDatabase
        
        # Datenbank erstellen
        db = EmailDatabase('test_email.db')
        
        # Test-Eintrag
        test_email = {
            'message_id': 'test_db_123',
            'subject': 'Test Email',
            'from_address': 'test@example.com',
            'to_addresses': '[]',
            'date': '2024-08-13T10:00:00',
            'body': 'Test body',
            'body_html': None,
            'folder': 'INBOX',
            'is_read': 0,
            'is_flagged': 0,
            'attachments': '[]',
            'category': 'work',
            'priority': 5,
            'sentiment': 'neutral',
            'labels': '[]'
        }
        
        # Speichern
        success = db.save_email(test_email)
        if success:
            print("   ✅ E-Mail gespeichert")
        
        # Abrufen
        retrieved = db.get_email('test_db_123')
        if retrieved:
            print("   ✅ E-Mail abgerufen")
        
        # Statistiken
        stats = db.get_statistics()
        print(f"   Statistiken: {stats.get('total', 0)} E-Mails")
        
        # Löschen
        db.delete_email('test_db_123')
        print("   ✅ Test-E-Mail gelöscht")
        
        # Cleanup
        if os.path.exists('test_email.db'):
            os.remove('test_email.db')
        
        print("✅ Datenbank funktioniert!")
        return True
        
    except Exception as e:
        print(f"❌ Fehler: {e}")
        return False


def test_full_system():
    """Testet das komplette System"""
    print("\n🔄 Teste komplettles System...")
    
    try:
        sys.path.insert(0, str(EMAIL_CONFIG_PATH))
        from email_manager import get_email_manager
        
        manager = get_email_manager()
        
        # E-Mails abrufen und verarbeiten
        print("  nis E-Mails und kategorisiere...")
        emails = manager.process_new_emails()
        print(f"   ✅ {len(emails)} E-Mails verarbeitet")
        
        # Statistiken
        stats = manager.get_statistics()
        print(f"   Statistiken: {stats.get('total', 0)} E-Mails gesamt")
        
        # Ungelesene
        unread = manager.monitor.get_unread_count()
        print(f"   Ungelesen: {unread}")
        
        # Hochpriorisiert
        high_prio = manager.monitor.get_high_priority_emails(min_priority=7, limit=5)
        print(f"   Hochpriorisiert: {len(high_prio)}")
        
        print("✅ Komplettes System funktioniert!")
        return True
        
    except Exception as e:
        print(f"❌ Fehler: {e}")
        import traceback
        traceback.print_exc()
        return False


def main():
    """Hauptfunktion"""
    print("=" * 60)
    print("🧪 E-MAIL AUTOMATION SETUP-TEST")
    print("=" * 60)
    
    # 1. .env Datei prüfen/erstellen
    if not check_env_file():
        print("\n📝 .env Datei wird erstellt...")
        create_sample_env()
        print("\n⚠️  BEARBEITE DIE .env DATEI MIT DEINEM PASSWORT!")
        print("   Dann führe dieses Skript erneut aus.")
        return
    
    # 2. E-Mail-Verbindung testen
    connection_ok = test_email_connection()
    
    if not connection_ok:
        print("\n❌ Verbindungstest fehlgeschlagen!")
        print("   Bitte prüfe:")
        print("   1. .env Datei auf korrekte Anmeldedaten")
        print("   2. Internetverbindung")
        print("   3. Hostinger IMAP-Server ist erreichbar")
        print("   4. SSL-Zertifikate sind gültig")
        print("\n   Tipp: Teste manuell mit:")
        print("   openssl s_client -connect imap.hostinger.com:993")
        return
    
    # 3. Kategorisierer testen
    categorizer_ok = test_categorizer()
    
    # 4. Datenbank testen
    database_ok = test_database()
    
    # 5. Komplettes System testen
    system_ok = test_full_system()
    
    # Zusammenfassung
    print("\n" + "=" * 60)
    print("📊 ZUSAMMENFASSUNG")
    print("=" * 60)
    
    tests = [
        ("E-Mail-Verbindung", connection_ok),
        ("Kategorisierer", categorizer_ok),
        ("Datenbank", database_ok),
        ("Komplettes System", system_ok)
    ]
    
    all_passed = all(result for _, result in tests)
    
    for name, passed in tests:
        status = "✅ PASS" if passed else "❌ FAIL"
        print(f"   {status} - {name}")
    
    print("=" * 60)
    
    if all_passed:
        print("\n🎉 ALLE TESTS BESTANDEN!")
        print("\n🚀 Nächste Schritte:")
        print("   1. Starte das Monitoring:")
        print("      python -c \"import sys; sys.path.insert(0, '.'); from email_manager import get_email_manager; get_email_manager().start_monitoring(10)\"")
        print("\n   2. Lade den Skill in OpenCode:")
        print("      skill name=\"email-automation\"")
        print("\n   3. Utilisiere die CLI:")
        print("      python email_manager/skill.py check_inbox")
        print("      python email_manager/skill.py get_stats")
        print("      python email_manager/skill.py start_monitoring --interval 15")
    else:
        print("\n❌ EINIGE TESTS FEHLGESCHLAGEN")
        print("   Bitte behebe die Probleme und führe das Skript erneut aus.")


if __name__ == "__main__":
    main()
