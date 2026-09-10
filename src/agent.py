"""
Phase 2J: Complete Unified Customer Support Agent API (Upgraded).
Main API entry point: agent.handle(customer_message, conversation_context)
Integrates Intent Classification, Qwen Dense Retrieval, BGE Reranking,
Explicit Escalation Policy, Grounded RAG Generation, and Response Relevance Verification.
"""
import os
from src.config import DATA_PROCESSED_DIR
from src.intent_classifier import MainIntentClassifier
from src.retrieval import FAISSRetriever
from src.reranker import BGEReranker
from src.escalation import EscalationPolicyGuard
from src.generator import GroundedRAGGenerator

class AmazonSupportAgent:
    def __init__(self, retriever=None, reranker=None, classifier=None, guard=None, generator=None):
        self.classifier = classifier or MainIntentClassifier()
        self.retriever = retriever or FAISSRetriever(auto_load=True)
        if getattr(self.retriever, 'index', None) is None and hasattr(self.retriever, 'load'):
            index_path = os.path.join(DATA_PROCESSED_DIR, "faiss.index")
            metadata_path = os.path.join(DATA_PROCESSED_DIR, "retrieval_corpus.json")
            if os.path.exists(index_path) and os.path.exists(metadata_path):
                self.retriever.load(index_path, metadata_path)
        self.reranker = reranker or BGEReranker()
        self.guard = guard or EscalationPolicyGuard()
        self.generator = generator or GroundedRAGGenerator()

    def handle(self, customer_message, conversation_context=None):
        """
        Main entry point for handling incoming customer support messages.
        
        Args:
            customer_message (str): Current inbound customer message text.
            conversation_context (list, optional): Previous conversation turn history.
            
        Returns:
            dict: Structured JSON output complying with Hiver assignment specification:
            {
                "intent": str,
                "intent_confidence": float,
                "alternatives": list of dict,
                "response": str,
                "decision": "AUTO-HANDLE" | "ESCALATE",
                "escalation_reason": str | None,
                "evidence_ids": list of str
            }
        """
        # Step 1: Intent Classification
        clf_result = self.classifier.classify(customer_message, conversation_context)
        intent = clf_result["intent"]
        confidence = clf_result["confidence"]
        alternatives = clf_result.get("alternatives", [])
        
        # Step 2: Dense Vector Retrieval (Top 20)
        candidates = self.retriever.retrieve(customer_message, top_k=20)
        
        # Step 3: Cross-Encoder Reranking (Top 3)
        top_evidence = self.reranker.rerank(customer_message, candidates, top_n=3)
        evidence_ids = [str(item["conversation_id"]) for item in top_evidence]
        
        # Step 4: Initial Escalation Policy Evaluation
        escalation_eval = self.guard.evaluate(
            customer_text=customer_message,
            intent=intent,
            intent_confidence=confidence,
            evidence_items=top_evidence,
            relevance_valid=True
        )
        
        # Step 5: Grounded Response Generation
        response_text = self.generator.generate(
            customer_text=customer_message,
            intent=intent,
            evidence_items=top_evidence,
            escalation_decision=escalation_eval,
            conversation_context=conversation_context
        )

        # Step 6: Task 7 - Response Relevance Verification
        if escalation_eval["decision"] == "AUTO-HANDLE":
            relevance_valid = self.generator.validate_response_relevance(
                response_text, customer_message, intent, top_evidence
            )
            if not relevance_valid:
                # Re-evaluate escalation policy with relevance failure flag
                escalation_eval = self.guard.evaluate(
                    customer_text=customer_message,
                    intent=intent,
                    intent_confidence=confidence,
                    evidence_items=top_evidence,
                    relevance_valid=False
                )
                response_text = self.generator.generate(
                    customer_text=customer_message,
                    intent=intent,
                    evidence_items=top_evidence,
                    escalation_decision=escalation_eval,
                    conversation_context=conversation_context
                )
        
        decision = escalation_eval["decision"]
        reason = escalation_eval["escalation_reason"]
        
        return {
            "intent": intent,
            "intent_confidence": round(float(confidence), 4),
            "alternatives": alternatives,
            "response": response_text,
            "decision": decision,
            "escalation_reason": reason,
            "evidence_ids": evidence_ids
        }
