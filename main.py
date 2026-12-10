from fastapi import FastAPI
from pydantic import BaseModel, Field

from agent import app as graph

api = FastAPI(title="Job Match Agent")


class MatchRequest(BaseModel):
    job_ad: str = Field(max_length=5000)
    cv: str = Field(max_length=5000)

class MatchResponse(BaseModel):
    score: int
    matched: list[str]
    gaps: list[str]
    tips: list[str]


@api.get("/")
def health():
    return {"status": "ok"}


@api.post("/match", response_model=MatchResponse)
def match(req: MatchRequest):
    out = graph.invoke({"job_ad": req.job_ad, "cv": req.cv})
    return out["result"]

