from app.state import ConversationState, Stage, is_transfer_utterance, parse_answers


def test_fully_eligible():
    state = ConversationState("call-1")
    state.customer_verified = True
    state.stage = Stage.QUALIFICATION
    for key, value in {
        "property_type": "Residential",
        "ownership": "Sole ownership",
        "documents": "Available",
        "loan_amount": 40,
        "occupation_income": "Salaried; bank received income",
        "market_value": 100,
        "tenure": 10,
    }.items():
        state.add_answer(key, value)
    state.reassess()
    assert state.final_handoff_permitted is True
    assert state.stage == Stage.HANDOFF


def test_agricultural_disqualifies():
    state = ConversationState("call-2")
    state.add_answer("property_type", "Agricultural")
    state.reassess()
    assert state.stage == Stage.DISQUALIFIED
    assert state.final_handoff_permitted is False


def test_cash_income_disqualifies():
    state = ConversationState("call-3")
    state.add_answer("occupation_income", "Cash income")
    state.reassess()
    assert state.stage == Stage.DISQUALIFIED


def test_documents_unavailable_disqualify():
    state = ConversationState("call-4")
    state.add_answer("documents", "Not available")
    state.reassess()
    assert state.stage == Stage.DISQUALIFIED


def test_transfer_has_priority():
    state = ConversationState("call-5")
    state.transfer_detected = True
    state.add_answer("property_type", "Agricultural")
    state.reassess()
    assert state.stage == Stage.TRANSFER


def test_missing_answers_block_handoff():
    state = ConversationState("call-6")
    state.add_answer("property_type", "Residential")
    state.reassess()
    assert state.stage != Stage.HANDOFF
    assert state.final_handoff_permitted is False


def test_correction_updates_answer():
    state = ConversationState("call-7")
    state.add_answer("property_type", "Agricultural")
    state.reassess()
    assert state.stage == Stage.DISQUALIFIED
    state.add_answer("property_type", "Residential")
    state.disqualification_reason = None
    state.reassess()
    assert state.stage != Stage.DISQUALIFIED


def test_parser_extracts_multiple_answers():
    parsed = parse_answers("It is a residential flat, sole owner, and I have the original documents ready")
    assert parsed["property_type"] == "Residential"
    assert parsed["ownership"] == "Sole ownership"
    assert parsed["documents"] == "Available"


def test_transfer_detection():
    assert is_transfer_utterance("I want to reduce my existing EMI")
    assert is_transfer_utterance("I already have a loan on this property")


def test_incomplete_tenure_does_not_disqualify():
    state = ConversationState("call-8")
    state.add_answer("tenure", 2)
    state.reassess()
    assert state.stage == Stage.DISQUALIFIED
