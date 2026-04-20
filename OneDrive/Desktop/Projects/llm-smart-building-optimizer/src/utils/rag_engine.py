import numpy as np

class EnergyRAG:
    def __init__(self, knowledge_path="data/energy_knowledge.txt"):
        self.chunks = []
        self.embeddings = []
        self._load_knowledge(knowledge_path)
        self._build_index()

    def _load_knowledge(self, path):
        with open(path, "r") as f:
            lines = [l.strip() for l in f.readlines() if l.strip()]
        self.chunks = lines

    def _simple_embed(self, text):
        words = set(text.lower().split())
        vocab = ["hvac", "temperature", "occupancy", "energy", "lighting",
                 "peak", "humidity", "standby", "setback", "cooling",
                 "heating", "efficiency", "reduce", "consumption", "building"]
        return np.array([1.0 if w in words else 0.0 for w in vocab])

    def _build_index(self):
        self.embeddings = [self._simple_embed(c) for c in self.chunks]

    def retrieve(self, query, k=2):
        q_vec = self._simple_embed(query)
        scores = []
        for i, emb in enumerate(self.embeddings):
            norm = np.linalg.norm(q_vec) * np.linalg.norm(emb)
            score = np.dot(q_vec, emb) / norm if norm > 0 else 0
            scores.append((score, i))
        scores.sort(reverse=True)
        top = [self.chunks[i] for _, i in scores[:k]]
        return "\n".join(top)