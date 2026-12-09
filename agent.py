import json
from dotenv import load_dotenv
from openai import OpenAI
from typing import TypedDict
from langgraph.graph import StateGraph, START, END

load_dotenv()


def ask_json(system, user):
    client = OpenAI()
    response = client.chat.completions.create(
        model="gpt-4o-mini",
        response_format={"type": "json_object"},
        messages=[
            {"role": "system", "content": system + " Reply with JSON only."},
            {"role": "user", "content": user},
        ],
    )
    return json.loads(response.choices[0].message.content)


class State(TypedDict):
    job_ad: str
    cv: str
    requirements: list
    result: dict


def extract(state: State):
    data = ask_json(
        'List the key technical skills in this job ad as {"requirements": [...]}.',
        state["job_ad"],
    )
    return {"requirements": data["requirements"]}


def match(state: State):
    data = ask_json(
        "Compare the CV to the skills list. Return "
        '{"score": <0-100>, "matched": [...], "gaps": [...], "tips": [...]}.',
        f"Skills: {state['requirements']}\n\nCV:\n{state['cv']}",
    )
    return {"result": data}


graph = StateGraph(State)
graph.add_node("extract", extract)
graph.add_node("match", match)
graph.add_edge(START, "extract")
graph.add_edge("extract", "match")
graph.add_edge("match", END)
app = graph.compile()


if __name__ == "__main__":
    out = app.invoke({
        "job_ad": open("examples/sample_ad.txt").read(),
        "cv": open("examples/sample_cv.txt").read(),
    })
    print(json.dumps(out["result"], indent=2))
