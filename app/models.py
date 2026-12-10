from pydantic import BaseModel, Field
from typing import Optional


class UtteranceRequest(BaseModel):
    customer_name: Optional[str] = None
    utterance: str
    language: Optional[str] = None


class AnswerUpdate(BaseModel):
    property_type: Optional[str] = None
    ownership: Optional[str] = None
    documents: Optional[str] = None
    loan_amount: Optional[float] = None
    occupation_income: Optional[str] = None
    market_value: Optional[float] = None
    tenure: Optional[float] = None


class ConversationCreate(BaseModel):
    customer_name: str = "Customer"
    language: str = "English"
