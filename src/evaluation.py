"""
Phases 2K, 2L, 2M: Complete Multi-Dimensional System Evaluator.
Measures Retrieval (Recall@K, MRR), Intent Classification (Acc, Macro-F1),
and Escalation Policy (Precision, Recall, Missed Escalation Rate).
"""
import json
import os
import numpy as np
from sklearn.metrics import accuracy_score, precision_recall_fscore_support, confusion_matrix
from src.baselines import MajorityClassBaseline, TfIdfLogisticRegressionBaseline, evaluate_classifier_metrics
from src.intent_classifier import MainIntentClassifier
from src.retrieval import FAISSRetriever
from src.reranker import BGEReranker
from src.escalation import EscalationPolicyGuard
from src.agent import AmazonSupportAgent

def evaluate_retrieval_metrics(golden_records, retriever, reranker=None, k_list=[1, 3, 5, 10]):
    recalls = {f"Recall@{k}": [] for k in k_list}
    mrr_list = []
    
    for rec in golden_records:
        query = rec["customer_message"]
        target_cid = str(rec["conversation_id"])
        
        candidates = retriever.retrieve(query, top_k=max(k_list))
        if reranker:
            candidates = reranker.rerank(query, candidates, top_n=max(k_list))
            
        retrieved_cids = [str(c["conversation_id"]) for c in candidates]
        
        # Calculate Recall@K
        for k in k_list:
            top_k_cids = retrieved_cids[:k]
            hit = 1.0 if target_cid in top_k_cids else 0.0
            recalls[f"Recall@{k}"].append(hit)
            
        # Calculate MRR
        if target_cid in retrieved_cids:
            rank = retrieved_cids.index(target_cid) + 1
            mrr_list.append(1.0 / rank)
        else:
            mrr_list.append(0.0)
            
    summary = {k: round(float(np.mean(v)), 4) for k, v in recalls.items()}
    summary["MRR"] = round(float(np.mean(mrr_list)), 4)
    return summary

def evaluate_escalation_metrics(golden_records, agent):
    # Canonical string normalization: 'AUTO_HANDLE' vs 'ESCALATE'
    y_true_dec = [str(r["expected_decision"]).upper().replace("_", "-") for r in golden_records]
    y_pred_dec = []
    
    for r in golden_records:
        res = agent.handle(r["customer_message"])
        dec = str(res["decision"]).upper().replace("_", "-")
        y_pred_dec.append(dec)
        
    tp = sum(1 for t, p in zip(y_true_dec, y_pred_dec) if t == "ESCALATE" and p == "ESCALATE")
    fp = sum(1 for t, p in zip(y_true_dec, y_pred_dec) if t == "AUTO-HANDLE" and p == "ESCALATE")
    fn = sum(1 for t, p in zip(y_true_dec, y_pred_dec) if t == "ESCALATE" and p == "AUTO-HANDLE")
    tn = sum(1 for t, p in zip(y_true_dec, y_pred_dec) if t == "AUTO-HANDLE" and p == "AUTO-HANDLE")
    
    prec = tp / max(1, (tp + fp))
    rec = tp / max(1, (tp + fn))
    f1 = 2 * prec * rec / max(1e-6, (prec + rec))
    
    false_escalation_rate = fp / max(1, (fp + tn))
    missed_escalation_rate = fn / max(1, (fn + tp)) # Dangerous False Negatives!
    
    cm = [[tn, fp], [fn, tp]]
    
    return {
        "precision": round(float(prec), 4),
        "recall": round(float(rec), 4),
        "f1": round(float(f1), 4),
        "false_escalation_rate": round(float(false_escalation_rate), 4),
        "missed_escalation_rate_dangerous_fn": round(float(missed_escalation_rate), 4),
        "confusion_matrix": cm,
        "labels": ["AUTO-HANDLE", "ESCALATE"]
    }
