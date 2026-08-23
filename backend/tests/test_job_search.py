import sys
from pathlib import Path
from unittest.mock import Mock, patch

BACKEND_DIR = Path(__file__).resolve().parents[1]
if str(BACKEND_DIR) not in sys.path:
    sys.path.insert(0, str(BACKEND_DIR))

import requests

from tools.job_search import search_jobs


def _adzuna_item(
    title="AI Engineer",
    company="Acme",
    location="London",
    url="https://example.com/job",
    salary_min=40000,
    salary_max=60000,
):
    item = {
        "title": title,
        "company": {"display_name": company},
        "location": {"display_name": location},
        "redirect_url": url,
    }
    if salary_min is not None:
        item["salary_min"] = salary_min
    if salary_max is not None:
        item["salary_max"] = salary_max
    return item


@patch("providers.adzuna_provider.requests.get")
def test_search_jobs_parses_adzuna_results(mock_get):
    response = Mock()
    response.status_code = 200
    response.json.return_value = {"results": [_adzuna_item()]}
    mock_get.return_value = response

    jobs = search_jobs("AI Engineer", "London")

    assert isinstance(jobs, list)
    assert jobs == [
        {
            "company": "Acme",
            "job": "AI Engineer",
            "location": "London",
            "url": "https://example.com/job",
            "salary_min": 40000,
            "salary_max": 60000,
        }
    ]
    mock_get.assert_called_once()
    assert mock_get.call_args.kwargs["timeout"] == 10


@patch("providers.adzuna_provider.requests.get")
def test_search_jobs_empty_results(mock_get):
    response = Mock()
    response.status_code = 200
    response.json.return_value = {"results": []}
    mock_get.return_value = response

    result = search_jobs("Unknown Role", "London")

    assert result["jobs"] == []
    assert "No jobs found" in result["message"]


@patch("providers.adzuna_provider.requests.get")
def test_search_jobs_timeout(mock_get):
    mock_get.side_effect = requests.Timeout()

    result = search_jobs("AI Engineer", "London")

    assert result["error"] == "Adzuna API request timed out"
    assert result["status"] is None
