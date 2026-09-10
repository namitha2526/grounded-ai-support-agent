"""
Phase 2G: Semantic Embedding Module.
Provides dense vector encoding for historical AmazonHelp cases and incoming customer queries.
Supports SentenceTransformers / HuggingFace embeddings with fallback to TF-IDF dense projection.
"""
import numpy as np
from sklearn.feature_extraction.text import TfidfVectorizer

class DenseEmbedder:
    def __init__(self, model_name="sentence-transformers/all-MiniLM-L6-v2"):
        self.model_name = model_name
        self.st_model = None
        self.tfidf_fallback = None
        self._init_model()

    def _init_model(self):
        try:
            from sentence_transformers import SentenceTransformer
            print(f"Loading embedding model: {self.model_name}...")
            self.st_model = SentenceTransformer(self.model_name)
        except Exception as e:
            print(f"SentenceTransformer not loaded ({e}). Using TF-IDF 384-dim dense projection embedder.")
            self.tfidf_fallback = TfidfVectorizer(max_features=384)

    def fit_fallback(self, texts):
        if self.tfidf_fallback is not None:
            self.tfidf_fallback.fit(texts)

    def encode(self, texts):
        if isinstance(texts, str):
            texts = [texts]
            
        if self.st_model is not None:
            embeddings = self.st_model.encode(texts, convert_to_numpy=True, show_progress_bar=False)
            return embeddings.astype('float32')
            
        if self.tfidf_fallback is not None:
            vecs = self.tfidf_fallback.transform(texts).toarray()
            # Normalize to unit length for inner product / cosine similarity
            norms = np.linalg.norm(vecs, axis=1, keepdims=True)
            norms[norms == 0] = 1.0
            return (vecs / norms).astype('float32')
            
        # Default random zero projection safeguard
        return np.zeros((len(texts), 384), dtype='float32')
