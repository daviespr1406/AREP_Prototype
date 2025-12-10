from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
import tempfile
import git
import os
import shutil
import uuid

app = FastAPI(title="Crawler Service")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

class CrawlRequest(BaseModel):
    url: str

BASE_STORAGE = os.environ.get("CRAWL_BASE", "/data/repos")
os.makedirs(BASE_STORAGE, exist_ok=True)

@app.post("/crawl")
async def crawl_repo(req: CrawlRequest):
    repo_id = str(uuid.uuid4())
    target = os.path.join(BASE_STORAGE, repo_id)
    try:
        git.Repo.clone_from(req.url, target)
    except Exception as e:
        if os.path.exists(target):
            shutil.rmtree(target)
        raise HTTPException(status_code=400, detail=f"Clone failed: {e}")

    file_list = []
    for root, dirs, files in os.walk(target):
        for f in files:
            if f.endswith(('.py', '.java', '.js', '.jsx', '.ts', '.go', '.cpp', '.c')):
                rel = os.path.relpath(os.path.join(root, f), target)
                file_list.append(rel)

    return {"repo_id": repo_id, "path": target, "files": file_list}

@app.get("/health")
async def health():
    return {"status": "ok"}
