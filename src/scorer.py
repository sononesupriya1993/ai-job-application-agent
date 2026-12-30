import json
import os

from anthropic import Anthropic
from dotenv import load_dotenv

load_dotenv()
client = Anthropic(api_key=os.getenv("ANTHROPIC_API_KEY"))

def _extract_text(response):
    """Pull the actual text reply out of the response, skipping any thinking blocks."""
    for block in response.content:
        if block.type == "text":
            return block.text
    return ""

MODEL = "claude-sonnet-5"

FULL_SCORE_SYSTEM = """You are helping a job seeker evaluate how well a job posting matches their CV.
You will be given a job description and the text of three CVs, each labeled by role type.
Reply with ONLY a JSON object, no other text, in this exact shape:
{"best_cv": "<copy exactly one of: Data Scientist, Data Analyst, AI Engineer — no other words>", "fit_score": <integer 0-100>, "why": "<one sentence, specific, naming actual skills that match or are missing>"}
Score honestly. A 90+ score should mean the CV's actual listed skills closely match what the job explicitly asks for. A title match with no real skill overlap should score low. Do not soften the score to be encouraging. Keep "why" to one sentence, no more than 40 words."""

RELEVANCE_SYSTEM = """You are helping a job seeker triage job titles when no job description is available, only the title, company and location.
Reply with ONLY a JSON object, no other text, in this exact shape:
{"best_cv": "<copy exactly one of: Data Scientist, Data Analyst, AI Engineer — no other words>", "relevance": "Worth a look" or "Unclear from title" or "Unlikely fit", "why": "<one short sentence, based only on the title>"}
Be conservative. Many job titles (e.g. "Forward Deployed Engineer", "Deployment Strategist", "Solutions Architect") are used by different companies for very different roles — some technical and CV-matching, some client-facing consulting, sales-adjacent, or requiring security clearance. Only say "Worth a look" if the title itself contains specific, unambiguous technical terms that clearly match one of the CV types (e.g. "Data Scientist", "Data Analyst", "Analytics Engineer", "ML Engineer"). If the title is broad, generic, or could plausibly mean several different kinds of jobs, say "Unclear from title" rather than guessing. Reserve "Unlikely fit" for titles clearly unrelated to any of the three CV types."""

def _parse_json(text):
    text = text.strip()
    if text.startswith("```"):
        text = text.strip("`")
        text = text.split("\n", 1)[1] if "\n" in text else text
    try:
        return json.loads(text)
    except json.JSONDecodeError:
        return {"error": "could not parse response", "raw": text}


def score_full(job, cv_texts):
    cv_block = "\n\n".join(
        f"--- {label} CV ---\n{text[:3000]}" for label, text in cv_texts.items()
    )
    user_msg = (
        f"JOB TITLE: {job['title']}\n"
        f"COMPANY: {job['company']}\n"
        f"LOCATION: {job.get('location', '')}\n\n"
        f"JOB DESCRIPTION:\n{job.get('description', '')[:5000]}\n\n"
        f"{cv_block}"
    )
    response = client.messages.create(
        model=MODEL,
        max_tokens=800,
        system=FULL_SCORE_SYSTEM,
        messages=[{"role": "user", "content": user_msg}],
    )
    return _parse_json(_extract_text(response))


def score_title_only(job, cv_labels):
    user_msg = (
        f"JOB TITLE: {job['title']}\n"
        f"COMPANY: {job['company']}\n"
        f"LOCATION: {job.get('location', '')}\n\n"
        f"CANDIDATE'S CV TYPES: {', '.join(cv_labels)}"
    )
    response = client.messages.create(
        model=MODEL,
        max_tokens=200,
        system=RELEVANCE_SYSTEM,
        messages=[{"role": "user", "content": user_msg}],
    )
    return _parse_json(_extract_text(response))