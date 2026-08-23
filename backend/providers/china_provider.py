def search(keyword, location, country=None, salary_min=None):
    print(
        "CHINA_PROVIDER CALLED:",
        keyword,
        location,
        country,
        salary_min,
        flush=True,
    )

    return [
        {
            "company": "Hangzhou CloudWorks",
            "job": "AI应用工程师",
            "location": "杭州",
            "url": "https://example.com/jobs/hangzhou-ai-engineer",
            "salary_min": 15000,
            "salary_max": 25000,
        },
        {
            "company": "West Lake AI Lab",
            "job": "AI应用工程师",
            "location": "杭州",
            "url": "https://example.com/jobs/westlake-ai-app",
            "salary_min": 18000,
            "salary_max": 28000,
        },
    ]
