
from langchain_core.tools import tool
from services.jobs_api import fetch_jobs


@tool
def search_jobs(
    title: str,
    location: str,
    page: int = 1
) -> list:
    """
    Search real job postings by job title and location.

    Args:
        title: Job title such as Data Analyst.
        location: City or location such as Bangalore.
        page: Adzuna result page number.

    Returns:
        A list of job postings with employer,
        salary, description and posting date.
    """

    return fetch_jobs(
        title=title,
        location=location,
        page=page,
        results_per_page=50
    )
