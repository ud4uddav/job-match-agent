import json
from dotenv import load_dotenv
from openai import OpenAI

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


if __name__ == "__main__":
    job_ad = """
    We need a developer who is proficient in Python and preferably TypeScript.
    Experience with LangGraph, LangChain and the OpenAI SDK is expected.
    """
    result = ask_json(
        'List the key technical skills in this job ad as {"requirements": [...]}.',
        job_ad,
    )
    print(result)
    print(result["requirements"])