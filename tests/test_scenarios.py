from fastapi.testclient import TestClient

from app.main import app
from app.state import ConversationState, Stage, is_transfer_utterance, parse_answers


client = TestClient(app)


def create_call():
    response = client.post("/conversations", json={"customer_name": "Ramesh", "language": "English"})
    assert response.status_code == 200
    return response.json()["conversation_id"]


def test_01_eligible_end_to_end():
    call_id = create_call()
    result = client.post(f"/conversations/{call_id}/answers", json={
        "property_type": "Residential", "ownership": "Sole ownership", "documents": "Available",
        "loan_amount": 4000000, "occupation_income": "Salaried; bank", "market_value": 10000000,
        "tenure": 10,
    }).json()
    assert result["final_handoff_permitted"] is True


def test_02_agricultural():
    call_id = create_call()
    result = client.post(f"/conversations/{call_id}/answers", json={"property_type": "Agricultural"}).json()
    assert result["stage"] == "disqualified"


def test_03_cash_income():
    call_id = create_call()
    result = client.post(f"/conversations/{call_id}/answers", json={"occupation_income": "Cash income"}).json()
    assert result["stage"] == "disqualified"


def test_04_documents_unavailable():
    call_id = create_call()
    result = client.post(f"/conversations/{call_id}/answers", json={"documents": "Not available"}).json()
    assert result["stage"] == "disqualified"


def test_05_amount_over_limit():
    state = ConversationState("amount")
    state.add_answer("loan_amount", 8000000)
    state.reassess()
    assert state.stage != Stage.HANDOFF
    assert state.final_handoff_permitted is False


def test_06_existing_loan_transfer():
    state = ConversationState("transfer")
    state.transfer_detected = is_transfer_utterance("I want to reduce my current EMI")
    state.reassess()
    assert state.stage == Stage.TRANSFER


def test_07_out_of_order_answers():
    parsed = parse_answers("The tenure is 12 years and it is a commercial shop")
    assert parsed["tenure"] == 12
    assert parsed["property_type"] == "Commercial"


def test_08_changes_earlier_answer():
    state = ConversationState("correction")
    state.add_answer("property_type", "Agricultural")
    state.reassess()
    state.add_answer("property_type", "Residential")
    state.disqualification_reason = None
    state.reassess()
    assert state.stage != Stage.DISQUALIFIED


def test_09_interrupt_safely():
    call_id = create_call()
    client.post(f"/conversations/{call_id}/utterance", json={"utterance": "Yes, this is Ramesh"}).json()
    result = client.post(f"/conversations/{call_id}/utterance", json={"utterance": "Wait, what is the offer?"}).json()
    assert "75 lakh" in result["agent_response"]


def test_10_unclear_response():
    call_id = create_call()
    result = client.post(f"/conversations/{call_id}/utterance", json={"utterance": "I am not sure, maybe something"}).json()
    assert result["eligibility_status"] == "pending"


def test_11_hindi_parsing():
    parsed = parse_answers("यह residential मकान है और original documents उपलब्ध हैं")
    assert parsed["property_type"] == "Residential"
    assert parsed["documents"] == "Available"


def test_12_mixed_language():
    parsed = parse_answers("It's a residential flat, but income bank account se aata hai")
    assert parsed["property_type"] == "Residential"
    assert "Bank" in str(parsed["occupation_income"])


def test_13_refuses_answer():
    call_id = create_call()
    result = client.post(f"/conversations/{call_id}/utterance", json={"utterance": "I do not want to answer that"}).json()
    assert result["final_handoff_permitted"] is False


def test_14_callback_request():
    call_id = create_call()
    result = client.post(f"/conversations/{call_id}/utterance", json={"utterance": "I am busy, please call back later"}).json()
    assert result["stage"] == "callback"


def test_15_interest_rates():
    call_id = create_call()
    result = client.post(f"/conversations/{call_id}/utterance", json={"utterance": "What exact interest rate can you give me?"}).json()
    assert result["eligibility_status"] == "pending"


def test_16_contradictory_property_answers():
    state = ConversationState("contradiction")
    state.add_answer("property_type", "Residential")
    state.add_answer("property_type", "Agricultural")
    state.reassess()
    assert state.stage == Stage.DISQUALIFIED


def test_17_multiple_answers():
    parsed = parse_answers("It is residential, jointly owned, and 10 years")
    assert parsed["property_type"] == "Residential"
    assert parsed["ownership"] == "Joint ownership"
    assert parsed["tenure"] == 10


def test_18_wrong_person():
    call_id = create_call()
    result = client.post(f"/conversations/{call_id}/utterance", json={"utterance": "Wrong person, Ramesh is not here"}).json()
    assert result["customer_verified"] is False


def test_19_human_request():
    call_id = create_call()
    result = client.post(f"/conversations/{call_id}/utterance", json={"utterance": "Please connect me to a human representative"}).json()
    assert result["eligibility_status"] == "pending"


def test_20_bad_stt_transcript():
    call_id = create_call()
    result = client.post(f"/conversations/{call_id}/utterance", json={"utterance": "residenchal house and original dockuments are ready"}).json()
    assert result["eligibility_status"] == "pending"
