"""Dựng KB "luật lệ có kiểu" cho lát 8 Điều của BLLĐ 45/2019 BẰNG LLM rồi hỏi đáp 16 câu (đo M4 của docs/design/typed_rules.md mục 4).

Làm gì, theo các bước T1-T6 của đặc tả (cho mỗi lần chạy lan = 1, 2, 3, ba lần độc lập vì số lần nằm trong payload của khoá cache):
  T1  một lời gọi: bộ khái niệm cho cả 8 Điều (concepts.json).
  T2  mỗi Điều một lời gọi (cụt max_tokens/không phải JSON thì tách theo Khoản một lần): rules, khong_quy_tac, khai_niem_moi.
  T3  gộp khai_niem_moi vào concepts (theo id; khái niệm trượt kiểm bản thân bị loại), chạy cổng G1-G6 của src/typed_rules.py;
      Điều có đơn vị trượt được hỏi lại tối đa 2 vòng, lời nhắc sửa chứa NGUYÊN VĂN danh sách lỗi cổng. Còn trượt thì để cổng cô lập.
  T6  dịch 16 câu (chỉ trường cau_hoi) thành facts.json, lô 4 câu; cổng dữ kiện (vị từ, số đối số, trích là chuỗi con của câu hỏi),
      trượt thì hỏi lại 1 vòng kèm lỗi; rồi chạy `typed_rules.py kiem` và `hoi`.
LLM chỉ thấy chữ luật (slice_units.json, cạnh ngoại lệ 1.5) và chữ câu hỏi; không thấy dap_an, can_cu, giai_thich, phi, và không đọc gold luật lệ.

Ra: data/processed/typed_rules/llm_lan<n>/{concepts,rules,khong_quy_tac,facts}.json, chi_phi.json, nhat_ky.json;
    docs/run_reports/typed_rules/typed_rules_kiem_llm_lan<n>.txt và typed_rules_hoi_llm_lan<n>.txt.
Chạy lại: mọi lời gọi đi qua llm_client nên lượt đã xong đọc từ cache (lượt cụt/lỗi không vào cache nên chạy lại sẽ gọi lại lượt đó).
  CKEY_API_KEY=... python3.12 -I utils/llm_runs/typed_rules_build.py [--lan 1 2 3] [--chi-doc-cache]
--chi-doc-cache: chế độ replay, thiếu cache thì dừng, không gọi mạng. Cần Python >= 3.10 (llm_client). Mô hình cố định ở MODEL; tuyến chết thì dừng và báo.
"""
import argparse
import collections
import json
import re
import subprocess
import sys
import threading
import unicodedata
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent.parent
sys.path.insert(0, str(ROOT / "src"))
import llm_client  # noqa: E402
import typed_rules as tr  # noqa: E402

MODEL = "dungcsnd113/gemini-flash-3.8"
PROMPT_VERSION = "kieu-1"
DOC = "BLLD_45-2019"
DIEU = tr.DIEU_MAC_DINH
CAU_HOI = ["B01", "B03", "B04", "B05", "B06", "B07", "B08", "B11", "B12", "B13", "B17", "B24", "B25", "B26", "B28", "B34"]
SLICE = ROOT / "data" / "eval_dev" / "typed_rules_gold" / "slice_units.json"  # chỉ file này của thư mục gold (chữ luật lấy bằng máy)
OUT = ROOT / "data" / "processed" / "typed_rules"
BAO_CAO = ROOT / "docs" / "run_reports" / "typed_rules"
THREADS = 4
LO_CAU = 4
VONG_SUA = 2

# ---------------------------------------------------------------------------------------------------------------------
# Lời nhắc. Ví dụ chỉ dùng điều khoản BỊA (thưởng cuối năm, "VB_MAU"), không lấy từ 8 Điều của lát.
# ---------------------------------------------------------------------------------------------------------------------

DAC_TA = """Biểu diễn "luật lệ có kiểu" (mọi đầu ra là JSON thuần, không rào markdown, không lời giải thích ngoài JSON).

KHÁI NIỆM (concepts): mỗi mục {"id", "loai", "doi_so", "nghia", "trich", "nguon"}.
- id: ASCII snake_case, tiếng Việt không dấu, duy nhất (vd thuong_cuoi_nam). Một khái niệm một nghĩa, một nơi khai; dùng lại khái niệm giữa các Điều.
- loai thuộc: vai, doi_tuong, hanh_vi, thuoc_tinh, quan_he, so_do, ket_luan.
- doi_so: danh sách kiểu đối số, mỗi kiểu là id của một khái niệm loai vai hoặc doi_tuong, hoặc "so" (số nguyên), hoặc "hanh_vi" (một hạng hành vi).
- nghia: một câu giải thích. trich: danh sách chuỗi con NGUYÊN VĂN của chữ ít nhất một đơn vị nguồn (hoặc câu dẫn / tiêu đề Điều của nó). nguon: mã đầy đủ các đơn vị nguồn.
- Vai cơ bản (nhớ khai đủ): {"id":"nld","loai":"vai","doi_so":["nld"]} người lao động; {"id":"nsdld","loai":"vai","doi_so":["nsdld"]} người sử dụng lao động;
  {"id":"hop_dong","loai":"doi_tuong","doi_so":["hop_dong","nld","nsdld"]} hợp đồng lao động giữa A và C (hop_dong(H, A, C)).
- hanh_vi: một việc có thể được/phải/bị cấm làm, vd thuong_cuoi_nam(H) doi_so ["hop_dong"]. thuoc_tinh/quan_he: điều kiện về một đối tượng, vd bi_khien_trach(A). so_do: đại lượng, vd so_thang_lam_viec(A, N) doi_so ["nld","so"]. ket_luan: kết luận không phải quyền/nghĩa vụ/cấm (trạng thái, thuộc diện), vd duoc_xep_hang_uu_tien(A).
- Máy đã cấp sẵn, KHÔNG khai lại: duoc(Ai, hành_vi), phai(Ai, hành_vi), cam(Ai, hành_vi), ap_dung(mã_đơn_vị).

LUẬT LỆ (rules): mỗi mục {"id", "nguon", "dau", "than", "trich"}, ví dụ (điều khoản BỊA, chỉ để minh hoạ cú pháp):
  Điều X (VB_MAU.DX), tiêu đề "Thưởng cuối năm". Khoản 1 (VB_MAU.DX.K1): "Người sử dụng lao động phải thưởng cho người lao động đã làm việc từ 06 tháng trở lên trong năm, trừ trường hợp quy định tại khoản 3 Điều này."
  Khoản 3 (VB_MAU.DX.K3): "Người lao động bị kỷ luật khiển trách trong năm."
  -> {"id":"DX.K1#1","nguon":"VB_MAU.DX.K1","dau":"phai(C, thuong_cuoi_nam(H))","than":["hop_dong(H, A, C)","so_thang_lam_viec(A, N)","N #>= 6","not ap_dung(dx_k3)"],
      "trich":["Người sử dụng lao động phải thưởng cho người lao động","đã làm việc từ 06 tháng trở lên trong năm","trừ trường hợp quy định tại khoản 3 Điều này"]}
- id luật lệ: <mã đơn vị bỏ tiền tố văn bản>#<số thứ tự>, vd DX.K1#2. nguon: mã đầy đủ của đơn vị (đơn vị lá) mà luật lệ dịch.
- Cú pháp literal (tập con Prolog): nguyên tử ten hoặc ten(t1, ..., tn); hạng là biến (chữ hoa đầu: A, C, H, N), hằng (chữ thường), số nguyên, hoặc hạng ghép ten(...). Số viết bằng chữ số, bỏ số 0 đầu (06 -> 6).
- Đầu: MỘT nguyên tử, có thể có tiền tố "-" (phủ định cổ điển). Thân: nguyên tử; "-nguyên_tử"; "not nguyên_tử" (phủ định mặc định: luật nói "không có/không phải X" thì viết not X); so sánh "N #>= 6" với #>=, #>, #<, #=<, #=, #\\=.
- Quyền/nghĩa vụ/cấm: đầu duoc(Ai, hành_vi) cho "có quyền / được", phai(Ai, hành_vi) cho "phải / có nghĩa vụ", cam(Ai, hành_vi) cho "không được / bị cấm / nghiêm cấm"; Ai là biến vai (C hoặc A), hành_vi là hạng ghép của một khái niệm loai hanh_vi. Kết luận khác dùng khái niệm loai ket_luan, phủ định bằng "-".
- Con số là hằng trong phép so sánh (hoặc đối số kiểu so), không chôn vào tên khái niệm. Mọi con số viết bằng chữ số trong chữ của đơn vị (trừ số hiệu dẫn chiếu như Điều 29, khoản 2) phải xuất hiện như hằng số nguyên trong luật lệ của đơn vị đó.
- Ngoại lệ "trừ trường hợp quy định tại X": thêm vào thân "not ap_dung(x)", x = mã đơn vị bị dẫn viết thường, dấu chấm đổi thành gạch dưới, bỏ tiền tố văn bản (VB_MAU.DX.K3 -> dx_k3; điểm đ viết là dd như trong mã).
- Mọi biến ở đầu và ở literal "not" / phép so sánh phải xuất hiện trong một literal dương của thân (nên thân thường mở đầu bằng hop_dong(H, A, C) khi dùng H, A, C).
- Điều kiện kiểu "hoặc" (các lựa chọn độc lập) hay nhiều hành vi trong một đơn vị: mỗi lựa chọn/hành vi MỘT luật lệ (#1, #2, ...), vì thân không có phép hoặc.
- Giữ MỌI điều kiện, kể cả điều kiện nằm ở câu dẫn (đơn vị cha) hoặc ở tiêu đề Điều; chủ thể và kết luận có thể nằm ở câu dẫn hay tiêu đề. Đừng bỏ vế điều kiện nào của chữ gốc.
- trich: các chuỗi con NGUYÊN VĂN (giữ đúng dấu, khoảng trắng) của chữ đơn vị nguồn, câu dẫn (chữ đơn vị cha, đi lên mọi cấp) hoặc tiêu đề Điều. Hợp các trich của các luật lệ của một đơn vị phải phủ mọi chữ mang nội dung của đơn vị đó, và của câu dẫn nếu đơn vị có câu dẫn; nên trích nguyên cả câu/cụm, đừng cắt vụn, đừng bỏ chữ nào mang điều kiện.
- Đơn vị mà chữ không phải một quy tắc có thể viết thành luật lệ (định nghĩa; câu dẫn thuần chỉ giới thiệu danh sách các điểm con, nội dung nằm ở các điểm con) thì đưa vào khong_quy_tac: {"don_vi": mã đầy đủ, "ly_do": ...}. Đơn vị vừa có luật lệ vừa nằm trong khong_quy_tac là sai.
"""

SYS_KHAI_NIEM = DAC_TA + """
NHIỆM VỤ: lập bộ khái niệm ĐÓNG, gọn cho các Điều được đưa ra, đủ để viết luật lệ cho mọi đơn vị có quy tắc: vai, hành vi, thuộc tính, quan hệ, số đo, kết luận. Dùng lại khái niệm giữa các Điều (cùng một hành vi mà nhiều Điều nhắc tới thì một khái niệm duy nhất, ví dụ "tạm hoãn nghỉ phép" được hai Điều nhắc thì chỉ một khái niệm). Không khai khái niệm cho điều kiện chỉ xuất hiện như câu dẫn trống. Đặt tên khái niệm theo nghĩa pháp lý, không nhét con số hay chủ thể vào tên.
Trả JSON: {"concepts": [ ... ]}"""

SYS_TRICH = DAC_TA + """
NHIỆM VỤ: viết luật lệ cho các đơn vị được yêu cầu của MỘT Điều, bằng bộ khái niệm đã cho (chỉ dùng id có trong bộ đó, đúng số đối số và kiểu). Bạn thấy cả Điều (tiêu đề, câu dẫn, mọi đơn vị) và chữ các đơn vị được dẫn chiếu tới. Chỉ khi thật cần một khái niệm chưa có mới khai thêm trong khai_niem_moi (đủ trường như concepts, trich/nguon là chữ nguyên văn); ưu tiên dùng khái niệm sẵn có.
Trả JSON: {"rules": [...], "khong_quy_tac": [{"don_vi": "...", "ly_do": "..."}], "khai_niem_moi": [...]}. Mọi đơn vị có chữ trong phạm vi yêu cầu phải có ít nhất một luật lệ HOẶC nằm trong khong_quy_tac."""

SYS_HOI = """Bạn dịch câu hỏi pháp lý tiếng Việt thành dữ kiện có kiểu để một máy suy luận đối chiếu với bộ luật lệ. Mọi đầu ra là JSON thuần.

Mỗi câu dịch thành {"id", "phi", "su_kien", "trich"}:
- phi: MỘT nguyên tử là điều câu hỏi muốn biết, dùng hằng (không biến): duoc(c, ten_hanh_vi(h)) khi hỏi "có được/có quyền", phai(...) khi hỏi "có phải/có nghĩa vụ", cam(...) khi hỏi "có bị cấm", hoặc một khái niệm loai ket_luan. Có thể có tiền tố "-" chỉ khi câu hỏi hỏi thẳng điều ngược. phi là null nếu câu hỏi không biểu diễn được bằng bộ khái niệm đã cho (ngoài phạm vi); KHÔNG bịa khái niệm.
- su_kien: danh sách nguyên tử (hằng, không biến) mô tả điều CÂU HỎI NÓI: nld(a), nsdld(c), hop_dong(h, a, c) (a, b là người lao động; c là người sử dụng lao động; h là hợp đồng), các thuộc tính/quan hệ/số đo trong bộ khái niệm. Số là số nguyên. Điều câu hỏi nói là không có thì viết "-nguyên_tử". Chỉ nêu điều câu hỏi nói hoặc hàm ý trực tiếp; không thêm điều kiện câu hỏi không nói.
- Mọi vị từ phải có trong bộ khái niệm, đúng số đối số và kiểu đối số; duoc/phai/cam chỉ dùng ở phi.
- Đơn vị đo của số phải khớp nghĩa của khái niệm (khái niệm đo bằng ngày thì số ngày; không tự đổi tháng sang ngày).
- trich: từ điển {"<nguyên tử trong su_kien>": "<chuỗi con NGUYÊN VĂN của câu hỏi nói ra điều đó>"} cho mọi sự kiện không phải nld/nsdld/hop_dong; chuỗi trích phải xuất hiện y nguyên trong chữ câu hỏi.
Trả JSON: {"facts": [ {...}, ... ]} theo đúng thứ tự và id các câu được đưa."""


def ma_ngan(uid):
    return uid.split(".", 1)[1]


def chuan_nfc(s):
    return unicodedata.normalize("NFC", s)


# ---------------------------------------------------------------------------------------------------------------------
# Dữ liệu vào (chỉ chữ luật + chữ câu hỏi)
# ---------------------------------------------------------------------------------------------------------------------

def nap_lat():
    """-> (danh sách đơn vị theo thứ tự văn bản, {id: đơn vị})."""
    lst = json.load(open(SLICE, encoding="utf-8"))
    return lst, {u["unit_id"]: u for u in lst}


def nap_canh():
    """Cạnh ngoại lệ 1.5 trong lát: [(s, o, evidence)] (s là đơn vị ngoại lệ, o là đơn vị gốc bị chặn: luật lệ của o có `not ap_dung(s)`)."""
    out = []
    for name in ("exceptions_general/exceptions_general_edges", "exceptions_explicit/exceptions_explicit_edges"):
        p = ROOT / "data" / "processed_tach2" / f"{name}_{DOC}.jsonl"
        if p.exists():
            for line in open(p, encoding="utf-8"):
                if line.strip():
                    e = json.loads(line)
                    if e.get("p") == "exception_of" and tr.dieu_cua(e["s"]) in DIEU and tr.dieu_cua(e["o"]) in DIEU:
                        out.append((e["s"], e["o"], e.get("evidence", "")))
    return out


DAN_RE = re.compile(r"(?:điểm\s+([a-zđ]{1,2})\s+)?(?:khoản\s+(\d+)\s+)?Điều\s+(\d+)", re.I)


def don_vi_dan_chieu(text, uids):
    """Đơn vị trong lát mà chữ `text` dẫn tới bằng 'điểm x khoản k Điều n' (n phải là số, không phải 'Điều này')."""
    out = []
    for m in DAN_RE.finditer(text or ""):
        d, k, a = m.group(3), m.group(2), (m.group(1) or "").lower().replace("đ", "dd")
        uid = f"{DOC}.D{d}" + (f".K{k}" if k else "") + (f".{a}" if a and k else "")
        if uid in uids and uid not in out:
            out.append(uid)
    return out


def khoi_dieu(d, lat, byid, canh, pham_vi, truoc=None):
    """Phần chữ của lời nhắc T2 cho Điều d: tiêu đề, mọi đơn vị, dẫn chiếu, ngoại lệ ghi rõ, phạm vi yêu cầu."""
    cua = [u for u in lat if tr.dieu_cua(u["unit_id"]) == d]
    L = [f"ĐIỀU {d} của {DOC}. Tiêu đề: {cua[0]['heading_dieu']}", "", "Các đơn vị của Điều (mã đầy đủ, đơn vị cha trong ngoặc, chữ):"]
    for u in cua:
        if u["text"]:
            cha = u["parent"] if u["parent"] in byid and byid[u["parent"]]["text"] else None
            L.append(f"- [{u['unit_id']}]" + (f" (cha: {cha})" if cha else "") + f" {u['text']}")
    ngoai = []
    for u in cua:
        for r in don_vi_dan_chieu(u["text"], byid):
            if tr.dieu_cua(r) != d and r not in ngoai and byid[r]["text"]:
                ngoai.append(r)
    for s, o, ev in canh:
        if tr.dieu_cua(o) == d and tr.dieu_cua(s) != d and s not in ngoai and byid[s]["text"]:
            ngoai.append(s)
    if ngoai:
        L += ["", "Chữ các đơn vị được dẫn chiếu tới (ở Điều khác):"] + [f"- [{r}] {byid[r]['text']}" for r in ngoai]
    ca = [(s, o, ev) for s, o, ev in canh if tr.dieu_cua(o) == d]
    if ca:
        L += ["", "Ngoại lệ ghi rõ (máy đã xác định từ chữ luật): luật lệ của đơn vị GỐC phải có literal `not ap_dung(<mã đơn vị ngoại lệ>)` trong ít nhất một luật lệ:"]
        L += [f"- đơn vị gốc {o}: thêm not ap_dung({tr.ma_don_vi(s)})  (ngoại lệ là {s}; chữ nêu: {ev!r})" for s, o, ev in ca]
    L += ["", f"Bộ khái niệm (đóng): xem phần dưới.", "", "PHẠM VI YÊU CẦU: viết luật lệ (hoặc đưa vào khong_quy_tac) cho các đơn vị có chữ sau: " + ", ".join(pham_vi)]
    if truoc:
        L += ["", truoc]
    return "\n".join(L)


def bang_khai_niem_chu(concepts):
    return "\n".join(f"- {c['id']} [{c['loai']}] doi_so={json.dumps(c.get('doi_so', []), ensure_ascii=False)}: {c.get('nghia', '')}" for c in concepts)


# ---------------------------------------------------------------------------------------------------------------------
# Gọi model
# ---------------------------------------------------------------------------------------------------------------------

class TuyenChet(RuntimeError):
    """Tuyến ckey lỗi (không phải đầu ra hỏng): dừng và báo, không đổi tuyến."""


class Lo:
    """Bộ gọi model của một lần chạy: ghi chi phí, đếm lượt cụt."""

    def __init__(self, client, lan):
        self.client, self.lan = client, lan
        self.lock = threading.Lock()
        self.chi_phi, self.cut = [], []

    def hoi(self, task, system, user, nhan, thu=1, extra=None):
        """Một lời gọi; trả output hoặc ném OutputRejected (đầu ra hỏng: cụt/không JSON). Tuyến lỗi: thử lại một lần sau rồi TuyenChet."""
        payload = {"lan": self.lan, "user": user, **(extra or {})}
        if thu > 1:
            payload["thu"] = thu
        for lan_thu in (1, 2):
            try:
                rec = self.client.ask(task, PROMPT_VERSION, system, user, None, role="api", payload=payload, label=nhan)
                break
            except llm_client.OutputRejected as e:
                with self.lock:
                    self.cut.append({"nhan": nhan, "thu": thu, "loi": str(e)[:200]})
                raise
            except llm_client.LLMError as e:
                if isinstance(e, (llm_client.QuotaReached, llm_client.CacheMiss, llm_client.LLMUnavailable)) or lan_thu == 2:
                    raise TuyenChet(f"{nhan}: {e}")
                sys.stderr.write(f"      ! {nhan}: {str(e)[:150]}; thử lại một lần\n")
        u = rec.get("usage") or {}
        with self.lock:
            self.chi_phi.append({"task": task, "nhan": nhan, "thu": thu, "cost_vnd": u.get("cost_vnd") or 0, "input_tokens": u.get("input_tokens") or 0,
                                 "output_tokens": u.get("output_tokens") or 0, "request_id": rec.get("request_id")})
        return rec["output"]

    def hoi_thu(self, task, system, user, nhan, so_thu=2, extra=None):
        """Thử tối đa so_thu lần với đầu ra hỏng; lần cuối vẫn hỏng thì ném OutputRejected."""
        for thu in range(1, so_thu + 1):
            try:
                return self.hoi(task, system, user, nhan, thu, extra)
            except llm_client.OutputRejected:
                if thu == so_thu:
                    raise


def danh_sach(out, khoa):
    """Đầu ra có thể là {khoa: [...]} hoặc thẳng [...]; -> list (rỗng nếu lạ)."""
    if isinstance(out, dict):
        out = out.get(khoa)
    return [x for x in out if isinstance(x, dict)] if isinstance(out, list) else []


# ---------------------------------------------------------------------------------------------------------------------
# T1 và quản khái niệm
# ---------------------------------------------------------------------------------------------------------------------

ID_RE = tr.ID_RE


def lam_sach_khai_niem(concepts, units, nhat_ky, nguon_tin):
    """Gộp theo id (giữ mục đầu), thêm vai cơ bản nếu thiếu, loại khái niệm trượt kiểm bản thân (lặp tới khi sạch). -> danh sách mới."""
    out, seen = [], set(("nld", "nsdld", "hop_dong"))  # ba vai cơ bản do máy cấp bản chuẩn: bỏ bản của model (tránh một bản hỏng kéo sập mọi khái niệm gõ trên nó)
    for c in concepts:
        cid = c.get("id") if isinstance(c, dict) else None
        if not isinstance(cid, str) or not ID_RE.match(cid) or cid in seen or cid in tr.MAY_CAP:
            if isinstance(cid, str) and cid not in seen:
                nhat_ky.setdefault("khai_niem_loai", []).append(f"{cid}: id không hợp lệ/trùng máy cấp ({nguon_tin})")
            continue
        seen.add(cid)
        out.append({"id": cid, "loai": c.get("loai"), "doi_so": c.get("doi_so") if isinstance(c.get("doi_so"), list) else [],
                    "nghia": c.get("nghia", ""), "trich": c.get("trich") if isinstance(c.get("trich"), list) else [],
                    "nguon": c.get("nguon") if isinstance(c.get("nguon"), list) else []})
    mau = {"nld": ("vai", ["nld"], "người lao động", "Người lao động"), "nsdld": ("vai", ["nsdld"], "người sử dụng lao động", "Người sử dụng lao động"),
           "hop_dong": ("doi_tuong", ["hop_dong", "nld", "nsdld"], "hợp đồng lao động giữa người lao động A và người sử dụng lao động C", "hợp đồng lao động")}
    for cid, (loai, ds, nghia, chu) in mau.items():
        uid = next((u for u, x in units.items() if x.get("text") and chu in x["text"] and tr.dieu_cua(u) in DIEU), None)
        if uid:
            out.append({"id": cid, "loai": loai, "doi_so": ds, "nghia": nghia, "trich": [chu], "nguon": [uid]})
    for _ in range(8):
        loi = tr.kiem_khai_niem(out, units)
        if not loi:
            break
        ids = {c["id"] for c in out}
        bo = {e.split(":")[0] for e in loi if e.split(":")[0] in ids}
        if not bo:
            break
        nhat_ky.setdefault("khai_niem_loai", []).extend(e for e in loi if e.split(":")[0] in bo)
        out = [c for c in out if c["id"] not in bo]
    return out


def t1(lo, lat, units, nhat_ky):
    L = [f"Chữ của 8 Điều (Điều {' '.join(DIEU)}) của {DOC}. Mỗi dòng: [mã đầy đủ] (đơn vị cha trong ngoặc) chữ. Tiêu đề từng Điều ở đầu Điều.", ""]
    byid = {u["unit_id"]: u for u in lat}
    cur = None
    for u in lat:
        d = tr.dieu_cua(u["unit_id"])
        if d != cur:
            cur = d
            L.append(f"== Điều {d}: {u['heading_dieu']}")
        if u["text"]:
            cha = u["parent"] if u["parent"] in byid and byid[u["parent"]]["text"] else None
            L.append(f"[{u['unit_id']}]" + (f" (cha: {cha})" if cha else "") + f" {u['text']}")
    user = "\n".join(L) + "\n\nLập concepts.json."
    out = lo.hoi_thu("typed_rules_concepts", SYS_KHAI_NIEM, user, "T1 khái niệm", so_thu=2)
    ds = danh_sach(out, "concepts")
    nhat_ky["t1_khai_niem_tho"] = len(ds)
    return lam_sach_khai_niem(ds, units, nhat_ky, "T1")


# ---------------------------------------------------------------------------------------------------------------------
# T2, T3
# ---------------------------------------------------------------------------------------------------------------------

def don_vi_co_chu(d, lat):
    return [u["unit_id"] for u in lat if tr.dieu_cua(u["unit_id"]) == d and u["text"]]


def goi_trich(lo, d, lat, byid, canh, concepts, pham_vi, nhan, task="typed_rules_extract", truoc=None, so_thu=2, extra=None):
    user = khoi_dieu(d, lat, byid, canh, pham_vi, truoc) + "\n\nBỘ KHÁI NIỆM:\n" + bang_khai_niem_chu(concepts)
    out = lo.hoi_thu(task, SYS_TRICH, user, nhan, so_thu=so_thu, extra=extra)
    if not isinstance(out, dict):
        raise llm_client.OutputRejected("đầu ra T2 không phải từ điển")
    return {"rules": danh_sach(out, "rules"), "kq": danh_sach(out, "khong_quy_tac"), "moi": danh_sach(out, "khai_niem_moi")}


def t2_dieu(lo, d, lat, byid, canh, concepts, nhat_ky):
    """Một Điều: một lời gọi; cụt/hỏng thì tách theo Khoản một lần (ghi nhật ký)."""
    pv = don_vi_co_chu(d, lat)
    try:
        return goi_trich(lo, d, lat, byid, canh, concepts, pv, f"T2 Điều {d}", so_thu=1)
    except llm_client.OutputRejected as e:
        nhat_ky.setdefault("cut_tach_khoan", []).append({"dieu": d, "loi": str(e)[:200]})
        sys.stderr.write(f"      ! Điều {d} cụt/hỏng ({str(e)[:100]}), tách theo Khoản\n")
    nhom = collections.OrderedDict()
    for u in pv:
        p = u.split(".")
        nhom.setdefault(".".join(p[:3]) if len(p) >= 3 else u, []).append(u)
    gop = {"rules": [], "kq": [], "moi": []}
    for k, us in nhom.items():
        try:
            r = goi_trich(lo, d, lat, byid, canh, concepts, us, f"T2 Điều {d} {ma_ngan(k)}", extra={"khoan": k}, so_thu=2)
        except llm_client.OutputRejected as e:  # Khoản vẫn hỏng: bỏ trống, cổng G4 báo các đơn vị thiếu và vòng sửa hỏi lại đúng các đơn vị đó
            nhat_ky.setdefault("cut_khoan", []).append({"khoan": k, "loi": str(e)[:200]})
            continue
        for x in gop:
            gop[x] += r[x]
    return gop


def hop_nhat(ket_qua, concepts, units, nhat_ky, khoi_tao=None):
    """Gộp đầu ra T2 của các Điều: rules, khong_quy_tac (theo đơn vị), khái niệm mới (theo id). -> (concepts, rules, kq)."""
    rules, kq, moi = [], {}, []
    for r in ket_qua:
        rules += r["rules"]
        for x in r["kq"]:
            kq[x.get("don_vi") or x.get("id")] = x.get("ly_do", "")
        moi += r["moi"]
    cs = lam_sach_khai_niem(concepts + moi, units, nhat_ky, "T2 khai_niem_moi")
    nhat_ky["khai_niem_moi_them"] = len(cs) - len(concepts)
    return cs, rules, kq


def chay_cong(concepts, rules, kq, units, canh):
    return tr.chay_cong(concepts, rules, kq, units, [(s, o) for s, o, _ in canh], DIEU)


def sua(lo, lat, byid, canh, units, concepts, rules, kq, ket, vong, nhat_ky):
    """Một vòng sửa: mỗi Điều có đơn vị trượt hỏi lại, kèm NGUYÊN VĂN lỗi cổng. -> (concepts, rules, kq, số Điều hỏi)."""
    hong = collections.defaultdict(list)
    for e in ket["errors"]:
        if e["don_vi"] in byid:
            hong[tr.dieu_cua(e["don_vi"])].append(e)
    ds = sorted(hong)
    if not ds:
        return concepts, rules, kq, 0
    jobs = {}
    for d in ds:
        us = sorted({e["don_vi"] for e in hong[d]}, key=lambda x: list(byid).index(x))
        cu = [r for r in rules if r.get("nguon") in us]
        cu_kq = {u: kq[u] for u in us if u in kq}
        loi = "\n".join(f"{e['cong']} {e['don_vi']}: {e['loi']}" for e in hong[d])
        truoc = ("LẦN TRƯỚC bạn đã viết cho các đơn vị trượt cổng máy:\n" + json.dumps({"rules": cu, "khong_quy_tac": cu_kq}, ensure_ascii=False)
                 + "\n\nCổng máy báo các lỗi sau (nguyên văn):\n" + loi
                 + "\n\nHãy viết lại ĐÚNG và ĐẦY ĐỦ luật lệ (và khong_quy_tac nếu hợp) cho các đơn vị trong phạm vi yêu cầu để hết các lỗi trên, giữ nguyên nghĩa chữ luật. "
                 "Không đụng tới đơn vị ngoài phạm vi.")
        jobs[d] = (us, truoc)
    with ThreadPoolExecutor(THREADS) as ex:
        fut = {d: ex.submit(goi_trich, lo, d, lat, byid, canh, concepts, us, f"sửa v{vong} Điều {d}", "typed_rules_extract", truoc, 2, {"vong_sua": vong, "dieu": d})
               for d, (us, truoc) in jobs.items()}
        res = {}
        for d, f in fut.items():
            try:
                res[d] = f.result()
            except llm_client.OutputRejected as e:
                nhat_ky.setdefault("sua_hong", []).append({"dieu": d, "vong": vong, "loi": str(e)[:200]})
    for d, r in res.items():
        us = set(jobs[d][0])
        rules = [x for x in rules if x.get("nguon") not in us] + [x for x in r["rules"] if x.get("nguon") in us]
        for u in us:
            kq.pop(u, None)
        for x in r["kq"]:
            if (x.get("don_vi") or x.get("id")) in us:
                kq[x.get("don_vi") or x.get("id")] = x.get("ly_do", "")
        concepts = lam_sach_khai_niem(concepts + r["moi"], units, nhat_ky, f"sửa v{vong}")
    return concepts, rules, kq, len(jobs)


# ---------------------------------------------------------------------------------------------------------------------
# T6
# ---------------------------------------------------------------------------------------------------------------------

def loi_dich(e, concepts, cau):
    """Cổng dữ kiện: phi và su_kien dùng vị từ có trong concepts, đúng số đối số; trich là chuỗi con nguyên văn của câu hỏi. -> [lỗi chữ]."""
    loi = []
    phi = e.get("phi")
    if phi is not None:
        if not isinstance(phi, str):
            return ["phi phải là chuỗi hoặc null"]
        try:
            l = tr.phan_tich(phi)
            if l.loai != "atom" or l.naf:
                loi.append(f"phi phải là nguyên tử: {phi!r}")
            else:
                sub = []
                tr.kiem_nguyen_tu(l.term, tr.bang_khai_niem(concepts), sub, cho_phep_bien=False)
                loi += [f"phi: {m}" for m in sub]
        except tr.LoiCuPhap as x:
            loi.append(f"phi sai cú pháp: {x}")
    if not isinstance(e.get("su_kien"), list) or not all(isinstance(x, str) for x in e.get("su_kien", [])):
        return loi + ["su_kien phải là danh sách chuỗi"]
    _, l2 = tr.kiem_du_kien(e, concepts)
    loi += l2
    t = e.get("trich") or {}
    if not isinstance(t, dict):
        loi.append("trich phải là từ điển")
    else:
        for k, v in t.items():
            if not isinstance(v, str) or not v.strip() or chuan_nfc(v) not in chuan_nfc(cau):
                loi.append(f"trich của {k!r} không phải chuỗi con nguyên văn của câu hỏi: {str(v)[:60]!r}")
    return loi


def t6(lo, concepts, luat_tot, cau, nhat_ky):
    dau = sorted({r["dau"] for r in luat_tot})
    nen = ("BỘ KHÁI NIỆM:\n" + bang_khai_niem_chu(concepts) + "\n\nĐẦU CÁC LUẬT LỆ ĐANG CÓ trong KB (kết luận mà KB suy ra được; phi nên nằm trong dạng này, thay biến bằng hằng):\n"
           + "\n".join(f"- {x}" for x in dau))
    ids = list(cau)
    batches = [ids[i:i + LO_CAU] for i in range(0, len(ids), LO_CAU)]

    def mot_lo(i, b, truoc=None, vong=0):
        user = nen + "\n\nCÂU HỎI (id: chữ câu hỏi; ngày hỏi 2024-06-01 cho mọi câu):\n" + "\n".join(f"{x}: {cau[x]}" for x in b)
        if truoc:
            user += "\n\n" + truoc
        out = lo.hoi_thu("typed_rules_answer", SYS_HOI, user, f"T6 lô {i + 1}" + (f" sửa{vong}" if vong else ""), so_thu=2, extra={"lo": i + 1, "vong_sua": vong, "ids": b})
        return {x["id"]: x for x in danh_sach(out, "facts") if isinstance(x.get("id"), str)}

    with ThreadPoolExecutor(THREADS) as ex:
        res = list(ex.map(lambda ib: mot_lo(*ib), enumerate(batches)))
    facts = {}
    for r in res:
        facts.update(r)
    loi = {x: (loi_dich(facts[x], concepts, cau[x]) if x in facts else ["thiếu câu trong đầu ra"]) for x in ids}
    hong = [x for x in ids if loi[x]]
    nhat_ky["t6_hong_truoc_sua"] = {x: loi[x] for x in hong}
    if hong:
        bs = [hong[i:i + LO_CAU] for i in range(0, len(hong), LO_CAU)]
        def sua_lo(ib):
            i, b = ib
            truoc = "LẦN TRƯỚC các câu sau trượt cổng dữ kiện của máy (nguyên văn):\n" + "\n".join(f"{x}: " + "; ".join(loi[x]) + f"\n   bạn đã viết: {json.dumps(facts.get(x), ensure_ascii=False)}" for x in b) \
                + "\nHãy dịch lại ĐÚNG các câu này (chỉ các câu trong danh sách CÂU HỎI trên) và sửa mọi lỗi."
            return mot_lo(i, b, truoc, vong=1)
        with ThreadPoolExecutor(THREADS) as ex:
            for r in ex.map(sua_lo, enumerate(bs)):
                for x, e in r.items():
                    if x in hong:
                        facts[x] = e
        loi = {x: (loi_dich(facts[x], concepts, cau[x]) if x in facts else ["thiếu câu trong đầu ra"]) for x in ids}
    nhat_ky["t6_hong_sau_sua"] = {x: loi[x] for x in ids if loi[x]}
    out = []
    for x in ids:
        e = facts.get(x) or {}
        out.append({"id": x, "phi": e.get("phi"), "su_kien": e.get("su_kien") if isinstance(e.get("su_kien"), list) else [],
                    "trich": e.get("trich") if isinstance(e.get("trich"), dict) else {}})
    return out


# ---------------------------------------------------------------------------------------------------------------------
# Một lần chạy
# ---------------------------------------------------------------------------------------------------------------------

def tien_trinh(msg):
    sys.stderr.write(f"[typed_rules_build] {msg}\n")
    sys.stderr.flush()


def ghi_json(p, x):
    p.write_text(json.dumps(x, ensure_ascii=False, indent=1) + "\n", encoding="utf-8", newline="\n")


def chay_lan(client, lan):
    lo = Lo(client, lan)
    thu_muc = OUT / f"llm_lan{lan}"
    thu_muc.mkdir(parents=True, exist_ok=True)
    BAO_CAO.mkdir(parents=True, exist_ok=True)
    lat, byid = nap_lat()
    units = tr.nap_don_vi(DOC)
    canh = nap_canh()
    nk = {"lan": lan, "model": MODEL, "prompt_version": PROMPT_VERSION}
    tien_trinh(f"lần {lan}: T1")
    concepts = t1(lo, lat, units, nk)
    tien_trinh(f"lần {lan}: {len(concepts)} khái niệm; T2")
    with ThreadPoolExecutor(THREADS) as ex:
        ket = list(ex.map(lambda d: t2_dieu(lo, d, lat, byid, canh, concepts, nk), DIEU))
    concepts, rules, kq = hop_nhat(ket, concepts, units, nk)
    ghi_json(thu_muc / "rules_truoc_sua.json", rules)
    kqc = chay_cong(concepts, rules, kq, units, canh)
    nk["truoc_sua"] = {"loi_cong": len(kqc["errors"]), "don_vi_co_lap": len(kqc["co_lap"]), "dem_cong": dict(collections.Counter(e["cong"] for e in kqc["errors"]))}
    luot_sua = 0
    for vong in range(1, VONG_SUA + 1):
        if not kqc["errors"]:
            break
        tien_trinh(f"lần {lan}: sửa vòng {vong} ({len(kqc['errors'])} lỗi)")
        concepts, rules, kq, n = sua(lo, lat, byid, canh, units, concepts, rules, kq, kqc, vong, nk)
        luot_sua += n
        kqc = chay_cong(concepts, rules, kq, units, canh)
        nk[f"sau_sua_vong{vong}"] = {"loi_cong": len(kqc["errors"]), "don_vi_co_lap": len(kqc["co_lap"]), "dem_cong": dict(collections.Counter(e["cong"] for e in kqc["errors"]))}
    nk["luot_sua"] = luot_sua
    ghi_json(thu_muc / "concepts.json", concepts)
    ghi_json(thu_muc / "rules.json", rules)
    ghi_json(thu_muc / "khong_quy_tac.json", [{"don_vi": k, "ly_do": v} for k, v in kq.items()])
    # số đơn vị qua/trượt từng cổng (đơn vị có chữ trong lát)
    co_chu = [u for u in byid if byid[u]["text"]]
    nk["so_khai_niem"], nk["so_luat_le"], nk["so_don_vi_co_chu"] = len(concepts), len(rules), len(co_chu)
    nk["luat_vao_chuong_trinh"] = len(kqc["luat_tot"])
    nk["don_vi_truot_theo_cong"] = {g: sorted({e["don_vi"] for e in kqc["errors"] if e["cong"] == g}) for g in ("G1", "G2", "G3", "G4", "G5", "G6")}
    tien_trinh(f"lần {lan}: T6")
    qs = {q["id"]: q["cau_hoi"] for q in json.load(open(tr.CAU_HOI_MAC_DINH, encoding="utf-8"))["cau_hoi"] if q["id"] in CAU_HOI}  # chỉ trường cau_hoi
    facts = t6(lo, concepts, kqc["luat_tot"], {x: qs[x] for x in CAU_HOI}, nk)
    ghi_json(thu_muc / "facts.json", facts)
    for lenh, ten in (("kiem", "kiem"), ("hoi", "hoi")):
        cmd = [sys.executable, "-I", str(ROOT / "src" / "typed_rules.py"), lenh, str(thu_muc)] + ([str(thu_muc / "facts.json")] if lenh == "hoi" else []) \
            + ["--ghi", str(BAO_CAO / f"typed_rules_{ten}_llm_lan{lan}.txt")]
        p = subprocess.run(cmd, capture_output=True, text=True, encoding="utf-8", cwd=ROOT)
        nk[f"{lenh}_ma_thoat"] = p.returncode
        if p.returncode not in (0, 1):
            nk[f"{lenh}_stderr"] = p.stderr[-500:]
    tong = {"cost_vnd": sum(c["cost_vnd"] for c in lo.chi_phi), "input_tokens": sum(c["input_tokens"] for c in lo.chi_phi),
            "output_tokens": sum(c["output_tokens"] for c in lo.chi_phi), "so_loi_goi": len(lo.chi_phi)}
    nk["so_lan_cut"] = len(lo.cut)
    nk["cut"] = lo.cut
    ghi_json(thu_muc / "chi_phi.json", {"tong": tong, "luot": lo.chi_phi})
    ghi_json(thu_muc / "nhat_ky.json", nk)
    tien_trinh(f"lần {lan}: xong; {tong}")
    return tong


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--lan", type=int, nargs="+", default=[1, 2, 3])
    ap.add_argument("--chi-doc-cache", action="store_true")
    a = ap.parse_args()
    cfg = llm_client.load_config()
    cfg["api.model"] = MODEL
    client = llm_client.Client(mode="replay" if a.chi_doc_cache else "live", config=cfg, log=llm_client.stderr_log)
    sys.stdout.reconfigure(encoding="utf-8")
    for lan in a.lan:
        try:
            print(f"lần {lan}:", json.dumps(chay_lan(client, lan), ensure_ascii=False))
        except TuyenChet as e:
            print(f"DỪNG lần {lan}: tuyến lỗi hoặc thiếu cache: {e}")
            sys.exit(2)


if __name__ == "__main__":
    main()
