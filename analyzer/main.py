from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
import os
import torch
from typing import List
from transformers import AutoTokenizer, AutoModel
from sklearn.cluster import KMeans
from sklearn.ensemble import IsolationForest
import numpy as np

app = FastAPI(title="Analyzer Service")
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Load CodeBERT model and tokenizer
print("Loading CodeBERT model...")
tokenizer = AutoTokenizer.from_pretrained("microsoft/codebert-base")
model = AutoModel.from_pretrained("microsoft/codebert-base")
print("CodeBERT model loaded.")

class AnalyzeRequest(BaseModel):
    repo_path: str
    files: List[str]

def get_code_embedding(code: str):
    # Tokenize and truncate to 512 tokens
    inputs = tokenizer(code, return_tensors="pt", max_length=512, truncation=True, padding=True)
    with torch.no_grad():
        outputs = model(**inputs)
    # Use the [CLS] token embedding (first token)
    embedding = outputs.last_hidden_state[:, 0, :].squeeze().numpy()
    return embedding

@app.post("/analyze")
async def analyze(req: AnalyzeRequest):
    if not os.path.exists(req.repo_path):
        raise HTTPException(status_code=400, detail="repo_path not exists")

    embeddings = []
    file_meta = []
    
    print(f"Analyzing {len(req.files)} files...")
    
    for f in req.files:
        full = os.path.join(req.repo_path, f)
        try:
            with open(full, 'r', encoding='utf-8', errors='ignore') as fh:
                code = fh.read()
        except Exception:
            continue
            
        if not code.strip():
            continue

        try:
            emb = get_code_embedding(code)
            embeddings.append(emb)
            file_meta.append({"file": f, "size": len(code)})
        except Exception as e:
            print(f"Error embedding {f}: {e}")
            continue

    if not embeddings:
        return {"files": [], "summary": {"n_files": 0, "note": "No valid files to analyze"}}

    # Perform K-Means clustering
    # Determine K (number of clusters) - heuristic: sqrt(n/2) or max 5, min 2
    n_samples = len(embeddings)
    n_clusters = max(2, min(5, int(np.sqrt(n_samples))))
    
    if n_samples < 2:
        n_clusters = 1
        labels = [0] * n_samples
        anomaly_scores = [0.0] * n_samples # Not enough data for anomaly detection
    else:
        # Clustering
        kmeans = KMeans(n_clusters=n_clusters, random_state=42)
        labels = kmeans.fit_predict(embeddings)
        
        # Anomaly Detection (Isolation Forest)
        iso_forest = IsolationForest(contamination='auto', random_state=42)
        iso_forest.fit(embeddings)
        # decision_function returns negative for outliers, positive for inliers.
        # We normalize this to a 0-100 "Quality/Consistency" score.
        raw_scores = iso_forest.decision_function(embeddings)
        
        anomaly_scores = []
        for s in raw_scores:
            # Map -0.5 -> 0, 0.5 -> 100
            norm_score = max(0, min(100, (s + 0.5) * 100))
            anomaly_scores.append(norm_score)

    results = []
    for meta, label, score in zip(file_meta, labels, anomaly_scores):
        results.append({
            "file": meta['file'], 
            "size": meta['size'], 
            "cluster": int(label),
            "quality_score": round(score, 2)
        })

    return {
        "files": results, 
        "summary": {
            "n_files": len(results),
            "n_clusters": int(n_clusters),
            "model": "microsoft/codebert-base + IsolationForest"
        }
    }

@app.get("/health")
async def health():
    return {"status": "ok"}
