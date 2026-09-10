"""
Phase 2I: Explicit Escalation Policy Layer (Upgraded).
Evaluates explicit policy rules, intent confidence, retrieval relevance scores,
security constraints, and response relevance checks to output deterministic decisions:
AUTO-HANDLE vs ESCALATE, along with explicit justification.
"""

from src.intent_taxonomy import (
    INTENT_REFUND_PAYMENT, INTENT_ACCOUNT_LOGIN, INTENT_SELLER_DISPUTE
)

RULE_FINANCIAL_DISPUTE = "financial_dispute"
RULE_ACCOUNT_SECURITY = "account_security"
RULE_THIRD_PARTY_DISPUTE = "third_party_dispute"
RULE_SENSITIVE_KEYWORD = "sensitive_keyword"
RULE_LOW_INTENT_CONFIDENCE = "low_intent_confidence"
RULE_LOW_RETRIEVAL_EVIDENCE = "low_retrieval_evidence"
RULE_RELEVANCE_FAILURE = "response_relevance_failure"
RULE_POLICY_STANDARD = "policy_standard_auto_handle"

class EscalationPolicyGuard:
    def __init__(self, min_intent_conf=0.15, min_evidence_score=0.25):
        self.min_intent_conf = min_intent_conf
        self.min_evidence_score = min_evidence_score

    def evaluate(self, customer_text, intent, intent_confidence, evidence_items=None, relevance_valid=True):
        text_lower = customer_text.lower()

        # Rule 1: Account Security & Access Lock
        if intent == INTENT_ACCOUNT_LOGIN or any(k in text_lower for k in ["locked", "hack", "stolen credit card", "2fa", "otp", "password reset", "without my permission"]):
            return {
                "decision": "ESCALATE",
                "escalation_reason": "Account access and security credentials require direct private verification.",
                "trigger_rule": RULE_ACCOUNT_SECURITY
            }

        # Rule 2: Financial Dispute & Double Charge Refunds
        if intent == INTENT_REFUND_PAYMENT or any(k in text_lower for k in ["double charge", "charged twice", "bank charge", "unauthorized charge", "credit card refund"]):
            return {
                "decision": "ESCALATE",
                "escalation_reason": "Financial payment disputes and bank refunds require human billing agent authorization.",
                "trigger_rule": RULE_FINANCIAL_DISPUTE
            }

        # Rule 3: Third-Party Marketplace Vendor Dispute (Fraud/Fake/Severe)
        if any(k in text_lower for k in ["fake seller", "counterfeit", "unresponsive vendor"]):
            return {
                "decision": "ESCALATE",
                "escalation_reason": "Third-party marketplace disputes require seller investigation escalation.",
                "trigger_rule": RULE_THIRD_PARTY_DISPUTE
            }

        # Rule 4: Sensitive / Escalation Keywords
        sensitive_keywords = ["attorney", "lawyer", "legal", "supervisor", "manager", "better business bureau", "bbb"]
        if any(w in text_lower for w in sensitive_keywords):
            return {
                "decision": "ESCALATE",
                "escalation_reason": "Message contains explicit request for supervisor or legal escalation.",
                "trigger_rule": RULE_SENSITIVE_KEYWORD
            }

        # Rule 5: Low Intent Confidence
        if intent_confidence < self.min_intent_conf:
            return {
                "decision": "ESCALATE",
                "escalation_reason": f"Intent classification confidence ({intent_confidence:.2f}) is below threshold ({self.min_intent_conf}).",
                "trigger_rule": RULE_LOW_INTENT_CONFIDENCE
            }

        # Rule 6: Insufficient Retrieval Evidence
        top_score = 0.0
        if evidence_items and len(evidence_items) > 0:
            top_score = evidence_items[0].get("reranker_score", evidence_items[0].get("similarity_score", evidence_items[0].get("retrieval_score", 0.0)))

        if evidence_items is not None and top_score < self.min_evidence_score:
            return {
                "decision": "ESCALATE",
                "escalation_reason": f"Historical retrieval evidence score ({top_score:.2f}) is insufficient for grounded auto-response.",
                "trigger_rule": RULE_LOW_RETRIEVAL_EVIDENCE
            }

        # Rule 7: Response Relevance Check Failure
        if not relevance_valid:
            return {
                "decision": "ESCALATE",
                "escalation_reason": "Generated response failed relevance/grounding verification against query and evidence.",
                "trigger_rule": RULE_RELEVANCE_FAILURE
            }

        # Default Rule: Auto-handle standard query
        return {
            "decision": "AUTO-HANDLE",
            "escalation_reason": None,
            "trigger_rule": RULE_POLICY_STANDARD
        }
