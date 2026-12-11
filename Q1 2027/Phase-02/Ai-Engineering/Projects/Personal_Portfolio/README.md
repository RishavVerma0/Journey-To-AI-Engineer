# AI Portfolio: chat with my AI

Recruiters can chat with an AI version of me. It answers **only** from `backend/profile.json`, and can score how well I fit a pasted job description.

**Live site:** _add your Vercel link_ · **API:** _add your Render link_

![Chat screenshot](screenshots/chat.png)
![Job fit screenshot](screenshots/job-fit.png)

## Stack
React (Vite) · FastAPI · Groq (Llama 3.3) · Pydantic

## Run locally
**1. Get a free key** at https://console.groq.com/keys

**2. Backend**
```bash
cd backend
python -m venv venv
source venv/bin/activate        # Windows: venv\Scripts\activate
pip install -r requirements.txt
cp .env.example .env            # then paste your GROQ_API_KEY
uvicorn main:app --reload       # http://localhost:8000/docs
```

**3. Frontend** (new terminal)
```bash
cd frontend
cp .env.example .env
npm install
npm run dev                     # http://localhost:5173
```
Edit `backend/profile.json` with your real details and change `OWNER` in `frontend/src/App.jsx`.

## Deploy backend on Render (free)
1. Push to GitHub (see below).
2. Render → New → Web Service → pick your repo.
3. Root Directory: `backend` · Build: `pip install -r requirements.txt` · Start: `uvicorn main:app --host 0.0.0.0 --port $PORT`
4. Environment variables: `GROQ_API_KEY`, and `CORS_ORIGINS` (set to your Vercel URL after step below).
5. Test `https://your-api.onrender.com/health`.

Free instances sleep when idle, so the first request may take ~30 s.

## Deploy frontend on Vercel
1. Vercel → Add New Project → import the repo.
2. Root Directory: `frontend` (Vite is auto-detected).
3. Environment variable: `VITE_API_URL` = your Render URL (no trailing slash).
4. Deploy, then put the Vercel URL into Render's `CORS_ORIGINS` and redeploy the backend.

## Push to GitHub
```bash
git init
git add .
git commit -m "AI portfolio"
git branch -M main
git remote add origin https://github.com/<you>/ai-portfolio.git
git push -u origin main
```
Never commit `.env` (it is in `.gitignore`). If a key leaks, rotate it in Groq.

## How it works
- `/chat` streams the answer; the frontend sends the full conversation each time (that is the memory).
- `/match` returns JSON validated by Pydantic (`MatchResult`).
- The system prompt forbids invented facts and tells the AI to say when it doesn't know.