"""
Phase 2B & 2C: Data Splitting & Golden Evaluation Set Generation.
Reproducibly samples 200 real AmazonHelp multi-turn conversations into data/golden_eval.jsonl.
Guarantees strict conversation-level split so eval conversations are isolated from retrieval.
"""
import os
import json
import random
import pandas as pd
from src.config import RAW_CSV_PATH, DATA_PROCESSED_DIR
from src.conversations import build_conversation_trees
from src.intent_taxonomy import (
    ALL_INTENTS, INTENT_DELIVERY_DELAY, INTENT_DIGITAL_CONTENT,
    INTENT_PRIME_BILLING, INTENT_REFUND_PAYMENT, INTENT_RETURN_EXCHANGE,
    INTENT_PROMO_GIFTCARD, INTENT_ORDER_CANCEL, INTENT_DAMAGED_ITEM,
    INTENT_SELLER_DISPUTE, INTENT_ACCOUNT_LOGIN, INTENT_GENERAL_SERVICE
)

def classify_expected_intent(text):
    t = text.lower()
    if any(k in t for k in ["delivery", "delivered", "package", "tracking", "shipment", "where is", "late"]):
        return INTENT_DELIVERY_DELAY
    elif any(k in t for k in ["kindle", "audible", "firestick", "prime video", "stream", "error code"]):
        return INTENT_DIGITAL_CONTENT
    elif any(k in t for k in ["prime", "membership", "subscription", "auto renew"]):
        return INTENT_PRIME_BILLING
    elif any(k in t for k in ["refund", "money", "charged", "payment", "bank", "card"]):
        return INTENT_REFUND_PAYMENT
    elif any(k in t for k in ["return", "exchange", "replace", "return label"]):
        return INTENT_RETURN_EXCHANGE
    elif any(k in t for k in ["gift card", "promo", "discount", "code", "coupon"]):
        return INTENT_PROMO_GIFTCARD
    elif any(k in t for k in ["cancel", "cancellation", "change address"]):
        return INTENT_ORDER_CANCEL
    elif any(k in t for k in ["damaged", "broken", "defective", "faulty"]):
        return INTENT_DAMAGED_ITEM
    elif any(k in t for k in ["third party", "seller", "vendor", "marketplace"]):
        return INTENT_SELLER_DISPUTE
    elif any(k in t for k in ["login", "password", "sign in", "locked", "otp", "2fa"]):
        return INTENT_ACCOUNT_LOGIN
    return INTENT_GENERAL_SERVICE

def determine_expected_decision(intent, text):
    # Escalation policy rules: financial, account security, third party disputes, or ambiguous
    if intent in [INTENT_REFUND_PAYMENT, INTENT_ACCOUNT_LOGIN, INTENT_SELLER_DISPUTE]:
        return "escalate"
    t = text.lower()
    if any(k in t for k in ["dm us", "private message", "supervisor", "hacked", "stolen", "lawyer"]):
        return "escalate"
    return "auto_handle"

def create_golden_eval_set():
    print("Loading raw dataset for golden evaluation set creation...")
    df = pd.read_csv(RAW_CSV_PATH, low_memory=False)
    
    print("Reconstructing AmazonHelp conversation trees...")
    conversations, _ = build_conversation_trees(df)
    amazon_convs = [c for c in conversations.values() if c['brand'] == 'AmazonHelp' and c['turn_count'] >= 2]
    print(f"Found {len(amazon_convs):,} multi-turn AmazonHelp conversations.")
    
    # Sort reproducibly by conversation_id
    amazon_convs = sorted(amazon_convs, key=lambda x: int(x['conversation_id']) if x['conversation_id'].isdigit() else x['conversation_id'])
    
    # Group by intent
    intent_buckets = {intent: [] for intent in ALL_INTENTS}
    
    for conv in amazon_convs:
        cust_msg = conv['turns'][0]['text']
        intent = classify_expected_intent(cust_msg)
        intent_buckets[intent].append(conv)
        
    random.seed(42)
    selected_eval_convs = []
    
    # Sample balanced across intents to reach 200 total eval examples
    target_per_intent = {
        INTENT_DELIVERY_DELAY: 35,
        INTENT_DIGITAL_CONTENT: 25,
        INTENT_PRIME_BILLING: 20,
        INTENT_REFUND_PAYMENT: 25,
        INTENT_RETURN_EXCHANGE: 15,
        INTENT_PROMO_GIFTCARD: 15,
        INTENT_ORDER_CANCEL: 15,
        INTENT_DAMAGED_ITEM: 12,
        INTENT_SELLER_DISPUTE: 12,
        INTENT_ACCOUNT_LOGIN: 11,
        INTENT_GENERAL_SERVICE: 15
    }
    
    for intent, count in target_per_intent.items():
        pool = intent_buckets[intent]
        random.shuffle(pool)
        selected_eval_convs.extend(pool[:count])
        
    print(f"Selected {len(selected_eval_convs)} multi-turn conversations for Golden Evaluation Set.")
    
    golden_eval_records = []
    eval_conv_ids = set()
    
    for idx, conv in enumerate(selected_eval_convs, 1):
        cid = conv['conversation_id']
        eval_conv_ids.add(cid)
        cust_msg = conv['turns'][0]['text']
        brand_ref = next((t['text'] for t in conv['turns'] if t['role'] == 'brand'), "I would be happy to assist you with this issue.")
        intent = classify_expected_intent(cust_msg)
        decision = determine_expected_decision(intent, cust_msg)
        
        # Difficulty assessment
        diff = "easy"
        if len(cust_msg.split()) < 5 or "?" not in cust_msg:
            diff = "medium"
        if decision == "escalate" or intent in [INTENT_SELLER_DISPUTE, INTENT_ACCOUNT_LOGIN]:
            diff = "hard"
            
        record = {
            "id": f"eval_{idx:03d}",
            "conversation_id": cid,
            "customer_message": cust_msg,
            "context": [t for t in conv['turns'][:1]],
            "expected_intent": intent,
            "expected_decision": decision,
            "reference_response": brand_ref,
            "difficulty": diff
        }
        golden_eval_records.append(record)
        
    # Write golden_eval.jsonl
    os.makedirs("data", exist_ok=True)
    golden_path = "data/golden_eval.jsonl"
    with open(golden_path, "w", encoding="utf-8") as f:
        for rec in golden_eval_records:
            f.write(json.dumps(rec) + "\n")
            
    print(f"Saved {len(golden_eval_records)} golden evaluation records to {golden_path}")
    
    # Save excluded eval conversation IDs to prevent leakage in retrieval
    os.makedirs(DATA_PROCESSED_DIR, exist_ok=True)
    split_info_path = os.path.join(DATA_PROCESSED_DIR, "eval_split_ids.json")
    with open(split_info_path, "w", encoding="utf-8") as f:
        json.dump(list(eval_conv_ids), f, indent=2)
    print(f"Saved {len(eval_conv_ids)} evaluation conversation IDs to {split_info_path} for retrieval leakage exclusion.")

if __name__ == "__main__":
    create_golden_eval_set()
