#!/usr/bin/env python3
"""4-arm ablation experiment runner for the Labor Law nested-exception benchmark.

Arms:
  1. Direct LLM baseline (no Concept Graph, no s(CASP))
  2. Concept Graph + Legal Logical CoT (eta=0, single pass)
  3. Iterative Refinement with Binary Verifier Feedback (eta=2)
  4. Iterative Refinement with Detailed Symbolic Feedback (eta=2)

The experiment requires a live, configured LLM and fails fast instead of
emitting dummy ``LLM disabled`` (0.0%) benchmark artifacts.
"""
from __future__ import annotations

import json
import sys
import time
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

import cot_rule_extractor as cot
import llm
import scasp_feedback_loop as feedback
import symbolic_legal_verifier as verifier


def _require_live_llm() -> None:
    """Fail fast when no live LLM is configured.

    The 4-arm ablation is LLM-backed; a disabled LLM would only produce empty
    verdicts and a misleading 0.0% accuracy report, so we abort instead of
    writing dummy benchmark artifacts.
    """
    if not llm.enabled():
        sys.exit(
            "LLM is not enabled: set LLM_API_KEY and LLM_MODEL in .env before "
            "running the 4-arm ablation."
        )


def arm1_direct_llm(question: str, facts: list[str]) -> dict:
    """Arm 1: direct LLM baseline (no concept graph, no s(CASP))."""
    facts_txt = "\n".join(f"- {f}" for f in facts) or "(không có)"
    prompt = (
        f"Câu hỏi: {question}\n"
        f"Sự kiện đã biết:\n{facts_txt}\n\n"
        "Hãy trả lời câu hỏi pháp lý này. Chọn một trong các kết luận:\n"
        "- Concluded: có đủ cơ sở pháp lý để kết luận\n"
        "- Refuted: có bằng chứng pháp lý phản bác\n"
        "- Insufficient Basis: thiếu dữ kiện để kết luận\n"
        "- Quarantined/Out-of-Scope: ngoài phạm vi hoặc không xác định\n\n"
        "Trả về ĐÚNG MỘT đối tượng JSON: {\"verdict\": \"<verdict>\"}"
    )
    raw = llm.complete(
        prompt,
        system="Bạn là luật sư Việt Nam. Trả lời ngắn gọn.",
        temperature=0.0,
    )
    if not raw:
        return {"verdict": "", "note": "LLM returned empty"}
    try:
        data = json.loads(raw)
        return {"verdict": data.get("verdict", ""), "note": ""}
    except json.JSONDecodeError:
        return {"verdict": "", "note": f"JSON parse error: {raw[:100]}"}


def arm2_cot_single_pass(question: str, facts: list[str], depth: int) -> dict:
    """Arm 2: concept graph + legal logical CoT (eta=0, single pass)."""
    steps, verdict, problems = cot.extract_chain(question, depth, tuple(facts))
    return {
        "verdict": verdict,
        "steps": len(steps),
        "problems": len(problems),
        "note": "",
    }


def _feedback_arm(question, facts, depth, eta, units, edges_rows, rules,
                  exceptions, goals, feedback_mode, alphas) -> dict:
    """Run one eta-iteration verifier-guided refinement arm (arms 3 and 4)."""
    result = feedback.repair(
        question,
        goals,
        facts=tuple(facts),
        rules=rules,
        exceptions=exceptions,
        units=units,
        edges_rows=edges_rows,
        depth=depth,
        eta=eta,
        feedback_mode=feedback_mode,
        alphas=alphas,
    )
    return {
        "verdict": result["verdict"],
        "best_reward": result["best_reward"],
        "iterations": result["iterations"],
        "steps": len(result["steps"]),
        "history": [
            {"iteration": h["iteration"], "reward": round(h["reward"], 4)}
            for h in result["history"]
        ],
        "note": result.get("note", ""),
    }


def arm3_binary_feedback(question, facts, depth, eta, units, edges_rows, rules,
                         exceptions, goals) -> dict:
    """Arm 3: iterative refinement with binary verifier feedback (eta=2)."""
    return _feedback_arm(question, facts, depth, eta, units, edges_rows, rules,
                         exceptions, goals, "binary", (0.5, 0.3, 0.2))


def arm4_detailed_feedback(question, facts, depth, eta, units, edges_rows, rules,
                           exceptions, goals) -> dict:
    """Arm 4: iterative refinement with detailed symbolic feedback (eta=2)."""
    return _feedback_arm(question, facts, depth, eta, units, edges_rows, rules,
                         exceptions, goals, "detailed", (0.5, 0.3, 0.2))


def _checkpoint(results, out_json):
    """Persist incremental progress so an interrupted run never loses completed cases."""
    payload = dict(results)
    for key in list(payload["arms"]):
        if key.endswith("_metrics"):
            payload["arms"].pop(key, None)
    Path(out_json).parent.mkdir(parents=True, exist_ok=True)
    with open(out_json, "w", encoding="utf-8") as f:
        json.dump(payload, f, ensure_ascii=False, indent=2)


def run_ablation(eval_path: str, src_path: str, out_json: str, out_md: str):
    """Run all 4 arms on the full evaluation dataset."""
    _require_live_llm()

    cases = []
    with open(eval_path, encoding="utf-8") as f:
        for line in f:
            if line.strip():
                cases.append(json.loads(line))

    units, edges_rows, rules, exceptions = verifier.load_knowledge(src_path)

    results = {
        "metadata": {
            "dataset": eval_path,
            "source": src_path,
            "total_cases": len(cases),
            "timestamp": time.strftime("%Y-%m-%d %H:%M:%S"),
            "llm_enabled": llm.enabled(),
            "llm_model": llm._env("LLM_MODEL"),
            "feedback_prompt_version": feedback.PROMPT_VERSION,
        },
        "arms": {
            "arm1_direct_llm": [],
            "arm2_cot_single_pass": [],
            "arm3_binary_feedback": [],
            "arm4_detailed_feedback": [],
        },
    }

    print(f"Running 4-arm ablation on {len(cases)} cases...")
    print(f"LLM enabled: {llm.enabled()}")

    for i, case in enumerate(cases, 1):
        qid = case["id"]
        question = case["question"]
        facts = case.get("facts", [])
        gold = case["gold_verdict"]
        depth = case.get("exception_depth", 2) or 2
        anchor = case.get("anchor")
        goals = {f"holds('{anchor}')"} if anchor else set()

        print(f"\n[{i}/{len(cases)}] {qid}: depth={depth}, gold={gold}")

        # Arm 1
        print(f"  Arm 1 (direct LLM)...", end=" ", flush=True)
        t0 = time.time()
        r1 = arm1_direct_llm(question, facts)
        t1 = time.time()
        r1["gold"] = gold
        r1["correct"] = r1["verdict"] == gold
        r1["time_s"] = round(t1 - t0, 2)
        results["arms"]["arm1_direct_llm"].append(r1)
        print(f"verdict={r1['verdict']}, correct={r1['correct']}, time={r1['time_s']}s")

        # Arm 2
        print(f"  Arm 2 (CoT eta=0)...", end=" ", flush=True)
        t0 = time.time()
        r2 = arm2_cot_single_pass(question, facts, depth)
        t1 = time.time()
        r2["gold"] = gold
        r2["correct"] = r2["verdict"] == gold
        r2["time_s"] = round(t1 - t0, 2)
        results["arms"]["arm2_cot_single_pass"].append(r2)
        print(f"verdict={r2['verdict']}, steps={r2['steps']}, correct={r2['correct']}, time={r2['time_s']}s")

        # Arm 3
        print(f"  Arm 3 (binary feedback eta=2)...", end=" ", flush=True)
        t0 = time.time()
        r3 = arm3_binary_feedback(question, facts, depth, eta=2,
                                  units=units, edges_rows=edges_rows,
                                  rules=rules, exceptions=exceptions, goals=goals)
        t1 = time.time()
        r3["gold"] = gold
        r3["correct"] = r3["verdict"] == gold
        r3["time_s"] = round(t1 - t0, 2)
        results["arms"]["arm3_binary_feedback"].append(r3)
        print(f"verdict={r3['verdict']}, reward={r3['best_reward']:.2f}, iters={r3['iterations']}, correct={r3['correct']}, time={r3['time_s']}s")

        # Arm 4
        print(f"  Arm 4 (detailed feedback eta=2)...", end=" ", flush=True)
        t0 = time.time()
        r4 = arm4_detailed_feedback(question, facts, depth, eta=2,
                                    units=units, edges_rows=edges_rows,
                                    rules=rules, exceptions=exceptions, goals=goals)
        t1 = time.time()
        r4["gold"] = gold
        r4["correct"] = r4["verdict"] == gold
        r4["time_s"] = round(t1 - t0, 2)
        results["arms"]["arm4_detailed_feedback"].append(r4)
        print(f"verdict={r4['verdict']}, reward={r4['best_reward']:.2f}, iters={r4['iterations']}, correct={r4['correct']}, time={r4['time_s']}s")

        _checkpoint(results, out_json)  # incremental per-case checkpoint
        print(f"    [checkpoint] saved {i}/{len(cases)} -> {out_json}")

    # Compute per-arm metrics (snapshot: the loop below adds *_metrics keys).
    for arm_name, arm_results in list(results["arms"].items()):
        total = len(arm_results)
        correct = sum(1 for r in arm_results if r["correct"])
        results["arms"][arm_name + "_metrics"] = {
            "total": total,
            "correct": correct,
            "accuracy": round(correct / total, 4) if total > 0 else 0.0,
            "avg_time_s": round(sum(r["time_s"] for r in arm_results) / total, 2) if total > 0 else 0.0,
        }
        if arm_name in ("arm3_binary_feedback", "arm4_detailed_feedback"):
            avg_reward = sum(r["best_reward"] for r in arm_results) / total if total > 0 else 0.0
            avg_iters = sum(r["iterations"] for r in arm_results) / total if total > 0 else 0.0
            results["arms"][arm_name + "_metrics"]["avg_reward"] = round(avg_reward, 4)
            results["arms"][arm_name + "_metrics"]["avg_iterations"] = round(avg_iters, 2)

    Path(out_json).parent.mkdir(parents=True, exist_ok=True)
    with open(out_json, "w", encoding="utf-8") as f:
        json.dump(results, f, ensure_ascii=False, indent=2)
    print(f"\nWrote {out_json}")

    write_markdown_report(results, out_md)
    print(f"Wrote {out_md}")

    return results


def write_markdown_report(results: dict, out_md: str):
    """Write a human-readable Markdown report."""
    arm_descriptions = {
        "arm1_direct_llm": "Direct LLM (no CG, no s(CASP))",
        "arm2_cot_single_pass": "CG + CoT (eta=0, single pass)",
        "arm3_binary_feedback": "Binary verifier feedback (eta=2)",
        "arm4_detailed_feedback": "Detailed symbolic feedback (eta=2)",
    }

    lines = [
        "# Labor Law 4-Arm Ablation — Verified Results\n",
        f"**Dataset:** {results['metadata']['dataset']}  ",
        f"**Total cases:** {results['metadata']['total_cases']}  ",
        f"**LLM:** {results['metadata']['llm_model'] or 'disabled'}  ",
        f"**Timestamp:** {results['metadata']['timestamp']}\n",
        "## Summary Table\n",
        "| Arm | Description | Accuracy | Avg Time (s) |",
        "|-----|-------------|----------|--------------|",
    ]

    for arm_key, desc in arm_descriptions.items():
        metrics = results["arms"][arm_key + "_metrics"]
        acc = f"{metrics['accuracy'] * 100:.1f}%"
        time_s = f"{metrics['avg_time_s']:.2f}"
        lines.append(f"| {arm_key} | {desc} | {acc} | {time_s} |")

    lines.append("\n## Per-Arm Details\n")
    for arm_key, desc in arm_descriptions.items():
        metrics = results["arms"][arm_key + "_metrics"]
        lines.append(f"### {arm_key}: {desc}\n")
        lines.append(f"- **Accuracy:** {metrics['correct']}/{metrics['total']} = {metrics['accuracy'] * 100:.1f}%")
        lines.append(f"- **Avg time:** {metrics['avg_time_s']:.2f}s")
        if arm_key in ("arm3_binary_feedback", "arm4_detailed_feedback"):
            lines.append(f"- **Avg reward:** {metrics['avg_reward']:.4f}")
            lines.append(f"- **Avg iterations:** {metrics['avg_iterations']:.2f}")
        lines.append("")

    lines.append("## Notes\n")
    lines.append("- All verdicts computed from live LLM calls (no mocks).")
    lines.append("- Arms 3 & 4 use eta=2 iterations with verifier feedback.")
    lines.append("- Concept Book bounds the CoT to Articles 35/36/37/39/46/169.")
    lines.append("")

    Path(out_md).write_text("\n".join(lines), encoding="utf-8")


if __name__ == "__main__":
    import argparse

    _require_live_llm()

    ap = argparse.ArgumentParser(description="4-arm ablation experiment")
    ap.add_argument("--eval", default="data/labor/eval_nested_exceptions.jsonl")
    ap.add_argument("--src", default="data/raw/lld2019_labor.md")
    ap.add_argument("--out-json", default="results/labor_ablation_4arm_verified.json")
    ap.add_argument("--out-md", default="results/labor_ablation_4arm_verified.md")
    args = ap.parse_args()

    run_ablation(args.eval, args.src, args.out_json, args.out_md)
