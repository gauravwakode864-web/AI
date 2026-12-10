from __future__ import annotations

import os
import re
import uuid
from pathlib import Path

from fastapi import FastAPI, HTTPException, Request
from fastapi.responses import HTMLResponse

from dotenv import load_dotenv

from app.models import AnswerUpdate, ConversationCreate, UtteranceRequest
from app.state import (
    CHECKLIST,
    ConversationState,
    Stage,
    is_transfer_utterance,
    parse_answers,
)

load_dotenv()

app = FastAPI(title="Aangan Capital LAP Voice Agent")
conversations: dict[str, ConversationState] = {}


@app.get("/health")
async def health():
    return {"status": "ok"}


@app.post("/conversations")
async def create_conversation(body: ConversationCreate):
    conversation_id = str(uuid.uuid4())
    state = ConversationState(
        conversation_id=conversation_id,
        customer_name=body.customer_name,
        language=body.language,
    )
    conversations[conversation_id] = state
    return {"conversation_id": conversation_id, "state": state_to_dict(state)}


@app.get("/conversations/{conversation_id}")
async def get_conversation(conversation_id: str):
    state = conversations.get(conversation_id)
    if not state:
        raise HTTPException(status_code=404, detail="Conversation not found")
    return state_to_dict(state)


@app.post("/conversations/{conversation_id}/answers")
async def update_answers(conversation_id: str, body: AnswerUpdate):
    state = conversations.get(conversation_id)
    if not state:
        raise HTTPException(status_code=404, detail="Conversation not found")
    for key, value in body.model_dump(exclude_none=True).items():
        state.add_answer(key, value)
    state.reassess()
    return state_to_dict(state)


@app.post("/conversations/{conversation_id}/utterance")
async def process_utterance(conversation_id: str, body: UtteranceRequest):
    state = conversations.get(conversation_id)
    if not state:
        raise HTTPException(status_code=404, detail="Conversation not found")

    if body.customer_name:
        state.customer_name = body.customer_name
    if body.language:
        state.language = body.language

    utterance = body.utterance.strip()
    state.history.append({"role": "customer", "text": utterance})

    normalized = utterance.lower()
    if is_transfer_utterance(normalized):
        state.transfer_detected = True
        state.reassess()
        agent_response = "A loan-transfer specialist will contact you shortly."
        state.history.append({"role": "agent", "text": agent_response})
        result = state_to_dict(state)
        result["agent_response"] = agent_response
        return result

    if re.search(r"\b(offer|how much|75 lakh|loan amount)\b", normalized) and not any(word in normalized for word in ("want", "need", "borrow")):
        agent_response = "Aangan Capital has a pre-approved Loan Against Property offer for existing customers of up to 75 lakh rupees."
        state.history.append({"role": "agent", "text": agent_response})
        result = state_to_dict(state)
        result["agent_response"] = agent_response
        return result

    if re.search(r"interest|rate|guarantee|approved|approval", normalized):
        agent_response = "Exact interest rates and approval will be decided by the senior loan specialist after verification. I cannot guarantee a rate or final approval."
        state.history.append({"role": "agent", "text": agent_response})
        result = state_to_dict(state)
        result["agent_response"] = agent_response
        return result

    if re.search(r"human|representative|agent|person", normalized):
        state.human_requested = True
        agent_response = "I understand. If you prefer, I can arrange for a senior loan specialist to call you."
        state.history.append({"role": "agent", "text": agent_response})
        result = state_to_dict(state)
        result["agent_response"] = agent_response
        return result

    if state.stage in (Stage.GREETING, Stage.VERIFY):
        if any(word in normalized for word in ("yes", "correct", "speaking", "haan", "han", "ji", "this is")):
            state.customer_verified = True
            state.stage = Stage.OFFER

    if any(word in normalized for word in ("busy", "later", "call back", "callback", "baad mein", "dubara", "phone back")):
        state.stage = Stage.CALLBACK

    for key, value in parse_answers(utterance).items():
        state.add_answer(key, value)

    state.reassess()

    if state.stage == Stage.DISQUALIFIED:
        agent_response = disqualification_response(state)
    elif state.stage == Stage.TRANSFER:
        agent_response = "A specialist for loan transfer will contact you shortly."
    elif state.stage == Stage.CALLBACK:
        agent_response = "No problem. What time would be convenient for us to call you back?"
    elif state.stage == Stage.OFFER:
        state.stage = Stage.QUALIFICATION
        agent_response = "Aangan Capital has a pre-approved Loan Against Property offer of up to 75 lakh rupees."
    elif state.stage == Stage.HANDOFF:
        agent_response = "I have collected all the details. A senior loan expert will call you shortly to confirm the next steps and exact terms."
    else:
        agent_response = next_question(state)

    state.history.append({"role": "agent", "text": agent_response})
    result = state_to_dict(state)
    result["agent_response"] = agent_response
    return result


def next_question(state: ConversationState) -> str:
    loan_amount = state.answers.get("loan_amount")
    if isinstance(loan_amount, (int, float)) and loan_amount > 7_500_000:
        return "This offer is limited to 75 lakh rupees. Would you like to proceed with 75 lakh?"

    if state.missing:
        prompts = {
            "property_type": "What type of property is it: residential, commercial, or industrial?",
            "ownership": "Is the property in your sole name or jointly owned?",
            "documents": "Are the original property documents available?",
            "loan_amount": "How much would you like to borrow, up to 75 lakh rupees?",
            "occupation_income": "Are you salaried or self-employed, and is your income received through a bank account?",
            "market_value": "What is the estimated current market value of the property?",
            "tenure": "How many years would you like for repayment, between 3 and 15 years?",
        }
        field = state.missing[0]
        if field == "loan_amount" and isinstance(state.answers.get("loan_amount"), (int, float)):
            amount = float(state.answers["loan_amount"])
            if amount > 7_500_000:
                return "This offer is limited to 75 lakh rupees. Would you like to proceed with 75 lakh?"
        return prompts[field]

    return "Please confirm the details once more."


def disqualification_response(state: ConversationState) -> str:
    reason = state.disqualification_reason or "the mandatory eligibility conditions are not met"
    if state.language.lower().startswith("hindi"):
        return f"Maaf kijiye, is offer ke liye {reason}"
    return f"Thank you for sharing that. Based on {reason} you do not meet the criteria for this specific offer at this time."


def state_to_dict(state: ConversationState) -> dict:
    return {
        "conversation_id": state.conversation_id,
        "customer_name": state.customer_name,
        "customer_verified": state.customer_verified,
        "stage": state.stage.value,
        "language": state.language,
        "answers": state.answers,
        "missing": state.missing,
        "eligibility_status": state.eligibility_status,
        "disqualification_reason": state.disqualification_reason,
        "transfer_detected": state.transfer_detected,
        "callback_time": state.callback_time,
        "human_requested": state.human_requested,
        "final_handoff_permitted": state.final_handoff_permitted,
        "history": state.history,
    }


@app.get("/dashboard", response_class=HTMLResponse)
async def dashboard():
    template_path = Path(__file__).resolve().parent.parent / "static" / "dashboard.html"
    return template_path.read_text(encoding="utf-8")


@app.get("/api/conversations")
async def list_conversations():
    return [state_to_dict(state) for state in conversations.values()]


@app.post("/retell/webhook")
async def retell_webhook(request: Request):
    payload = await request.json()
    event = payload.get("event")
    call = payload.get("call", {})
    call_id = str(call.get("call_id") or call.get("id") or uuid.uuid4())

    state = conversations.setdefault(call_id, ConversationState(call_id))

    if event == "call_started":
        state.stage = Stage.VERIFY
    elif event in ("call_ended", "call_analyzed"):
        state.history.append({"role": "system", "text": event})

    if event == "call_analyzed":
        state.history.extend(
            {"role": "system", "text": str(item)}
            for item in call.get("transcript", [])
        )

    return {"received": True}
