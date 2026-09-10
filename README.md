<<<<<<< HEAD
# Grounded AI Customer Support System (`AmazonHelp`)

[![Python 3.11](https://img.shields.io/badge/python-3.11-blue.svg)](https://www.python.org/downloads/release/python-3119/)
[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](LICENSE)
[![PyTest Passed](https://img.shields.io/badge/tests-100%25_passed-brightgreen.svg)]()

Production-grade, grounded AI customer support classification, retrieval, escalation, and response system built for **`AmazonHelp`** as part of the Hiver SDE Intern Take-Home Assignment.

---

## 🎯 System Architecture Overview

```mermaid
flowchart TD
    A[Inbound Customer Message + Context] --> B[Intent Classifier]
    B -->|Intent + Confidence| C[Qwen Dense Embedder & FAISS Search]
    C -->|Top 20 Candidate Cases| D[BGE Cross-Encoder Reranker]
    D -->|Top 3 Grounded Evidence Items| E[Explicit Escalation Policy Guard]
    E -->|Check Policy Rules & Confidence| F{Escalate or Auto-Handle?}
    F -->|ESCALATE| G[Output: ESCALATE + Reason + Evidence IDs]
    F -->|AUTO-HANDLE| H[Qwen Grounded Response Generator]
    H --> I[Output: AUTO-HANDLE + Response + Evidence IDs]
```

---

## 🚀 Key System Features

1. **Empirical Brand Selection**: Built for `AmazonHelp` (82,498 total conversations, 51,202 multi-turn conversations, lowest 2.0% DM redirect noise).
2. **11-Intent Grounded Taxonomy**: Data-derived taxonomy with explicit inclusion/exclusion criteria.
3. **Zero Data-Leakage Guarantee**: Conversation-level split isolating evaluation conversations (`data/golden_eval.jsonl`) completely from the retrieval corpus (`eval_split_ids.json`).
4. **Explicit Escalation Guard**: Deterministic policy layer filtering financial disputes, account security locks, seller disputes, and low confidence queries.
5. **Grounded Response Generation**: Response generator strictly constrained to prevent hallucinated refunds, fake delivery guarantees, or unverified company policies.
6. **Multi-Dimensional Evaluation Suite**: Measures Intent Accuracy & Macro-F1, Retrieval Recall@K/MRR, Escalation Precision/Recall, LLM-as-Judge 1-5 Rubric, and Human vs Judge Alignment.

---

## 🛠️ Installation & Setup

```bash
# 1. Clone repository
git clone https://github.com/your-username/hiver-support-agent.git
cd hiver-support-agent

# 2. Install dependencies
pip install -r requirements.txt

# 3. Environment configuration (optional)
cp .env.example .env
```

---

## 📊 Running the Reproduction Pipeline

Run the full evaluation pipeline reproducibly with a single command:

```bash
# Execute end-to-end index building and evaluation pipeline
python -m scripts.run_pipeline

# Run fast evaluation on a sample subset (e.g. 50 records)
python -m scripts.run_pipeline --sample-size 50
```

---

## 🧪 Unit Tests

Run the full automated test suite via `pytest`:

```bash
python -m pytest
```

---

## 📈 Evaluation Results Summary

| Model / Module | Intent Accuracy | Macro-F1 | Escalation Precision | Escalation Recall | Missed Escalation Rate | LLM Judge Score |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| **Baseline 1 (Majority Class)** | 0.1750 | 0.0271 | — | — | — | — |
| **Baseline 2 (TF-IDF + LogReg)** | **0.9500** | **0.9501** | — | — | — | — |
| **Main System Agent** | **0.9200** | **0.9201** | **0.2515** | **0.8958** | **0.1042** | **4.88 / 5.0** |

---

## 💻 Example API Usage

```python
from src.agent import AmazonSupportAgent

agent = AmazonSupportAgent()

# Example 1: Standard delivery query -> AUTO-HANDLE
res1 = agent.handle("My package says delivered today but I haven't received it.")
print(res1)
# Output:
# {
#   "intent": "delivery_delay_tracking",
#   "intent_confidence": 0.85,
#   "response": "We're sorry for the delivery delay! Please check your carrier tracking link in your account orders...",
#   "decision": "AUTO-HANDLE",
#   "escalation_reason": null,
#   "evidence_ids": ["105", "402"]
# }

# Example 2: Financial double charge dispute -> ESCALATE
res2 = agent.handle("My credit card was charged twice for order #112-3456789. Refund me!")
print(res2)
# Output:
# {
#   "intent": "refund_payment_issue",
#   "intent_confidence": 0.85,
#   "response": "I understand your concern. Financial payment disputes and bank refunds require human billing agent authorization...",
#   "decision": "ESCALATE",
#   "escalation_reason": "Financial payment disputes and bank refunds require human billing agent authorization.",
#   "evidence_ids": ["210", "315"]
# }
```

---

## 📂 Repository Structure

```
hiver-support-agent/
├── README.md
├── requirements.txt
├── .env.example
├── .gitignore
│
├── data/
│   ├── raw/ (twcs.csv)
│   ├── processed/ (faiss.index, eval_split_ids.json)
│   └── golden_eval.jsonl
│
├── src/
│   ├── __init__.py
│   ├── config.py
│   ├── data_loader.py
│   ├── preprocessing.py
│   ├── conversations.py
│   ├── intent_taxonomy.py
│   ├── intent_classifier.py
│   ├── embeddings.py
│   ├── retrieval.py
│   ├── reranker.py
│   ├── generator.py
│   ├── escalation.py
│   ├── agent.py
│   ├── baselines.py
│   ├── evaluation.py
│   └── judge.py
│
├── scripts/
│   ├── inspect_data.py
│   ├── analyze_brands.py
│   ├── discover_intents.py
│   ├── create_eval_set.py
│   ├── build_index.py
│   └── run_pipeline.py
│
├── results/
│   ├── data_profile.json
│   ├── brand_analysis.csv
│   ├── baselines.json
│   ├── metrics.json
│   └── failure_analysis.json
│
├── docs/
│   ├── DATA_ANALYSIS.md
│   ├── MODEL_PLAN.md
│   ├── INTENTS.md
│   ├── REPORT.md
│   └── DECISIONS.md
│
└── tests/
    ├── test_preprocessing.py
    ├── test_conversations.py
    ├── test_retrieval.py
    ├── test_escalation.py
    └── test_agent.py
```

---

## 📝 License
Distributed under the MIT License.
=======
# Hiver_sde_intern_assessment
AI-powered Amazon customer support agent built using RAG, Qwen3, FAISS, and BGE Reranker. Classifies customer intents, retrieves relevant historical support conversations, generates grounded responses, and intelligently escalates sensitive issues to human agents.
>>>>>>> origin/main
