"""
Unit tests and comprehensive regression test suite for unified support agent API.
"""
import pytest
from src.agent import AmazonSupportAgent
from src.intent_taxonomy import (
    INTENT_DELIVERY_DELAY, INTENT_REFUND_PAYMENT, INTENT_RETURN_EXCHANGE,
    INTENT_SELLER_DISPUTE, INTENT_ACCOUNT_LOGIN
)

@pytest.fixture(scope="module")
def agent():
    return AmazonSupportAgent()

def test_agent_handle_structured_output(agent):
    res = agent.handle("Where is my package tracking?")
    
    assert "intent" in res
    assert "intent_confidence" in res
    assert "alternatives" in res
    assert "response" in res
    assert "decision" in res
    assert res["decision"] in ["AUTO-HANDLE", "ESCALATE"]
    assert "evidence_ids" in res
    assert isinstance(res["evidence_ids"], list)

def test_task10_regression_return_exchange_intent(agent):
    """Task 10: 'How long do I have to return an item?' -> return_exchange_process"""
    res = agent.handle("How long do I have to return an item?")
    assert res["intent"] == INTENT_RETURN_EXCHANGE
    assert res["decision"] == "AUTO-HANDLE"
    assert len(res["response"]) > 15
    assert len(res["evidence_ids"]) > 0

def test_task10_regression_financial_dispute_intent(agent):
    """Task 10: 'I was charged twice for my order.' -> refund_payment_issue"""
    res = agent.handle("I was charged twice for my order.")
    assert res["intent"] == INTENT_REFUND_PAYMENT
    assert res["decision"] == "ESCALATE"
    assert "financial" in res["escalation_reason"].lower() or "payment" in res["escalation_reason"].lower()

def test_task10_regression_delivery_late_intent(agent):
    """Task 10: 'My package is late.' -> delivery_delay_tracking"""
    res = agent.handle("My package is late.")
    assert res["intent"] == INTENT_DELIVERY_DELAY
    assert res["decision"] == "AUTO-HANDLE"
    assert len(res["response"]) > 15

def test_task10_regression_account_login_intent(agent):
    """Task 10: 'I can't log into my account.' -> account_access_login"""
    res = agent.handle("I can't log into my account.")
    assert res["intent"] == INTENT_ACCOUNT_LOGIN
    assert res["decision"] == "ESCALATE"

def test_task10_regression_seller_dispute_intent(agent):
    """Task 10: 'The seller sent the wrong product and refuses to help.' -> seller_third_party_dispute"""
    res = agent.handle("The seller sent the wrong product and refuses to help.")
    assert res["intent"] == INTENT_SELLER_DISPUTE
    assert len(res["response"]) > 15
    assert len(res["evidence_ids"]) > 0

def test_regression_low_confidence_retrieval_escalate():
    """Task 10: Low-confidence / empty retrieval -> should escalate."""
    class DummyEmptyRetriever:
        def retrieve(self, query_text, top_k=20):
            return []

    dummy_agent = AmazonSupportAgent(retriever=DummyEmptyRetriever())
    res = dummy_agent.handle("Where is my package?")
    assert res["decision"] == "ESCALATE"
    assert "insufficient" in res["escalation_reason"].lower()

def test_regression_evidence_ids_present(agent):
    """Task 10: Retrieved evidence -> evidence IDs must be present in final output."""
    res = agent.handle("My package status says delivered but I have not received it.")
    assert isinstance(res["evidence_ids"], list)
    assert len(res["evidence_ids"]) > 0
    for eid in res["evidence_ids"]:
        assert isinstance(eid, str)
        assert len(eid) > 0
