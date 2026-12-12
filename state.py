
from typing import TypedDict, List, Dict, Any, Optional


class ScoutState(TypedDict, total=False):

    # User input
    role: str
    location: str
    seniority: str
    work_mode: str
    currency: str

    # Human-in-the-loop
    clarification_questions: List[str]
    clarification_answers: Dict[str, Any]
    clarification_complete: bool

    # Search planning
    search_titles: List[str]
    search_plan: Dict[str, Any]

    # Job collection
    postings: List[Dict[str, Any]]
    search_attempts: int
    target_postings: int
    enough_postings: bool

    # Analysis
    analysis_results: Dict[str, Any]

    # Final output
    brief_json: Dict[str, Any]
    brief_markdown: str

    # Run tracking
    assumptions: List[str]
    errors: List[str]
    run_notes: List[str]
