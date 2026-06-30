from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from github_client import get_commits
from vector_store import ingest_commits
from rag_engine import answer_question

app = FastAPI(title="DevLog AI")
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"]
)
class IngestRequest(BaseModel):
    owner: str
    repo: str
    max_commits: int = 100

class ChatRequest(BaseModel):
    question: str
    repo_name: str

@app.get("/")
def root():
    return{
        "status":"DevLog AI is running"
    }

@app.post("/ingest")
async def ingest_repo(req: IngestRequest):
    try:
        commits = get_commits(req.owner, req.repo,req.max_commits)
        if not commits:
            raise HTTPException(
                status_code=404,
                detail="No commits found. Check that the owner and repo names are correct and the repo is public."
            )
        repo_name = f"{req.owner}/{req.repo}"
        count = ingest_commits(commits,repo_name)
        return{
            "message": f"Successfully ingested {count} commits from {repo_name}",
            "commit_count": count,
            "repo": repo_name,
            "sample_commit": commits[0]["message"]
        }
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))
    
@app.post("/chat")
async def chat(req:ChatRequest):
    try:
        result = answer_question(req.question,req.repo_name)
        return result
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))