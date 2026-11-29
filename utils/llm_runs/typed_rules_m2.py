"""Đo M2 (docs/design/typed_rules.md mục 4): KB gold + LLM dịch câu hỏi (t6 của typed_rules_build.py, cùng lời nhắc), 3 lần.
Khoá cache khác M4: payload thêm "kb": "gold". Không đưa facts.json/ghi_chu.md của gold vào lời nhắc.
  CKEY_API_KEY=... python3.12 -I utils/llm_runs/typed_rules_m2.py [--lan 1 2 3]
Ra: data/processed/typed_rules/m2_gold_lan<n>/{facts,nhat_ky,chi_phi}.json; docs/run_reports/typed_rules/typed_rules_hoi_m2_lan<n>.txt
"""
import argparse
import json
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent.parent
sys.path.insert(0, str(ROOT / "src"))
sys.path.insert(0, str(Path(__file__).resolve().parent))
import llm_client  # noqa: E402
import typed_rules_build as b  # noqa: E402

GOLD = ROOT / "data" / "eval_dev" / "typed_rules_gold"


class LoGold(b.Lo):
    def hoi(self, task, system, user, nhan, thu=1, extra=None):
        return super().hoi(task, system, user, nhan, thu, {**(extra or {}), "kb": "gold"})


def chay(client, lan):
    lo = LoGold(client, lan)
    d = b.OUT / f"m2_gold_lan{lan}"
    d.mkdir(parents=True, exist_ok=True)
    concepts = json.load(open(GOLD / "concepts.json", encoding="utf-8"))
    rules = json.load(open(GOLD / "rules.json", encoding="utf-8"))
    qs = {q["id"]: q["cau_hoi"] for q in json.load(open(b.tr.CAU_HOI_MAC_DINH, encoding="utf-8"))["cau_hoi"] if q["id"] in b.CAU_HOI}
    nk = {"lan": lan, "model": b.MODEL, "prompt_version": b.PROMPT_VERSION, "kb": "gold"}
    facts = b.t6(lo, concepts, rules, {x: qs[x] for x in b.CAU_HOI}, nk)
    b.ghi_json(d / "facts.json", facts)
    rep = ROOT / "docs" / "run_reports" / "typed_rules" / f"typed_rules_hoi_m2_lan{lan}.txt"
    p = subprocess.run([sys.executable, "-I", str(ROOT / "src" / "typed_rules.py"), "hoi", str(GOLD), str(d / "facts.json"), "--ghi", str(rep)],
                       capture_output=True, text=True, encoding="utf-8", cwd=ROOT)
    nk["hoi_ma_thoat"] = p.returncode
    if p.returncode not in (0, 1):
        nk["hoi_stderr"] = p.stderr[-500:]
    tong = {"cost_vnd": sum(c["cost_vnd"] for c in lo.chi_phi), "input_tokens": sum(c["input_tokens"] for c in lo.chi_phi),
            "output_tokens": sum(c["output_tokens"] for c in lo.chi_phi), "so_loi_goi": len(lo.chi_phi)}
    nk["cut"] = lo.cut
    b.ghi_json(d / "chi_phi.json", {"tong": tong, "luot": lo.chi_phi})
    b.ghi_json(d / "nhat_ky.json", nk)
    return tong


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--lan", type=int, nargs="+", default=[1, 2, 3])
    a = ap.parse_args()
    cfg = llm_client.load_config()
    cfg["api.model"] = b.MODEL
    client = llm_client.Client(mode="live", config=cfg, log=llm_client.stderr_log)
    sys.stdout.reconfigure(encoding="utf-8")
    for lan in a.lan:
        try:
            print(f"lần {lan}:", json.dumps(chay(client, lan), ensure_ascii=False), flush=True)
        except b.TuyenChet as e:
            print(f"DỪNG lần {lan}: tuyến lỗi: {e}")
            sys.exit(2)


if __name__ == "__main__":
    main()
