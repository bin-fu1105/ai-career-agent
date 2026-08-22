ROLE_SKILLS = {
    "ai engineer": [
        {"name": "Python", "aliases": ["python"], "priority": 1},
        {"name": "PyTorch", "aliases": ["pytorch", "torch"], "priority": 1},
        {"name": "LLMs", "aliases": ["llm", "llms", "large language model", "大模型", "大语言模型"], "priority": 1},
        {"name": "Prompt Engineering", "aliases": ["prompt", "prompt engineering"], "priority": 2},
        {"name": "RAG", "aliases": ["rag", "retrieval augmented"], "priority": 2},
        {"name": "LangChain / Agent Tools", "aliases": ["langchain", "agent", "tool use", "function calling"], "priority": 2},
        {"name": "FastAPI", "aliases": ["fastapi", "flask", "django"], "priority": 2},
        {"name": "Vector Databases", "aliases": ["vector db", "vector database", "faiss", "chroma", "pinecone", "milvus"], "priority": 3},
        {"name": "Docker", "aliases": ["docker"], "priority": 3},
        {"name": "SQL", "aliases": ["sql", "postgres", "mysql"], "priority": 3},
        {"name": "Git", "aliases": ["git", "github"], "priority": 3},
        {"name": "Cloud (AWS/GCP)", "aliases": ["aws", "gcp", "azure", "cloud"], "priority": 3},
    ],
    "machine learning engineer": [
        {"name": "Python", "aliases": ["python"], "priority": 1},
        {"name": "PyTorch or TensorFlow", "aliases": ["pytorch", "torch", "tensorflow"], "priority": 1},
        {"name": "Machine Learning", "aliases": ["machine learning", "ml", "机器学习"], "priority": 1},
        {"name": "Deep Learning", "aliases": ["deep learning", "深度学习"], "priority": 1},
        {"name": "Feature Engineering", "aliases": ["feature engineering", "features"], "priority": 2},
        {"name": "Model Evaluation", "aliases": ["evaluation", "metrics", "auc", "f1"], "priority": 2},
        {"name": "MLOps", "aliases": ["mlops", "mlflow", "airflow"], "priority": 2},
        {"name": "SQL", "aliases": ["sql"], "priority": 3},
        {"name": "Docker", "aliases": ["docker"], "priority": 3},
        {"name": "Cloud (AWS/GCP)", "aliases": ["aws", "gcp", "azure", "cloud"], "priority": 3},
    ],
    "data scientist": [
        {"name": "Python", "aliases": ["python"], "priority": 1},
        {"name": "SQL", "aliases": ["sql"], "priority": 1},
        {"name": "Statistics", "aliases": ["statistics", "统计", "hypothesis"], "priority": 1},
        {"name": "Pandas", "aliases": ["pandas"], "priority": 2},
        {"name": "Machine Learning", "aliases": ["machine learning", "sklearn", "scikit-learn", "机器学习"], "priority": 2},
        {"name": "Data Visualization", "aliases": ["visualization", "matplotlib", "seaborn", "plotly"], "priority": 2},
        {"name": "Experiment Design", "aliases": ["ab test", "a/b", "experiment"], "priority": 3},
        {"name": "Notebooks", "aliases": ["jupyter", "notebook"], "priority": 3},
    ],
    "software engineer": [
        {"name": "Python or JavaScript", "aliases": ["python", "javascript", "typescript", "java"], "priority": 1},
        {"name": "Git", "aliases": ["git", "github"], "priority": 1},
        {"name": "Data Structures", "aliases": ["data structures", "algorithms", "leetcode"], "priority": 2},
        {"name": "REST APIs", "aliases": ["api", "rest", "fastapi", "express"], "priority": 2},
        {"name": "SQL", "aliases": ["sql"], "priority": 2},
        {"name": "Testing", "aliases": ["test", "pytest", "unit test"], "priority": 3},
        {"name": "Docker", "aliases": ["docker"], "priority": 3},
    ],
}

DEFAULT_ROLE = "ai engineer"


def _normalize_role(target_role):
    role = (target_role or "").strip().lower()

    if not role:
        return DEFAULT_ROLE

    aliases = {
        "ai engineer": ["ai engineer", "ai", "artificial intelligence"],
        "machine learning engineer": [
            "machine learning engineer",
            "ml engineer",
            "mle",
            "ml",
        ],
        "data scientist": ["data scientist", "data science", "ds"],
        "software engineer": [
            "software engineer",
            "backend",
            "fullstack",
            "full stack",
            "swe",
        ],
    }

    for catalog_name, labels in aliases.items():
        for label in labels:
            if label in role:
                return catalog_name

    return DEFAULT_ROLE


def _background_has_skill(background_text, aliases):
    text = f" {(background_text or '').lower()} "

    for alias in aliases:
        needle = alias.lower()
        if len(needle) <= 2:
            if f" {needle} " in text:
                return True
            continue
        if needle in text:
            return True

    return False


def analyze_skill_gap(background, target_role):
    print("ANALYZE_SKILL_GAP CALLED:", background, target_role, flush=True)

    role_key = _normalize_role(target_role)
    catalog = ROLE_SKILLS[role_key]
    display_role = (target_role or "").strip() or "AI Engineer"

    have = []
    missing = []

    for skill in catalog:
        if _background_has_skill(background, skill["aliases"]):
            have.append(skill["name"])
        else:
            missing.append(skill)

    missing_names = [skill["name"] for skill in missing]
    priority = [
        skill["name"]
        for skill in sorted(missing, key=lambda item: item["priority"])
    ]

    result = {
        "target_role": display_role,
        "have": have,
        "missing": missing_names,
        "priority": priority,
    }

    print("SKILL GAP RESULT:", result, flush=True)
    return result
