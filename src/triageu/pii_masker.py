"""PII Masking module for TriageU (Risk R1 Mitigation).

Scrubs student/staff names, uOttawa 9-digit student IDs, email addresses,
and phone numbers before any ticket text is sent to an external LLM API.
Stores reversible token mappings inside the local PII Vault table.
"""

import re
from dataclasses import dataclass, field
from typing import Dict, List, Tuple


EMAIL_REGEX = re.compile(r"\b[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}\b")
STUDENT_ID_REGEX = re.compile(r"\b(?:300\d{6}|\d{9})\b")
PHONE_REGEX = re.compile(r"\b(?:\+?1[-.\s]?)?\(?\d{3}\)?[-.\s]?\d{3}[-.\s]?\d{4}\b")
NAME_PREFIX_REGEX = re.compile(
    r"(?:my name is|je m'appelle|name:|nom\s*:|regards,|cordialement,|merci,)\s+([A-ZÀ-Ÿ][a-zà-ÿ]+(?:\s+[A-ZÀ-Ÿ][a-zà-ÿ'-]+)+)",
    re.IGNORECASE,
)


@dataclass
class MaskResult:
    """Result of PII masking operation on an incoming ticket."""

    masked_text: str
    token_map: Dict[str, str] = field(default_factory=dict)
    pii_count: int = 0


def mask_ticket_pii(raw_text: str) -> MaskResult:
    """Mask personal identifiers in raw ticket text and return token mapping.

    Args:
        raw_text: Unmasked ticket subject and body text.

    Returns:
        MaskResult containing the scrubbed text, reversible token dictionary,
        and total count of masked entities.
    """
    if not raw_text:
        return MaskResult(masked_text="", token_map={}, pii_count=0)

    masked = raw_text
    token_map: Dict[str, str] = {}
    counter = 0

    def _replace_matches(
        pattern: re.Pattern[str], label: str, text: str, group_idx: int = 0
    ) -> Tuple[str, int]:
        """Replace regex pattern matches with indexed placeholder tokens."""
        nonlocal counter
        matches: List[str] = []
        for match in pattern.finditer(text):
            target = match.group(group_idx)
            if target not in matches:
                matches.append(target)

        updated = text
        for target in matches:
            counter += 1
            token = f"[{label}_{counter}]"
            token_map[token] = target
            updated = updated.replace(target, token)
        return updated, len(matches)

    masked, _ = _replace_matches(EMAIL_REGEX, "EMAIL", masked)
    masked, _ = _replace_matches(STUDENT_ID_REGEX, "STUDENT_ID", masked)
    masked, _ = _replace_matches(PHONE_REGEX, "PHONE", masked)
    masked, _ = _replace_matches(NAME_PREFIX_REGEX, "PERSON_NAME", masked, group_idx=1)

    return MaskResult(
        masked_text=masked,
        token_map=token_map,
        pii_count=counter,
    )
