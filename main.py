from fastapi import FastAPI
from pydantic import BaseModel, Field
from agent import app as graph
from fastapi.responses import HTMLResponse

PAGE = """<!doctype html>
<html lang="en">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <title>Job Match Agent</title>
  <style>
    body { font-family: system-ui, sans-serif; max-width: 760px; margin: 2rem auto; padding: 0 1rem; }
    textarea { width: 100%; height: 160px; margin-bottom: 1rem; }
    button { padding: .6rem 1.2rem; font-size: 1rem; }
    h3 { margin-bottom: .3rem; }
  </style>
</head>
<body>
  <h1>Job Match Agent</h1>
  <p>Paste a job ad and your CV to get a fit score, gaps and tips.
     Please do not paste personal details. Text is sent to OpenAI.</p>
  <textarea id="ad" placeholder="Job ad"></textarea>
  <textarea id="cv" placeholder="CV text"></textarea>
  <button id="go">Match</button>
  <p id="status"></p>
  <div id="out"></div>
  <script>
    const out = document.getElementById("out");
    const status = document.getElementById("status");

    function section(title, text) {
      const h = document.createElement("h3");
      h.textContent = title;
      const p = document.createElement("p");
      p.textContent = text;
      out.append(h, p);
    }

    document.getElementById("go").onclick = async () => {
      out.innerHTML = "";
      status.textContent = "Working... the first request may take a minute.";
      try {
        const r = await fetch("/match", {
          method: "POST",
          headers: { "Content-Type": "application/json" },
          body: JSON.stringify({
            job_ad: document.getElementById("ad").value,
            cv: document.getElementById("cv").value,
          }),
        });
        if (!r.ok) {
          status.textContent = "Error " + r.status + ": check that both boxes are filled and under 5000 characters.";
          return;
        }
        const d = await r.json();
        status.textContent = "";
        section("Score", d.score + " / 100");
        section("Matched", d.matched.join(", "));
        section("Gaps", d.gaps.join(", "));
        section("Tips", d.tips.join(" | "));
      } catch (e) {
        status.textContent = "Something went wrong. Try again.";
      }
    };
  </script>
</body>
</html>"""


api = FastAPI(title="Job Match Agent")


class MatchRequest(BaseModel):
    job_ad: str = Field(max_length=5000)
    cv: str = Field(max_length=5000)

class MatchResponse(BaseModel):
    score: int
    matched: list[str]
    gaps: list[str]
    tips: list[str]

PAGE = """<!doctype html>
<html lang="en">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <title>Job Match Agent</title>
  <style>
    body { font-family: system-ui, sans-serif; max-width: 760px; margin: 2rem auto; padding: 0 1rem; }
    textarea { width: 100%; height: 160px; margin-bottom: 1rem; }
    button { padding: .6rem 1.2rem; font-size: 1rem; }
    h3 { margin-bottom: .3rem; }
  </style>
</head>
<body>
  <h1>Job Match Agent</h1>
  <p>Paste a job ad and your CV to get a fit score, gaps and tips.
     Please do not paste personal details. Text is sent to OpenAI.</p>
  <textarea id="ad" placeholder="Job ad"></textarea>
  <textarea id="cv" placeholder="CV text"></textarea>
  <button id="go">Match</button>
  <p id="status"></p>
  <div id="out"></div>
  <script>
    const out = document.getElementById("out");
    const status = document.getElementById("status");

    function section(title, text) {
      const h = document.createElement("h3");
      h.textContent = title;
      const p = document.createElement("p");
      p.textContent = text;
      out.append(h, p);
    }

    document.getElementById("go").onclick = async () => {
      out.innerHTML = "";
      status.textContent = "Working... the first request may take a minute.";
      try {
        const r = await fetch("/match", {
          method: "POST",
          headers: { "Content-Type": "application/json" },
          body: JSON.stringify({
            job_ad: document.getElementById("ad").value,
            cv: document.getElementById("cv").value,
          }),
        });
        if (!r.ok) {
          status.textContent = "Error " + r.status + ": check that both boxes are filled and under 5000 characters.";
          return;
        }
        const d = await r.json();
        status.textContent = "";
        section("Score", d.score + " / 100");
        section("Matched", d.matched.join(", "));
        section("Gaps", d.gaps.join(", "));
        section("Tips", d.tips.join(" | "));
      } catch (e) {
        status.textContent = "Something went wrong. Try again.";
      }
    };
  </script>
</body>
</html>"""


@api.get("/", response_class=HTMLResponse)
def home():
    return PAGE                                           


@api.get("/health")
def health():
    return {"status": "ok"}


@api.post("/match", response_model=MatchResponse)
def match(req: MatchRequest):
    out = graph.invoke({"job_ad": req.job_ad, "cv": req.cv})
    return out["result"]

