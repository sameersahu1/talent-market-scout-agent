
import re
import pandas as pd
from collections import Counter


SKILL_ALIASES = {
    "postgres": "PostgreSQL",
    "postgresql": "PostgreSQL",
    "powerbi": "Power BI",
    "power bi": "Power BI",
    "ms excel": "Excel",
    "machine learning": "Machine Learning"
}


KNOWN_SKILLS = [
    "Python", "SQL", "Excel", "Power BI",
    "Tableau", "Machine Learning", "AWS",
    "Azure", "Statistics", "Pandas",
    "NumPy", "PostgreSQL", "Java",
    "Communication", "Data Visualization"
]


def extract_skills(description):

    text = (description or "").lower()
    found = set()

    for skill in KNOWN_SKILLS:

        if skill.lower() in text:
            found.add(
                SKILL_ALIASES.get(
                    skill.lower(), skill
                )
            )

    for alias, canonical in SKILL_ALIASES.items():

        pattern = r"\b" + re.escape(alias) + r"\b"

        if re.search(pattern, text):
            found.add(canonical)

    return found


def analyse_market(postings):

    total = len(postings)

    salaries = []
    companies = Counter()
    skills = Counter()

    for job in postings:

        company = job.get("company")

        if company:
            companies[company] += 1

        salary_min = job.get("salary_min")
        salary_max = job.get("salary_max")

        if (
            isinstance(salary_min, (int, float))
            and isinstance(salary_max, (int, float))
            and salary_min > 0
            and salary_max >= salary_min
        ):
            salaries.append(
                (salary_min + salary_max) / 2
            )

        job_skills = extract_skills(
            job.get("description", "")
        )

        for skill in job_skills:
            skills[skill] += 1

    salary_count = len(salaries)

    if salaries:
        series = pd.Series(salaries)

        salary_stats = {
            "median": float(series.median()),
            "q1": float(series.quantile(0.25)),
            "q3": float(series.quantile(0.75))
        }
    else:
        salary_stats = {
            "median": None,
            "q1": None,
            "q3": None
        }

    return {
        "total_postings": total,
        "salary_disclosure_count": salary_count,
        "salary_disclosure_percentage": (
            round(salary_count / total * 100, 2)
            if total else 0
        ),
        "salary_statistics": salary_stats,
        "top_companies": companies.most_common(10),
        "top_skills": skills.most_common(15)
    }
