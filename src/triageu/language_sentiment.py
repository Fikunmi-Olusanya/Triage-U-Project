"""Bilingual (EN/FR) Language Detection and Sentiment Tie-Breaker Module.

Addresses uOttawa's bilingual ticket environment (Risk R14) and implements
sentiment scoring used strictly as a tie-breaker between equal-priority tickets
so loud complaints never outrank critical outages (Risk R9).
"""

import re
from dataclasses import dataclass


FRENCH_MARKERS = {
    "bonjour", "merci", "mon", "ma", "mes", "je", "ne", "pas", "plus",
    "accès", "acces", "mot", "passe", "connexion", "connecter", "cours",
    "examen", "problème", "probleme", "urgent", "impossible", "aide",
    "courriel", "réseau", "reseau", "ordinateur", "écran", "ecran",
    "depuis", "aujourd'hui", "cordialement", "salut", "panne", "bloqué",
}

ENGLISH_MARKERS = {
    "hello", "hi", "thanks", "my", "cannot", "can't", "unable", "login",
    "password", "reset", "locked", "access", "course", "exam", "problem",
    "issue", "urgent", "broken", "laptop", "screen", "wifi", "wireless",
    "network", "email", "outlook", "help", "please", "outage", "down",
}

NEGATIVE_SENTIMENT_CUES = {
    "frustrated", "unacceptable", "angry", "ridiculous", "terrible",
    "furious", "useless", "worst", "immediately", "asap", "panic",
    "inacceptable", "furieux", "horrible", "catastrophe", "panique",
    "urgent", "stressé", "stresse", "désespéré", "desespere", "bloqué",
}

POSITIVE_SENTIMENT_CUES = {
    "thanks", "thank", "appreciate", "kindly", "whenever",
    "merci", "cordialement", "svp", "s'il vous plaît",
}


@dataclass
class LanguageSentimentResult:
    """Output of language classification and sentiment analysis."""

    language: str  # "EN", "FR", or "MIXED"
    fr_ratio: float
    sentiment_label: str  # "NEGATIVE", "NEUTRAL", or "POSITIVE"
    sentiment_score: float  # -1.0 (very frustrated) to +1.0 (calm/polite)
    tie_breaker_boost: int  # 0 to 15 priority tie-breaker points


def analyze_language_and_sentiment(text: str) -> LanguageSentimentResult:
    """Detect ticket language (EN, FR, MIXED) and sentiment score.

    Args:
        text: Masked ticket text.

    Returns:
        LanguageSentimentResult with language code and tie-breaker score.
    """
    words = re.findall(r"[a-zA-Zà-ÿÀ-Ÿ']+", text.lower())
    if not words:
        return LanguageSentimentResult(
            language="EN",
            fr_ratio=0.0,
            sentiment_label="NEUTRAL",
            sentiment_score=0.0,
            tie_breaker_boost=0,
        )

    fr_hits = sum(1 for w in words if w in FRENCH_MARKERS)
    en_hits = sum(1 for w in words if w in ENGLISH_MARKERS)
    total_lang_hits = fr_hits + en_hits

    if total_lang_hits == 0:
        language = "EN"
        fr_ratio = 0.0
    else:
        fr_ratio = round(fr_hits / total_lang_hits, 3)
        if fr_hits > 0 and en_hits > 0 and 0.25 <= fr_ratio <= 0.75:
            language = "MIXED"
        elif fr_ratio > 0.5:
            language = "FR"
        else:
            language = "EN"

    neg_hits = sum(1 for w in words if w in NEGATIVE_SENTIMENT_CUES)
    pos_hits = sum(1 for w in words if w in POSITIVE_SENTIMENT_CUES)
    exclamation_bonus = min(text.count("!"), 3) * 0.15

    raw_sentiment = (pos_hits * 0.3) - (neg_hits * 0.45) - exclamation_bonus
    sentiment_score = round(max(-1.0, min(1.0, raw_sentiment)), 3)

    if sentiment_score <= -0.3:
        sentiment_label = "NEGATIVE"
        tie_breaker_boost = min(15, int(abs(sentiment_score) * 15))
    elif sentiment_score >= 0.25:
        sentiment_label = "POSITIVE"
        tie_breaker_boost = 0
    else:
        sentiment_label = "NEUTRAL"
        tie_breaker_boost = 3

    return LanguageSentimentResult(
        language=language,
        fr_ratio=fr_ratio,
        sentiment_label=sentiment_label,
        sentiment_score=sentiment_score,
        tie_breaker_boost=tie_breaker_boost,
    )
