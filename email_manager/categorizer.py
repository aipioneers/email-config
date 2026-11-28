"""
E-Mail Kategorisierer - Automatische Klassifizierung von E-Mails

Kategorisiert E-Mails in:
- Arbeit/Projekte (work, projects)
- Finanzen/Rechnungen (finance, invoices)
- Persönlich (personal)
- Newsletter/Marketing (newsletter)
- Spam/Junk (spam)
- Dringend (urgent)
- Wichtig (important)
- Zu lesen (to_read)
"""

import re
from typing import List, Dict, Optional, Any
from dataclasses import dataclass
from datetime import datetime, timedelta
import logging

logger = logging.getLogger(__name__)


@dataclass
class EmailCategory:
    """Definiert eine E-Mail Kategorie"""
    name: str
    display_name: str
    description: str
    keywords: List[str] = None
    sender_domains: List[str] = None
    subject_patterns: List[str] = None
    priority: int = 0  # 0-10
    color: str = "#000000"
    icon: str = "📧"


# Definierte Kategorien
CATEGORIES = {
    "urgent": EmailCategory(
        name="urgent",
        display_name="Dringend",
        description="E-Mails die sofortige Aufmerksamkeit erfordern",
        keywords=["drings", "sofort", "ASAP", "urgent", "important", "Frist", "deadline", "Rechnung fällig"],
        subject_patterns=[r"Re:.*", r"FW:.*", r"Antwort:.*"],
        priority=10,
        color="#FF0000",
        icon="⚠️"
    ),
    "work": EmailCategory(
        name="work",
        display_name="Arbeit",
        description="Berufliche E-Mails und Projekte",
        keywords=["Projekt", "Meeting", "Besprechung", "Kunde", "Client", "Offer", "Angebot", "Vertrag", "quis", "pioneers"],
        sender_domains=["pioneers.ai", "audius", "github.com", "gitlab.com"],
        priority=8,
        color="#0066CC",
        icon="💼"
    ),
    "finance": EmailCategory(
        name="finance",
        display_name="Finanzen",
        description="Rechnungen, Zahlungen, Bankangelegenheiten",
        keywords=["Rechnung", "Invoice", "Zahlung", "Payment", "Bank", "Konto", "Steuer", "MwSt", "€", "$"],
        sender_domains=["paypal.com", "stripe.com", "bank", "sparkasse", "commerzbank", "deutsche-bank"],
        priority=7,
        color="#00AA00",
        icon="💰"
    ),
    "personal": EmailCategory(
        name="personal",
        display_name="Privat",
        description="Persönliche E-Mails von Freunden und Familie",
        sender_domains=["gmail.com", "googlemail.com", "yahoo.com", "web.de", "gmx.de"],
        priority=5,
        color="#AA00AA",
        icon="🏠"
    ),
    "newsletter": EmailCategory(
        name="newsletter",
        display_name="Newsletter",
        description="Newsletter und Marketing E-Mails",
        keywords=["Newsletter", "Update", "Neuigkeiten", "Angebot", "Deal", "Sale", "Rabatt"],
        subject_patterns=[r".*Newsletter.*", r".*Update.*", r".*Weekly.*", r".*Monthly.*"],
        priority=2,
        color="#888888",
        icon="📰"
    ),
    "spam": EmailCategory(
        name="spam",
        display_name="Spam",
        description="Ungewünschte E-Mails",
        keywords=["Viagra", "casino", "win", "winner", "free", "kostenlos", "Gewinnspiel", "connect", "verify", "account"],
        sender_domains=[" Viola", "meds"],
        priority=1,
        color="#990000",
        icon="🗑️"
    ),
    "to_read": EmailCategory(
        name="to_read",
        display_name="Zu lesen",
        description="E-Mails die später gelesen werden sollen",
        priority=3,
        color="#FFAA00",
        icon="📚"
    ),
    "important": EmailCategory(
        name="important",
        display_name="Wichtig", 
        description="Wichtige E-Mails zur sécurité",
        priority=9,
        color="#FF6600",
        icon="⭐"
    )
}


class EmailCategorizer:
    """
    Automatischer E-Mail Kategorisierer
    """
    
    def __init__(self):
        self.categories = CATEGORIES
        self._compile_patterns()
    
    def _compile_patterns(self):
        """Kompiliert Regex-Patterns für bessere Performance"""
        for category_name, category in self.categories.items():
            compiled_patterns = []
            
            # Keywords als Regex
            if category.keywords:
                for keyword in category.keywords:
                    compiled_patterns.append(re.compile(rf'\b{re.escape(keyword)}\b', re.IGNORECASE))
            
            # Subject Patterns
            if category.subject_patterns:
                for pattern in category.subject_patterns:
                    compiled_patterns.append(re.compile(pattern, re.IGNORECASE))
            
            category._compiled_patterns = compiled_patterns
            
            # Sender Domains als Regex
            if category.sender_domains:
                domain_patterns = []
                for domain in category.sender_domains:
                    domain_patterns.append(re.compile(rf'@{re.escape(domain)}$', re.IGNORECASE))
                category._domain_patterns = domain_patterns
            else:
                category._domain_patterns = []
    
    def categorize(self, email_message) -> Dict[str, Any]:
        """
        Kategorisiert eine E-Mail und gibt Kategorien mit Confidence zurück
        """
        if not email_message:
            return {"category": "unknown", "confidence": 0}
        
        # Extrahiere relevanten Text für die Kategorisierung
        subject = email_message.subject or ""
        from_address = email_message.from_address or ""
        body = email_message.body or ""
        
        # Erstelle eine kombinierte Text-Darstellung
        text_content = f"{subject} {from_address} {body[:500]}"  # Nur erste 500 Zeichen
        
        # Bewerte jede Kategorie
        category_scores = {}
        for category_name, category in self.categories.items():
            score = self._calculate_score(text_content, from_address, category)
            if score > 0:
                category_scores[category_name] = score
        
        # Normalisiere Scores
        if category_scores:
            max_score = max(category_scores.values())
            for category_name in category_scores:
                category_scores[category_name] = category_scores[category_name] / max_score
        
        # Wähle die beste Kategorie
        if category_scores:
            best_category = max(category_scores, key=category_scores.get)
            return {
                "category": best_category,
                "confidence": category_scores[best_category],
                "all_scores": category_scores
            }
        
        return {"category": "unknown", "confidence": 0}
    
    def _calculate_score(self, text: str, from_address: str, category: EmailCategory) -> float:
        """Berechnet den Score für eine bestimmte Kategorie"""
        score = 0.0
        
        # Prüfe Sender Domains
        for domain_pattern in category._domain_patterns:
            if domain_pattern.search(from_address):
                score += 3.0  # Hohe Gewichtung für Sender-Domain
        
        # Prüfe Keywords und Patterns im Text
        for pattern in category._compiled_patterns:
            if pattern.search(text):
                score += 1.0
        
        # Priorität der Kategorie als Basis-Score
        score += category.priority * 0.1
        
        return score
    
    def categorize_batch(self, emails: List) -> List[Dict[str, Any]]:
        """Kategorisiert mehrere E-Mails"""
        return [self.categorize(email) for email in emails]
    
    def get_category(self, category_name: str) -> Optional[EmailCategory]:
        """Holt eine bestimmte Kategorie"""
        return self.categories.get(category_name)
    
    def get_all_categories(self) -> Dict[str, EmailCategory]:
        """Gibt alle verfügbaren Kategorien zurück"""
        return self.categories
    
    def analyze_sentiment(self, email_message) -> str:
        """
        Einfache Stimmungsanalyse (positiv/neutral/negativ)
        """
        if not email_message or not email_message.body:
            return "neutral"
        
        text = email_message.body.lower()
        
        # Negative Wörter
        negative_words = [
            "problem", "fehler", "error", "falsch", "schlecht", "unzufrieden",
            "abgelehnt", "storniert", "abgebrochen", "nein", "nicht möglich",
            "urgent", "drings", "sofort", "frist", "deadline verpasst"
        ]
        
        # Positive Wörter  
        positive_words = [
            "danke", "thank", "gut", "erfolg", "success", "bestätigt", "ja",
            "akzeptiert", "perfekt", "wunderbar", "toll", "great", "excellent"
        ]
        
        negative_count = sum(1 for word in negative_words if word in text)
        positive_count = sum(1 for word in positive_words if word in text)
        
        if negative_count > positive_count:
            return "negative"
        elif positive_count > negative_count:
            return "positive"
        else:
            return "neutral"
    
    def calculate_priority(self, email_message, category_result: Dict[str, Any]) -> int:
        """
        Berechnet die Priorität einer E-Mail (0-10)
        """
        if not email_message:
            return 0
        
        priority = 0
        
        # Kategorie-Priorität
        category_name = category_result.get("category", "unknown")
        category = self.get_category(category_name)
        if category:
            priority += category.priority * 0.3
        
        # Stimmungsanalyse
        sentiment = self.analyze_sentiment(email_message)
        if sentiment == "negative":
            priority += 3
        elif sentiment == "positive":
            priority += 1
        
        # Dringlichkeitsindikatoren im Betreff
        subject = email_message.subject or ""
        urgent_keywords = ["drings", "urgent", "ASAP", "sofort", "Frist", "deadline"]
        if any(keyword.lower() in subject.lower() for keyword in urgent_keywords):
            priority += 4
        
        # Re: oder FW: in Betreff (Antworten haben oft höhere Priorität)
        if subject.lower().startswith(("re:", "aw:", "fw:")):
            priority += 2
        
        # Persönliche Ansprache
        body = email_message.body or ""
        if "Tobias" in body or "Herr Oberrauch" in body:
            priority += 2
        
        # Begrenze auf 0-10
        return min(max(int(priority), 0), 10)
    
    def full_analysis(self, email_message) -> Dict[str, Any]:
        """
        Komplette Analyse einer E-Mail:
        - Kategorisierung
        - Stimmungsanalyse  
        - Prioritätsberechnung
        """
        if not email_message:
            return {}
        
        # Kategorisierung
        category_result = self.categorize(email_message)
        
        # Stimmungsanalyse
        sentiment = self.analyze_sentiment(email_message)
        
        # Prioritätsberechnung
        priority = self.calculate_priority(email_message, category_result)
        
        return {
            **category_result,
            "sentiment": sentiment,
            "priority": priority
        }


# Einfache Factory-Funktion
def get_categorizer() -> EmailCategorizer:
    """Erstellt einen neuen EmailCategorizer"""
    return EmailCategorizer()
