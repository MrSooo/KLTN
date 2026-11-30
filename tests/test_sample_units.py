"""Test trình rút mẫu đọc tay (utils/sample_units.py) và trình tính X (utils/sample_units_score.py), A70.
Dữ liệu chấm là ví dụ tổng hợp để thử đường ống, không phải độ chính xác của gì cả."""
import sys
import tempfile
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))  # -I không tự thêm thư mục script
import _harness  # noqa: E402

sys.path.insert(0, str(_harness.ROOT / "utils"))
import sample_units  # noqa: E402
import sample_units_score  # noqa: E402


def test_sample_units_count_and_columns():
    rows = sample_units.build_rows()
    assert len(rows) == 227 and len({r[1] for r in rows}) == 227
    assert [r[0] for r in rows] == [str(i) for i in range(1, 228)]
    assert all(len(r) == 8 and r[5] == r[6] == r[7] == "" for r in rows)
    assert all("\t" not in c and "\n" not in c for r in rows for c in r)
    assert all(len(r[3]) <= sample_units.LEAD_MAX and r[4] and r[2] for r in rows)


def test_sample_units_deterministic():
    assert sample_units.build_rows() == sample_units.build_rows()


def _tsv(lines):
    head = "\t".join(sample_units.HEADER)
    body = [f"{i}\tU{i}\tt\t\tchu\t{q}\t{m}\t" for i, (q, m) in enumerate(lines, 1)]
    d = tempfile.mkdtemp()
    p = Path(d) / "x.tsv"
    p.write_text("\n".join([head] + body) + "\n", encoding="utf-8")
    return p


def test_score_stops_at_60():
    # stt1 k; stt2..59 Q1 (58); stt60 KH (59 co quy tac); stt61 Q2+MS (du 60 -> dung); phan sau khong duoc tinh
    lines = [("k", "")] + [("c", "Q1")] * 58 + [("c", "KH"), ("c", "Q2+MS"), ("c", "ZZ")] + [("c", "Q1")] * 10
    r = sample_units_score.score(_tsv(lines))
    assert r["enough"] and r["has"] == 60 and r["denom"] == 60 and r["read"] == 61
    assert r["match"] == 59 and r["miss"] == ["U60"] and not r["warn"]


def test_score_counts_and_warnings():
    lines = [("c", "Q1"), ("c", "KH"), ("c", "Q2+MS"), ("c", "ZZ"), ("c", ""), ("k", "Q1")]
    r = sample_units_score.score(_tsv(lines))
    assert not r["enough"] and r["has"] == 5 and r["match"] == 2 and r["denom"] == 5
    assert r["miss"] == ["U2", "U4", "U5"] and len(r["warn"]) == 2
    assert r["dist"]["Q1"] == 1 and r["dist"]["MS"] == 1 and r["dist"]["KH"] == 1


_harness.run(globals())
