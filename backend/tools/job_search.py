from dotenv import load_dotenv

from providers.adzuna_provider import search as search_adzuna
from providers.china_provider import search as search_china

load_dotenv()

CHINA_COUNTRIES = {"cn", "china", "zh"}


def search_jobs(keyword: str, location: str, country=None, salary_min=None):
    print(
        "SEARCH_JOBS CALLED:",
        keyword,
        location,
        country,
        salary_min,
        flush=True,
    )

    country_key = (country or "").strip().lower()
    if country_key in CHINA_COUNTRIES:
        return search_china(
            keyword,
            location,
            country=country,
            salary_min=salary_min,
        )

    return search_adzuna(
        keyword,
        location,
        country=country,
        salary_min=salary_min,
    )
