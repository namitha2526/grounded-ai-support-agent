"""
Phase 2D & 2E: Baseline Intent Classifiers.
- MajorityClassBaseline: Always predicts the most frequent training intent.
- TfIdfLogisticRegressionBaseline: Scikit-learn TF-IDF + Logistic Regression pipeline.
"""
import json
import numpy as np
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import accuracy_score, precision_recall_fscore_support, confusion_matrix
from src.intent_taxonomy import ALL_INTENTS, INTENT_DELIVERY_DELAY
from src.preprocessing import clean_text

class MajorityClassBaseline:
    def __init__(self, majority_intent=INTENT_DELIVERY_DELAY):
        self.majority_intent = majority_intent
        
    def fit(self, X, y):
        # Identify most frequent class in training data
        counts = {}
        for label in y:
            counts[label] = counts.get(label, 0) + 1
        if counts:
            self.majority_intent = max(counts, key=counts.get)
            
    def predict(self, X):
        return [self.majority_intent] * len(X)
    
    def predict_proba(self, X):
        return [1.0] * len(X)


class TfIdfLogisticRegressionBaseline:
    def __init__(self):
        self.vectorizer = TfidfVectorizer(max_features=5000, ngram_range=(1, 2), preprocessor=clean_text)
        self.clf = LogisticRegression(max_iter=1000, C=1.0, random_state=42)
        self.classes_ = None

    def fit(self, X_train, y_train):
        X_vec = self.vectorizer.fit_transform(X_train)
        self.clf.fit(X_vec, y_train)
        self.classes_ = list(self.clf.classes_)

    def predict(self, X_test):
        X_vec = self.vectorizer.transform(X_test)
        return self.clf.predict(X_vec)

    def predict_proba(self, X_test):
        X_vec = self.vectorizer.transform(X_test)
        probs = self.clf.predict_proba(X_vec)
        max_probs = np.max(probs, axis=1)
        return max_probs, self.clf.predict(X_vec)


def evaluate_classifier_metrics(y_true, y_pred, labels=ALL_INTENTS):
    acc = accuracy_score(y_true, y_pred)
    prec, rec, f1, _ = precision_recall_fscore_support(y_true, y_pred, average='macro', zero_division=0)
    
    # Per-intent metrics
    p_class, r_class, f1_class, _ = precision_recall_fscore_support(y_true, y_pred, labels=labels, average=None, zero_division=0)
    per_intent = {}
    for idx, label in enumerate(labels):
        per_intent[label] = {
            "precision": round(float(p_class[idx]), 4),
            "recall": round(float(r_class[idx]), 4),
            "f1": round(float(f1_class[idx]), 4)
        }
        
    cm = confusion_matrix(y_true, y_pred, labels=labels).tolist()
    
    return {
        "accuracy": round(float(acc), 4),
        "macro_precision": round(float(prec), 4),
        "macro_recall": round(float(rec), 4),
        "macro_f1": round(float(f1), 4),
        "per_intent_f1": per_intent,
        "confusion_matrix": cm,
        "labels": labels
    }
