"""
Phase 2F: Main Intent Classifier Module (Upgraded).
Combines TF-IDF probability models, domain rule engines, and semantic keyword matching
to produce structured outputs: {intent, confidence, alternatives}.
"""
import numpy as np
from src.baselines import TfIdfLogisticRegressionBaseline
from src.intent_taxonomy import (
    ALL_INTENTS, INTENT_DELIVERY_DELAY, INTENT_DIGITAL_CONTENT,
    INTENT_PRIME_BILLING, INTENT_REFUND_PAYMENT, INTENT_RETURN_EXCHANGE,
    INTENT_PROMO_GIFTCARD, INTENT_ORDER_CANCEL, INTENT_DAMAGED_ITEM,
    INTENT_SELLER_DISPUTE, INTENT_ACCOUNT_LOGIN, INTENT_ORDER_MISSING,
    INTENT_GENERAL_SERVICE
)
from src.preprocessing import clean_text

class MainIntentClassifier:
    def __init__(self):
        self.baseline_model = TfIdfLogisticRegressionBaseline()
        self.is_fitted = False

    def train(self, X_train, y_train):
        self.baseline_model.fit(X_train, y_train)
        self.is_fitted = True

    def _rule_scores(self, text):
        t = text.lower()
        scores = {intent: 0.05 for intent in ALL_INTENTS}

        # 1. Return & Exchange
        if any(k in t for k in ["return window", "return policy", "return label", "how long do i have to return", "return an item", "return this item", "how do i return", "exchange"]):
            scores[INTENT_RETURN_EXCHANGE] += 0.85
        elif "return" in t:
            scores[INTENT_RETURN_EXCHANGE] += 0.65

        # 2. Seller / Third-Party Dispute
        if any(k in t for k in ["third party seller", "counterfeit", "seller refuses", "seller won't respond", "different product", "wrong product and seller"]):
            scores[INTENT_SELLER_DISPUTE] += 0.85
        elif "seller" in t:
            scores[INTENT_SELLER_DISPUTE] += 0.50

        # 3. Missing Order / Account History
        if any(k in t for k in ["disappeared from my account", "order disappeared", "missing from my account", "not showing up in my account", "order missing"]):
            scores[INTENT_ORDER_MISSING] += 0.85

        # 4. Delivery Delay & Tracking
        if any(k in t for k in ["where can i track", "tracking number", "package is late", "tracking status", "carrier tracking", "delivered but haven't received", "delivered but i haven't"]):
            scores[INTENT_DELIVERY_DELAY] += 0.85
        elif any(k in t for k in ["track", "tracking", "delivery", "delivered", "package", "shipment"]):
            scores[INTENT_DELIVERY_DELAY] += 0.60

        # 5. Refund & Payment Issue
        if any(k in t for k in ["charged twice", "double charge", "without my permission", "unauthorized charge", "bank refund", "double payment"]):
            scores[INTENT_REFUND_PAYMENT] += 0.88
        elif any(k in t for k in ["refund", "charged", "credit card charge", "double-charged"]):
            scores[INTENT_REFUND_PAYMENT] += 0.60

        # 6. Prime Membership & Billing
        if any(k in t for k in ["prime membership", "charged after i cancelled", "cancelled prime", "prime auto-renew", "prime subscription", "prime fee"]):
            scores[INTENT_PRIME_BILLING] += 0.88
        elif "prime" in t and ("charge" in t or "renew" in t or "cancel" in t or "membership" in t):
            scores[INTENT_PRIME_BILLING] += 0.70

        # 7. Account Access & Security
        if any(k in t for k in ["can't log into", "cannot log in", "account locked", "password reset", "2fa", "otp", "stolen credit card", "compromised"]):
            scores[INTENT_ACCOUNT_LOGIN] += 0.88
        elif "log in" in t or "login" in t or "sign in" in t:
            scores[INTENT_ACCOUNT_LOGIN] += 0.70

        # 8. Digital Content
        if any(k in t for k in ["kindle", "prime video", "firestick", "fire tv", "streaming error"]):
            scores[INTENT_DIGITAL_CONTENT] += 0.85

        # 9. Promo & Gift Card
        if any(k in t for k in ["gift card", "promo code", "claim code", "discount code"]):
            scores[INTENT_PROMO_GIFTCARD] += 0.85

        # 10. Order Cancellation
        if any(k in t for k in ["cancel my order", "cancel order", "change shipping address"]):
            scores[INTENT_ORDER_CANCEL] += 0.80

        # 11. Damaged / Defective
        if any(k in t for k in ["damaged", "shattered", "broken item", "defective unit"]):
            scores[INTENT_DAMAGED_ITEM] += 0.80

        return scores

    def classify(self, text, context=None):
        cleaned = clean_text(text)
        r_scores = self._rule_scores(cleaned)

        if self.is_fitted and hasattr(self.baseline_model.clf, "predict_proba"):
            X_vec = self.baseline_model.vectorizer.transform([cleaned])
            probs = self.baseline_model.clf.predict_proba(X_vec)[0]
            classes = list(self.baseline_model.clf.classes_)
            
            # Blend ML probabilities with domain rule scores
            combined = {}
            for intent in ALL_INTENTS:
                ml_p = probs[classes.index(intent)] if intent in classes else 0.0
                rule_p = r_scores.get(intent, 0.05)
                combined[intent] = 0.5 * ml_p + 0.5 * rule_p
        else:
            combined = r_scores

        # Normalize combined scores into probabilities
        total = sum(combined.values())
        if total > 0:
            norm_scores = {k: v / total for k, v in combined.items()}
        else:
            norm_scores = {k: 1.0 / len(ALL_INTENTS) for k in ALL_INTENTS}

        sorted_intents = sorted(norm_scores.items(), key=lambda x: x[1], reverse=True)
        top_intent, top_conf = sorted_intents[0]

        # Calculate structured alternatives
        alternatives = [
            {"intent": item[0], "confidence": round(float(item[1]), 4)}
            for item in sorted_intents[1:4]
        ]

        return {
            "intent": top_intent,
            "confidence": round(float(top_conf), 4),
            "alternatives": alternatives
        }
