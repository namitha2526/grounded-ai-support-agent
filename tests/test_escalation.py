"""
Unit tests for explicit escalation policy guard.
"""
from src.escalation import EscalationPolicyGuard
from src.intent_taxonomy import INTENT_REFUND_PAYMENT, INTENT_DELIVERY_DELAY

def test_escalation_financial_dispute():
    guard = EscalationPolicyGuard()
    eval_res = guard.evaluate(
        customer_text="My credit card was charged twice! Refund me!",
        intent=INTENT_REFUND_PAYMENT,
        intent_confidence=0.90
    )
    assert eval_res["decision"] == "ESCALATE"
    assert eval_res["trigger_rule"] == "financial_dispute"

def test_escalation_auto_handle_standard_delivery():
    guard = EscalationPolicyGuard()
    eval_res = guard.evaluate(
        customer_text="Where is my package delivery status?",
        intent=INTENT_DELIVERY_DELAY,
        intent_confidence=0.85,
        evidence_items=[{"similarity_score": 0.80}]
    )
    assert eval_res["decision"] == "AUTO-HANDLE"
    assert eval_res["escalation_reason"] is None
