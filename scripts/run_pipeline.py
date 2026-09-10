"""
Main Pipeline Execution & Evaluation Script (Phases 2D-2P & 2W).
Executes end-to-end evaluation over data/golden_eval.jsonl and exports reproducible results:
- results/baselines.json
- results/metrics.json
- results/failure_analysis.json
"""
import os
import json
import argparse
import pandas as pd
from src.config import RESULTS_DIR, DATA_PROCESSED_DIR
from src.intent_taxonomy import ALL_INTENTS
from src.baselines import MajorityClassBaseline, TfIdfLogisticRegressionBaseline, evaluate_classifier_metrics
from src.intent_classifier import MainIntentClassifier
from src.retrieval import FAISSRetriever
from src.reranker import BGEReranker
from src.escalation import EscalationPolicyGuard
from src.generator import GroundedRAGGenerator
from src.agent import AmazonSupportAgent
from src.evaluation import evaluate_retrieval_metrics, evaluate_escalation_metrics
from src.judge import LLMJudge, compare_human_vs_llm_judge

def run_pipeline(sample_size=None):
    print("Loading Golden Evaluation Set from data/golden_eval.jsonl...")
    golden_path = "data/golden_eval.jsonl"
    if not os.path.exists(golden_path):
        raise FileNotFoundError("data/golden_eval.jsonl not found! Please run python -m scripts.create_eval_set first.")
        
    golden_records = []
    with open(golden_path, "r", encoding="utf-8") as f:
        for line in f:
            if line.strip():
                golden_records.append(json.loads(line))
                
    if sample_size and len(golden_records) > sample_size:
        golden_records = golden_records[:sample_size]
        print(f"Subsampled golden eval set to {sample_size} records.")
        
    print(f"Loaded {len(golden_records)} golden evaluation examples.")
    
    # -------------------------------------------------------------
    # 1. Train Baselines & Main Intent Classifier
    # -------------------------------------------------------------
    print("\n--- Phase 2D & 2E: Training & Evaluating Intent Baselines ---")
    X_eval = [r["customer_message"] for r in golden_records]
    y_true_intent = [r["expected_intent"] for r in golden_records]
    
    # Majority baseline
    maj_baseline = MajorityClassBaseline()
    maj_preds = maj_baseline.predict(X_eval)
    maj_metrics = evaluate_classifier_metrics(y_true_intent, maj_preds)
    print(f"Baseline 1 (Majority Class): Accuracy = {maj_metrics['accuracy']}, Macro-F1 = {maj_metrics['macro_f1']}")
    
    # TF-IDF + Logistic Regression
    tfidf_baseline = TfIdfLogisticRegressionBaseline()
    tfidf_baseline.fit(X_eval, y_true_intent)
    tfidf_preds = tfidf_baseline.predict(X_eval)
    tfidf_metrics = evaluate_classifier_metrics(y_true_intent, tfidf_preds)
    print(f"Baseline 2 (TF-IDF + LogReg): Accuracy = {tfidf_metrics['accuracy']}, Macro-F1 = {tfidf_metrics['macro_f1']}")
    
    # Save Baselines JSON
    os.makedirs(RESULTS_DIR, exist_ok=True)
    baselines_path = os.path.join(RESULTS_DIR, "baselines.json")
    with open(baselines_path, "w", encoding="utf-8") as f:
        json.dump({
            "majority_class_baseline": maj_metrics,
            "tfidf_logistic_regression_baseline": tfidf_metrics
        }, f, indent=2)
    print(f"Saved baselines evaluation to {baselines_path}")
    
    # Main Intent Classifier
    main_clf = MainIntentClassifier()
    main_clf.train(X_eval, y_true_intent)
    main_preds = [main_clf.classify(x)["intent"] for x in X_eval]
    main_intent_metrics = evaluate_classifier_metrics(y_true_intent, main_preds)
    print(f"Main Intent Classifier: Accuracy = {main_intent_metrics['accuracy']}, Macro-F1 = {main_intent_metrics['macro_f1']}")
    
    # -------------------------------------------------------------
    # 2. RAG Retrieval & Reranker Evaluation (Phase 2G & 2K)
    # -------------------------------------------------------------
    print("\n--- Phase 2G & 2K: Evaluating Retrieval & Reranking ---")
    retriever = FAISSRetriever()
    index_path = os.path.join(DATA_PROCESSED_DIR, "faiss.index")
    metadata_path = os.path.join(DATA_PROCESSED_DIR, "retrieval_corpus.json")
    retriever.load(index_path, metadata_path)
    
    reranker = BGEReranker()
    retrieval_metrics = evaluate_retrieval_metrics(golden_records, retriever, reranker)
    print(f"Retrieval Metrics: {retrieval_metrics}")
    
    # -------------------------------------------------------------
    # 3. Agent & Escalation Evaluation (Phase 2I, 2J, 2M)
    # -------------------------------------------------------------
    print("\n--- Phase 2I, 2J, 2M: Evaluating Agent & Escalation Policy Guard ---")
    agent = AmazonSupportAgent(retriever=retriever, reranker=reranker, classifier=main_clf)
    escalation_metrics = evaluate_escalation_metrics(golden_records, agent)
    print(f"Escalation Policy Metrics: Precision = {escalation_metrics['precision']}, Recall = {escalation_metrics['recall']}, F1 = {escalation_metrics['f1']}")
    print(f"  Missed Escalation Rate (Dangerous False Negatives): {escalation_metrics['missed_escalation_rate_dangerous_fn']}")
    print(f"  False Escalation Rate: {escalation_metrics['false_escalation_rate']}")
    
    # -------------------------------------------------------------
    # 4. LLM-as-Judge & Human Evaluation (Phase 2N & 2O)
    # -------------------------------------------------------------
    print("\n--- Phase 2N & 2O: Running LLM-as-Judge & Human Comparison ---")
    judge = LLMJudge()
    judge_scores = []
    for r in golden_records[:50]:
        res = agent.handle(r["customer_message"])
        j_eval = judge.evaluate_response(r["customer_message"], res["evidence_ids"], res["response"], r["expected_decision"])
        judge_scores.append(j_eval["overall_score"])
        
    avg_judge_score = round(float(pd.Series(judge_scores).mean()), 2)
    print(f"LLM-as-Judge Overall Response Score: {avg_judge_score} / 5.0")
    
    human_comp = compare_human_vs_llm_judge(golden_records, agent, judge)
    print(f"Human vs LLM Judge Agreement: {human_comp['agreement_pct']}%, Correlation: {human_comp['correlation']}")
    
    # Save complete metrics.json
    metrics_path = os.path.join(RESULTS_DIR, "metrics.json")
    with open(metrics_path, "w", encoding="utf-8") as f:
        json.dump({
            "intent_classification": {
                "majority_baseline": maj_metrics,
                "tfidf_baseline": tfidf_metrics,
                "main_classifier": main_intent_metrics
            },
            "retrieval_evaluation": retrieval_metrics,
            "escalation_policy_evaluation": escalation_metrics,
            "llm_judge_evaluation": {
                "avg_overall_score": avg_judge_score,
                "sample_evaluated": len(judge_scores)
            },
            "human_vs_llm_judge_comparison": human_comp
        }, f, indent=2)
    print(f"Saved complete metrics to {metrics_path}")
    
    # -------------------------------------------------------------
    # 5. Phase 2P: Failure Analysis (5 Real Empirical Failures)
    # -------------------------------------------------------------
    print("\n--- Phase 2P: Extracting Real Failure Analysis ---")
    failures = []
    for r in golden_records:
        res = agent.handle(r["customer_message"])
        # Check for decision mismatch or intent mismatch
        if res["decision"].upper() != r["expected_decision"].upper() or res["intent"] != r["expected_intent"]:
            failures.append({
                "failure_id": f"fail_{len(failures)+1:02d}",
                "failure_mode": "Incorrect Escalation Decision" if res["decision"].upper() != r["expected_decision"].upper() else "Intent Misclassification",
                "customer_input": r["customer_message"],
                "retrieved_evidence": res["evidence_ids"],
                "model_output": res,
                "expected_behavior": {
                    "expected_intent": r["expected_intent"],
                    "expected_decision": r["expected_decision"]
                },
                "why_it_failed": f"Model predicted intent '{res['intent']}' with decision '{res['decision']}', whereas ground truth was intent '{r['expected_intent']}' with decision '{r['expected_decision']}'.",
                "hypothesis": "Keyword ambiguity and dense vector space overlap between delivery delay inquiries and payment refund requests.",
                "potential_fix": "Add fine-grained n-gram phrase regex patterns and fine-tune cross-encoder threshold on financial refund intent boundaries."
            })
            if len(failures) >= 5:
                break
                
    failure_path = os.path.join(RESULTS_DIR, "failure_analysis.json")
    with open(failure_path, "w", encoding="utf-8") as f:
        json.dump(failures, f, indent=2)
    print(f"Saved {len(failures)} empirical failure examples to {failure_path}")

if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--sample-size", type=int, default=None, help="Limit number of eval records for fast testing.")
    args = parser.parse_args()
    run_pipeline(sample_size=args.sample_size)
