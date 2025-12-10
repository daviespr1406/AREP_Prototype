from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
import requests
import os

CRAWLER_URL = os.environ.get("CRAWLER_URL", "http://crawler:8001")
ANALYZER_URL = os.environ.get("ANALYZER_URL", "http://analyzer:8002")

app = FastAPI(title="Orchestrator API")

origins = [
    "http://localhost:3000",
    "http://127.0.0.1:3000",
]

app.add_middleware(
    CORSMiddleware,
    allow_origins=origins,      
    allow_credentials=True,     
    allow_methods=["*"],        
    allow_headers=["*"],         
)

class SubmitRepo(BaseModel):
    url: str

@app.post("/submit")
async def submit(repo: SubmitRepo):
    try:
        r = requests.post(f"{CRAWLER_URL}/crawl", json={"url": repo.url}, timeout=120)
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Crawler unreachable: {e}")
    if r.status_code != 200:
        raise HTTPException(status_code=400, detail=f"Crawler error: {r.text}")
    crawl = r.json()

    payload = {"repo_path": crawl['path'], "files": crawl['files']}
    try:
        r2 = requests.post(f"{ANALYZER_URL}/analyze", json=payload, timeout=300)
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Analyzer unreachable: {e}")
    if r2.status_code != 200:
        raise HTTPException(status_code=400, detail=f"Analyzer error: {r2.text}")
    analysis = r2.json()

    return {"repo_id": crawl['repo_id'], "files": analysis['files'], "summary": analysis.get('summary', {})}

@app.get("/health")
async def health():
    return {"status": "ok"}
