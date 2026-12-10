from __future__ import annotations

from dataclasses import dataclass, field
from enum import Enum
import re
from typing import Optional


class Stage(str, Enum):
    GREETING = "greeting"
    VERIFY = "verify"
    OFFER = "offer"
    QUALIFICATION = "qualification"
    CALLBACK = "callback"
    DISQUALIFIED = "disqualified"
    TRANSFER = "transfer"
    HANDOFF = "handoff"


CHECKLIST = (
    "property_type",
    "ownership",
    "documents",
    "loan_amount",
    "occupation_income",
    "market_value",
    "tenure",
)


@dataclass
class ConversationState:
    conversation_id: str
    customer_name: str = "Customer"
    customer_verified: bool = False
    stage: Stage = Stage.GREETING
    language: str = "English"
    answers: dict[str, object] = field(default_factory=dict)
    eligibility_status: str = "pending"
    disqualification_reason: Optional[str] = None
    transfer_detected: bool = False
    callback_time: Optional[str] = None
    human_requested: bool = False
    final_handoff_permitted: bool = False
    history: list[dict[str, str]] = field(default_factory=list)

    @property
    def missing(self) -> list[str]:
        return [field_name for field_name in CHECKLIST if field_name not in self.answers]

    def add_answer(self, field_name: str, value: object) -> None:
        self.answers[field_name] = value

    def reassess(self) -> None:
        if self.transfer_detected:
            self.stage = Stage.TRANSFER
            self.eligibility_status = "transfer"
            return

        self.disqualification_reason = None
        self.final_handoff_permitted = False
        self.eligibility_status = "pending"

        property_type = str(self.answers.get("property_type", "")).lower()
        documents = str(self.answers.get("documents", "")).lower()
        income = str(self.answers.get("occupation_income", "")).lower()
        loan_amount = self.answers.get("loan_amount")
        tenure = self.answers.get("tenure")

        if "agricultural" in property_type:
            self.disqualification_reason = "Agricultural property is not eligible for this offer."
        elif "not available" in documents or "no" in documents:
            self.disqualification_reason = "Original property documents are unavailable."
        elif "cash" in income:
            self.disqualification_reason = "Income received in cash is not eligible for this offer."
        elif isinstance(loan_amount, (int, float)) and loan_amount > 7_500_000:
            self.disqualification_reason = None
        elif isinstance(tenure, (int, float)) and not 3 <= tenure <= 15:
            self.disqualification_reason = "The requested tenure must be between 3 and 15 years."

        if self.disqualification_reason:
            self.stage = Stage.DISQUALIFIED
            self.eligibility_status = "disqualified"
            self.final_handoff_permitted = False
            return

        if not self.missing:
            valid_amount = isinstance(loan_amount, (int, float)) and loan_amount <= 7_500_000
            valid_tenure = isinstance(tenure, (int, float)) and 3 <= tenure <= 15
            if valid_amount and valid_tenure:
                self.eligibility_status = "qualified"
                self.stage = Stage.HANDOFF
                self.final_handoff_permitted = True
            else:
                self.eligibility_status = "pending"
                self.stage = Stage.QUALIFICATION
        else:
            self.eligibility_status = "pending"
            if self.stage in (Stage.DISQUALIFIED, Stage.HANDOFF):
                self.stage = Stage.QUALIFICATION


def is_transfer_utterance(text: str) -> bool:
    normalized = text.lower()
    patterns = (
        r"existing loan", r"loan on (the|my|this) property", r"existing property loan",
        r"reduce.*emi", r"lower.*emi", r"refinan(?:ce|cing)", r"transfer.*(loan|property loan)",
        r"balance transfer", r"bt loan", r"existing.*lap",
    )
    return any(re.search(pattern, normalized) for pattern in patterns)


def parse_rupees(text: str) -> Optional[float]:
    normalized = text.lower().replace(",", "")
    match = re.search(r"(\d+(?:\.\d+)?)\s*(lakh|lac|lakhs|crore|cr)", normalized)
    if match:
        value = float(match.group(1))
        unit = match.group(2)
        return value * 10_000_000 if unit in ("crore", "cr") else value * 100_000
    match = re.search(r"(?:rs\.?|₹|rupees?)\s*(\d+(?:\.\d+)?)", normalized)
    if match:
        return float(match.group(1))
    matches = re.findall(r"\b(\d+(?:\.\d+)?)\b", normalized)
    if matches:
        candidates = [float(value) for value in matches]
        if len(candidates) == 1:
            value = candidates[0]
            if value < 100:
                return None
            return value
    return None


def parse_answers(text: str) -> dict[str, object]:
    normalized = text.lower()
    found: dict[str, object] = {}

    if re.search(r"\bagri(?:cultural|culture)?\b|कृषि|खेती", normalized):
        found["property_type"] = "Agricultural"
    elif re.search(r"\bindustrial\b|factory|फैक्ट्री", normalized):
        found["property_type"] = "Industrial"
    elif re.search(r"\bcommercial\b|shop|office|दुकान|कार्यालय", normalized):
        found["property_type"] = "Commercial"
    elif re.search(r"\bresidential\b|house|flat|घर|फ्लैट|मकान", normalized):
        found["property_type"] = "Residential"

    if re.search(r"sole|only me|single owner|अकेले|मेरे नाम", normalized):
        found["ownership"] = "Sole ownership"
    elif re.search(r"joint|family|partner|shared|जॉइंट|साझा", normalized):
        found["ownership"] = "Joint ownership"

    if re.search(r"original.{0,20}(available|ready|have|हैं)|do have|उपलब्ध", normalized) or re.search(r"\b(yes|haan|han)\b", normalized):
        found["documents"] = "Available"
    if re.search(r"(not available|no original|don.?t have|missing|नहीं हैं|उपलब्ध नहीं)", normalized):
        found["documents"] = "Not available"

    loan_context = re.search(r"(?:loan|borrow|lending|looking for|need)[^.!?]{0,45}", normalized)
    if loan_context:
        amount = parse_rupees(loan_context.group(0))
        if amount is not None:
            found["loan_amount"] = amount

    if re.search(r"\bcash\b|नकद", normalized):
        found["occupation_income"] = "Cash income"
    elif re.search(r"bank|salary|bank account|सैलरी|वेतन|बैंक", normalized):
        found["occupation_income"] = "Bank received income"

    tenure_match = re.search(r"(\d+(?:\.\d+)?)\s*(years?|yrs?|साल)", normalized)
    if tenure_match:
        found["tenure"] = float(tenure_match.group(1))

    market_match = re.search(r"market.{0,35}(?:value|worth)|(?:value|worth).{0,35}(?:market|property)", normalized)
    if market_match:
        market_value = parse_rupees(market_match.group(0))
        if market_value is not None:
            found["market_value"] = market_value

    return found
