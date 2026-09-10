"""
Phase 2G: FAISS Vector Search & Retrieval Corpus Engine.
Builds FAISS index over historical resolved AmazonHelp cases and retrieves top-K candidates.
"""
import os
import json
import numpy as np
import faiss
from src.embeddings import DenseEmbedder

from src.config import DATA_PROCESSED_DIR

class FAISSRetriever:
    def __init__(self, embedder=None, auto_load=True):
        self.embedder = embedder or DenseEmbedder()
        self.index = None
        self.corpus_records = []
        if auto_load:
            index_path = os.path.join(DATA_PROCESSED_DIR, "faiss.index")
            metadata_path = os.path.join(DATA_PROCESSED_DIR, "retrieval_corpus.json")
            if os.path.exists(index_path) and os.path.exists(metadata_path):
                self.load(index_path, metadata_path)
        
    def build_index(self, records):
        """
        Args:
            records (list of dict): List of corpus cases containing:
                - conversation_id
                - customer_issue
                - brand_response
                - resolution_status
        """
        self.corpus_records = records
        texts = [r['customer_issue'] for r in records]
        
        if hasattr(self.embedder, 'fit_fallback'):
            self.embedder.fit_fallback(texts)
            
        embeddings = self.embedder.encode(texts)
        dim = embeddings.shape[1]
        
        # Build FAISS inner-product index (cosine similarity for normalized vectors)
        self.index = faiss.IndexFlatIP(dim)
        # Normalize embeddings for cosine distance
        faiss.normalize_L2(embeddings)
        self.index.add(embeddings)
        print(f"FAISS index built with {self.index.ntotal} records of dimension {dim}.")
        
    def retrieve(self, query_text, top_k=20):
        if self.index is None or not self.corpus_records:
            return []
            
        q_emb = self.embedder.encode([query_text])
        faiss.normalize_L2(q_emb)
        scores, indices = self.index.search(q_emb, top_k)
        
        results = []
        for rank, idx in enumerate(indices[0]):
            if idx < 0 or idx >= len(self.corpus_records):
                continue
            rec = self.corpus_records[idx].copy()
            rec['similarity_score'] = round(float(scores[0][rank]), 4)
            results.append(rec)
            
        return results

    def save(self, index_path, metadata_path):
        os.makedirs(os.path.dirname(index_path), exist_ok=True)
        if self.index is not None:
            faiss.write_index(self.index, index_path)
        with open(metadata_path, "w", encoding="utf-8") as f:
            json.dump(self.corpus_records, f, indent=2)
            
    def load(self, index_path, metadata_path):
        if os.path.exists(index_path) and os.path.exists(metadata_path):
            self.index = faiss.read_index(index_path)
            with open(metadata_path, "r", encoding="utf-8") as f:
                self.corpus_records = json.load(f)
            # Ensure embedder fallback is fitted on corpus texts
            texts = [r['customer_issue'] for r in self.corpus_records]
            if hasattr(self.embedder, 'fit_fallback'):
                self.embedder.fit_fallback(texts)
            print(f"Loaded FAISS index with {self.index.ntotal} records from {index_path}.")
            return True
        return False
