
import json

from langgraph.types import interrupt
from langchain_groq import ChatGroq

from config import GROQ_API_KEY, GROQ_MODEL
from prompts import (
    SEARCH_SYSTEM_PROMPT,
    ANALYSIS_SYSTEM_PROMPT
)
from tools import search_jobs
from services.analysis import analyse_market
from schemas import MarketBrief


llm = ChatGroq(
    model=GROQ_MODEL,
    api_key=GROQ_API_KEY,
    temperature=0
)


def validate_request(state):

    role = state.get("role", "").strip()
    location = state.get("location", "").strip()

    questions = []

    if not role:
        questions.append("Which job role are you hiring for?")

    elif role.lower() in [
        "engineer", "developer", "analyst", "manager"
    ]:
        questions.append(
            f"Which type of {role} do you mean?"
        )

    if not location:
        questions.append(
            "Which city or geographical area?"
        )

    elif location.lower() in [
        "india", "usa", "texas", "california"
    ]:
        questions.append(
            f"Do you mean the whole {location} "
            "or a particular city?"
        )

    return {
        "clarification_questions": questions,
        "clarification_complete": not bool(questions)
    }


def clarification_node(state):

    answers = interrupt({
        "message": "Please clarify your hiring request.",
        "questions": state.get(
            "clarification_questions", []
        )
    })

    return {
        "role": answers.get("role", state.get("role", "")),
        "location": answers.get(
            "location", state.get("location", "")
        ),
        "seniority": answers.get(
            "seniority", state.get("seniority", "")
        ),
        "currency": answers.get(
            "currency", state.get("currency", "INR")
        ),
        "clarification_answers": answers,
        "clarification_complete": True
    }


def plan_search_node(state):

    role = state["role"]
    location = state["location"]

    prompt = f"""
    Create useful job title variations for:
    Role: {role}
    Location: {location}

    Return JSON with a key named titles.
    Include no more than 3 relevant variations.
    """

    response = llm.invoke(prompt)

    try:
        data = json.loads(response.content)
        titles = data.get("titles", [role])
    except (ValueError, TypeError):
        titles = [role]

    titles = [
        title.strip()
        for title in titles
        if isinstance(title, str) and title.strip()
    ]

    if not titles:
        titles = [role]

    return {
        "search_titles": titles[:3],
        "search_plan": {
            "role": role,
            "location": location,
            "titles": titles[:3]
        }
    }


def fetch_postings_node(state):

    tool_enabled_llm = llm.bind_tools([search_jobs])

    titles = state.get("search_titles", [])
    location = state["location"]

    all_jobs = list(state.get("postings", []))
    errors = list(state.get("errors", []))

    for title in titles:

        try:
            response = tool_enabled_llm.invoke([
                (
                    "system",
                    SEARCH_SYSTEM_PROMPT
                ),
                (
                    "human",
                    f"Search for jobs with title "
                    f"{title} in {location}. "
                    f"Use the search_jobs tool."
                )
            ])

            for tool_call in response.tool_calls:

                if tool_call["name"] == "search_jobs":

                    result = search_jobs.invoke(
                        tool_call["args"]
                    )

                    if isinstance(result, list):
                        all_jobs.extend(result)

        except Exception as exc:
            errors.append(
                f"Search failed for {title}: {str(exc)}"
            )

    unique = {}

    for job in all_jobs:

        key = (
            job.get("id")
            or job.get("url")
            or (
                job.get("title"),
                job.get("company"),
                job.get("location")
            )
        )

        unique[str(key)] = job

    return {
        "postings": list(unique.values()),
        "search_attempts": (
            state.get("search_attempts", 0) + 1
        ),
        "errors": errors
    }


def check_postings_node(state):

    enough = len(state.get("postings", [])) >= (
        state.get("target_postings", 20)
    )

    return {"enough_postings": enough}


def broaden_search_node(state):

    old_titles = state.get("search_titles", [])
    role = state.get("role", "")

    expanded = list(old_titles)

    if role not in expanded:
        expanded.append(role)

    return {
        "search_titles": list(dict.fromkeys(expanded)),
        "run_notes": list(
            state.get("run_notes", [])
        ) + ["Search broadened because posting count was low."]
    }


def analyse_postings_node(state):

    postings = state.get("postings", [])

    # Process large datasets in batches.
    batch_size = 200

    combined = {
        "total_postings": len(postings),
        "salary_disclosure_count": 0,
        "salary_values": [],
        "top_companies": [],
        "top_skills": []
    }

    all_analysis = []

    for start in range(0, len(postings), batch_size):

        batch = postings[start:start + batch_size]

        result = analyse_market(batch)

        all_analysis.append(result)

    # Recalculate aggregate statistics across all postings.
    result = analyse_market(postings)

    return {
        "analysis_results": result
    }


def generate_brief_node(state):

    analysis = state.get("analysis_results", {})

    prompt = f"""
    {ANALYSIS_SYSTEM_PROMPT}

    Role: {state.get('role')}
    Location: {state.get('location')}
    Currency: {state.get('currency', 'INR')}

    Verified analysis data:
    {json.dumps(analysis, default=str)}

    Write a structured talent market brief.

    Include:
    - A 2-3 sentence summary.
    - Evidence-backed insights.
    - Confidence levels.
    - Recommended job title.
    - Salary band, if supported by the data.
    - Top skills.
    - Hiring outlook.
    - Run notes.

    Never invent data.
    """

    structured_llm = llm.with_structured_output(
        MarketBrief
    )

    brief = structured_llm.invoke(prompt)

    brief_data = brief.model_dump()

    markdown = f"""
# Talent Market Brief

**Role:** {brief.role}

**Location:** {brief.location}

## Summary

{brief.summary}

## Market Insights

{chr(10).join(
    f"- {item.finding} "
    f"(Confidence: {item.confidence}; "
    f"Postings: {item.postings_count})"
    for item in brief.insights
)}

## Recommendations

**Suggested title:** {brief.recommendations.suggested_job_title}

**Salary range:** {brief.recommendations.salary_min} -
{brief.recommendations.salary_max} {brief.recommendations.currency}

**Top skills:** {", ".join(brief.recommendations.top_skills)}

## Hiring Outlook

**{brief.hiring_outlook.rating}**

{brief.hiring_outlook.reason}

## Run Notes

Postings analysed: {brief.run_notes.postings_analysed}
"""

    return {
        "brief_json": brief_data,
        "brief_markdown": markdown
    }
