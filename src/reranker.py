"""
Phase 2G: Cross-Encoder Reranker Module (BAAI/bge-reranker-v2-m3).
Reranks top-20 candidate retrieval cases to extract top 3-5 highest relevance evidence items.
Formats output with standardized schema:
{conversation_id, customer_message, brand_response, retrieval_score, reranker_score}
"""
import numpy as np

class BGEReranker:
    def __init__(self, model_name="BAAI/bge-reranker-v2-m3"):
        self.model_name = model_name
        self.cross_encoder = None
        self._init_model()

    def _init_model(self):
        try:
            from sentence_transformers import CrossEncoder
            print(f"Loading cross-encoder reranker model: {self.model_name}...")
            self.cross_encoder = CrossEncoder(self.model_name)
        except Exception as e:
            print(f"CrossEncoder not loaded ({e}). Using lightweight token-overlap cross-attention reranker.")
            self.cross_encoder = None

    def rerank(self, query_text, candidate_records, top_n=3):
        if not candidate_records:
            return []

        q_words = set(query_text.lower().split())

        if self.cross_encoder is not None:
            pairs = [[query_text, rec.get('customer_issue', rec.get('customer_message', ''))] for rec in candidate_records]
            scores = self.cross_encoder.predict(pairs)
            scored_candidates = []
            for idx, score in enumerate(scores):
                c = candidate_records[idx]
                r_score = round(float(score), 4)
                ret_score = c.get('similarity_score', c.get('retrieval_score', 0.5))
                scored_candidates.append({
                    "conversation_id": str(c["conversation_id"]),
                    "customer_message": c.get("customer_issue", c.get("customer_message", "")),
                    "brand_response": c.get("brand_response", ""),
                    "retrieval_score": ret_score,
                    "reranker_score": r_score,
                    "similarity_score": ret_score
                })
            sorted_recs = sorted(scored_candidates, key=lambda x: x['reranker_score'], reverse=True)
            return sorted_recs[:top_n]

        # Lightweight cross-attention fallback scoring based on query term overlap & domain alignment
        scored_candidates = []
        for rec in candidate_records:
            cust_msg = rec.get('customer_issue', rec.get('customer_message', ''))
            doc_words = set(cust_msg.lower().split())
            overlap = len(q_words.intersection(doc_words)) / max(1, len(q_words))
            base_sim = rec.get('similarity_score', rec.get('retrieval_score', 0.5))
            
            # Domain keyword bonus
            bonus = 0.0
            if any(w in query_text.lower() for w in ["return", "exchange"]) and any(w in cust_msg.lower() for w in ["return", "exchange"]):
                bonus += 0.2
            elif any(w in query_text.lower() for w in ["seller", "different product", "wrong item"]) and any(w in cust_msg.lower() for w in ["seller", "wrong", "different"]):
                bonus += 0.2
            elif any(w in query_text.lower() for w in ["disappeared", "missing", "order"]) and any(w in cust_msg.lower() for w in ["order", "account"]):
                bonus += 0.2

            rerank_score = round(min(1.0, 0.5 * base_sim + 0.3 * overlap + bonus), 4)
            ret_score = rec.get('similarity_score', rec.get('retrieval_score', 0.5))

            scored_candidates.append({
                "conversation_id": str(rec["conversation_id"]),
                "customer_message": cust_msg,
                "brand_response": rec.get("brand_response", ""),
                "retrieval_score": ret_score,
                "reranker_score": rerank_score,
                "similarity_score": ret_score
            })

        sorted_recs = sorted(scored_candidates, key=lambda x: x['reranker_score'], reverse=True)
        return sorted_recs[:top_n]
