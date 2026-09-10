"""
Build Retrieval Index Script (Phase 2G).
Loads non-eval AmazonHelp historical resolved conversations, generates embeddings,
and builds FAISS index saved to data/processed/faiss.index.
"""
import os
import json
import pandas as pd
from src.config import RAW_CSV_PATH, DATA_PROCESSED_DIR
from src.conversations import build_conversation_trees
from src.retrieval import FAISSRetriever

def build_retrieval_corpus_index(sample_limit=15000):
    eval_ids_path = os.path.join(DATA_PROCESSED_DIR, "eval_split_ids.json")
    eval_ids = set()
    if os.path.exists(eval_ids_path):
        with open(eval_ids_path, "r", encoding="utf-8") as f:
            eval_ids = set(json.load(f))
        print(f"Loaded {len(eval_ids)} evaluation conversation IDs to exclude from retrieval corpus.")

    print("Loading raw dataset to extract AmazonHelp historical conversations...")
    df = pd.read_csv(RAW_CSV_PATH, low_memory=False)
    conversations, _ = build_conversation_trees(df)
    
    # Filter for AmazonHelp conversations NOT in evaluation set
    retrieval_records = []
    for cid, conv in conversations.items():
        if conv['brand'] != 'AmazonHelp':
            continue
        if cid in eval_ids:
            continue
        if conv['turn_count'] < 2:
            continue
            
        cust_turn = next((t['text'] for t in conv['turns'] if t['role'] == 'customer'), conv['turns'][0]['text'])
        brand_turn = next((t['text'] for t in conv['turns'] if t['role'] == 'brand'), None)
        if not brand_turn:
            continue
            
        retrieval_records.append({
            "conversation_id": cid,
            "customer_issue": cust_turn,
            "brand_response": brand_turn,
            "turn_count": conv['turn_count'],
            "resolution_status": conv['resolution_status']
        })
        
    print(f"Total available non-leakage retrieval records: {len(retrieval_records):,}")
    
    # Sample if sample_limit provided
    if sample_limit and len(retrieval_records) > sample_limit:
        retrieval_records = retrieval_records[:sample_limit]
        print(f"Subsampled retrieval corpus to {len(retrieval_records):,} records for fast execution.")
        
    index_path = os.path.join(DATA_PROCESSED_DIR, "faiss.index")
    metadata_path = os.path.join(DATA_PROCESSED_DIR, "retrieval_corpus.json")
    
    print("Building FAISS index...")
    retriever = FAISSRetriever()
    retriever.build_index(retrieval_records)
    retriever.save(index_path, metadata_path)
    print(f"FAISS index and metadata saved to {DATA_PROCESSED_DIR}!")

if __name__ == "__main__":
    build_retrieval_corpus_index()
