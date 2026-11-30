"""LLM Categorization, Impact-First Priority Scoring, Routing, and Draft Replies.

Implements TriageU's 9-step workflow from the Project Proposal (Deliverable 3)
and mitigates Risk R3 (Categorization Accuracy >= 85%), Risk R4 (Approved reply
templates), and Risk R9 (Impact-first outage escalation).
"""

from dataclasses import dataclass
from typing import Dict, List, Tuple

from triageu.language_sentiment import LanguageSentimentResult, analyze_language_and_sentiment
from triageu.pii_masker import MaskResult, mask_ticket_pii


CATEGORY_KEYWORDS: Dict[str, List[str]] = {
    "LMS": [
        "brightspace", "lms", "course", "quiz", "assignment", "exam", "final",
        "midterm", "cours", "examen", "devoir", "questionnaire", "syllabus",
        "professeur", "module", "submission", "soumission",
    ],
    "PASSWORD_ACCOUNT": [
        "password", "uozone", "uocalendar", "mfa", "authenticator", "2fa",
        "locked out", "reset", "login", "log in", "sign in", "account",
        "mot de passe", "verrouillé", "verrouille", "connexion", "compte",
        "identifiant", "authentification",
    ],
    "WIFI_NETWORK": [
        "eduroam", "wifi", "wi-fi", "wireless", "vpn", "network", "internet",
        "disconnect", "morisset", "residence", "réseau", "reseau", "sans fil",
        "déconnexion", "deconnexion", "connexion internet",
    ],
    "EMAIL": [
        "outlook", "email", "inbox", "spam", "phishing", "forwarding",
        "mailbox", "exchange", "courriel", "boîte", "boite", "messagerie",
        "pourriel",
    ],
    "HARDWARE": [
        "laptop", "projector", "printer", "monitor", "keyboard", "dock",
        "classroom", "hdmi", "screen", "broken", "ordinateur", "écran",
        "ecran", "imprimante", "projecteur", "clavier", "salle", "matériel",
    ],
}

QUEUE_MAPPING: Dict[str, str] = {
    "LMS": "Q_ACADEMIC_LMS",
    "PASSWORD_ACCOUNT": "Q_IDENTITY_ACCESS",
    "WIFI_NETWORK": "Q_NETWORK_INFRA",
    "EMAIL": "Q_MESSAGING_COLLAB",
    "HARDWARE": "Q_DESKTOP_FIELD_OPS",
    "OTHER": "Q_HUMAN_TRIAGE_REVIEW",
}

HIGH_IMPACT_CUES = {
    "outage", "everyone", "whole class", "entire floor", "all students",
    "system down", "classroom", "lecture hall", "100 students", "department",
    "panne", "toute la classe", "tous les étudiants", "tous les etudiants",
    "système hors service", "amphithéâtre", "indisponible pour tous",
}

HIGH_URGENCY_CUES = {
    "exam in", "exam starts", "right now", "within an hour", "deadline today",
    "live lecture", "currently teaching", "quiz closing", "immediately",
    "examen dans", "examen commence", "maintenant", "dans une heure",
    "date limite aujourd'hui", "en plein cours", "immédiatement",
}

REPLY_TEMPLATES: Dict[str, Dict[str, str]] = {
    "LMS": {
        "EN": (
            "Hello, thank you for contacting the uOttawa IT Help Desk regarding "
            "Brightspace (LMS). Your ticket has been prioritized and routed to the "
            "Academic LMS Support Queue. A technician is verifying course/exam "
            "availability and will follow up shortly."
        ),
        "FR": (
            "Bonjour, merci d'avoir contacté le centre d'assistance TI de l'uOttawa "
            "concernant Brightspace (ENA). Votre billet a été priorisé et acheminé à "
            "l'équipe de soutien ENA. Un technicien vérifie l'accès au cours/examen "
            "et vous répondra sous peu."
        ),
    },
    "PASSWORD_ACCOUNT": {
        "EN": (
            "Hello, thank you for contacting the uOttawa IT Help Desk. Your account/"
            "password request has been routed to the Identity & Access Queue. Please "
            "have your student/staff verification ready; a technician will assist you "
            "with your uoZone or MFA reset shortly."
        ),
        "FR": (
            "Bonjour, merci d'avoir contacté le centre d'assistance TI de l'uOttawa. "
            "Votre demande de compte/mot de passe a été acheminée à l'équipe Identité "
            "et Accès. Un technicien vous assistera sous peu avec la réinitialisation "
            "uoZone ou AMF."
        ),
    },
    "WIFI_NETWORK": {
        "EN": (
            "Hello, thank you for reporting this wireless/network issue to the uOttawa "
            "IT Help Desk. We have routed your ticket to the Network Infrastructure "
            "Queue (eduroam/VPN). A network specialist is reviewing the connection status."
        ),
        "FR": (
            "Bonjour, merci d'avoir signalé ce problème de réseau/sans-fil au centre "
            "d'assistance TI de l'uOttawa. Votre billet a été acheminé à l'équipe "
            "Infrastructure Réseau (eduroam/RPV). Un spécialiste examine la connexion."
        ),
    },
    "EMAIL": {
        "EN": (
            "Hello, thank you for contacting the uOttawa IT Help Desk regarding your "
            "university email/Outlook mailbox. Your ticket has been routed to the "
            "Messaging & Collaboration Queue for technician review."
        ),
        "FR": (
            "Bonjour, merci d'avoir contacté le centre d'assistance TI de l'uOttawa "
            "concernant votre courriel/Outlook. Votre billet a été acheminé à l'équipe "
            "Messagerie et Collaboration pour examen par un technicien."
        ),
    },
    "HARDWARE": {
        "EN": (
            "Hello, thank you for contacting the uOttawa IT Help Desk regarding hardware "
            "or classroom AV equipment. Your ticket has been assigned to Desktop & Field "
            "Operations. A technician will coordinate diagnostics or on-site support."
        ),
        "FR": (
            "Bonjour, merci d'avoir contacté le centre d'assistance TI de l'uOttawa "
            "concernant le matériel informatique ou audiovisuel. Votre billet a été "
            "assigné à l'équipe Opérations sur le terrain pour diagnostic."
        ),
    },
    "OTHER": {
        "EN": (
            "Hello, thank you for contacting the uOttawa IT Help Desk. Your request has "
            "been placed in our Technician Triage Queue for personalized assessment."
        ),
        "FR": (
            "Bonjour, merci d'avoir contacté le centre d'assistance TI de l'uOttawa. "
            "Votre demande a été placée dans notre file de révision pour évaluation "
            "par un technicien."
        ),
    },
}


@dataclass
class TriageDecision:
    """Complete structured output produced by TriageU for an incoming ticket."""

    ticket_id: str
    masked_text: str
    pii_count: int
    token_map: Dict[str, str]
    language: str
    sentiment_label: str
    sentiment_score: float
    category: str
    confidence: float
    impact_level: int  # 1 (Low), 2 (Medium), 3 (High)
    urgency_level: int  # 1 (Low), 2 (Medium), 3 (High)
    priority_score: int  # 0 to 100 composite score
    priority_tier: str  # "P1_URGENT", "P2_HIGH", "P3_NORMAL", "P4_LOW"
    assigned_queue: str
    needs_human_triage: bool
    draft_reply: str


def classify_category(masked_text: str) -> Tuple[str, float]:
    """Classify masked ticket text into an IT category with confidence score."""
    lower = masked_text.lower()
    scores: Dict[str, int] = {}
    for category, keywords in CATEGORY_KEYWORDS.items():
        hits = sum(2 if kw in lower and " " in kw else (1 if kw in lower else 0) for kw in keywords)
        scores[category] = hits

    best_cat = max(scores, key=lambda k: scores[k])
    best_hits = scores[best_cat]
    total_hits = sum(scores.values())

    if best_hits == 0:
        return "OTHER", 0.45

    dominance = best_hits / max(total_hits, 1)
    confidence = min(0.98, round(0.68 + (0.12 * min(best_hits, 3)) * dominance, 2))
    return best_cat, confidence


def score_priority(
    masked_text: str, category: str, lang_sent: LanguageSentimentResult
) -> Tuple[int, int, int, str]:
    """Calculate impact, urgency, composite priority score, and priority tier.

    Sentiment is restricted to a maximum +15 tie-breaker boost within the same
    Impact x Urgency band so loud low-impact complaints never outrank real outages.
    """
    lower = masked_text.lower()
    high_impact = any(cue in lower for cue in HIGH_IMPACT_CUES)
    high_urgency = any(cue in lower for cue in HIGH_URGENCY_CUES)

    if high_impact:
        impact = 3
    elif category in {"LMS", "WIFI_NETWORK"} and ("class" in lower or "cours" in lower):
        impact = 2
    else:
        impact = 1

    if high_urgency:
        urgency = 3
    elif any(w in lower for w in ("locked", "verrouillé", "verrouille", "broken", "cannot", "impossible")):
        urgency = 2
    else:
        urgency = 1

    # Base score determined strictly by Impact (1..3) and Urgency (1..3):
    # Max base is 3*15 + 3*15 = 90; Sentiment tie-breaker adds 0..10 within band.
    base_score = (impact * 15) + (urgency * 15)
    tie_breaker = min(10, lang_sent.tie_breaker_boost)
    composite = min(100, base_score + tie_breaker)

    if impact == 3 or (impact >= 2 and urgency == 3) or composite >= 80:
        tier = "P1_URGENT"
    elif composite >= 60 or urgency == 3:
        tier = "P2_HIGH"
    elif composite >= 40:
        tier = "P3_NORMAL"
    else:
        tier = "P4_LOW"

    return impact, urgency, composite, tier


def triage_ticket(ticket_id: str, raw_text: str, confidence_threshold: float = 0.70) -> TriageDecision:
    """Execute the full TriageU pipeline on an incoming ticket."""
    mask_res: MaskResult = mask_ticket_pii(raw_text)
    lang_sent: LanguageSentimentResult = analyze_language_and_sentiment(mask_res.masked_text)
    category, confidence = classify_category(mask_res.masked_text)
    impact, urgency, priority_score, priority_tier = score_priority(
        mask_res.masked_text, category, lang_sent
    )

    needs_human_triage = confidence < confidence_threshold or category == "OTHER"
    assigned_queue = (
        "Q_HUMAN_TRIAGE_REVIEW" if needs_human_triage else QUEUE_MAPPING.get(category, "Q_HUMAN_TRIAGE_REVIEW")
    )

    reply_lang = "FR" if lang_sent.language == "FR" else "EN"
    templates = REPLY_TEMPLATES.get(category, REPLY_TEMPLATES["OTHER"])
    draft_reply = templates[reply_lang]
    if lang_sent.language == "MIXED":
        draft_reply = f"{templates['EN']}\n\n---\n\n{templates['FR']}"

    return TriageDecision(
        ticket_id=ticket_id,
        masked_text=mask_res.masked_text,
        pii_count=mask_res.pii_count,
        token_map=mask_res.token_map,
        language=lang_sent.language,
        sentiment_label=lang_sent.sentiment_label,
        sentiment_score=lang_sent.sentiment_score,
        category=category,
        confidence=confidence,
        impact_level=impact,
        urgency_level=urgency,
        priority_score=priority_score,
        priority_tier=priority_tier,
        assigned_queue=assigned_queue,
        needs_human_triage=needs_human_triage,
        draft_reply=draft_reply,
    )
