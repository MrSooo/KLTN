"""Direct-LLM baseline: asks a capable LLM the raw legal question without KB/s(CASP).

Why: the main KLTN system answers yes/no legal questions through a knowledge-base pipeline.
To quantify the KB's contribution, we need a *fair* baseline that gives the LLM the same
question but no symbolic rules, no gold labels, and no KB vocabulary.

All completions route through src/llm_client.py's cache infrastructure:
  - `replay` mode: cache-only, zero live API calls, deterministic (Dec 8 dry-run safe).
  - `cache_or_live` mode: cache-first, falls back to live API only when explicitly opted in.
  - ckey route: set KLTN_LLM_RUN=ckey to use the ckey proxy model. Cache keys include
    the model name, so ckey and default-run entries never collide.

CLI:
  python -I utils/baselines/llm_direct.py --questions data/eval_dev/blld_questions.json
  python -I utils/baselines/llm_direct.py --questions data/eval_dev/blld_questions.json --mode cache_or_live
  python -I utils/baselines/llm_direct.py --questions data/eval_dev/blld_questions.json --dry-run
"""
import argparse
import datetime
import json
import sys
from pathlib import Path

_ROOT = Path(__file__).resolve().parent.parent.parent
_SRC = _ROOT / "src"
sys.path.insert(0, str(_SRC))

import llm_client  # noqa: E402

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
    """Load question dataset (blld_questions.json or lldnn_questions.json format)."""
    data = json.loads(path.read_text(encoding="utf-8"))
    return data["cau_hoi"]


def build_user_prompt(question: dict) -> str:
    """Only the question text — no KB context, no s(CASP) traces, no gold labels."""
    return json.dumps({"cau_hoi": question["cau_hoi"]}, ensure_ascii=False)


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
              dry_run: bool = False) -> dict:
    """Run the baseline over a question dataset. Returns summary metrics.

    mode: "replay" (cache-only) or "cache_or_live" (cache-first, live fallback).
    dry_run: verify cache hits without scoring — for ckey route verification.
    """
    llm_mode = "replay" if mode == "replay" else "live"
    cfg = llm_client.load_config()
    client = llm_client.Client(mode=llm_mode, config=cfg, log=llm_client.stderr_log)
    questions = load_questions(questions_path)
    results, errors = [], 0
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
    n = len(results)
    correct = sum(1 for r in results if r.get("correct"))
    summary = {
        "dataset": str(questions_path), "mode": mode, "llm_mode": llm_mode,
        "model": cfg.get("api.model", cfg.get("chinh.model", "?")),
        "total": n, "correct": correct,
        "accuracy": round(correct / n, 4) if n else None,
        "cache_hits": client.hits, "api_calls": client.calls,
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
                    help="Path to question dataset JSON")
    ap.add_argument("--output", default=None,
                    help="Path for JSON report (default: results/baseline_direct_<stem>.json)")
    ap.add_argument("--mode", choices=("replay", "cache_or_live"), default="replay",
                    help="replay = cache-only (default); cache_or_live = cache-first then live API")
    ap.add_argument("--dry-run", action="store_true",
                    help="Verify cache hits without writing report (ckey route verification)")
    args = ap.parse_args(argv)
    qpath = Path(args.questions)
    if not qpath.exists():
        print(f"KHÔNG THẤY file câu hỏi: {qpath}", file=sys.stderr)
        return 1
    out = Path(args.output) if args.output else (
        _ROOT / "results" / f"baseline_direct_{qpath.stem}.json")
    summary = run_batch(qpath, args.mode, out, dry_run=args.dry_run)
    print(json.dumps(summary, ensure_ascii=False, indent=2))
    if args.dry_run and summary["errors"] > 0:
        print(f"CẢNH BÁO: {summary['errors']} câu lỗi cache/API", file=sys.stderr)
    return 0


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    sys.stderr.reconfigure(encoding="utf-8")
    raise SystemExit(main())
