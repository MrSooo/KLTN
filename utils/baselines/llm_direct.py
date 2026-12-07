"""Direct-LLM baseline: asks a capable LLM the raw legal question without KB/s(CASP).

Why: the main KLTN system answers yes/no legal questions through a knowledge-base pipeline.
To quantify the KB's contribution, we need a *fair* baseline that gives the LLM the same
question but no symbolic rules, no gold labels, and no KB vocabulary.

Two provider routes:
  - src/llm_client.py (default when KLTN_LLM_RUN=ckey or --provider llm_client):
    full cache infrastructure with role-based quota, retry, multi-provider support.
  - src/llm.py (default when llm.enabled() or --provider env_llm):
    lightweight OpenAI-compatible client with its own deterministic disk cache under
    data/llm_cache/baseline_direct/, keyed by sha256(model+base_url+system+user).

Modes:
  - `replay`: cache-only, zero live API calls, deterministic.
  - `cache_or_live`: cache-first, falls back to live API on miss.

CLI:
  python -I utils/baselines/llm_direct.py --questions data/eval_dev/blld_questions.json
  python -I utils/baselines/llm_direct.py --questions data/eval_dev/blld_questions.jsonl
  python -I utils/baselines/llm_direct.py --questions data/eval_dev/blld_questions.json --mode cache_or_live
  python -I utils/baselines/llm_direct.py --questions data/eval_dev/blld_questions.json --provider env_llm
"""
import argparse
import datetime
import hashlib
import json
import os
import sys
from pathlib import Path

_ROOT = Path(__file__).resolve().parent.parent.parent
_SRC = _ROOT / "src"
sys.path.insert(0, str(_SRC))
# Project root needed for `from utils.baselines.score_baseline import ...` in --score path.
sys.path.insert(0, str(_ROOT))

import llm_client  # noqa: E402
import llm  # noqa: E402

TASK = "baseline_direct"
PROMPT_VERSION = "baseline-1"

# Verdict labels must match answering.py's taxonomy exactly (A41, method.md).
# Any unrecognised label normalises to "khong_tra_loi" (safe default).
VERDICT_LABELS = ("ket_luan_duoc", "bi_bac", "chua_du_can_cu", "khong_tra_loi")
VERDICT_ALIASES = {
    "ket_luan_duoc": "ket_luan_duoc", "bi_bac": "bi_bac",
    "chua_du_can_cu": "chua_du_can_cu", "khong_tra_loi": "khong_tra_loi",
    "ketluan_duoc": "ket_luan_duoc", "kl_duoc": "ket_luan_duoc",
    "concluded": "ket_luan_duoc", "refuted": "bi_bac",
    "insufficient": "chua_du_can_cu", "insufficient_basis": "chua_du_can_cu",
    "quarantined": "khong_tra_loi", "out_of_scope": "khong_tra_loi",
    "ngoai_pham_vi": "khong_tra_loi",
}

# Fair prompting: baseline sees ONLY the raw question + standard instruction.
SYSTEM_PROMPT = (
    "Bạn là một chuyên gia về pháp luật lao động Việt Nam. Hãy trả lời câu hỏi "
    "sau đây dựa trên hiểu biết của bạn về Bộ luật Lao động 2019 và các nghị định "
    "hướng dẫn.\n\n"
    "Trả lời bằng JSON với các trường:\n"
    '- "verdict": một trong "ket_luan_duoc", "bi_bac", "chua_du_can_cu", '
    '"khong_tra_loi".\n'
    '- "explanation": giải thích ngắn gọn (1-3 câu) bằng tiếng Việt.\n'
    '- "citations": danh sách các điều luật viện dẫn (vd: ["Đ151.K1"]), '
    'hoặc danh sách rỗng.'
)

RESPONSE_SCHEMA = {
    "type": "object",
    "properties": {
        "verdict": {"type": "string", "enum": list(VERDICT_LABELS)},
        "explanation": {"type": "string"},
        "citations": {"type": "array", "items": {"type": "string"}},
    },
    "required": ["verdict", "explanation", "citations"],
}


def normalise_verdict(raw: str) -> str:
    """Map a raw LLM verdict string to one of the four canonical labels.
    Unknown labels fall through to "khong_tra_loi" (safe default)."""
    key = (raw or "").strip().casefold().replace(" ", "_")
    return VERDICT_ALIASES.get(key, "khong_tra_loi")


def load_questions(path: Path) -> list[dict]:
    """Load questions from .json (list or {"cau_hoi": [...]}) or .jsonl (one dict per line).

    Why the branch: eval_dev ships .json with a wrapper object, but heldout and ad-hoc
    subsets use .jsonl for streaming. Both must yield the same list[dict] so run_batch
    is format-agnostic."""
    suffix = path.suffix.lower()
    if suffix == ".jsonl":
        items = []
        for lineno, raw in enumerate(path.read_text(encoding="utf-8").splitlines(), 1):
            stripped = raw.strip()
            if not stripped:
                continue
            try:
                obj = json.loads(stripped)
            except json.JSONDecodeError as e:
                raise ValueError(f"{path} line {lineno}: invalid JSON: {e}") from e
            if not isinstance(obj, dict) or "cau_hoi" not in obj:
                raise ValueError(f"{path} line {lineno}: missing 'cau_hoi' field")
            items.append(obj)
        return items
    # .json: accept a bare list of dicts or a wrapper with "cau_hoi" key
    data = json.loads(path.read_text(encoding="utf-8"))
    if isinstance(data, list):
        items = data
    elif isinstance(data, dict) and "cau_hoi" in data:
        items = data["cau_hoi"]
    else:
        raise ValueError(f"{path}: expected a list or object with 'cau_hoi' key")
    for i, item in enumerate(items):
        if not isinstance(item, dict) or "cau_hoi" not in item:
            raise ValueError(f"{path} item {i}: missing 'cau_hoi' field")
    return items


def build_user_prompt(question: dict) -> str:
    """Only the question text — no KB context, no s(CASP) traces, no gold labels."""
    return json.dumps({"cau_hoi": question["cau_hoi"]}, ensure_ascii=False)


# ---------------------------------------------------------------------------
# env_llm provider: src/llm.py with deterministic disk cache
# ---------------------------------------------------------------------------

ENV_LLM_CACHE_DIR = _ROOT / "data" / "llm_cache" / "baseline_direct"


def _env_llm_cache_key(system_prompt: str, user_prompt: str) -> str:
    """sha256(model + base_url + system + user) — deterministic across runs.

    Why include model and base_url: the same prompt against different endpoints/models
    may yield different answers; the key must distinguish them so cache entries never
    collide across configurations."""
    model = os.environ.get("LLM_MODEL", "")
    base_url = os.environ.get("LLM_BASE_URL", "https://api.openai.com/v1")
    raw = json.dumps([model, base_url, system_prompt, user_prompt], ensure_ascii=False, sort_keys=True)
    return hashlib.sha256(raw.encode("utf-8")).hexdigest()


def _env_llm_cache_path(key: str) -> Path:
    return ENV_LLM_CACHE_DIR / f"{key}.json"


def run_single_env_llm(question: dict, mode: str) -> dict:
    """Ask one question via src/llm.py with disk caching.

    mode: "replay" (cache-only) or "cache_or_live" (cache-first, live fallback).
    Returns a result row compatible with run_single()."""
    user = build_user_prompt(question)
    key = _env_llm_cache_key(SYSTEM_PROMPT, user)
    path = _env_llm_cache_path(key)

    # Cache hit: replay and cache_or_live both read from disk
    if path.exists():
        record = json.loads(path.read_text(encoding="utf-8"))
        output = record.get("output", {})
        raw_verdict = output.get("verdict", "") if isinstance(output, dict) else ""
        return {
            "id": question["id"], "ngay": question.get("ngay", ""),
            "chuan": question.get("dap_an", ""),
            "verdict_raw": raw_verdict,
            "verdict": normalise_verdict(raw_verdict),
            "correct": normalise_verdict(raw_verdict) == question.get("dap_an", ""),
            "explanation": output.get("explanation", "") if isinstance(output, dict) else "",
            "citations": output.get("citations", []) if isinstance(output, dict) else [],
            "model": record.get("model", ""),
            "cache_hit": True,
        }

    # Cache miss
    if mode == "replay":
        raise llm_client.CacheMiss(f"env_llm cache miss for {question['id']} (key={key[:16]}...)")

    # cache_or_live: call llm.complete() and save to cache
    if not llm.enabled():
        raise llm_client.LLMUnavailable("LLM_API_KEY or LLM_MODEL not set")

    raw_text = llm.complete(user, system=SYSTEM_PROMPT, temperature=0.0)
    if raw_text is None:
        raise llm_client.LLMError("llm.complete() returned None")

    # Parse JSON from the response (llm._strip_fences already removed ``` blocks)
    try:
        output = json.loads(raw_text)
    except (ValueError, TypeError) as e:
        raise llm_client.LLMError(f"env_llm output not JSON: {e}") from e

    record = {
        "model": os.environ.get("LLM_MODEL", ""),
        "base_url": os.environ.get("LLM_BASE_URL", "https://api.openai.com/v1"),
        "system": SYSTEM_PROMPT,
        "user": user,
        "output": output,
        "created": datetime.datetime.now(datetime.timezone.utc).isoformat(timespec="seconds"),
    }
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(record, ensure_ascii=False, indent=1) + "\n", encoding="utf-8", newline="\n")

    raw_verdict = output.get("verdict", "") if isinstance(output, dict) else ""
    return {
        "id": question["id"], "ngay": question.get("ngay", ""),
        "chuan": question.get("dap_an", ""),
        "verdict_raw": raw_verdict,
        "verdict": normalise_verdict(raw_verdict),
        "correct": normalise_verdict(raw_verdict) == question.get("dap_an", ""),
        "explanation": output.get("explanation", "") if isinstance(output, dict) else "",
        "citations": output.get("citations", []) if isinstance(output, dict) else [],
        "model": record["model"],
        "cache_hit": False,
    }


def resolve_provider(provider_arg: str) -> str:
    """Decide which provider to use.

    Priority:
      1. Explicit --provider flag (llm_client or env_llm)
      2. KLTN_LLM_RUN=ckey env var → llm_client
      3. llm.enabled() → env_llm
      4. Fallback → llm_client (will load config and may fail if not configured)"""
    if provider_arg in ("llm_client", "env_llm"):
        return provider_arg
    # auto: check env vars
    if os.environ.get("KLTN_LLM_RUN") == "ckey":
        return "llm_client"
    if llm.enabled():
        return "env_llm"
    return "llm_client"


def run_single(client: llm_client.Client, question: dict) -> dict:
    """Ask the LLM one question via the cached client. Returns a result row with
    the normalised verdict for direct comparison with answering.py output."""
    user = build_user_prompt(question)
    record = client.ask(
        task=TASK, prompt_version=PROMPT_VERSION,
        system=SYSTEM_PROMPT, user=user, schema=RESPONSE_SCHEMA,
        role="api",
        payload={"id": question["id"], "cau_hoi": question["cau_hoi"]},
    )
    output = record.get("output", {})
    raw_verdict = output.get("verdict", "") if isinstance(output, dict) else ""
    return {
        "id": question["id"], "ngay": question.get("ngay", ""),
        "chuan": question.get("dap_an", ""),
        "verdict_raw": raw_verdict,
        "verdict": normalise_verdict(raw_verdict),
        "correct": normalise_verdict(raw_verdict) == question.get("dap_an", ""),
        "explanation": output.get("explanation", "") if isinstance(output, dict) else "",
        "citations": output.get("citations", []) if isinstance(output, dict) else [],
        "model": record.get("requested_model", ""),
    }


def run_batch(questions_path: Path, mode: str, output_path: Path | None = None,
              dry_run: bool = False, provider: str = "auto") -> dict:
    """Run the baseline over a question dataset. Returns summary metrics.

    mode: "replay" (cache-only) or "cache_or_live" (cache-first, live fallback).
    provider: "auto" (resolve from env), "llm_client", or "env_llm".
    dry_run: verify cache hits without scoring — for route verification."""
    resolved = resolve_provider(provider)
    questions = load_questions(questions_path)
    results, errors, cache_hits, api_calls = [], 0, 0, 0

    if resolved == "env_llm":
        model_name = os.environ.get("LLM_MODEL", "?")
        for q in questions:
            try:
                row = run_single_env_llm(q, mode)
                if row.get("cache_hit"):
                    cache_hits += 1
                else:
                    api_calls += 1
                results.append(row)
            except llm_client.CacheMiss:
                results.append({"id": q["id"], "ngay": q.get("ngay", ""),
                                "chuan": q.get("dap_an", ""), "verdict": "CACHE_MISS",
                                "correct": False})
            except llm_client.LLMError as e:
                errors += 1
                results.append({"id": q["id"], "ngay": q.get("ngay", ""),
                                "chuan": q.get("dap_an", ""), "verdict": f"ERROR: {e}",
                                "correct": False})
    else:
        # llm_client provider
        llm_mode = "replay" if mode == "replay" else "live"
        cfg = llm_client.load_config()
        client = llm_client.Client(mode=llm_mode, config=cfg, log=llm_client.stderr_log)
        model_name = cfg.get("api.model", cfg.get("chinh.model", "?"))
        for q in questions:
            try:
                results.append(run_single(client, q))
            except llm_client.CacheMiss:
                results.append({"id": q["id"], "ngay": q.get("ngay", ""),
                                "chuan": q.get("dap_an", ""), "verdict": "CACHE_MISS",
                                "correct": False})
            except llm_client.LLMError as e:
                errors += 1
                results.append({"id": q["id"], "ngay": q.get("ngay", ""),
                                "chuan": q.get("dap_an", ""), "verdict": f"ERROR: {e}",
                                "correct": False})
        cache_hits, api_calls = client.hits, client.calls

    n = len(results)
    correct = sum(1 for r in results if r.get("correct"))
    summary = {
        "dataset": str(questions_path), "mode": mode, "provider": resolved,
        "model": model_name,
        "total": n, "correct": correct,
        "accuracy": round(correct / n, 4) if n else None,
        "cache_hits": cache_hits, "api_calls": api_calls,
        "errors": errors, "dry_run": dry_run,
        "timestamp": datetime.datetime.now(datetime.timezone.utc).isoformat(timespec="seconds"),
    }
    if output_path and not dry_run:
        output_path.parent.mkdir(parents=True, exist_ok=True)
        output_path.write_text(json.dumps(
            {"summary": summary, "results": results},
            ensure_ascii=False, indent=1) + "\n", encoding="utf-8", newline="\n")
    return summary


def main(argv=None):
    ap = argparse.ArgumentParser(description="Direct-LLM baseline (cached)")
    ap.add_argument("--questions", default=str(_ROOT / "data" / "eval_dev" / "blld_questions.json"),
                    help="Path to question dataset (.json or .jsonl)")
    ap.add_argument("--output", default=None,
                    help="Path for JSON report (default: results/baseline_direct_<stem>.json)")
    ap.add_argument("--mode", choices=("replay", "cache_or_live"), default="replay",
                    help="replay = cache-only (default); cache_or_live = cache-first then live API")
    ap.add_argument("--provider", choices=("auto", "llm_client", "env_llm"), default="auto",
                    help="auto: llm_client if KLTN_LLM_RUN=ckey, else env_llm if llm.enabled(), else llm_client")
    ap.add_argument("--dry-run", action="store_true",
                    help="Verify cache hits without writing report")
    ap.add_argument("--score", action="store_true",
                    help="After writing report, run score_baseline for detailed metrics")
    args = ap.parse_args(argv)
    qpath = Path(args.questions)
    if not qpath.exists():
        print(f"KHÔNG THẤY file câu hỏi: {qpath}", file=sys.stderr)
        return 1
    out = Path(args.output) if args.output else (
        _ROOT / "results" / f"baseline_direct_{qpath.stem}.json")
    summary = run_batch(qpath, args.mode, out, dry_run=args.dry_run, provider=args.provider)
    print(json.dumps(summary, ensure_ascii=False, indent=2))
    if args.dry_run and summary["errors"] > 0:
        print(f"CẢNH BÁO: {summary['errors']} câu lỗi cache/API", file=sys.stderr)
    # --score: detailed grading report via score_baseline (parity with answering.py)
    if args.score and not args.dry_run and out.exists():
        from utils.baselines.score_baseline import score_file, format_report
        metrics = score_file(out, qpath)
        print(format_report(metrics, title=f"Dev Baseline Score ({qpath.name})"))
    return 0


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    sys.stderr.reconfigure(encoding="utf-8")
    raise SystemExit(main())
