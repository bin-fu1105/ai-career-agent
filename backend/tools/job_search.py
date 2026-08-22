import os
import requests
from dotenv import load_dotenv

load_dotenv()

TIMEOUT_SECONDS = 10


def search_jobs(keyword: str, location: str):
    print("SEARCH_JOBS CALLED:", keyword, location, flush=True)

    app_id = os.getenv("ADZUNA_APP_ID")
    app_key = os.getenv("ADZUNA_APP_KEY")

    url = (
        "https://api.adzuna.com/v1/api/jobs/gb/search/1"
    )

    params = {
        "app_id": app_id,
        "app_key": app_key,
        "results_per_page": 5,
        "what": keyword,
        "where": location,
    }

    try:
        response = requests.get(
            url,
            params=params,
            timeout=TIMEOUT_SECONDS,
        )
    except requests.Timeout:
        return {
            "error": "Adzuna API request timed out",
            "status": None,
        }
    except requests.RequestException as exc:
        return {
            "error": "Adzuna API request failed",
            "detail": str(exc),
            "status": None,
        }

    print("STATUS:", response.status_code, flush=True)

    try:
        data = response.json()
    except ValueError:
        return {
            "error": "Adzuna API returned invalid JSON",
            "status": response.status_code,
        }

    print("ADZUNA RESPONSE:", flush=True)
    print(data, flush=True)

    if response.status_code != 200:
        return {
            "error": "Adzuna API request failed",
            "status": response.status_code,
        }

    jobs = []

    for item in data.get("results") or []:
        company = item.get("company") or {}
        job_location = item.get("location") or {}

        job = {
            "company": company.get("display_name"),
            "job": item.get("title"),
            "location": job_location.get("display_name"),
            "url": item.get("redirect_url"),
        }

        salary_min = item.get("salary_min")
        salary_max = item.get("salary_max")
        if salary_min is not None:
            job["salary_min"] = salary_min
        if salary_max is not None:
            job["salary_max"] = salary_max

        jobs.append(job)

    if not jobs:
        return {
            "jobs": [],
            "message": (
                f"No jobs found for keyword={keyword!r} "
                f"location={location!r}"
            ),
        }

    return jobs
