import json
import os
import sys
import urllib.error
from pathlib import Path
from unittest.mock import patch

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "src"))
sys.path.insert(0, str(Path(__file__).resolve().parent))

import llm
import run_4arm_ablation


class FakeResponse:
    def __init__(self, value):
        self.value = value

    def __enter__(self):
        return self

    def __exit__(self, *exc):
        return False

    def read(self):
        return json.dumps(self.value).encode("utf-8")


def valid_response(text="ok"):
    return {"choices": [{"message": {"content": text}}]}


def test_llm_retries_429_and_5xx_with_bounded_backoff():
    responses = iter([
        urllib.error.HTTPError("https://example.invalid", 429, "busy", {}, None),
        urllib.error.HTTPError("https://example.invalid", 503, "busy", {}, None),
        FakeResponse(valid_response()),
    ])
    sleeps = []

    def fake_urlopen(*args, **kwargs):
        response = next(responses)
        if isinstance(response, BaseException):
            raise response
        return response

    with patch.dict(os.environ, {"LLM_API_KEY": "test-key", "LLM_MODEL": "test-model"}):
        with patch.object(llm.urllib.request, "urlopen", side_effect=fake_urlopen) as request:
            with patch.object(llm.time, "sleep", side_effect=sleeps.append):
                assert llm.complete("prompt", temperature=0.0) == "ok"
    assert request.call_count == 3
    assert sleeps == [0.5, 1.0]


def test_llm_surfaces_non_retryable_and_exhausted_http_errors():
    for status, expected_calls in ((401, 1), (503, 3)):
        error = urllib.error.HTTPError("https://example.invalid", status, "busy", {}, None)
        with patch.dict(os.environ, {"LLM_API_KEY": "test-key", "LLM_MODEL": "test-model"}):
            with patch.object(llm.urllib.request, "urlopen", side_effect=error) as request:
                with patch.object(llm.time, "sleep"):
                    try:
                        llm.complete("prompt")
                    except llm.LLMRequestError as exc:
                        assert f"HTTP {status}" in str(exc)
                    else:
                        raise AssertionError("configured request failures must be explicit")
        assert request.call_count == expected_calls


def test_feedback_arms_send_different_feedback_modes_and_weights():
    calls = []

    def fake_repair(*args, **kwargs):
        calls.append(kwargs)
        return {"verdict": "", "best_reward": 0.0, "iterations": 0, "steps": [], "history": []}

    with patch.object(run_4arm_ablation.feedback, "repair", side_effect=fake_repair):
        shared = {"units": set(), "edges_rows": [], "rules": [], "exceptions": [], "goals": set()}
        run_4arm_ablation.arm3_binary_feedback("q", [], 1, 2, **shared)
        run_4arm_ablation.arm4_detailed_feedback("q", [], 1, 2, **shared)

    assert calls[0]["feedback_mode"] == "binary"
    assert calls[1]["feedback_mode"] == "detailed"
    assert calls[0]["alphas"] == calls[1]["alphas"] == (0.5, 0.3, 0.2)


def test_all_gold_sets_share_temporal_and_counterfactual_schema():
    paths = (
        ROOT / "data" / "labor" / "eval_labor_expanded_39.jsonl",
        ROOT / "data" / "civil_eval_nested_exceptions.jsonl",
        ROOT / "data" / "eval_english_nested_exceptions.jsonl",
    )
    rows = []
    for path in paths:
        rows.extend(json.loads(line) for line in path.read_text(encoding="utf-8").splitlines() if line.strip())

    assert len(rows) == 82
    assert len({row["id"] for row in rows}) == 82
    assert {row["gold_verdict"] for row in rows} == {
        "Concluded", "Refuted", "Insufficient Basis", "Quarantined/Out-of-Scope"
    }
    for row in rows:
        assert row["exception_depth"] in (1, 2, 3) or (
            row["kind"] == "out_of_scope" and row["exception_depth"] is None
        )
        assert "tau" in row and (row["tau"] is None or len(row["tau"]) == 10)
        assert isinstance(row["input_fluents"], list)
        assert isinstance(row["counterfactuals"], list)
        for counterfactual in row["counterfactuals"]:
            assert set(counterfactual) == {"case_id", "tau", "input_fluents", "gold_verdict"}


if __name__ == "__main__":
    import _harness
    _harness.run(globals())
