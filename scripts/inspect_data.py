"""
Dataset profiling script (Task 2 & Task 3).
Inspects raw dataset twcs.csv programmatically in chunked passes.
Outputs profile results to results/data_profile.json.
"""
import os
import json
import pandas as pd
import numpy as np
from src.config import RAW_CSV_PATH, DATA_PROFILE_PATH, CHUNK_SIZE
from src.conversations import normalize_id, parse_response_ids

def profile_dataset():
    if not os.path.exists(RAW_CSV_PATH):
        raise FileNotFoundError(f"Dataset not found at {RAW_CSV_PATH}")

    file_size_bytes = os.path.getsize(RAW_CSV_PATH)
    file_size_mb = round(file_size_bytes / (1024 * 1024), 2)
    print(f"Profiling dataset: {RAW_CSV_PATH} ({file_size_mb} MB)...")

    total_rows = 0
    duplicate_rows_sample_count = 0
    missing_values = {}
    dtypes = {}
    
    unique_tweet_ids = set()
    duplicate_tweet_id_count = 0
    
    unique_authors = set()
    unique_brands = set()
    
    inbound_counts = {True: 0, False: 0}
    
    text_char_lengths = []
    text_word_lengths = []
    
    timestamps = []
    
    single_response_count = 0
    multi_response_count = 0
    no_response_count = 0
    
    has_parent_count = 0
    no_parent_count = 0
    
    # Process in chunks
    chunk_idx = 0
    for chunk in pd.read_csv(RAW_CSV_PATH, chunksize=CHUNK_SIZE, low_memory=False):
        chunk_idx += 1
        total_rows += len(chunk)
        print(f"  Processing chunk {chunk_idx} ({total_rows:,} rows processed so far)...")
        
        # dtypes sample
        if not dtypes:
            dtypes = {col: str(dtype) for col, dtype in chunk.dtypes.items()}
            
        # missing values
        for col in chunk.columns:
            missing_values[col] = missing_values.get(col, 0) + int(chunk[col].isna().sum())
            
        # Tweet IDs & Duplicates
        tids = chunk['tweet_id'].dropna().astype(str).tolist()
        for tid in tids:
            norm_tid = normalize_id(tid)
            if norm_tid in unique_tweet_ids:
                duplicate_tweet_id_count += 1
            else:
                unique_tweet_ids.add(norm_tid)
                
        # Authors & Brands
        authors = chunk['author_id'].dropna().astype(str).tolist()
        for auth in authors:
            auth_str = auth.strip()
            unique_authors.add(auth_str)
            if not auth_str.isdigit():
                unique_brands.add(auth_str)
                
        # Inbound distribution
        inbound_series = chunk['inbound'].value_counts()
        for k, v in inbound_series.items():
            k_bool = bool(k)
            inbound_counts[k_bool] = inbound_counts.get(k_bool, 0) + int(v)
            
        # Response tweet ID analysis
        res_ids_series = chunk['response_tweet_id']
        for val in res_ids_series:
            parsed = parse_response_ids(val)
            if len(parsed) == 0:
                no_response_count += 1
            elif len(parsed) == 1:
                single_response_count += 1
            else:
                multi_response_count += 1
                
        # Parent tweet ID analysis
        parents_series = chunk['in_response_to_tweet_id']
        for val in parents_series:
            norm_p = normalize_id(val)
            if norm_p:
                has_parent_count += 1
            else:
                no_parent_count += 1
                
        # Text length stats sample (keep 10,000 samples per chunk to manage memory)
        texts = chunk['text'].dropna().astype(str).sample(min(10000, len(chunk)), random_state=42)
        for text in texts:
            text_char_lengths.append(len(text))
            text_word_lengths.append(len(text.split()))
            
        # Timestamps min/max sample
        valid_dates = chunk['created_at'].dropna().astype(str)
        if not valid_dates.empty:
            timestamps.append(valid_dates.min())
            timestamps.append(valid_dates.max())

    profile = {
        "file_info": {
            "raw_csv_path": RAW_CSV_PATH,
            "file_size_bytes": file_size_bytes,
            "file_size_mb": file_size_mb
        },
        "dataset_shape": {
            "total_rows": total_rows,
            "columns_count": len(dtypes),
            "columns": list(dtypes.keys()),
            "data_types": dtypes
        },
        "integrity_metrics": {
            "missing_values_per_column": missing_values,
            "duplicate_tweet_id_count": duplicate_tweet_id_count,
            "unique_tweet_ids_count": len(unique_tweet_ids),
            "unique_authors_count": len(unique_authors),
            "unique_brands_count": len(unique_brands),
            "unique_brands_list": sorted(list(unique_brands))
        },
        "semantics_and_relationships": {
            "inbound_distribution": {
                "inbound_true_customer": inbound_counts.get(True, 0),
                "inbound_false_brand": inbound_counts.get(False, 0)
            },
            "response_tweet_id_stats": {
                "no_response": no_response_count,
                "single_response": single_response_count,
                "multi_response": multi_response_count
            },
            "parent_tweet_id_stats": {
                "has_parent": has_parent_count,
                "no_parent_root": no_parent_count
            }
        },
        "text_statistics": {
            "char_length": {
                "min": int(np.min(text_char_lengths)),
                "max": int(np.max(text_char_lengths)),
                "mean": round(float(np.mean(text_char_lengths)), 2),
                "median": float(np.median(text_char_lengths))
            },
            "word_length": {
                "min": int(np.min(text_word_lengths)),
                "max": int(np.max(text_word_lengths)),
                "mean": round(float(np.mean(text_word_lengths)), 2),
                "median": float(np.median(text_word_lengths))
            }
        },
        "temporal_range": {
            "sample_earliest": min(timestamps) if timestamps else None,
            "sample_latest": max(timestamps) if timestamps else None
        }
    }

    os.makedirs(os.path.dirname(DATA_PROFILE_PATH), exist_ok=True)
    with open(DATA_PROFILE_PATH, "w", encoding="utf-8") as f:
        json.dump(profile, f, indent=2)

    print(f"\nData profiling complete! Saved to {DATA_PROFILE_PATH}")

if __name__ == "__main__":
    profile_dataset()
