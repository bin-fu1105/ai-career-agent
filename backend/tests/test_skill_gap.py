import sys
from pathlib import Path

BACKEND_DIR = Path(__file__).resolve().parents[1]
if str(BACKEND_DIR) not in sys.path:
    sys.path.insert(0, str(BACKEND_DIR))

from tools.skill_gap import analyze_skill_gap

RESULT_KEYS = {"target_role", "have", "missing", "priority"}


def test_analyze_skill_gap_returns_structured_dict():
    result = analyze_skill_gap(
        background="I know Python, PyTorch and FastAPI",
        target_role="AI Engineer",
    )

    assert set(result.keys()) == RESULT_KEYS
    assert result["target_role"] == "AI Engineer"
    assert result["have"] == ["Python", "PyTorch", "FastAPI"]
    assert "LLMs" in result["missing"]
    assert "RAG" in result["missing"]
    assert result["priority"][0] == "LLMs"
    assert set(result["priority"]) == set(result["missing"])
    assert not set(result["have"]) & set(result["missing"])


def test_analyze_skill_gap_empty_background_has_no_matched_skills():
    result = analyze_skill_gap(background="", target_role="AI Engineer")

    assert result["have"] == []
    assert len(result["missing"]) > 0
    assert set(result["priority"]) == set(result["missing"])
