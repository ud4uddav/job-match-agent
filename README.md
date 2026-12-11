# Job Match Agent 

![CI](https://github.com/ud4uddav/job-match-agent/actions/workflows/ci.yml/badge.svg)

An AI agent that compares a job ad with a CV and returns a fit score, matched skills, skill gaps and tips for improving the CV.

**Live demo:** https://job-match-agent-qq6z.onrender.com
**API docs:** https://job-match-agent-qq6z.onrender.com/docs

> The demo runs on a free hosting tier, so the first request after a quiet period can take about a minute while the server wakes up.

![Screenshot of the Job Match Agent](docs/screenshot.png)

## What it does

1. You paste a job ad and your CV text.
2. The agent extracts the key technical skills from the ad.
3. It compares those skills with your CV.
4. You get a score (0-100), matched skills, gaps and concrete tips.

The score is an LLM's judgement, not an objective measurement. Treat it as a quick second opinion, not a verdict.

## How it works

```
Browser / API client
        |
        v
  FastAPI  (POST /match, input validation)
        |
        v
  LangGraph agent
     START -> extract -> match -> END
                |          |
                v          v
          OpenAI SDK (JSON output)
```

- **State:** a shared dictionary (`job_ad`, `cv`, `requirements`, `result`) that every step reads and updates.
- **`extract` node:** asks the model for the skills in the job ad, as JSON.
- **`match` node:** compares those skills with the CV and returns score, matched, gaps and tips as JSON.
- **FastAPI** validates the request (both fields required, max 5000 characters each) and serves a small web page.

## Tech stack

Python, LangGraph, OpenAI SDK, FastAPI, Pydantic, pytest, GitHub Actions, Render.

## Run it locally

```bash
git clone https://github.com/ud4uddav/job-match-agent.git
cd job-match-agent
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
echo "OPENAI_API_KEY=your-key-here" > .env
uvicorn main:api --reload
```

Open http://127.0.0.1:8000 for the web page, or http://127.0.0.1:8000/docs for the interactive API docs.

To run the agent from the command line with the sample files:

```bash
python agent.py
```

## API

`POST /match`

Request:

```json
{
  "job_ad": "We need a developer with Python and the OpenAI SDK.",
  "cv": "I know Python, React and Node. I built a FastAPI project."
}
```

Response:

```json
{
  "score": 75,
  "matched": ["Python"],
  "gaps": ["OpenAI SDK"],
  "tips": ["Add a project that uses an LLM API"]
}
```

Inputs longer than 5000 characters are rejected with `422`.

## Tests and CI

```bash
pytest
```

The tests replace the LLM call with a fixed fake answer, so they are fast, free and need no API key. They check that:

- the LangGraph agent passes data between nodes correctly,
- the `/match` endpoint returns the expected result,
- oversized input is rejected,
- the home page loads.

They verify the wiring, not the quality of the AI's advice.

GitHub Actions runs the same tests on every push and pull request.

## Deployment

Deployed on Render. The build command is `pip install -r requirements.txt` and the start command is `uvicorn main:api --host 0.0.0.0 --port $PORT`. The OpenAI key is stored as an environment variable on Render and is never committed to the repo.

## Privacy

Text you submit is sent to OpenAI to generate the result. Please do not paste personal details such as phone numbers or addresses.

## How I built this

I designed the two-step flow (extract, then match), the API shape and the input limits. I used Claude as a coding assistant to help write and debug the code, and I worked through each part so that I can explain it: the OpenAI SDK call, structured JSON output, LangGraph state, nodes and edges, FastAPI validation, mocking the LLM in tests, CI and deployment. I ran and tested everything myself.

## Limitations and next steps

- Rate limiting per visitor, to protect the API budget
- A typed response model so the docs show the exact output shape
- Upload a CV as PDF instead of pasting text
- Retry and fallback handling when the model returns malformed JSON
- Compare one CV against several job ads

