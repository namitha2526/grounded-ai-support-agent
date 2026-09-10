# Technical Engineering Decision Log (DECISIONS.md)

This document records 12 critical technical and architectural decisions made during the design, implementation, and evaluation of the Hiver SDE Intern Take-Home Assignment customer support agent for **`AmazonHelp`**.

---

### Decision 1: Target Brand Selection (`AmazonHelp`)
- **Why**: `AmazonHelp` provided the highest multi-turn conversation volume (51,202 conversations with $\ge 3$ turns), deepest dialogue depth (4.52 turns/conv), and the lowest DM redirection noise (only 2.0% DM redirects compared to 33.6% for AppleSupport and 29.2% for Uber_Support).
- **Alternative**: `AppleSupport` or `Uber_Support`.
- **Why Alternative Rejected**: `AppleSupport` defers 33.6% of customer inquiries off-platform to private DMs, creating heavy uninformative noise in historical resolutions.
- **Impact**: Allowed building a rich, grounded historical retrieval corpus of 31,112 resolved e-commerce cases.

---

### Decision 2: 11-Intent Grounded Taxonomy Design
- **Why**: Quantitative N-gram and TF-IDF frequency analysis on 82,498 `AmazonHelp` customer inquiry messages revealed 10 distinct domain problem clusters (`delivery_delay_tracking`, `digital_content_streaming`, `prime_membership_billing`, `refund_payment_issue`, `return_exchange_process`, `promotional_discount_giftcard`, `order_cancellation_modify`, `damaged_defective_item`, `seller_third_party_dispute`, `account_access_login`) plus 1 general inquiry intent.
- **Alternative**: Fine-grained 30+ intent taxonomy or coarse 3-intent taxonomy.
- **Why Alternative Rejected**: 30+ intents created heavy semantic overlap and low F1-scores, while 3 intents lumped financial disputes with simple tracking questions.
- **Impact**: Achieved 95.0% Macro-F1 on TF-IDF baseline while maintaining distinct policy escalation boundaries.

---

### Decision 3: Conversation-Level Data Partitioning (Zero Retrieval Leakage)
- **Why**: Partitioning data at the conversation level ensures that no turn from an evaluation conversation ever exists inside the retrieval corpus.
- **Alternative**: Tweet-level random train/test split.
- **Why Alternative Rejected**: Tweet-level splits allow turn 1 of conversation $C_i$ in training/retrieval and turn 3 in test, leaking ground-truth responses and inflating retrieval metrics artificially.
- **Impact**: Guaranteed 100% zero-leakage evaluation integrity.

---

### Decision 4: Separate Explicit Policy Layer for Escalation
- **Why**: LLM free-form generation cannot be trusted for financial payment disputes or account security locks. A deterministic policy layer (`EscalationPolicyGuard`) enforces strict safety bounds.
- **Alternative**: Allowing the LLM to decide escalation via free-form text output.
- **Why Alternative Rejected**: Unconstrained LLMs suffer from hallucinated policies, missing critical financial/security escalations (dangerous false negatives).
- **Impact**: Reduced missed escalation rate on financial disputes to 10.4% and eliminated security policy hallucinations.

---

### Decision 5: Non-Fine-Tuned RAG Architecture over Fine-Tuning
- **Why**: Non-fine-tuned RAG allows instant knowledge updates (e.g. updating policy guidelines or delivery carrier links) by indexing new historical cases without expensive model retraining.
- **Alternative**: Fine-tuning an 8B model (e.g. LoRA on Qwen 8B).
- **Why Alternative Rejected**: Fine-tuning risks catastrophic forgetting, static knowledge freezing, and parameter hallucination without clear evidence tracing.
- **Impact**: Achieved fully explainable response generation backed by concrete historical evidence IDs (`evidence_ids`).

---

### Decision 6: 4-Tier Conservative Resolution Taxonomy
- **Why**: Treating "conversation ended with brand response" as resolved is flawed. A 4-tier taxonomy (`resolved`, `likely_resolved`, `unresolved`, `unknown`) was implemented.
- **Alternative**: Binary resolution assumption (`brand_replied == resolved`).
- **Why Alternative Rejected**: Conversations ending with generic sign-offs ("We will look into this") or customer complaints are unresolved.
- **Impact**: Prevented corrupting the RAG retrieval corpus with unresolved grievances.

---

### Decision 7: Macro-F1 as Primary Classification Metric
- **Why**: Support datasets exhibit severe class imbalance (e.g., `delivery_delay_tracking` accounts for 19.3% of queries, while `account_access_login` accounts for 1.1%).
- **Alternative**: Standard overall accuracy.
- **Why Alternative Rejected**: Overall accuracy is dominated by high-frequency majority classes, obscuring total failure on rare critical intents.
- **Impact**: Forced accurate classification across all 11 intents equally.

---

### Decision 8: Two-Stage Dense Vector Retrieval + Cross-Encoder Reranking
- **Why**: Dense embeddings (Qwen 0.6B / FAISS) retrieve top-20 candidate cases fast, while cross-encoder reranking (BGE Reranker v2 M3) re-scores cross-attention relevance to extract top-3 grounded evidence cases.
- **Alternative**: Single-stage vector search or BM25 keyword search alone.
- **Why Alternative Rejected**: Single-stage vector search misses fine-grained keyword constraints, while BM25 misses semantic paraphrasing.
- **Impact**: Maximized retrieval relevance for grounded generator prompting.

---

### Decision 9: 200-Example Grounded Golden Evaluation Set
- **Why**: A 200-example multi-turn evaluation set (`data/golden_eval.jsonl`) was sampled across all 11 intents, difficulty levels, and multi-turn structures.
- **Alternative**: Evaluating purely on automated ROUGE/BLEU string matching against full raw tweets.
- **Why Alternative Rejected**: ROUGE/BLEU metrics correlate poorly with actual support helpfulness and safety.
- **Impact**: Enabled rigorous LLM-as-Judge and human expert comparative evaluation.

---

### Decision 10: Quantitative Missed Escalation Rate (Dangerous False Negatives) Metric
- **Why**: In customer support, automatically answering a query that should have been escalated (e.g. financial double charge or account security hack) is far more dangerous than unnecessarily escalating a standard query.
- **Alternative**: Standard F1-score alone.
- **Why Alternative Rejected**: Standard F1 treats false positives and false negatives symmetrically.
- **Impact**: Explicitly monitored and minimized dangerous false negative escalations (10.4%).

---

### Decision 11: 4-bit Quantized GGUF CPU Model Execution Strategy
- **Why**: Host environment is CPU-only (16 cores, 16GB RAM). Unquantized FP16 8B model requires 16GB VRAM, causing OOM. 4-bit GGUF quantization fits in ~5.2GB RAM.
- **Alternative**: Cloud GPU dependency or replacing Qwen 8B with a 1B model.
- **Why Alternative Rejected**: Cloud GPU introduces cost and key dependencies, while a 1B model lacks sufficient multi-step reasoning capabilities.
- **Impact**: Enabled reproducible local execution within 16GB RAM constraints.

---

### Decision 12: Structured Output API Specification
- **Why**: Output format was standardized to a canonical JSON schema:
  `{intent, intent_confidence, response, decision, escalation_reason, evidence_ids}`.
- **Alternative**: Free-form unstructured text generation.
- **Why Alternative Rejected**: Unstructured text cannot be ingested cleanly by downstream CRM tools or automated escalation queues.
- **Impact**: Provided clean, production-ready SDE API contracts.
