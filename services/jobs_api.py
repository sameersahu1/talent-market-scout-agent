
import requests
from config import (
    ADZUNA_APP_ID,
    ADZUNA_API_KEY,
    ADZUNA_COUNTRY
)


def fetch_jobs(
    title: str,
    location: str,
    page: int = 1,
    results_per_page: int = 50
):
    url = (
        f"https://api.adzuna.com/v1/api/jobs/"
        f"{ADZUNA_COUNTRY}/search/{page}"
    )

    params = {
        "app_id": ADZUNA_APP_ID,
        "app_key": ADZUNA_API_KEY,
        "what": title,
        "where": location,
        "results_per_page": results_per_page,
        "content-type": "application/json"
    }

    response = requests.get(
        url,
        params=params,
        timeout=20
    )

    response.raise_for_status()

    data = response.json()

    jobs = []

    for job in data.get("results", []):
        salary_min = job.get("salary_min")
        salary_max = job.get("salary_max")

        jobs.append({
            "id": str(job.get("id", "")),
            "title": job.get("title"),
            "company": (
                job.get("company", {}).get("display_name")
            ),
            "location": (
                job.get("location", {}).get("display_name")
            ),
            "description": job.get("description", ""),
            "created": job.get("created"),
            "salary_min": salary_min,
            "salary_max": salary_max,
            "url": job.get("redirect_url"),
            "source": "Adzuna"
        })

    return jobs
