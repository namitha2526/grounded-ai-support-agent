"""
Task 7: Initial Intent Discovery for selected brand (AmazonHelp).
Runs N-gram & keyword frequency analysis on AmazonHelp customer messages
to derive candidate customer intents empirically from data.
"""
import json
import re
from collections import Counter
import pandas as pd
from src.config import RAW_CSV_PATH
from src.conversations import build_conversation_trees, clean_text

def discover_amazon_intents():
    print("Loading AmazonHelp customer messages for exploratory intent analysis...")
    df = pd.read_csv(RAW_CSV_PATH, usecols=["tweet_id", "author_id", "inbound", "created_at", "text", "response_tweet_id", "in_response_to_tweet_id"], low_memory=False)
    
    # Filter for AmazonHelp tweets and conversations
    amazon_tids = set(df[df['author_id'] == 'AmazonHelp']['tweet_id'].astype(str))
    
    # Reconstruct trees for AmazonHelp
    conversations, _ = build_conversation_trees(df)
    amazon_convs = [c for c in conversations.values() if c['brand'] == 'AmazonHelp']
    print(f"Total AmazonHelp reconstructed conversations: {len(amazon_convs):,}")
    
    # Extract first customer turn text for every AmazonHelp conversation
    first_customer_msgs = []
    for c in amazon_convs:
        for turn in c['turns']:
            if turn['role'] == 'customer':
                first_customer_msgs.append({
                    "conv_id": c['conversation_id'],
                    "text": turn['text'],
                    "resolution_status": c['resolution_status'],
                    "turn_count": c['turn_count']
                })
                break
                
    print(f"Extracted {len(first_customer_msgs):,} initial customer inquiry messages.")
    
    # Keyword & Phrase frequency analysis
    phrase_counter = Counter()
    for item in first_customer_msgs:
        t = item['text'].lower()
        # Find 2-grams and 3-grams
        words = [w for w in re.findall(r'\b[a-z]{3,}\b', t) if w not in {'the', 'and', 'you', 'for', 'that', 'this', 'with', 'have', 'are', 'was', 'not', 'can', 'your', 'my', 'amazon', 'amazonhelp'}]
        for i in range(len(words)-1):
            phrase_counter[' '.join(words[i:i+2])] += 1
            
    print("\nTop 20 Customer Issue Keywords/Phrases:")
    for phrase, count in phrase_counter.most_common(20):
        print(f"  - '{phrase}': {count:,} occurrences")

    # Group into preliminary intent categories with quantitative counts & real examples
    intent_keywords = {
        "delivery_delay_tracking": ["delivery", "delivered", "package", "tracking", "shipment", "where is", "not received", "late", "courier", "transit"],
        "order_cancellation_modify": ["cancel", "cancellation", "cancel order", "modify order", "change address"],
        "refund_payment_issue": ["refund", "money", "charged", "payment", "bank", "card", "debit", "credit", "account charged"],
        "damaged_defective_item": ["damaged", "broken", "defective", "wrong item", "faulty", "missing item", "empty box"],
        "prime_membership_billing": ["prime", "membership", "subscription", "auto renew", "prime video", "student prime"],
        "account_access_login": ["login", "password", "sign in", "otp", "locked", "hacked", "verification", "security code"],
        "return_exchange_process": ["return", "exchange", "replace", "pick up", "return window", "return label"],
        "digital_content_streaming": ["kindle", "audible", "firestick", "prime video", "app", "stream", "download"],
        "promotional_discount_giftcard": ["gift card", "promo", "discount", "code", "coupon", "cashback", "offer"],
        "seller_third_party_dispute": ["third party", "seller", "third-party", "vendor", "marketplace", "scam seller"]
    }
    
    intent_analysis = []
    for intent_name, keywords in intent_keywords.items():
        matching_items = []
        for item in first_customer_msgs:
            t = item['text'].lower()
            if any(kw in t for kw in keywords):
                matching_items.append(item)
                
        freq = len(matching_items)
        sample_quotes = [m['text'] for m in matching_items[:3]]
        
        # Check resolution availability
        resolved_count = sum(1 for m in matching_items if m['resolution_status'] in ['resolved', 'likely_resolved'])
        res_pct = round(resolved_count / freq * 100, 1) if freq > 0 else 0.0
        
        intent_analysis.append({
            "intent_name": intent_name,
            "frequency_count": freq,
            "frequency_pct": round(freq / len(first_customer_msgs) * 100, 2),
            "historical_resolved_pct": res_pct,
            "sample_examples": sample_quotes
        })
        
    print("\nPreliminary Candidate Intents Breakdown:")
    for ia in intent_analysis:
        print(f"\nIntent: {ia['intent_name']} ({ia['frequency_count']:,} msgs, {ia['frequency_pct']}%)")
        print(f"  Historical Resolution Rate: {ia['historical_resolved_pct']}%")
        print(f"  Example: \"{ia['sample_examples'][0][:100]}...\"")

if __name__ == "__main__":
    discover_amazon_intents()
