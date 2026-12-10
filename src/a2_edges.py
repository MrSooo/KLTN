"""A2a: cạnh cấu trúc contains / part_of giữa Chương > Điều > Khoản > Điểm (Chương chỉ khi file nguồn có tiêu đề Chương).

Chỉ đọc triples của A1 (data/processed/a1/a1_triples_<stem>.jsonl), không import a1_parse: nếu A1 đánh mã sai thì
lỗi hiện ra ở đây thay vì bị che, vì cha được suy từ chuỗi mã còn kiểm tra dùng thuộc tính type của A1.

Chạy: python -I src/a2_edges.py <file md nguồn>          (bắt buộc truyền path, không có mặc định)
      python -I src/a2_edges.py <file md nguồn> --refs   (Bước 2: chỉ in dẫn chiếu và bảng hình dạng, không ghi file)
      python -I src/a2_edges.py <file md nguồn> --refers-to   (A2b: ghi a2_refs_<stem>.jsonl và docs/bao_cao_chay/a2/a2_unresolved_<stem>.txt)
      python -I src/a2_edges.py <file md nguồn> --triggers   (A3 bước 1: chỉ in cụm kích hoạt ngoại lệ, không ghi file)
"""
import argparse
import collections
import itertools
import json
import re
import sys
from pathlib import Path
from typing import NamedTuple

ROOT = Path(__file__).resolve().parent.parent
PROCESSED_DIR = ROOT / "data" / "processed"  # mỗi bước ghi vào thư mục con riêng: a1/, a2/, ..., a8/

# Loại của cha mà mỗi loại con phải có. Nguồn là thuộc tính type của A1, độc lập với chuỗi mã.
PARENT_TYPE = {"khoan": "dieu", "diem": "khoan",
               # English statutory hierarchy: Section > Subsection > Paragraph > Clause > Subparagraph
               "subsection": "section", "paragraph": "subsection", "clause": "paragraph", "subparagraph": "clause"}
CHUONG = "chuong"
# Section (Anh) đóng vai trò gốc tương tự Chương: không có cha.
ROOT_TYPES = {CHUONG, "section"}  # Điều có thuộc tính chuong (mã Chương, review F-09) thì cha của nó là Chương đó, không suy từ mã
EN_LABEL_LEVEL = {"section": 10, "subsection": 11, "paragraph": 12, "clause": 13, "subparagraph": 14}
EN_LABELS = {
    "section": "section", "sections": "section",
    "subsection": "subsection", "subsections": "subsection",
    "paragraph": "paragraph", "paragraphs": "paragraph",
    "clause": "clause", "clauses": "clause",
    "subparagraph": "subparagraph", "subparagraphs": "subparagraph",
}
EN_ARG_RE = r"(?:this|\(\d+\)(?:\([a-z]\))?|\([a-z]\)|\([A-Z]\)|\([ivxlcdm]+\)|\d+)"
EN_ARG_LIST_RE = rf"{EN_ARG_RE}(?:[ ]*,[ ]*{EN_ARG_RE})*(?:(?:,[ ]*|[ ]+)(?:and|or)[ ]+{EN_ARG_RE})?"
EN_ITEM = rf"(?<!\w)(sections?|subsections?|paragraphs?|clauses?|subparagraphs?)[ ]+({EN_ARG_LIST_RE})(?!\w)"
EN_ITEM_RE = re.compile(EN_ITEM, re.I)
EN_CHAIN_RE = re.compile(rf"{EN_ITEM}(?:[ ]+of[ ]+{EN_ITEM})*", re.I)
EN_ARG_VALUE_RE = re.compile(EN_ARG_RE)
EN_ROMAN_RE = re.compile(r"^(?=.+$)m{0,4}(cm|cd|d?c{0,3})(xc|xl|l?x{0,3})(ix|iv|v?i{0,3})$", re.I)

# Thuộc tính của đơn vị mà hàm nạp giữ lại (text, chuong có thể vắng); heading, version không dùng ở A2a.
REQUIRED_ATTRS = ("type", "number", "source_line")
KEPT_ATTRS = REQUIRED_ATTRS + ("text", CHUONG)


def triples_path(src):
    return PROCESSED_DIR / "a1" / f"a1_triples_{Path(src).stem}.jsonl"


def edges_path(src):
    return PROCESSED_DIR / "a2" / f"a2_edges_{Path(src).stem}.jsonl"


def load_units(path):
    """Gom triples theo s thành {id: {type, number, text (nếu có), source_line}}, giữ thứ tự xuất hiện trong file."""
    units = {}
    with open(path, encoding="utf-8", newline="") as f:
        for line_no, line in enumerate(f, 1):
            if not line.strip():
                continue
            row = json.loads(line)
            s, p, o = row["s"], row["p"], row["o"]
            if p not in KEPT_ATTRS:
                continue
            attrs = units.setdefault(s, {})
            if p in attrs:
                raise ValueError(f"{path}:{line_no}: {s} có thuộc tính {p} lặp")
            attrs[p] = o
    for s, attrs in units.items():
        missing = [a for a in REQUIRED_ATTRS if a not in attrs]
        if missing:
            raise ValueError(f"{path}: {s} thiếu thuộc tính {missing}")
    return units


def parent_of(code):
    """Cha của một mã, chỉ suy từ chuỗi mã: tách theo dấu chấm.

    2 đoạn là Điều, không có cha (None). Nhiều hơn 2 đoạn thì cha là các đoạn trừ đoạn cuối.
    Mã 1 đoạn, rỗng hoặc có đoạn rỗng thì báo lỗi, không đoán.
    """
    parts = code.split(".")
    if len(parts) < 2 or not all(parts):
        raise ValueError(f"mã không hợp lệ: {code!r}")
    return None if len(parts) == 2 else ".".join(parts[:-1])


def build_edges(units):
    """Mỗi cặp cha-con trực tiếp thành 2 cạnh (s, p, o): (cha, contains, con) rồi (con, part_of, cha).

    Duyệt theo thứ tự đơn vị trong file triples; hai cạnh của cùng một con nằm liền nhau. Cha của Khoản/Điểm suy từ mã;
    cha của Điều là thuộc tính chuong (không có thì Điều là gốc); Chương là gốc.
    """
    edges = []
    for code, u in units.items():
        parent = u.get(CHUONG) if u["type"] == "dieu" else None if u["type"] in ROOT_TYPES else parent_of(code)
        if parent is None:
            continue
        edges.append((parent, "contains", code))
        edges.append((code, "part_of", parent))
    return edges


def check_edges(units, edges):
    """Trả về list lỗi (rỗng nếu sạch). So loại của cha theo thuộc tính type của A1, không theo mã."""
    errors = []

    for edge, n in collections.Counter(edges).items():
        if n > 1:
            errors.append(f"cạnh trùng {n} lần: {edge}")

    contains = [(s, o) for s, p, o in edges if p == "contains"]
    part_of = [(o, s) for s, p, o in edges if p == "part_of"]  # đảo về (cha, con) để so với contains
    for s, o in contains:
        missing = [x for x in (s, o) if x not in units]
        if missing:
            errors.append(f"contains {s} -> {o}: không có trong tập đơn vị: {missing}")
            continue
        want = CHUONG if units[o]["type"] == "dieu" else PARENT_TYPE.get(units[o]["type"])
        if units[s]["type"] != want:
            errors.append(f"{o} (type {units[o]['type']}) có cha {s} (type {units[s]['type']}), "
                          f"mong đợi cha type {want}")
    if collections.Counter(contains) != collections.Counter(part_of):
        errors.append(f"contains và part_of không đối xứng: chỉ có contains {sorted(set(contains) - set(part_of))}, "
                      f"chỉ có part_of {sorted(set(part_of) - set(contains))}")

    # Khoản/Điểm có đúng một cha; Điều có một cha nếu văn bản có Chương, không có nếu không; Chương/Section là gốc
    has_chuong = any(u["type"] == CHUONG for u in units.values())
    n_parents = collections.Counter(o for _, o in contains)
    for code, u in units.items():
        want = 0 if u["type"] in ROOT_TYPES else int(has_chuong) if u["type"] == "dieu" else 1
        if n_parents[code] != want:
            errors.append(f"{code} (type {u['type']}) có {n_parents[code]} cha, mong đợi {want}")
    n_children = sum(1 for u in units.values() if u["type"] not in ROOT_TYPES and (u["type"] != "dieu" or has_chuong))
    if len(contains) != n_children:
        errors.append(f"số contains = {len(contains)}, số đơn vị type khác dieu = {n_children}")
    return errors


def write_edges(edges, path):
    """Ghi JSONL, mỗi dòng {"s","p","o","evidence"}. evidence rỗng cho cạnh cấu trúc."""
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    with open(path, "w", encoding="utf-8", newline="\n") as f:
        for s, p, o in edges:
            f.write(json.dumps({"s": s, "p": p, "o": o, "evidence": ""}, ensure_ascii=False) + "\n")


def fail_if_errors(errors):
    if not errors:
        return
    print("\nLỖI KIỂM CẠNH (phải rỗng):", file=sys.stderr)
    for e in errors:
        print(" ", e, file=sys.stderr)
    raise SystemExit(1)


def read_units(src):
    tpath = triples_path(src)
    if not tpath.exists():
        raise SystemExit(f"chưa có {tpath}; chạy python src/a1_parse.py -s 4 {src} trước")
    return load_units(tpath)


def run(src):
    """Đọc triples của A1, dựng và kiểm cạnh, chỉ ghi khi sạch."""
    units = read_units(src)
    edges = build_edges(units)
    fail_if_errors(check_edges(units, edges))

    per_pred = collections.Counter(p for _, p, _ in edges)
    print("số đơn vị:", len(units), "| số cạnh:", len(edges), "| theo loại:", dict(per_pred))
    out = edges_path(src)
    write_edges(edges, out)
    print("đã ghi", out)


# ---- Bước 2: liệt kê dẫn chiếu trong text, chưa tạo cạnh ----

# Một cụm là chuỗi các mục "từ khoá + đối số" (đối số: số, một chữ điểm, hoặc "này"), nối bằng dấu cách, dấu phẩy,
# "và" hoặc "hoặc", có thể kèm đuôi "của Bộ luật này". Từ khoá không kèm đối số ("thời điểm mở", "điều kiện",
# "một khoản tiền") không thuộc cụm mà được đếm riêng là bị loại. Chỉ nối bằng dấu cách (không \s) nên cụm
# không vắt qua dòng mới giữa hai đoạn của một đơn vị.
_KW = r"(?:điều|khoản|điểm)"
_ARG = r"(?:\d+|này|[^\W\d_])(?!\w)"
_ITEM = rf"(?<!\w){_KW}[ ]+{_ARG}"
_SEP = r"(?:,[ ]*|[ ]+(?:và|hoặc)[ ]+|[ ]+)"
# Bảng chữ Điểm (khớp a1_parse.DIEM_LETTERS, không f j w z). Văn bản luật hay liệt kê nhiều điểm
# trong một cụm: "điểm a, b, c, đ và g khoản 1 Điều này" — các chữ sau chữ đầu không kèm từ khoá "điểm".
_DIEM_LETTERS = "abcdđeghiklmnopq"
_DIEM_ENUM = rf"(?<![\w])điểm[ ]+[{_DIEM_LETTERS}](?![\w])(?:(?:,[ ]*|[ ]+(?:và|hoặc)[ ]+)[{_DIEM_LETTERS}](?![\w]))*"
_NUM_ENUM = rf"(?<![\w])(?:điều|khoản)[ ]+\d+(?!\w)(?:(?:,[ ]*|[ ]+(?:và|hoặc)[ ]+)\d+(?!\w))*"
_CITE_ITEM = rf"(?:{_DIEM_ENUM}|{_NUM_ENUM}|{_ITEM})"
CHAIN_RE = re.compile(rf"{_CITE_ITEM}(?:{_SEP}{_CITE_ITEM})*(?: của Bộ luật này)?", re.I)
ITEM_RE = re.compile(rf"(?<!\w)({_KW})[ ]+(\d+|này|[^\W\d_])(?!\w)", re.I)  # để chuẩn hoá hình dạng
KEYWORD_RE = re.compile(rf"(?<!\w){_KW}(?!\w)", re.I)

CONTEXT_CHARS = 40  # số ký tự lấy quanh cụm


class Ref(NamedTuple):
    unit: str     # mã đơn vị chứa cụm
    phrase: str   # cụm nguyên văn
    shape: str    # hình dạng: số thành N, chữ điểm thành X
    context: str  # CONTEXT_CHARS ký tự mỗi bên của cụm
    end: int      # vị trí ngay sau cụm trong text, để xét đuôi (tail_of)


class Excluded(NamedTuple):
    unit: str
    keyword: str  # từ khoá nguyên văn
    after: str    # từ đứng ngay sau từ khoá, "" nếu không có


def shape_of(phrase):
    """Chuẩn hoá cụm: số thành N, chữ điểm thành X; giữ nguyên chữ hoa/thường của từ khoá, "này", và, hoặc, đuôi."""
    def norm(m):
        arg = m.group(2)
        kind = "N" if arg[0].isdigit() else "này" if arg.casefold() == "này" else "X"
        return f"{m.group(1)} {kind}"
    phrase = ITEM_RE.sub(norm, phrase)

    def norm_english(match):
        markers = []
        for value in EN_ARG_VALUE_RE.findall(match.group(2)):
            if re.fullmatch(r"\(\d+\)\([a-z]\)", value, re.I):
                markers.append("(N)(X)")
            elif value.startswith("("):
                inner = value[1:-1]
                markers.append("(N)" if inner.isdigit() else "(X)")
            else:
                markers.append("N")
        return match.group(1) + " " + ", ".join(markers)

    return EN_ITEM_RE.sub(norm_english, phrase)


def find_refs(units):
    """Với mỗi đơn vị có text, trả về (refs, excluded, total): các cụm dẫn chiếu, các từ khoá bị loại, số từ khoá.

    total = số lần xuất hiện nguyên từ của điều/khoản/điểm (kể cả viết thường) = số từ khoá nằm trong cụm + len(excluded).
    """
    refs, excluded, total = [], [], 0
    for code, u in units.items():
        text = u.get("text")
        if not text:
            continue
        english_items = list(EN_ITEM_RE.finditer(text))
        for left, right in zip(english_items, english_items[1:]):
            connector = text[left.end():right.start()]
            if re.fullmatch(r"[ ]*(?:[,;][ ]*|[ ]+(?:and|or)[ ]+)[ ]*", connector):
                left_level = EN_LABEL_LEVEL[EN_LABELS[left.group(1).casefold()]]
                right_level = EN_LABEL_LEVEL[EN_LABELS[right.group(1).casefold()]]
                if left_level != right_level:
                    raise ValueError(
                        f"{code}: mixed-level English citation items need 'of' between levels: "
                        f"{left.group(0)!r} {connector!r} {right.group(0)!r}"
                    )
        matches = sorted([*CHAIN_RE.finditer(text), *EN_CHAIN_RE.finditer(text)],
                         key=lambda match: match.start())
        spans = []
        for m in matches:
            if m.re is EN_CHAIN_RE and re.match(r"\([A-Za-z0-9]+\)", text[m.end():]):
                raise ValueError(f"{code}: unparseable English citation suffix after {m.group(0)!r}")
            spans.append(m.span())
            context = text[max(0, m.start() - CONTEXT_CHARS):m.end() + CONTEXT_CHARS]
            refs.append(Ref(code, m.group(0), shape_of(m.group(0)), context, m.end()))
        keyword_matches = [(m, m.group(0)) for m in KEYWORD_RE.finditer(text)]
        keyword_matches.extend((m, m.group(1)) for m in EN_ITEM_RE.finditer(text))
        for m, keyword in keyword_matches:
            total += 1
            if not any(a <= m.start() < b for a, b in spans):
                after = re.match(r"[ ]*(\w+)", text[m.end():])
                excluded.append(Excluded(code, keyword, after.group(1) if after else ""))
    return refs, excluded, total


def shape_table(refs):
    """Danh sách (hình dạng, số lần, ví dụ đầu tiên theo thứ tự file), xếp theo số lần giảm dần rồi theo hình dạng."""
    counts, example = collections.Counter(), {}
    for r in refs:
        counts[r.shape] += 1
        example.setdefault(r.shape, r)
    return [(shape, n, example[shape]) for shape, n in sorted(counts.items(), key=lambda kv: (-kv[1], kv[0]))]


def print_refs(refs, excluded, total):
    for r in refs:
        print(f"{r.unit}  {r.phrase!r}  {r.context!r}")
    print()
    print(f"{'số lần':>6}  {'hình dạng':<48}  ví dụ")
    for shape, n, ex in shape_table(refs):
        print(f"{n:>6}  {shape:<48}  {ex.unit}: {ex.phrase!r}")
    print()
    print(f"từ khoá: {total} = {total - len(excluded)} nằm trong {len(refs)} cụm + {len(excluded)} bị loại")
    by_kw = collections.defaultdict(collections.Counter)
    for e in excluded:
        by_kw[e.keyword.lower()][e.after] += 1
    for kw, after in sorted(by_kw.items()):
        print(f"  bị loại {kw}: {sum(after.values())}, từ theo sau:",
              ", ".join(f"{w or '(không có từ)'} {n}" for w, n in after.most_common()))


def run_refs(src):
    refs, excluded, total = find_refs(read_units(src))
    print_refs(refs, excluded, total)


# ---- A2b: cạnh refers_to từ các cụm dẫn chiếu ----

LEVEL = {"điều": 0, "khoản": 1, "điểm": 2}  # cấp của từ khoá: Điều > khoản > điểm
LEVEL_TYPE = ("dieu", "khoan", "diem")      # thuộc tính type của A1 theo cấp
EN_LEVEL_TYPE = ("section", "subsection", "paragraph", "clause", "subparagraph")


def refs_path(src):
    return PROCESSED_DIR / "a2" / f"a2_refs_{Path(src).stem}.jsonl"


def unresolved_path(src):
    """Mỗi file nguồn một file unresolved, để chạy file này không ghi đè file kia."""
    return ROOT / "docs" / "bao_cao_chay" / "a2" / f"a2_unresolved_{Path(src).stem}.txt"


def code_segment(level, arg):
    """Đoạn mã của một mục: Điều 5 -> D5, khoản 2 -> K2, điểm a -> a (đ -> dd như id của A1)."""
    if level == 0:
        return f"D{arg}"
    if level == 1:
        return f"K{arg}"
    if level == 2:
        return arg.replace("đ", "dd")
    if level == 10:
        return f"S{arg}"
    if level == 11:
        return f"SS{arg}"
    if level == 12:
        return f"P{arg}"
    if level == 13:
        return f"C{arg}"
    if level == 14:
        return f"SP{arg}"
    raise ValueError(f"cấp dẫn chiếu không hỗ trợ: {level}")


def enclosing_unit(source, level, units):
    """Tổ tiên (không tính chính source) có type đúng cấp level, đi ngược theo mã. Không có thì báo lỗi."""
    if level >= 10:
        want = EN_LEVEL_TYPE[level - 10]
        code = source
        while code is not None:
            if code not in units:
                raise ValueError(f"{source}: tổ tiên {code} không có trong tập đơn vị")
            if units[code]["type"] == want:
                return code
            code = parent_of(code)
        raise ValueError(f"{source}: không có tổ tiên type {want}")
    code = parent_of(source)
    while code is not None:
        if code not in units:
            raise ValueError(f"{source}: tổ tiên {code} không có trong tập đơn vị")
        if units[code]["type"] == LEVEL_TYPE[level]:
            return code
        code = parent_of(code)
    raise ValueError(f"{source}: không có tổ tiên type {LEVEL_TYPE[level]}")


def _citation_items(phrase):
    """Trích (level, arg) của một cụm dẫn chiếu, mở rộng danh sách liệt kê
    'điểm a, b, c, đ và g' / 'khoản 1, 2, 3 và 4' / 'điều 35, 36 và 37' thành từng mục riêng
    để group_targets sinh đủ các đích."""
    english = list(EN_ITEM_RE.finditer(phrase))
    if english:
        items = []
        for match in english:
            label = EN_LABELS[match.group(1).casefold()]
            level = EN_LABEL_LEVEL[label]
            values = EN_ARG_VALUE_RE.findall(match.group(2))
            for raw in values:
                if label == "subsection":
                    compound = re.fullmatch(r"\((\d+)\)(?:\(([a-z])\))?", raw, re.I)
                    if not compound:
                        raise ValueError(f"unparseable English citation item {match.group(0)!r}")
                    if compound.group(2):
                        items.append((EN_LABEL_LEVEL["paragraph"], compound.group(2).lower()))
                    items.append((level, compound.group(1)))
                    continue
                value = raw[1:-1] if raw.startswith("(") else raw
                if value.casefold() == "this":
                    items.append((level, "this"))
                    continue
                if label == "section":
                    valid = value.isdigit() and not raw.startswith("(")
                elif label == "paragraph":
                    valid = len(value) == 1 and value.isalpha() and value.islower() and raw.startswith("(")
                elif label == "clause":
                    valid = bool(EN_ROMAN_RE.fullmatch(value)) and raw.startswith("(")
                else:
                    valid = len(value) == 1 and value.isalpha() and value.isupper() and raw.startswith("(")
                if not valid:
                    raise ValueError(f"unparseable English citation item {match.group(0)!r}")
                items.append((level, value if label == "subparagraph" else value.lower()))
        return items

    items = []
    for m in ITEM_RE.finditer(phrase):
        kw = m.group(1).casefold()
        arg = m.group(2)
        items.append((LEVEL[kw], arg))
        pos = m.end()
        while True:
            sep = re.match(r"(?:,[ ]*|[ ]+(?:và|hoặc)[ ]+)", phrase[pos:])
            if not sep:
                break
            tail = phrase[pos + sep.end():]
            if LEVEL[kw] == 2:  # điểm: chữ cái
                let = re.match(rf"([{_DIEM_LETTERS}])(?!\w)", tail)
            else:               # điều/khoản: số
                let = re.match(rf"(\d+)(?!\w)", tail)
            if not let:
                break
            items.append((LEVEL[kw], let.group(1)))
            pos += sep.end() + let.end()
    return items


def group_targets(source, phrase, units):
    """Các mã đích của một cụm dẫn chiếu nằm trong đơn vị source (chưa kiểm đích có tồn tại).

    Cụm là chuỗi mục có cấp giảm liên tiếp (điểm > khoản > Điều). Mục cấp cao đứng cuối dùng chung cho các mục đứng
    trước nó: 'khoản 1 và khoản 3 Điều 616' ra 2 đích, 'Điều 631 và Điều 632' ra 2 đích. Cụm nhiều cấp chỉ ra MỘT đích
    sâu nhất: 'điểm a khoản 1 Điều 630' ra D630.K1.a. 'Điều này' / 'khoản này' là tổ tiên đúng loại của source.
    Dạng chưa có quy tắc thì báo lỗi, không đoán: cấp nhảy hoặc tăng, mục cấp trên có nhiều mục, 'này' không đứng
    cuối hoặc không đứng riêng, 'điểm này', cụm kết thúc bằng khoản/điểm có số (không có Điều).
    """
    def bad(why):
        return ValueError(f"{source}: {why}: {phrase!r}")

    items = _citation_items(phrase)
    if not items:
        raise bad("cụm không có mục nào")
    runs = [list(run) for _, run in itertools.groupby(items, key=lambda it: it[0])]  # các mục liền nhau cùng cấp
    levels = [run[0][0] for run in runs]
    if levels != list(range(levels[0], levels[0] - len(levels), -1)):
        raise bad(f"cấp các mục không giảm liên tiếp {levels}")
    anchor = runs[-1]  # nhóm cấp cao nhất, đứng cuối
    is_english = levels[0] >= 10
    this = [arg.casefold() in ("này", "this") for _, arg in items]
    if any(this[:-1]) or (this[-1] and len(anchor) > 1):
        raise bad("'này'/'this' chỉ được là mục đứng cuối và đứng riêng")
    if any(len(run) > 1 for run in runs[1:]):
        raise bad("mục cấp trên có nhiều hơn một mục")

    if this[-1]:
        if levels[-1] == 2:
            raise bad("'điểm này' chưa có quy tắc")
        prefixes = [enclosing_unit(source, levels[-1], units)]
    elif levels[-1] == 0:
        prefixes = [f"{source.split('.')[0]}.{code_segment(0, arg)}" for _, arg in anchor]
    elif is_english and levels[-1] == 10:
        if len(anchor) > 1 and len(runs) > 1:
            raise bad("nhiều Section không được dùng chung làm cha của một cụm con")
        prefixes = [f"{source.split('.')[0]}.{code_segment(10, arg)}" for _, arg in anchor]
    elif is_english and levels[-1] > 10:
        parent = enclosing_unit(source, levels[-1] - 1, units)
        prefixes = [f"{parent}.{code_segment(levels[-1], arg)}" for _, arg in anchor]
    else:
        raise bad("cụm kết thúc bằng cấp thấp hơn Điều/Section, không có cấp cao nhất")
    for run in reversed(runs[:-1]):  # từ cấp cao xuống cấp thấp
        prefixes = [f"{p}.{code_segment(level, arg)}" for p in prefixes for level, arg in run]
    return prefixes


def dieu_of(code):
    """Đơn vị gốc chứa mã, tức Điều tiếng Việt hoặc Section tiếng Anh."""
    parts = code.split(".")
    for i, part in enumerate(parts[1:], 1):
        if re.fullmatch(r"D\d+[a-z]?", part) or re.fullmatch(r"S\d+", part):
            return ".".join(parts[:i + 1])
    return ""


# Đuôi ngay sau một cụm (review F-01, F-02). Văn bản đang xử lý là Bộ luật: "Bộ luật này" là chính nó (CHAIN_RE đã nuốt
# "của Bộ luật này"); tên một văn bản khác là dẫn chiếu ra ngoài; "<loại khác> này" và "của <thứ khác>" chưa có quy tắc.
DOC_KINDS = r"(?:Hiến pháp|Bộ luật|Luật|Pháp lệnh|Nghị quyết|Nghị định|Quyết định|Thông tư)"
SELF_DOC = "bộ luật này"
EXTERNAL = "external:"  # tiền tố của cột đích trong unresolved khi cụm trỏ ra văn bản khác
TAIL_THIS_RE = re.compile(rf"[ ]+(?:của[ ]+)?({DOC_KINDS}[ ]+này)(?!\w)", re.I)
TAIL_DOC_RE = re.compile(rf"[ ]+(?:của[ ]+)?({DOC_KINDS}(?!\w)(?:(?![ ]+(?:và|hoặc)[ ]+)[^,.;:\n])*)", re.I)
TAIL_OF_RE = re.compile(r"[ ]+của(?!\w)", re.I)
TAIL_RANGE_RE = re.compile(r"[ ]+đến[ ]+(?:điều|khoản|điểm)(?!\w)", re.I)
TAIL_BARE_RE = re.compile(r"(?:,[ ]*|[ ]+(?:và|hoặc)[ ]+)\d+(?!\w)")
EN_TAIL_SELF_RE = re.compile(r"[ ]+of[ ]+this[ ]+(?:Act|Law|Code)(?!\w)", re.I)


def tail_of(ref, units):
    """Tên văn bản khác nếu cụm trỏ ra ngoài, None nếu cụm thuộc văn bản đang xử lý. Đuôi chưa có quy tắc thì ValueError."""
    def bad(why):
        return ValueError(f"{ref.unit}: {why}: {ref.phrase!r}")

    tail = units[ref.unit]["text"][ref.end:]
    if EN_TAIL_SELF_RE.match(tail):
        return None
    if TAIL_RANGE_RE.match(tail):
        raise bad("khoảng 'từ … đến …' chưa có quy tắc")
    if TAIL_BARE_RE.match(tail):
        raise bad("danh sách số trần sau cụm chưa có quy tắc")
    m = TAIL_THIS_RE.match(tail)
    if m:
        if m.group(1).casefold() == SELF_DOC:
            return None
        raise bad(f"'{m.group(1)}' không phải văn bản đang xử lý (Bộ luật)")
    m = TAIL_DOC_RE.match(tail)
    if m:
        return m.group(1).strip()
    if TAIL_OF_RE.match(tail):
        raise bad("đuôi 'của …' không nhận ra văn bản")
    return None


def uncovered(units):
    """Từ khoá điều/khoản/điểm kèm số mà không thuộc cụm nào ('Điều 5a', 'khoản 2a', số trần sau cụm): [Excluded]."""
    return [e for e in find_refs(units)[1]
            if e.after[:1].isdigit() or e.keyword.casefold() in EN_LABELS]


def build_refs(units, allow_uncovered=False):
    """Từ các cụm dẫn chiếu thành (edges, unresolved), theo thứ tự cụm trong file triples rồi thứ tự đích trong cụm.

    edges: (s, "refers_to", o, evidence): s là đơn vị chứa cụm, o là đích có trong units, evidence là cụm nguyên văn.
    unresolved: (s, cụm nguyên văn, đích); không tạo cạnh. Dành cho đích mà Điều của nó chưa được nạp, và cho cụm trỏ ra văn
    bản khác (đích là EXTERNAL + tên văn bản, ví dụ 'external:Luật Đất đai').
    Đích không có trong units mà Điều của nó có (ví dụ 'khoản 9 Điều 616' khi D616 chỉ có K1-K3) thì báo lỗi. Đuôi chưa có quy
    tắc (tail_of) và từ khoá kèm số nằm ngoài mọi cụm (uncovered) cũng báo lỗi, trừ khi allow_uncovered (A4 tự liệt kê chúng ở
    mục "Chưa phủ").
    """
    if not allow_uncovered:
        missed = uncovered(units)
        if missed:
            raise ValueError(f"từ khoá kèm số không thuộc cụm nào, chưa có quy tắc: {[(e.unit, e.keyword + ' ' + e.after) for e in missed]}")
    edges, unresolved = [], []
    for ref in find_refs(units)[0]:
        external = tail_of(ref, units)
        if external:
            unresolved.append((ref.unit, ref.phrase, EXTERNAL + external))
            continue
        for target in group_targets(ref.unit, ref.phrase, units):
            if target in units:
                edges.append((ref.unit, "refers_to", target, ref.phrase))
            elif dieu_of(target) in units:
                raise ValueError(f"{ref.unit}: đích {target} không có trong tập đơn vị dù {dieu_of(target)} có: {ref.phrase!r}")
            else:
                unresolved.append((ref.unit, ref.phrase, target))
    return edges, unresolved


def check_refs(units, edges, unresolved):
    """Trả về list lỗi (rỗng nếu sạch): không tự trỏ, không trùng, hai đầu tồn tại, evidence là đoạn của text nguồn."""
    errors = []
    for key, n in collections.Counter((s, p, o) for s, p, o, _ in edges).items():
        if n > 1:
            errors.append(f"cạnh trùng {n} lần: {key}")
    for s, p, o, evidence in edges:
        if p != "refers_to":
            errors.append(f"{s} -> {o}: p là {p!r}, mong đợi 'refers_to'")
        if s == o:
            errors.append(f"{s} refers_to chính nó: {evidence!r}")
        missing = [x for x in (s, o) if x not in units]
        if missing:
            errors.append(f"{s} -> {o}: không có trong tập đơn vị: {missing}")
        elif not evidence or evidence not in units[s].get("text", ""):
            errors.append(f"{s} -> {o}: evidence {evidence!r} không nằm trong text của {s}")
    for s, phrase, target in unresolved:
        if target.startswith(EXTERNAL):
            if target == EXTERNAL:
                errors.append(f"{s}: {phrase!r} trỏ ra ngoài nhưng không có tên văn bản")
        elif target in units:
            errors.append(f"{s}: {phrase!r} ghi unresolved nhưng {target} có trong tập đơn vị")
        elif dieu_of(target) in units:
            errors.append(f"{s}: {phrase!r} ghi unresolved nhưng {dieu_of(target)} (Điều của đích {target}) có trong tập đơn vị")
        if s not in units:
            errors.append(f"unresolved {s}: không có trong tập đơn vị")
    return errors


def write_ref_edges(edges, path):
    """Ghi JSONL, mỗi dòng {"s","p","o","evidence"}; evidence là cụm nguyên văn."""
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    with open(path, "w", encoding="utf-8", newline="\n") as f:
        for s, p, o, evidence in edges:
            f.write(json.dumps({"s": s, "p": p, "o": o, "evidence": evidence}, ensure_ascii=False) + "\n")


def write_unresolved(unresolved, path):
    """Mỗi dòng: đơn vị nguồn, cụm nguyên văn, đích thiếu, cách nhau bằng tab. Ghi cả khi rỗng để không còn file cũ."""
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    with open(path, "w", encoding="utf-8", newline="\n") as f:
        for s, phrase, target in unresolved:
            f.write(f"{s}\t{phrase}\t{target}\n")


def run_refers_to(src):
    """Dựng cạnh refers_to từ triples của A1, in từng cạnh, chỉ ghi file khi sạch."""
    units = read_units(src)
    try:
        edges, unresolved = build_refs(units)
    except ValueError as e:
        raise SystemExit(f"LỖI: {e}")
    fail_if_errors(check_refs(units, edges, unresolved))

    for s, _, o, evidence in edges:
        print(f"{s} → {o} | {evidence}")
    for s, phrase, target in unresolved:
        print(f"unresolved {s}: {phrase!r} (thiếu {target})")
    print("số đơn vị:", len(units), "| cạnh refers_to:", len(edges), "| unresolved:", len(unresolved))
    write_ref_edges(edges, refs_path(src))
    write_unresolved(unresolved, unresolved_path(src))
    print("đã ghi", refs_path(src))
    print("đã ghi", unresolved_path(src))


# ---- A3 bước 1: liệt kê cụm kích hoạt ngoại lệ, chưa tạo cạnh ----

# Ranh giới từ ở hai đầu nên "trừng", "trừu" không khớp. Quét từ trái sang phải nên "ngoại trừ" khớp từ chữ "ngoại" và
# thành một cụm, không đếm thêm "trừ" bên trong. English trigger shape is deliberately limited to the exact phrase
# "shall not apply"; only spaces are allowed inside phrases, so matches never cross a line break.
TRIGGER_RE = re.compile(
    r"(?<!\w)(?:ngoại[ ]+trừ|trừ|không[ ]+áp[ ]+dụng|shall[ ]+not[ ]+apply)(?!\w)", re.I
)
AFTER_WORDS = 6  # số từ lấy sau cụm; "từ" là chuỗi chữ \w+ (bỏ dấu câu), nên "trường hợp" tính 2 từ


class Trigger(NamedTuple):
    unit: str     # mã đơn vị chứa cụm
    phrase: str   # cụm nguyên văn
    kind: str     # trigger normalized to lowercase with single spaces
    after: str    # tối đa AFTER_WORDS từ đứng sau cụm, dừng ở hết đoạn, nguyên chữ hoa/thường
    context: str  # CONTEXT_CHARS ký tự mỗi bên của cụm


def find_triggers(units):
    """Với mỗi đơn vị có text, trả về các cụm kích hoạt ngoại lệ theo thứ tự đơn vị trong file triples rồi thứ tự trong text."""
    triggers = []
    for code, u in units.items():
        text = u.get("text")
        if not text:
            continue
        for m in TRIGGER_RE.finditer(text):
            words = re.findall(r"\w+", text[m.end():].split("\n")[0])[:AFTER_WORDS]  # không vượt qua hết đoạn
            context = text[max(0, m.start() - CONTEXT_CHARS):m.end() + CONTEXT_CHARS]
            triggers.append(Trigger(code, m.group(0), re.sub(r"[ ]+", " ", m.group(0)).casefold(), " ".join(words), context))
    return triggers


def trigger_table(triggers):
    """Danh sách (6 từ sau viết thường, số lần, ví dụ đầu tiên theo thứ tự file), xếp theo số lần giảm dần rồi theo chữ."""
    counts, example = collections.Counter(), {}
    for t in triggers:
        key = t.after.casefold()
        counts[key] += 1
        example.setdefault(key, t)
    return [(key, n, example[key]) for key, n in sorted(counts.items(), key=lambda kv: (-kv[1], kv[0]))]


def print_triggers(triggers):
    for t in triggers:
        print(f"{t.unit}  {t.phrase!r}  {t.after!r}  {t.context!r}")
    print()
    table = trigger_table(triggers)
    width = max([len(key) for key, _, _ in table] + [len(f"{AFTER_WORDS} từ đứng sau")])
    print(f"{'số lần':>6}  {f'{AFTER_WORDS} từ đứng sau':<{width}}  ví dụ")
    for key, n, ex in table:
        print(f"{n:>6}  {key:<{width}}  {ex.unit}: {ex.phrase!r}")
    print()
    per_kind = collections.Counter(t.kind for t in triggers)
    print(f"từ khoá: {len(triggers)} cụm = trừ {per_kind['trừ']} + ngoại trừ {per_kind['ngoại trừ']} + "
          f"không áp dụng {per_kind['không áp dụng']} (ngoại trừ tính một cụm, không đếm thêm trừ bên trong)")


def run_triggers(src):
    print_triggers(find_triggers(read_units(src)))


def main(argv=None):
    ap = argparse.ArgumentParser()
    ap.add_argument("path", help="file md nguồn, dùng để suy stem của file triples A1")
    mode = ap.add_mutually_exclusive_group()
    mode.add_argument("--refs", action="store_true",
                      help="Bước 2: chỉ in danh sách dẫn chiếu và bảng hình dạng, không ghi file nào")
    mode.add_argument("--refers-to", action="store_true",
                      help="A2b: dựng cạnh refers_to, ghi a2_refs_<stem>.jsonl và docs/bao_cao_chay/a2/a2_unresolved_<stem>.txt")
    mode.add_argument("--triggers", action="store_true",
                      help="A3 bước 1: chỉ in cụm trừ / ngoại trừ / không áp dụng và bảng 6 từ đứng sau, không ghi file nào")
    args = ap.parse_args(argv)
    run_fn = run_refs if args.refs else run_refers_to if args.refers_to else run_triggers if args.triggers else run
    run_fn(args.path)


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    sys.stderr.reconfigure(encoding="utf-8")
    main()
