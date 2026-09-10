"""
Brand Analysis & Conversation Reconstruction Script (Task 4, Task 5, Task 6).
Processes the full dataset to evaluate all 108 brands.
Exports:
- results/brand_analysis.csv
- results/sample_conversations.json
"""
import os
import json
import pandas as pd
import numpy as np
from src.config import RAW_CSV_PATH, BRAND_ANALYSIS_PATH, SAMPLE_CONVERSATIONS_PATH, CHUNK_SIZE
from src.conversations import build_conversation_trees, normalize_id, parse_response_ids

def analyze_all_brands():
    print("Loading full dataset for brand-level conversation reconstruction...")
    
    # Load dataset with required columns
    usecols = ["tweet_id", "author_id", "inbound", "created_at", "text", "response_tweet_id", "in_response_to_tweet_id"]
    df = pd.read_csv(RAW_CSV_PATH, usecols=usecols, low_memory=False)
    print(f"Loaded {len(df):,} total tweets.")
    
    # Extract unique brand author IDs (non-numeric author_ids)
    known_brands = set(df[~df['author_id'].astype(str).str.isdigit()]['author_id'].unique())
    print(f"Identified {len(known_brands)} unique brand accounts.")
    
    # Reconstruct all conversations in dataset
    print("Reconstructing dataset-wide conversation trees...")
    conversations, anomalies = build_conversation_trees(df)
    print(f"Reconstructed {len(conversations):,} total conversation trees.")
    print(f"Anomalies recorded: {anomalies}")
    
    # Map conversations to brands
    brand_convs = {}
    for cid, conv in conversations.items():
        b = conv["brand"]
        if b not in brand_convs:
            brand_convs[b] = []
        brand_convs[b].append(conv)
        
    print(f"Grouped conversations into {len(brand_convs)} brands.")
    
    # Compute brand metrics
    brand_stats = []
    
    for b in sorted(known_brands):
        conv_list = brand_convs.get(b, [])
        if not conv_list:
            continue
            
        total_convs = len(conv_list)
        conv_with_brand_resp = [c for c in conv_list if any(t["role"] == "brand" for t in c["turns"])]
        conv_multi_turn = [c for c in conv_list if c["turn_count"] >= 3]
        conv_resolved = [c for c in conv_list if c["resolution_status"] == "resolved"]
        conv_likely_resolved = [c for c in conv_list if c["resolution_status"] == "likely_resolved"]
        conv_unresolved = [c for c in conv_list if c["resolution_status"] == "unresolved"]
        conv_unknown = [c for c in conv_list if c["resolution_status"] == "unknown"]
        
        turn_lengths = [c["turn_count"] for c in conv_list]
        avg_turn_length = round(float(np.mean(turn_lengths)), 2) if turn_lengths else 0.0
        median_turn_length = float(np.median(turn_lengths)) if turn_lengths else 0.0
        
        # Count total tweets, customer tweets, brand tweets, unique customers
        total_tweets = sum(c["turn_count"] for c in conv_list)
        customer_tweets = sum(sum(1 for t in c["turns"] if t["role"] == "customer") for c in conv_list)
        brand_tweets = sum(sum(1 for t in c["turns"] if t["role"] == "brand") for c in conv_list)
        unique_customers = len(set(t["author"] for c in conv_list for t in c["turns"] if t["role"] == "customer"))
        
        response_rate = round(len(conv_with_brand_resp) / total_convs * 100, 2) if total_convs > 0 else 0.0
        
        brand_stats.append({
            "brand": b,
            "total_tweets": total_tweets,
            "customer_tweets": customer_tweets,
            "brand_tweets": brand_tweets,
            "unique_customers": unique_customers,
            "total_conversations": total_convs,
            "conversations_with_brand_response": len(conv_with_brand_resp),
            "multi_turn_conversations_ge_3": len(conv_multi_turn),
            "brand_response_rate_pct": response_rate,
            "avg_conversation_length": avg_turn_length,
            "median_conversation_length": median_turn_length,
            "resolution_resolved": len(conv_resolved),
            "resolution_likely_resolved": len(conv_likely_resolved),
            "resolution_unresolved": len(conv_unresolved),
            "resolution_unknown": len(conv_unknown)
        })
        
    df_brands = pd.DataFrame(brand_stats)
    # Sort by multi_turn_conversations_ge_3 descending
    df_brands = df_brands.sort_values(by="multi_turn_conversations_ge_3", ascending=False)
    
    os.makedirs(os.path.dirname(BRAND_ANALYSIS_PATH), exist_ok=True)
    df_brands.to_csv(BRAND_ANALYSIS_PATH, index=False)
    print(f"Saved brand analysis matrix to {BRAND_ANALYSIS_PATH}")
    
    # Extract sample multi-turn real conversations across top brands
    top_brands = df_brands.head(10)["brand"].tolist()
    sample_convs = {}
    
    for tb in top_brands:
        tb_convs = brand_convs.get(tb, [])
        # Pick 3 representative multi-turn conversations for each top brand
        multi_convs = [c for c in tb_convs if c["turn_count"] >= 3 and len(c["turns"]) >= 3][:3]
        sample_convs[tb] = multi_convs
        
    with open(SAMPLE_CONVERSATIONS_PATH, "w", encoding="utf-8") as f:
        json.dump(sample_convs, f, indent=2)
    print(f"Saved real sample conversations to {SAMPLE_CONVERSATIONS_PATH}")
    
    return df_brands, sample_convs

if __name__ == "__main__":
    analyze_all_brands()
