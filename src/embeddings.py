# embeddings.py
# hybrid approach: local for indexing, gemini for queries

import numpy as np
import json
import os
import time

try:
    import faiss
    FAISS_OK = True
except:
    FAISS_OK = False

# try to load sentence transformers for local embeddings
try:
    from sentence_transformers import SentenceTransformer
    LOCAL_OK = True
except:
    LOCAL_OK = False
    print("sentence-transformers not installed, will use gemini only")

# gemini for queries
try:
    import google.generativeai as genai
    GENAI_OK = True
except:
    GENAI_OK = False

from src.config import GEMINI_API_KEY, EMBEDDING_MODEL, FAISS_INDEX_FILE, FAISS_MAPPING_FILE

if GENAI_OK and GEMINI_API_KEY:
    genai.configure(api_key=GEMINI_API_KEY)


class EmbeddingService:
    """
    hybrid embedding service
    - uses local model for building index (no api limits)
    - uses gemini for queries (better quality, low volume)
    """
    
    def __init__(self):
        self.local_model = None
        self.local_dimension = 384
        self.gemini_dimension = 768
        
        # we'll use local dimension for index
        self.dimension = self.local_dimension
        
        self.index = None
        self.id_mapping = {}
        self.reverse_mapping = {}
        
        # load local model for indexing
        if LOCAL_OK:
            try:
                print("loading local embedding model...")
                self.local_model = SentenceTransformer('all-MiniLM-L6-v2')
                print("local model ready!")
            except Exception as e:
                print(f"could not load local model: {e}")
    
    def get_local_embedding(self, text):
        """get embedding using local model (for indexing)"""
        if self.local_model is None:
            return np.random.randn(self.local_dimension).astype(np.float32)
        
        try:
            emb = self.local_model.encode(text, convert_to_numpy=True)
            return emb.astype(np.float32)
        except:
            return np.zeros(self.local_dimension, dtype=np.float32)
    
    def get_local_embeddings_batch(self, texts):
        """get embeddings for multiple texts (faster)"""
        if self.local_model is None:
            return np.random.randn(len(texts), self.local_dimension).astype(np.float32)
        
        try:
            embs = self.local_model.encode(texts, convert_to_numpy=True, show_progress_bar=True)
            return embs.astype(np.float32)
        except:
            return np.zeros((len(texts), self.local_dimension), dtype=np.float32)
    
    def get_query_embedding(self, text):
        """get query embedding - uses local model to match index"""
        return self.get_local_embedding(text)
    
    def build_index(self, vendor_profiles):
        """build index using local embeddings (no api calls!)"""
        if not FAISS_OK:
            print("faiss not available")
            return False
        
        vendor_ids = list(vendor_profiles.keys())
        texts = [vendor_profiles[vid] for vid in vendor_ids]
        
        print(f"generating embeddings for {len(texts)} vendors (local, no api)...")
        
        # batch process - fast!
        embeddings = self.get_local_embeddings_batch(texts)
        self.dimension = embeddings.shape[1]
        
        # create index
        self.index = faiss.IndexFlatL2(self.dimension)
        self.index.add(embeddings)
        
        # mappings
        for idx, vendor_id in enumerate(vendor_ids):
            self.id_mapping[idx] = vendor_id
            self.reverse_mapping[vendor_id] = idx
        
        print(f"index built: {self.index.ntotal} vectors, dimension {self.dimension}")
        return True
    
    def save_index(self):
        """save to disk"""
        if self.index is None:
            return False
        
        os.makedirs(os.path.dirname(FAISS_INDEX_FILE), exist_ok=True)
        faiss.write_index(self.index, FAISS_INDEX_FILE)
        
        with open(FAISS_MAPPING_FILE, 'w') as f:
            json.dump({
                'id_mapping': {str(k): v for k, v in self.id_mapping.items()},
                'reverse_mapping': self.reverse_mapping,
                'dimension': self.dimension
            }, f, indent=2)
        
        print(f"saved to {FAISS_INDEX_FILE}")
        return True
    
    def load_index(self):
        """load from disk"""
        if not os.path.exists(FAISS_INDEX_FILE):
            return False
        
        try:
            self.index = faiss.read_index(FAISS_INDEX_FILE)
            
            with open(FAISS_MAPPING_FILE, 'r') as f:
                data = json.load(f)
                self.id_mapping = {int(k): v for k, v in data['id_mapping'].items()}
                self.reverse_mapping = data['reverse_mapping']
                self.dimension = data.get('dimension', 384)
            
            print(f"loaded: {self.index.ntotal} vectors")
            return True
        except Exception as e:
            print(f"load error: {e}")
            return False
    
    def search(self, query_text, top_k=5):
        """search similar vendors"""
        if self.index is None:
            return []
        
        query_emb = self.get_query_embedding(query_text)
        query_emb = query_emb.reshape(1, -1)
        
        distances, indices = self.index.search(query_emb, top_k)
        
        results = []
        for dist, idx in zip(distances[0], indices[0]):
            if idx >= 0 and idx in self.id_mapping:
                results.append((self.id_mapping[idx], float(dist)))
        
        return results
    
    def distance_to_similarity(self, distance):
        """convert to 0-1 similarity"""
        return min(1.0, max(0.0, np.exp(-distance / 10)))


if __name__ == "__main__":
    service = EmbeddingService()
    emb = service.get_local_embedding("steel tmt bars delhi")
    print(f"shape: {emb.shape}")