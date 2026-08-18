import os
import requests
from dotenv import load_dotenv

load_dotenv()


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

    response = requests.get(
        url,
        params=params
    )

    print("STATUS:", response.status_code, flush=True)

    data = response.json()

    print("ADZUNA RESPONSE:", flush=True)
    print(data, flush=True)

    if response.status_code != 200:
        return {
            "error": "Adzuna API request failed",
            "status": response.status_code
        }

    jobs = []

    for item in data.get("results", []):

        jobs.append(
            {
                "company": item.get("company", {}).get("display_name"),
                "job": item.get("title"),
                "location": item.get("location", {}).get("display_name"),
                "url": item.get("redirect_url")
            }
        )

    return jobs