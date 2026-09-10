# Technical Model Architecture & Evaluation Plan

**Assignment Phase**: Phase 1 — Dataset Profiling, Brand Selection, & Pipeline Foundation  
**Target Brand**: `AmazonHelp` (E-commerce Customer Support)  

---

## 1. System Architecture Overview

The target system is a **RAG-Grounded Customer Support Classification, Escalation, & Generation Agent**.

```
Incoming Customer Message
           │
           ├── 1. Intent Classifier (TF-IDF Baseline & Zero-Shot LLM)
           │
           ├── 2. Vector Index & Dense Retriever (Qwen3-Embedding-0.6B + FAISS)
           │      └── Retrieves Top-K Historical AmazonHelp Resolution Cases
           │
           ├── 3. Cross-Encoder Reranker (BAAI/bge-reranker-v2-m3)
           │      └── Reranks Candidates -> Top-N High-Relevance Cases
           │
           ├── 4. Decision & Escalation Guard (Rules + Confidence Threshold)
           │      ├── If High Risk / Account Access / Refund Dispute -> Human Escalation
           │      └── If Standard Query -> Automated RAG Generation
           │
           └── 5. Response Generator (Qwen3-8B 4-bit GGUF CPU)
                  └── Generates grounded brand response & reasoning
```

---

## 2. Component Specification

### Component 1: Intent Classifier & TF-IDF Baseline
- **Model**: `scikit-learn` TF-IDF Vectorizer + Logistic Regression Classifier.
- **Purpose**: Fast, deterministic baseline for classifying customer messages into candidate intent categories (`delivery_delay_tracking`, `refund_payment_issue`, `prime_membership_billing`, etc.). Serves as quantitative baseline for model evaluation.

### Component 2: Dense Vector Retriever
- **Model**: `Qwen/Qwen3-Embedding-0.6B` (or `Qwen/Qwen2.5-Coder-0.5B` / `bge-small-en-v1.5`).
- **Vector Database**: `FAISS` (`faiss-cpu` with `IndexFlatIP` / `IndexHNSWFlat`).
- **Purpose**: Encodes historical `AmazonHelp` resolved customer queries into dense vector embeddings for fast semantic similarity search.

### Component 3: Cross-Encoder Reranker
- **Model**: `BAAI/bge-reranker-v2-m3` (or `bge-reranker-base`).
- **Purpose**: Computes deep cross-attention relevance scores between the incoming customer inquiry and top-20 retrieved candidate cases, selecting top-3 grounded context examples.

### Component 4: Escalation & Confidence Guard
- **Logic**: Evaluates message risk, intent classification confidence, and presence of sensitive keywords (e.g. account lock, unauthorized charge, legal threat).
- **Output**: Structured decision (`"auto_respond"` vs `"escalate_to_human"`) with explicit justification.

### Component 5: Response Generator & Reasoning Engine
- **Model**: `Qwen/Qwen3-8B-Instruct` (or `Qwen/Qwen2.5-7B-Instruct`).
- **Purpose**: Generates empathetic, brand-aligned customer support responses strictly grounded in the retrieved historical resolution context.

---

## 3. Hardware Feasibility & CPU Execution Strategy

### Host Hardware Environment
- **OS**: Windows 10 (Build 10.0.26100)
- **CPU**: 16 logical cores
- **RAM**: 15.7 GB (~16 GB)
- **GPU**: None (CPU Execution)
- **Disk Space**: 114.8 GB free

### Memory Allocation Plan

| Model / Module | Precision / Format | Estimated RAM Footprint | Execution Engine | Feasibility Status |
| :--- | :--- | :--- | :--- | :--- |
| `Qwen3-Embedding-0.6B` | FP32 / FP16 | ~1.2 GB RAM | PyTorch CPU / Transformers | Fully Feasible |
| `bge-reranker-v2-m3` | FP32 / FP16 | ~1.1 GB RAM | PyTorch CPU / Transformers | Fully Feasible |
| `FAISS Index` (70k items) | Float32 Vectors | ~0.2 GB RAM | `faiss-cpu` | Fully Feasible |
| `Qwen3-8B-Instruct` | 4-bit Quantized (GGUF Q4_K_M) | ~5.2 GB RAM | `llama-cpp-python` (16 CPU threads) | Fully Feasible |
| **Total System RAM** | — | **~7.7 GB RAM** | **Fits in 16GB Host RAM** | **Feasible** |

> [!NOTE]
> **Phase 2 Implementation Notice**:
> Model conversion and inference engine installation (`llama-cpp-python` / GGUF execution runtime) will be implemented in Phase 2 after final intent taxonomy validation and pipeline indexing.

---

## 4. Golden Evaluation Framework

Evaluation will be conducted on a **Golden Evaluation Set of 200 multi-turn AmazonHelp conversations**:

1. **Automated Classification Metrics**:
   - Macro & Micro Precision, Recall, F1-Score (TF-IDF Baseline vs Zero-shot/RAG Classifier).
2. **Retrieval Relevance Metrics**:
   - Recall@K, MRR (Mean Reciprocal Rank), NDCG@K.
3. **Response Quality Metrics**:
   - ROUGE-L, BLEU, BERTScore against historical brand responses.
4. **LLM-as-Judge Evaluation**:
   - Pairwise quality scoring (Relevance, Factuality/Groundedness, Tone, Safety).
5. **Escalation Decision Accuracy**:
   - Confusion Matrix (Auto-handle vs Human Escalation precision/recall).
