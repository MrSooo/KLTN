"""Bước 1.7: chọn khái niệm (thẻ docs/design/concept_selection.md, quyết định A80 ở docs/decisions.md).

Mỗi khoảng chữ mà 1.6 chọn (ô A, D, X, Y, Z, chi_khi, E, S, thuat_ngu, và mọi khoảng của `khac`) được gắn một khái niệm trong bộ chung của cả kho.
Máy: chuẩn hoá mặt chữ, khớp nguyên chữ với khái niệm đã chốt, lấy ứng viên (cosine TF-IDF hợp cosine embedding), chia đợt, gắn mã.
LLM (deepseek qua ckey, như 1.6) chỉ chọn số thứ tự ứng viên hoặc 0 (mới). Máy KHÔNG tự gộp theo độ giống.

Chạy (python >= 3.10, -X utf8 trên Windows):
  python -I src/concept_selection.py dot  [--doc DOC]                                  (liệt kê các đợt, không LLM, không mạng)
  python -I src/concept_selection.py thu  [--doc DOC] --nen N --don-vi ID [ID ...]     (thử vài đơn vị trên bộ khái niệm của N đợt đầu, in trace, không ghi links)
  python -I src/concept_selection.py chay [--doc DOC] [--llm live|replay] [--song-song 8] [--den-dot N]
"""
import argparse
import collections
import concurrent.futures
import gzip
import hashlib
import json
import math
import operator
import os
import re
import statistics
import sys
import threading
import unicodedata
import urllib.request
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))  # -I không tự thêm thư mục script

import llm_client  # noqa: E402
import sandbox_api  # noqa: E402  (hằng số hỏi lại khi không phải JSON và giãn cách giữa các lượt)

ROOT = Path(__file__).resolve().parent.parent
PROMPT_VERSION = "chon-khai-niem-2"
TASK = "concept_selection"
PROMPT_PATH = ROOT / "src/prompts/concept_selection.txt"
PROMPT_SHA256 = "0f95ef09a98b07787a4c5caca232df6331991aab79819bd294faeb0b4b6c6ee7"
DEFAULT_DOC = "BLLD_45-2019"
PARSE_DIR = ROOT / "data/processed/parse"
PS_DIR = ROOT / "data/processed/pattern_selection"
OUT_DIR = ROOT / "data/processed/concept_selection"
REPORT_DIR = ROOT / "docs/run_reports/concept_selection"

EMBED_MODEL, EMBED_DIM = "text-embedding-3-small", 256  # tiền lệ predicates.py ở tag chuoi-cu-truoc-khi-go (A63)
EMBED_PATH = ROOT / "data/llm_cache/embeddings" / f"{EMBED_MODEL}-{EMBED_DIM}.json.gz"

# [THÊM] của thẻ, do agent chọn, chưa đo (thẻ mục 3, 8, 10): đổi một số là đổi kết quả nên ghi vào đây, không rải trong mã.
TOP_LEX, FLOOR_LEX = 8, 0.4  # cosine TF-IDF
TOP_EMB, FLOOR_EMB = 8, 0.5  # cosine embedding
MAX_CANDIDATES = 15
MAX_CUM = 8  # khoảng cần chọn tối đa trong một lời gọi
SPLIT_THRESHOLD = 200  # Chương có hơn ngần này khoảng chữ VÀ có Mục thì mỗi Mục một đợt
STOP_REJECT_RATE, STOP_MIN_CHUNKS = 0.20, 20  # luật dừng AGENT_RULES 10 (trượt cổng > 20%)

LEAD_WORDS = {"phải", "được", "và", "hoặc"}  # [THÊM 7] chữ mà mẫu câu của 1.6 đã mang sẵn, bỏ ở đầu khoảng
LEAD_COND_WORDS = {"khi", "nếu"}  # chỉ với ô điều kiện
TRAIL_WORDS = {"thì", "phải", "và", "hoặc"}
TRAIL_THUATNGU = {"là"}  # [THÊM 11] chữ "là" dư ở cuối ô thuật ngữ của Q8 (11/110 mã nền kết thúc bằng "là", L-023)


# ---------------------------------------------------------------- prompt
def prompt_text():
    """Chữ prompt (đã duyệt 01/12). CRLF -> LF trước khi băm: .gitattributes ép LF cho src/prompts nhưng checkout Windows cũ có thể còn CRLF."""
    return PROMPT_PATH.read_bytes().replace(b"\r\n", b"\n").decode("utf-8")


def check_prompt():
    got = hashlib.sha256(prompt_text().encode("utf-8")).hexdigest()
    if got != PROMPT_SHA256:
        raise SystemExit(f"LỖI: sha256 của {PROMPT_PATH.name} là {got}, mã mong {PROMPT_SHA256}; dừng (sửa prompt phải nâng PROMPT_VERSION)")


# ---------------------------------------------------------------- khoảng chữ và loại
def slot_loai(mau, slot):
    """Loại của ô (thẻ, bảng 'Khoảng nào gắn khái niệm'); None = không gắn khái niệm (N, M, don_vi, cum_so_sanh, T, dinh_nghia)."""
    if slot == "A":
        return "chu_the"
    if slot == "D":
        return "doi_tuong"
    if slot == "S":
        return "trang_thai"
    if slot == "thuat_ngu":
        return "thuat_ngu"
    if slot == "X":
        return "dai_luong" if mau in ("Q11", "Q12") else "hanh_vi"
    if slot == "Y":
        return "hanh_vi"
    if slot in ("Z", "chi_khi", "E"):
        return "dieu_kien"
    return None


def normalize(text, loai):
    """Mặt chữ chuẩn hoá = mã khái niệm (A80): NFC, chữ thường, bỏ dấu câu, bỏ chữ mẫu câu đã mang ở hai đầu (thẻ [THÊM 7])."""
    s = unicodedata.normalize("NFC", text or "").lower()
    words = re.sub(r"[^\w\s]|_", " ", s).split()
    lead = LEAD_WORDS | (LEAD_COND_WORDS if loai == "dieu_kien" else set())
    while words and words[0] in lead:
        words.pop(0)
    trail = TRAIL_WORDS | (TRAIL_THUATNGU if loai == "thuat_ngu" else set())
    while words and words[-1] in trail:
        words.pop()
    return " ".join(words)


Span = collections.namedtuple("Span", "vi_tri loai raw norm")
# Một cụm hỏi LLM: các khoảng CÙNG (chữ chuẩn hoá, loại) trong một đơn vị hỏi một lần [THÊM 12]; info {mã ứng viên: (TF-IDF, embedding, nguồn)}.
Item = collections.namedtuple("Item", "spans cands info")


def spans_of(row):
    """Các khoảng cần gắn khái niệm của một dòng `ok` của 1.6, theo thứ tự cố định. -> (danh sách Span, số khoảng chuẩn hoá ra rỗng bị bỏ).
    vi_tri = <đơn vị>#<số thứ tự mục>.<ô>.<số thứ tự khoảng trong ô>; mục `khac` không có ô nên dùng `khoang` làm tên ô."""
    ma, out = row["ma_don_vi"], []
    for m, (item, co) in enumerate(zip(row["muc"], row["chu_o"])):
        if item["mau"] == "khac":
            for k, raw in enumerate(co.get("khoang") or []):
                out.append(Span(f"{ma}#{m}.khoang.{k}", "cum_khac", raw, normalize(raw, "cum_khac")))
            continue
        for slot, texts in (co.get("o") or {}).items():
            loai = slot_loai(item["mau"], slot)
            if loai is None:
                continue
            for k, raw in enumerate(texts):
                out.append(Span(f"{ma}#{m}.{slot}.{k}", loai, raw, normalize(raw, loai)))
    kept = [s for s in out if s.norm]
    return kept, len(out) - len(kept)


# ---------------------------------------------------------------- cây văn bản, đợt
class Parse:
    """Quan hệ cha, loại, số hiệu, chữ và dòng nguồn của từng nút (đọc parse_triples)."""

    def __init__(self, doc):
        self.par, self.typ, self.num, self.text, self.line = {}, {}, {}, {}, {}
        for l in open(PARSE_DIR / f"parse_triples_{doc}.jsonl", encoding="utf-8"):
            r = json.loads(l)
            {"parent": self.par, "type": self.typ, "number": self.num, "text": self.text, "source_line": self.line}.get(r["p"], {})[r["s"]] = r["o"]

    def chuong_muc(self, u):
        """(Chương, Mục) của đơn vị: đi lên theo `parent`; Mục có thể không có."""
        ch = mu = None
        while u in self.par:
            u = self.par[u]
            if self.typ.get(u) == "muc" and mu is None:
                mu = u
            if self.typ.get(u) == "chuong":
                ch = u
                break
        return ch, mu


def build_waves(units, parse, threshold=SPLIT_THRESHOLD):
    """units: [(row, text, spans)] theo thứ tự tài liệu. Đợt = một Chương; Chương có hơn `threshold` khoảng chữ và có Mục thì mỗi Mục một đợt,
    Điều ngoài mọi Mục của Chương đó là một đợt riêng (thẻ mục 'Chạy theo đợt', [THÊM 10]). -> [{"ten": str, "units": [...]}] theo dòng nguồn."""
    total, has_muc = collections.Counter(), collections.defaultdict(bool)
    where = {}
    for u in units:
        ch, mu = parse.chuong_muc(u[0]["ma_don_vi"])
        where[u[0]["ma_don_vi"]] = (ch, mu)
        total[ch] += len(u[2])
        has_muc[ch] = has_muc[ch] or mu is not None
    groups = collections.defaultdict(list)
    for u in units:
        ch, mu = where[u[0]["ma_don_vi"]]
        big = total[ch] > threshold and has_muc[ch]
        groups[(ch, mu if big else None)].append(u)
    waves = []
    for (ch, mu), us in groups.items():
        us.sort(key=lambda x: parse.line.get(x[0]["ma_don_vi"], 0))
        ten = f"Chương {parse.num.get(ch, '?')}" + (f" Mục {parse.num.get(mu, '?')}" if mu else (" (ngoài Mục)" if total[ch] > threshold and has_muc[ch] else ""))
        waves.append({"ten": ten, "units": us, "dong": parse.line.get(us[0][0]["ma_don_vi"], 0)})
    waves.sort(key=lambda w: w["dong"])
    return waves


def load_units(doc, parse):
    """Các dòng `ok` của 1.6 kèm chữ đơn vị và khoảng chữ cần gắn. -> (units, số dòng bỏ vì muc/chu_o lệch, số khoảng rỗng bị bỏ)."""
    path = PS_DIR / f"pattern_selection_{doc}.jsonl"
    units, lech, rong = [], 0, 0
    for l in open(path, encoding="utf-8"):
        row = json.loads(l)
        if row["trang_thai"] != "ok":
            continue
        if len(row["muc"]) != len(row["chu_o"]):
            lech += 1
            continue
        spans, n_rong = spans_of(row)
        rong += n_rong
        if spans:
            units.append((row, " ".join(parse.text.get(row["ma_don_vi"], "").split()), spans))
    return units, lech, rong


# ---------------------------------------------------------------- độ giống: cosine TF-IDF và cosine embedding
def feats(s):
    w = s.split()
    return w + [a + "_" + b for a, b in zip(w, w[1:])]


class Lexical:
    """Cosine TF-IDF trên âm tiết đơn và cặp, IDF chỉ tính từ các mã đã chốt SAU đợt trước (không nhìn thấy đợt sau)."""

    def __init__(self, ids):
        n = len(ids)
        df = collections.Counter(f for i in ids for f in set(feats(i)))
        self.n, self.df = n, df
        self.post, self.norm = collections.defaultdict(list), {}
        for i in ids:
            v = self.vec(i)
            self.norm[i] = math.sqrt(sum(x * x for x in v.values()))
            for f, w in v.items():
                self.post[f].append((i, w))

    def vec(self, s):
        return {f: c * math.log((self.n + 1) / (self.df.get(f, 0) + 1) + 1) for f, c in collections.Counter(feats(s)).items()}

    def top(self, text, k, floor):
        v = self.vec(text)
        nv = math.sqrt(sum(x * x for x in v.values()))
        dot = collections.defaultdict(float)
        for f, w in v.items():
            for i, wi in self.post.get(f, ()):
                dot[i] += w * wi
        scored = [(d / (nv * self.norm[i]), i) for i, d in dot.items() if nv and self.norm[i]]
        return sorted([(s, i) for s, i in scored if s >= floor], key=lambda x: (-x[0], x[1]))[:k]


def fetch_ckey(texts):
    """Gọi /v1/embeddings của ckey (khoá chỉ ở biến môi trường). -> [vector] đúng thứ tự texts."""
    key = os.environ.get(llm_client.PROVIDERS["ckey"])
    if not key:
        raise llm_client.LLMUnavailable("chưa có CKEY_API_KEY trong biến môi trường (cần để lấy embedding)")
    body = json.dumps({"model": EMBED_MODEL, "input": texts, "dimensions": EMBED_DIM}).encode("utf-8")
    req = urllib.request.Request(llm_client.load_config()["api.base_url"].rstrip("/") + "/v1/embeddings", body,
                                 {"Authorization": f"Bearer {key}", "Content-Type": "application/json", "User-Agent": llm_client.USER_AGENT})
    try:
        with urllib.request.urlopen(req, timeout=300) as r:
            d = json.loads(r.read().decode("utf-8"))
    except Exception as e:  # lỗi tuyến: dừng, không đoán (như llm_client)
        raise llm_client.LLMError(f"embedding lỗi: {str(e)[:200]}")
    out = {x["index"]: [round(v, 5) for v in x["embedding"]] for x in d["data"]}
    return [out[i] for i in range(len(texts))]


class Embeddings:
    """Vector theo chữ chuẩn hoá, lưu cache gz (chạy lại là đọc cache, không gọi mạng). Tên file mang tên model và số chiều."""

    def __init__(self, path=EMBED_PATH, fetch=fetch_ckey):
        self.path, self.fetch, self.vec, self._unit = Path(path), fetch, {}, {}
        if self.path.exists():
            with gzip.open(self.path, "rt", encoding="utf-8") as f:
                self.vec = json.load(f)["vec"]

    def ensure(self, texts):
        need = sorted({t for t in texts if t} - set(self.vec))
        if not need:
            return 0
        for k in range(0, len(need), 500):
            for t, v in zip(need[k:k + 500], self.fetch(need[k:k + 500])):
                self.vec[t] = v
        self.path.parent.mkdir(parents=True, exist_ok=True)
        tmp = self.path.with_name(self.path.name + ".tmp")
        with gzip.open(tmp, "wt", encoding="utf-8") as f:
            json.dump({"model": EMBED_MODEL, "dimensions": EMBED_DIM, "vec": dict(sorted(self.vec.items()))}, f, ensure_ascii=False, separators=(",", ":"))
        tmp.replace(self.path)
        return len(need)

    def unit(self, text):
        u = self._unit.get(text)
        if u is None and text in self.vec:
            v = self.vec[text]
            n = math.sqrt(sum(x * x for x in v)) or 1.0
            u = self._unit[text] = [x / n for x in v]
        return u


class Snapshot:
    """Ảnh chụp bộ khái niệm chốt SAU đợt trước: registry {mã: {loại đã gặp}}. Mọi lời gọi trong một đợt nhìn cùng ảnh này."""

    def __init__(self, registry, emb):
        self.registry, self.emb = registry, emb
        self.lex = Lexical(list(registry)) if registry else None

    def candidates_scored(self, norm, loai):
        """Tối đa MAX_CANDIDATES mã: hợp của TOP_LEX theo cosine TF-IDF (từ FLOOR_LEX) và TOP_EMB theo cosine embedding (từ FLOOR_EMB),
        điểm = cao hơn của hai, hoà thì cùng loại trước rồi theo mã. -> [(mã, điểm TF-IDF, cosine embedding hoặc None, nguồn 'L'/'E'/'LE')]."""
        lex = {i: s for s, i in self.lex.top(norm, TOP_LEX, FLOOR_LEX)}
        q, emb = self.emb.unit(norm), {}
        if q is not None:
            for i in self.registry:
                u = self.emb.unit(i)
                if u is not None:
                    emb[i] = sum(map(operator.mul, q, u))
        top_emb = dict((i, s) for s, i in sorted([(s, i) for i, s in emb.items() if s >= FLOOR_EMB], key=lambda x: (-x[0], x[1]))[:TOP_EMB])
        best = {}
        for i, s in list(lex.items()) + list(top_emb.items()):
            best[i] = max(best.get(i, 0), s)
        order = sorted(best, key=lambda i: (-best[i], 0 if loai in self.registry[i] else 1, i))[:MAX_CANDIDATES]
        return [(i, lex.get(i, 0.0), emb.get(i), ("L" if i in lex else "") + ("E" if i in top_emb else "")) for i in order]

    def candidates(self, norm, loai):
        return [c[0] for c in self.candidates_scored(norm, loai)]


# ---------------------------------------------------------------- lời gọi LLM
def build_user(unit_text, items):
    """items: [(loại, chữ khoảng, [mã ứng viên])] -> chữ user đúng khuôn của thẻ."""
    lines = [f"[don_vi] {unit_text}"]
    for k, (loai, raw, cands) in enumerate(items, 1):
        lines.append(f"[cum {k}, {loai}] {raw}")
        lines += [f"  {j}. {c}" for j, c in enumerate(cands, 1)]
    return "\n".join(lines) + "\n"


def make_gate(counts):
    """Cổng hình dạng: {"chon":[...]}, đủ số phần tử, mỗi số nguyên trong 0..số ứng viên của cụm đó."""
    def gate(out):
        if not isinstance(out, dict) or set(out) != {"chon"}:
            raise ValueError('đầu ra không phải {"chon": [...]}')
        ch = out["chon"]
        if not isinstance(ch, list) or len(ch) != len(counts):
            raise ValueError(f"số phần tử {len(ch) if isinstance(ch, list) else '?'} khác số cụm {len(counts)}")
        for k, (c, n) in enumerate(zip(ch, counts), 1):
            if isinstance(c, bool) or not isinstance(c, int) or not 0 <= c <= n:
                raise ValueError(f"cụm {k}: {c!r} ngoài 0..{n}")
    return gate


def ask_chunk(client, system, ma, text, items):
    """Một lời gọi cho một nhóm ≤ MAX_CUM khoảng của một đơn vị. Không phải JSON (máy chủ trả end_turn) thì hỏi lại tối đa THU_LAI_JSON lần
    (như bộ chạy hộp cát); trượt cổng thì không hỏi lại. -> {"ok": True, "chon", "user", "raw", "tokens"} hay {"ok": False, "ly_do", "user"}."""
    user = build_user(text, items)
    gate = make_gate([len(c) for _, _, c in items])
    last = None
    for _ in range(sandbox_api.THU_LAI_JSON + 1):
        if client.mode == "live":
            client.sleep(sandbox_api.GIAN_CACH)
        try:
            rec = client.ask(TASK, PROMPT_VERSION, system, user, None, role=llm_client.API_ROLE, validate=gate, label=ma, temperature=0)
        except llm_client.InvalidOutput as e:
            return {"ok": False, "ly_do": f"trượt cổng: {str(e)[:150]}", "user": user}
        except llm_client.OutputRejected as e:
            last = e
            if (e.raw or {}).get("stop_reason") != "end_turn":
                break
            continue
        return {"ok": True, "chon": rec["output"]["chon"], "user": user, "raw": rec["output"], "tokens": (rec.get("usage") or {}).get("input_tokens")}
    return {"ok": False, "ly_do": f"không phải JSON: {str(last)[:150]}", "user": user}


# ---------------------------------------------------------------- một đợt
def plan_wave(units, snap):
    """Máy: khớp nguyên chữ, lấy ứng viên, chia lời gọi. -> (links {vi_tri: (mã, cách, loại)}, tasks [(đơn vị, chữ, [(Span, ứng viên)])])."""
    reg = snap.registry
    pend = {sp.norm for _, _, spans in units for sp in spans if sp.norm not in reg}
    if reg and pend:
        snap.emb.ensure(set(reg) | pend)  # vector của mọi mã đã chốt và mọi khoảng chưa khớp của đợt
    links, tasks = {}, []
    for row, text, spans in units:
        groups = {}
        for sp in spans:
            if sp.norm in reg:
                links[sp.vi_tri] = (sp.norm, "exact", sp.loai)
            else:
                groups.setdefault((sp.norm, sp.loai), []).append(sp)
        todo = []
        for (norm, loai), grp in groups.items():
            scored = snap.candidates_scored(norm, loai) if reg else []
            if scored:
                todo.append(Item(grp, [c[0] for c in scored], {c[0]: c[1:] for c in scored}))
            else:
                for sp in grp:
                    links[sp.vi_tri] = (sp.norm, "moi", sp.loai)
        for i in range(0, len(todo), MAX_CUM):
            tasks.append((row["ma_don_vi"], text, todo[i:i + MAX_CUM]))
    return links, tasks


def execute(client, system, tasks, workers):
    """Gọi LLM song song trong đợt. Lỗi tuyến (không phải đầu ra hỏng) dừng cả đợt: các lời gọi chưa bắt đầu không chạy. -> [kết quả hoặc None]."""
    stop = threading.Event()

    def work(t):
        if stop.is_set():
            return None
        ma, text, todo = t
        try:
            return ask_chunk(client, system, ma, text, [(it.spans[0].loai, it.spans[0].raw, it.cands) for it in todo])
        except llm_client.LLMError as e:  # tuyến lỗi, hết hạn mức, thiếu cache ở replay
            stop.set()
            return {"ok": False, "dung": str(e)[:200]}
    with concurrent.futures.ThreadPoolExecutor(max_workers=workers) as pool:
        return list(pool.map(work, tasks))


def apply_results(links, tasks, results, merges=None):
    """Gắn kết quả LLM vào links (mỗi câu trả lời chép cho mọi khoảng cùng chữ). `merges` (nếu có) nhận từng lần gộp bằng LLM:
    (chữ chuẩn hoá, loại, mã đích, số khoảng, TF-IDF, embedding, nguồn). -> (lời gọi bị từ chối, đã dừng, [token vào])."""
    rejected, tokens, dung = [], [], None
    for (ma, text, todo), res in zip(tasks, results):
        if res is None or res.get("dung"):
            dung = dung or (res or {}).get("dung", "chưa chạy")
            continue
        if not res["ok"]:
            rejected.append((ma, res["ly_do"]))
            continue
        if res.get("tokens"):
            tokens.append(res["tokens"])
        for it, k in zip(todo, res["chon"]):
            for sp in it.spans:
                links[sp.vi_tri] = (it.cands[k - 1], "llm", sp.loai) if k else (sp.norm, "moi", sp.loai)
            if k and merges is not None:
                merges.append((it.spans[0].norm, it.spans[0].loai, it.cands[k - 1], len(it.spans), *it.info[it.cands[k - 1]]))
    return rejected, dung, tokens


def commit_wave(registry, links):
    for ma, cach, loai in links.values():
        registry.setdefault(ma, set()).add(loai)


# ---------------------------------------------------------------- lọc gộp (thẻ "bản sửa 1.7", chủ đề tài duyệt 01/12: phương án 3, lọc sau)
# [THÊM 1] cụm chữ chức năng: phán đoán của agent từ chữ thừa của 48 dòng đã nhãn; KHÔNG lấy "điều kiện" (#21), "nơi" (#22), "tiến hành".
CHUC_NANG = ("trường hợp", "thi hành", "đối với", "từ", "quyền", "khi", "có", "là", "do", "bị", "theo")
KHONG_LOC_LOAI = "cum_khac"  # [THÊM 2] cum_khac chỉ dùng nhận diện ở bước hỏi đáp (A71/A80); chưa đo nên không lọc


def ghep_chuc_nang(words):
    """True nếu dãy từ `words` ghép trọn được bằng các cụm chức năng (dãy rỗng cũng ghép được)."""
    if not words:
        return True
    return any(words[:len(c.split())] == c.split() and ghep_chuc_nang(words[len(c.split()):]) for c in CHUC_NANG)


def nhom_hinh_chu(norm, dich):
    """Nhóm hình chữ của một lần gộp (chữ chuẩn hoá của khoảng `norm` -> mã đích `dich`), theo RANH GIỚI TỪ [THÊM 3].
    A: đích nằm trọn trong chữ dài hơn của khoảng; chữ thừa TRƯỚC đích và chữ thừa SAU đích mỗi phần tự ghép trọn bằng cụm chức năng
       thì A_func, ngược lại A_nd (không ghép chung hai phần: 'đối' ở một bên và 'với' ở bên kia không thành 'đối với'). Đích xuất hiện nhiều lần thì lấy lần đầu.
    B: khoảng nằm trọn trong đích dài hơn. C: còn lại."""
    w, t = norm.split(), dich.split()
    if len(w) > len(t):
        for i in range(len(w) - len(t) + 1):
            if w[i:i + len(t)] == t:
                return "A_func" if ghep_chuc_nang(w[:i]) and ghep_chuc_nang(w[i + len(t):]) else "A_nd"
    if len(t) > len(w):
        for i in range(len(t) - len(w) + 1):
            if t[i:i + len(w)] == w:
                return "B"
    return "C"


def quyet_dinh_loc(norm, loai, dich):
    """-> (giữ, nhóm). Giữ A_func và B; bác A_nd, C và mọi lần gộp lệch dãy chữ số (nhóm so_lech). `cum_khac` luôn giữ (nhóm None)."""
    if loai == KHONG_LOC_LOAI:
        return True, None
    if re.findall(r"\d+", norm) != re.findall(r"\d+", dich):  # [A99, vòng 1 mục 6] gộp đổi dãy chữ số (vd điều 193 -> điều 189) là đổi nghĩa dẫn chiếu: bác, bất kể hình chữ
        return False, "so_lech"
    nhom = nhom_hinh_chu(norm, dich)
    return nhom in ("A_func", "B"), nhom


def loc_gop(out_links, span_of):
    """Hậu kỳ sau mọi đợt: lần gộp LLM bị bác thì khái niệm là chữ chuẩn hoá của chính khoảng, cach = 'loc'. Không gọi LLM.
    -> (links mới cùng thứ tự, Counter {(nhóm, 'giu'|'bac'): số lần gộp}). Cổng hình dạng ở cuối hàm."""
    moi, dem = [], collections.Counter()
    for r in out_links:
        if r["cach"] == "llm":
            sp = span_of[r["vi_tri"]]
            giu, nhom = quyet_dinh_loc(sp.norm, sp.loai, r["khai_niem"])
            dem[(nhom, "giu" if giu else "bac")] += 1
            if not giu:
                r = {"vi_tri": r["vi_tri"], "khai_niem": sp.norm, "cach": "loc"}
        moi.append(r)
    assert [r["vi_tri"] for r in moi] == [r["vi_tri"] for r in out_links], "lọc đổi tập hay thứ tự vi_tri"
    for a, b in zip(out_links, moi):
        if b["cach"] == "loc":
            sp = span_of[b["vi_tri"]]
            assert (a["cach"] == "llm" or a == b) and sp.loai != KHONG_LOC_LOAI and b["khai_niem"] == sp.norm, f"dòng loc sai: {b}"  # a == b: đã lọc từ trước
        else:
            assert a == b, f"lọc đổi dòng không bị bác: {a} -> {b}"
    return moi, dem


# ---------------------------------------------------------------- chạy
def run(doc, mode, workers, max_waves=None, threshold=SPLIT_THRESHOLD, emb=None):
    check_prompt()
    parse = Parse(doc)
    units, lech, rong = load_units(doc, parse)
    waves = build_waves(units, parse, threshold)
    if max_waves:
        waves = waves[:max_waves]
    client = llm_client.Client(mode, log=llm_client.stderr_log)
    system = prompt_text()
    emb = emb or Embeddings()
    registry, out_links, stats, rejected_all, tokens_all, stopped, merges, norm_of, span_of = {}, [], [], [], [], None, [], {}, {}
    for w in waves:
        snap = Snapshot(registry, emb)
        links, tasks = plan_wave(w["units"], snap)
        rejected, dung, tokens = apply_results(links, tasks, execute(client, system, tasks, workers), merges)
        if dung:
            stopped = f"{w['ten']}: dừng giữa đợt ({dung}); đợt này chưa ghi, chạy lại lệnh để làm tiếp (các lời gọi xong đã nằm trong cache)"
            print(stopped, file=sys.stderr)
            break
        commit_wave(registry, links)
        norm_of.update({sp.vi_tri: sp.norm for _, _, spans in w["units"] for sp in spans})
        span_of.update({sp.vi_tri: sp for _, _, spans in w["units"] for sp in spans})
        for row, text, spans in w["units"]:
            out_links += [{"vi_tri": sp.vi_tri, "khai_niem": links[sp.vi_tri][0], "cach": links[sp.vi_tri][1]} for sp in spans if sp.vi_tri in links]
        cnt = collections.Counter(v[1] for v in links.values())
        stats.append({"dot": w["ten"], "khoang": sum(len(u[2]) for u in w["units"]), "cach": dict(cnt), "loi_goi": len(tasks), "tu_choi": len(rejected)})
        rejected_all += rejected
        tokens_all += tokens
        print(f"{w['ten']}: {stats[-1]['khoang']} khoảng, {dict(cnt)}, {len(tasks)} lời gọi, {len(rejected)} bị từ chối, bộ khái niệm {len(registry)}", file=sys.stderr)
        n_calls = sum(s["loi_goi"] for s in stats)
        if n_calls >= STOP_MIN_CHUNKS and len(rejected_all) / n_calls > STOP_REJECT_RATE:
            stopped = f"{w['ten']}: trượt cổng {len(rejected_all)}/{n_calls} > {STOP_REJECT_RATE:.0%}: dừng và báo (AGENT_RULES 10)"
            print(stopped, file=sys.stderr)
            break
    # kiểm cứng [THÊM 12]: mỗi khoảng đã vào đợt hoặc có đúng một liên kết, hoặc nằm trong lời gọi bị từ chối; chạy đủ không từ chối thì phải đủ số
    assert len({r["vi_tri"] for r in out_links}) == len(out_links), "trùng vi_tri trong links"
    if not stopped and not rejected_all:
        total = sum(len(u[2]) for w in waves for u in w["units"])
        assert len(out_links) == total, f"số liên kết {len(out_links)} khác số khoảng {total}"
    def tach(links):
        by_norm = collections.defaultdict(set)
        for r in links:
            by_norm[norm_of[r["vi_tri"]]].add(r["khai_niem"])
        return {n: c for n, c in by_norm.items() if len(c) > 1}
    # lọc gộp (thẻ bản sửa 1.7): sau mọi đợt nên không đổi lời nhắc của đợt nào, replay vẫn trúng cache
    truoc = {"cach": collections.Counter(r["cach"] for r in out_links), "khai_niem": len(registry), "tach": len(tach(out_links))}
    out_links, loc_dem = loc_gop(out_links, span_of)
    registry = {}  # dựng lại từ links đã lọc: mã của chữ bị bác là khái niệm riêng, mã đích chỉ còn những khoảng được giữ
    for r in out_links:
        registry.setdefault(r["khai_niem"], set()).add(span_of[r["vi_tri"]].loai)
    split = tach(out_links)
    write_outputs(doc, out_links, registry, stats, rejected_all, tokens_all, stopped, lech, rong, len(waves), merges, split, len(norm_of), (truoc, loc_dem))
    return 1 if stopped else 0


def write_outputs(doc, out_links, registry, stats, rejected, tokens, stopped, lech, rong, n_waves, merges=(), split=None, n_spans=None, loc=None):
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    REPORT_DIR.mkdir(parents=True, exist_ok=True)
    with open(OUT_DIR / f"links_{doc}.jsonl", "w", encoding="utf-8", newline="\n") as f:
        for r in out_links:
            f.write(json.dumps(r, ensure_ascii=False) + "\n")
    cach = collections.Counter(r["cach"] for r in out_links)
    uses = collections.Counter(r["khai_niem"] for r in out_links)
    once = collections.Counter(next(iter(sorted(registry[i]))) for i, n in uses.items() if n == 1)
    lines = [f"Bước 1.7 chọn khái niệm, {doc}, prompt {PROMPT_VERSION} (lệnh: python -X utf8 -I src/concept_selection.py chay)",
             f"Đợt đã xong: {len(stats)}/{n_waves}" + (f"; DỪNG: {stopped}" if stopped else ""),
             f"Khoảng đã gắn: {len(out_links)}; theo cách: {dict(cach)}"]
    if loc:
        truoc, dem = loc
        giu, bac = sum(v for (n, k), v in dem.items() if k == "giu"), sum(v for (n, k), v in dem.items() if k == "bac")
        lines.append(f"Lọc gộp (thẻ bản sửa 1.7): {giu + bac} lần gộp LLM, giữ {giu}, bác {bac} (cach trước lọc: {dict(truoc['cach'])}); "
                     f"khái niệm {truoc['khai_niem']} -> {len(registry)}; chữ bị gắn hơn một khái niệm {truoc['tach']} -> {len(split or {})}")
        lines.append("  theo nhóm hình chữ: " + ", ".join(f"{n or 'cum_khac (không lọc)'} {k}={v}" for (n, k), v in sorted(dem.items(), key=lambda x: (str(x[0][0]), x[0][1]))))
    lines += [
             f"Bộ khái niệm: {len(registry)}; dùng đúng một lần: {sum(once.values())} (theo loại: {dict(once)})",
             f"Lời gọi LLM: {sum(s['loi_goi'] for s in stats)}; bị từ chối: {len(rejected)}",
             f"Khoảng đã vào đợt: {n_spans}; chưa gắn (lời gọi bị từ chối): {n_spans - len(out_links)}",
             f"Mã kết thúc bằng ' là': {sum(1 for i in registry if i.endswith(' là'))}",
             f"Chữ chuẩn hoá bị gắn vào hơn một khái niệm (cùng chữ, đợt khác nhau LLM trả lời khác; sổ không ghi chữ gộp làm bí danh): {len(split or {})}"]
    if tokens:
        lines.append(f"Token vào mỗi lời gọi: trung vị {statistics.median(tokens):.0f}, lớn nhất {max(tokens)}")
    lines.append(f"Dòng 1.6 bỏ vì mục và chữ lệch nhau: {lech}; khoảng chuẩn hoá ra rỗng bị bỏ: {rong}")
    lines += [f"  {s['dot']}: {s['khoang']} khoảng, {s['cach']}, {s['loi_goi']} lời gọi, {s['tu_choi']} từ chối" for s in stats]
    lines += [f"  TỪ CHỐI {ma}: {why}" for ma, why in rejected]
    lines += [f"  CHỮ BỊ TÁCH {n!r} -> {sorted(c)}" for n, c in sorted((split or {}).items())]
    tg = collections.Counter(m[2] for m in merges)
    lines += ["", f"GỘP BẰNG LLM: {len(merges)} cụm (một dòng mỗi cụm khác chữ trong đơn vị), {len(tg)} khái niệm đích; nhóm theo đích, đích nhiều lần nhất trước",
              "  dạng: -> <đích>  <= [loại] <chữ> (xN khoảng) TF-IDF/embedding/nguồn"]
    for t, _ in sorted(tg.items(), key=lambda x: (-x[1], x[0])):
        lines.append(f"-> {t}  ({tg[t]} cụm)")
        lines += [f"     <= [{m[1]}] {m[0]} (x{m[3]}) {m[4]:.2f}/{'-' if m[5] is None else f'{m[5]:.2f}'}/{m[6]}" + ("" if quyet_dinh_loc(m[0], m[1], m[2])[0] else "  [BÁC bởi lọc]")
                  for m in sorted(merges, key=lambda m: m[0]) if m[2] == t]
    (REPORT_DIR / f"concept_selection_report_{doc}.txt").write_text("\n".join(lines) + "\n", encoding="utf-8", newline="\n")
    print("\n".join(lines[:10]))


def cmd_dot(doc, threshold):
    parse = Parse(doc)
    units, lech, rong = load_units(doc, parse)
    waves = build_waves(units, parse, threshold)
    print(f"{doc}: {len(units)} đơn vị có khoảng cần gắn, {sum(len(u[2]) for u in units)} khoảng, {len(waves)} đợt (ngưỡng chia Mục {threshold}); bỏ {lech} dòng lệch, {rong} khoảng rỗng")
    for i, w in enumerate(waves, 1):
        print(f"  {i:2d}. {w['ten']}: {len(w['units'])} đơn vị, {sum(len(u[2]) for u in w['units'])} khoảng")


def cmd_thu(doc, mode, workers, nen, ids, emb=None):
    """Thử trước khi chạy hàng loạt (AGENT_RULES 4.10): dựng bộ khái niệm từ `nen` đợt đầu rồi chạy các đơn vị chọn, in trace; không ghi links."""
    check_prompt()
    parse = Parse(doc)
    units, _, _ = load_units(doc, parse)
    waves = build_waves(units, parse)
    client = llm_client.Client(mode, log=llm_client.stderr_log)
    system, emb, registry = prompt_text(), emb or Embeddings(), {}
    for w in waves[:nen]:
        links, tasks = plan_wave(w["units"], Snapshot(registry, emb))
        _, dung, _ = apply_results(links, tasks, execute(client, system, tasks, workers))
        if dung:
            raise SystemExit(f"{w['ten']}: dừng ({dung})")
        commit_wave(registry, links)
    print(f"Bộ khái niệm nền sau {nen} đợt: {len(registry)} mã\n")
    want = {i if "." in i and i.startswith(doc) else f"{doc}.{i}" for i in ids}
    pick = [u for u in units if u[0]["ma_don_vi"] in want]
    links, tasks = plan_wave(pick, Snapshot(registry, emb))
    results = execute(client, system, tasks, workers)
    for u in pick:
        print(f"=== {u[0]['ma_don_vi']}: {len(u[2])} khoảng")
        for sp in u[2]:
            print(f"  {sp.vi_tri}  [{sp.loai}] {sp.raw!r} -> chuẩn hoá {sp.norm!r}" + ("  (KHỚP NGUYÊN CHỮ)" if links.get(sp.vi_tri, (0, 0))[1] == "exact" else ""))
    for (ma, text, todo), res in zip(tasks, results):
        print(f"\n--- lời gọi cho {ma} ({len(todo)} cụm)\n{(res or {}).get('user', '')}")
        print("đầu ra:", json.dumps((res or {}).get("raw", res), ensure_ascii=False), "| token vào:", (res or {}).get("tokens"))
        if res and res.get("ok"):
            for it, k in zip(todo, res["chon"]):
                for j, c in enumerate(it.cands, 1):
                    lex, e, ng = it.info[c]
                    print(f"    {j}. TF-IDF={lex:.2f} emb={'-' if e is None else f'{e:.2f}'} {ng}  {c[:60]}")
                print(f"  {', '.join(sp.vi_tri for sp in it.spans)}: chọn {k} -> {it.cands[k - 1] if k else 'MỚI: ' + it.spans[0].norm}")
    return 0


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    sub = ap.add_subparsers(dest="cmd", required=True)
    d = sub.add_parser("dot")
    d.add_argument("--doc", default=DEFAULT_DOC)
    d.add_argument("--nguong", type=int, default=SPLIT_THRESHOLD)
    for name in ("thu", "chay"):
        p = sub.add_parser(name)
        p.add_argument("--doc", default=DEFAULT_DOC)
        p.add_argument("--llm", choices=("live", "replay"), default="live")
        p.add_argument("--song-song", type=int, default=8)
        if name == "thu":
            p.add_argument("--nen", type=int, required=True, help="số đợt đầu dùng dựng bộ khái niệm nền")
            p.add_argument("--don-vi", nargs="+", required=True)
        else:
            p.add_argument("--den-dot", type=int, default=None)
    a = ap.parse_args(argv)
    if a.cmd == "dot":
        return cmd_dot(a.doc, a.nguong)
    if a.cmd == "thu":
        return cmd_thu(a.doc, a.llm, a.song_song, a.nen, a.don_vi)
    return run(a.doc, a.llm, a.song_song, a.den_dot)


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    raise SystemExit(main())
