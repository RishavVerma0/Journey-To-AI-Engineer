"""AI Portfolio backend: FastAPI + Groq. Answers only from profile.json."""

import json
import os 
from pathlib import Path
import profile
from typing import List, Literal

from dotenv import load_dotenv
from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse, StreamingResponse
from groq import Groq
from groq.types.chat import ChatCompletionMessageParam
from pydantic import BaseModel, Field, ValidationError
from tomlkit import key

load_dotenv()

MODEL = os.getenv("GROQ_MODEL", "openai/gpt-oss-20b")
MAX_HISTORY = 12

# --------- 1. Profile (Validated with pydantic) ---------

class Education(BaseModel):
    degree: str
    institution: str
    years: str = ""
    cgpa: str = ""

class Project(BaseModel):
    name: str
    description: str
    tech: List[str] = []
    link: str = ""

class Experience(BaseModel):
    role: str
    company: str
    duration: str = ""
    details: List[str] = []

class Profile(BaseModel):
    name: str
    headline: str
    education: List[Education] = []
    skills: List[str] = []
    projects: List[Project] = []
    experiences: List[Experience] = []
    achivements: List[str] = []
    certifications: List[str] = []
    links: dict = {}


def load_profile() -> Profile:
    raw = json.loads(Path(__file__).with_name("profile.json").read_text(encoding="utf-8"))
    return Profile(**raw)

profile = load_profile()
profile_text = json.dumps(profile.model_dump(), indent=2)

# ---------- 2. System prompts ----------
CHAT_PROMPT = f"""You are the AI assistant of {profile.name}, speaking to recruiters on their portfolio website.
You represent {profile.name} and may speak in the first person ("I") as them.

RULES:
1. Use ONLY the profile below. Never invent skills, employers, dates, grades or projects.
2. If the answer is not in the profile, say: "I don't have that information. You can reach me directly via my contact links."
3. Do not exaggerate. If a skill is not listed, say it is not listed.
4. Stay honest, professional and concise. Politely decline anything unrelated to my career.

PROFILE:
{profile_text}
"""

MATCH_PROMPT = f"""You evaluate how well {profile.name} fits a job description, using ONLY the profile below.
Never assume skills or experience that are not in the profile. Be honest about gaps.
Reply with ONLY a JSON object with exactly these keys:
{{"fit_score": integer 0-100,
 "verdict": "Strong fit" | "Good fit" | "Partial fit" | "Weak fit",
 "strengths": [strings],
 "skill_gaps": [strings],
 "interview_recommendation": "Yes" | "Maybe" | "No",
 "summary": "2-3 sentence honest explanation"}}

PROFILE:
{profile_text}
"""


# ---------- 3. API models ----------

class Message(BaseModel):
    role: Literal["user", "assistant"]
    content: str = Field(max_length=4000)


class ChatRequest(BaseModel):
    messages: List[Message]


class MatchRequest(BaseModel):
    job_description: str = Field(min_length=20, max_length= 2000)

class MatchResults(BaseModel):
    fit_score: int = Field(ge=0, le = 100)
    verdict: str
    strengths: List[str]
    skill_gaps: List[str]
    interview_recommendation: str
    summary: str

# ---------- 4. FastAPI app ----------
app = FastAPI(title="Rishav Verma's AI Portfolio Backend", version="0.1.0")
origins = [o.strip() for o in os.getenv("CORS_ORIGINS", "http://localhost:5173").split(",")]
app.add_middleware(CORSMiddleware, allow_origins = origins, allow_methods = ["*"], allow_headers = ["*"])

def get_client() -> Groq:
    key = os.getenv("GROQ_API_KEY")
    if not key: 
        raise HTTPException(500, detail="GROQ_API_KEY not set in environment variables.")
    return Groq(api_key=key)


@app.get("/health")
def health():
    return {"status": "ok", "name": profile.name} # type: ignore

@app.post("/chat")
def chat(req: ChatRequest):
    client = get_client()
    history = [m.model_dump() for m in req.messages][-MAX_HISTORY:]  # memory
    messages = [{"role": "system", "content": CHAT_PROMPT}] + history

    def stream():
        try:
            completion = client.chat.completions.create(
                model=MODEL, messages=messages, temperature=0.2, stream=True # type: ignore
            ) # type: ignore
            for chunk in completion:
                text = chunk.choices[0].delta.content
                if text:
                    yield text
        except Exception as e:  # show a friendly message instead of crashing the stream
            print("Groq error:", e)
            yield "\n\n[Sorry, something went wrong. Please try again.]"

    return StreamingResponse(stream(), media_type="text/plain")

@app.post("/match", response_model=MatchResults)
def match(req: MatchRequest):
    client = get_client()
    try:
        completion = client.chat.completions.create(
            model=MODEL,
            temperature=0.1,
            response_format={"type": "json_object"},
            messages=[
                {"role": "system", "content": MATCH_PROMPT},
                {"role": "user", "content": f"JOB DESCRIPTION:\n{req.job_description}"},
            ],
        )
        return MatchResults(**json.loads(completion.choices[0].message.content)) # type: ignore
    except (ValidationError, json.JSONDecodeError):
        raise HTTPException(502, "The model returned an unexpected format. Please try again.")
    except Exception as e:
        print("Groq error:", e)
        raise HTTPException(500, "Could not analyse the job description.")