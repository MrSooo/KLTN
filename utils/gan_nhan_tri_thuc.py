"""Công cụ gắn nhãn loại tri thức cho bộ câu hỏi dev (chẩn đoán 06/12; nhãn được bộ chấm đọc ở khối (10) của question_answering_score.py).

CHỈ CHỦ ĐỀ TÀI CHẠY trên gold thật, ở NGOÀI repo (AGENT_RULES 8.1: agent không đọc gold, không chạy công cụ này trên gold thật). Công cụ chạy cục bộ
(127.0.0.1), chỉ thư viện chuẩn, không mạng. KHÔNG đọc đầu ra của hệ thống (pred), để chủ đề tài gắn nhãn khi chưa biết hệ thống đúng hay sai.
Chỉ mở các câu thuộc phần dev của file chia; không có đường nào mở phần test.

Dùng (ba file lấy theo TÊN trong thư mục --thu-muc, mặc định $KLTN_HELDOUT_DIR; tìm trong thư mục đó rồi một cấp thư mục con):
  eval_input.jsonl, dap_an.jsonl, chia_dev_test.json  (muốn tên hay đường dẫn khác thì truyền --dau-vao / --dap-an / --chia)
  gắn nhãn:   python -X utf8 -I utils/gan_nhan_tri_thuc.py gan [--thu-muc <thư mục>] [--lan 2] [--cong 8765]
              rồi mở http://127.0.0.1:8765 . Phím 1-8 gắn nhãn và sang câu sau, 0 xoá nhãn, Backspace hoặc ← quay lại, → bỏ qua; mỗi lần bấm tự lưu.
  --lan 2:    gắn lại khoảng 30 câu cách đều, KHÔNG hiện nhãn lần 1 (đo độ tin cậy của chính bạn); lưu ở file riêng.
  xuất:       python -X utf8 -I utils/gan_nhan_tri_thuc.py xuat [--thu-muc <thư mục>] [--ghi-de]
              ghi dap_an_co_nhan.jsonl (thêm khoá loai_tri_thuc vào các câu đã gắn), in số tổng hợp và độ trùng lần 1 so với lần 2.
File nhãn nằm cạnh file đáp án: nhan_loai_tri_thuc.jsonl (lần 1), nhan_loai_tri_thuc_lan2.jsonl (lần 2); mỗi dòng {mid, nhan}, không chứa chữ của gold."""
import argparse
import collections
import json
import sys
import threading
import urllib.parse
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "src"))  # -I không tự thêm thư mục script
sys.path.insert(0, str(ROOT / "utils"))
import question_answering_score as sc  # noqa: E402

NHAN = [  # thứ tự = phím 1..8 (thứ tự ưu tiên khi câu thuộc nhiều loại nằm ở UU_TIEN, không phải ở đây)
    ("quy_tac", "Quy tắc", "được / phải / cấm theo điều kiện, có thể có ngoại lệ, gọn trong một chỗ"),
    ("dinh_nghia", "Định nghĩa", "'X là gì', 'ai thuộc diện Y'"),
    ("danh_sach", "Danh sách", "một danh mục đóng, liệt kê các trường hợp / loại"),
    ("so_tinh", "Số, tính", "con số, thời hạn, ngưỡng, phép tính"),
    ("thu_tuc", "Thủ tục", "quy trình, hồ sơ, thẩm quyền, trách nhiệm cơ quan"),
    ("hieu_luc", "Hiệu lực", "phụ thuộc văn bản sửa / thay / bãi bỏ, ngày áp dụng"),
    ("luat_khong_noi", "Luật không nói", "căn cứ gold rỗng, luật im lặng"),
    ("khac", "Khác", "không loại nào ở trên hợp"),
]
KEYS = [k for k, _, _ in NHAN]
UU_TIEN = "luat_khong_noi > hieu_luc > so_tinh > danh_sach > dinh_nghia > thu_tuc > quy_tac > khac"
TEXT_MAX = 2500
LAN2_SO_CAU = 30


def files(dap_an, lan):
    d = Path(dap_an).resolve().parent
    return d / ("nhan_loai_tri_thuc.jsonl" if lan == 1 else "nhan_loai_tri_thuc_lan2.jsonl")


def read_labels(path):
    """{mid: nhan}; dòng sau thắng; dòng nhan=null là xoá."""
    out = {}
    p = Path(path)
    if not p.is_file():
        return out
    for line in p.read_text(encoding="utf-8").splitlines():
        if not line.strip():
            continue
        try:
            r = json.loads(line)
        except ValueError:
            continue
        if isinstance(r, dict) and isinstance(r.get("mid"), str):
            if r.get("nhan") in KEYS:
                out[r["mid"]] = r["nhan"]
            elif r.get("nhan") is None:
                out.pop(r["mid"], None)
    return out


def append_label(path, mid, nhan):
    if nhan is not None and nhan not in KEYS:
        raise ValueError("nhãn không hợp lệ")
    with Path(path).open("a", encoding="utf-8", newline="\n") as f:
        f.write(json.dumps({"mid": mid, "nhan": nhan}, ensure_ascii=False) + "\n")
        f.flush()


TEN_MAC_DINH = {"dau_vao": "eval_input.jsonl", "dap_an": "dap_an.jsonl", "chia": "chia_dev_test.json"}


def find_file(base, name):
    """Tìm `name` trong base rồi trong các thư mục con trực tiếp; ném ValueError (kèm danh sách ứng viên) nếu không có hoặc có nhiều hơn một."""
    base = Path(base)
    cand = [base / name] if (base / name).is_file() else sorted(p / name for p in base.iterdir() if p.is_dir() and (p / name).is_file())
    if len(cand) != 1:
        raise ValueError(f"{name}: " + ("không thấy" if not cand else "có nhiều bản, hãy truyền đường dẫn cụ thể: " + "; ".join(str(c) for c in cand)) + f" (tìm trong {base})")
    return cand[0]


def resolve_paths(a, cac=("dau_vao", "dap_an", "chia")):
    """Trả {khoá: đường dẫn} cho các file cần; khoá nào không truyền thì tìm theo tên mặc định trong --thu-muc hoặc $KLTN_HELDOUT_DIR."""
    import os
    base = getattr(a, "thu_muc", None) or os.environ.get("KLTN_HELDOUT_DIR")
    out = {}
    for k in cac:
        v = getattr(a, k, None)
        if v:
            out[k] = Path(v)
        elif not base:
            raise ValueError(f"không biết tìm {TEN_MAC_DINH[k]} ở đâu: truyền --thu-muc hoặc đặt KLTN_HELDOUT_DIR, hoặc truyền --{k.replace('_', '-')}")
        else:
            out[k] = find_file(base, TEN_MAC_DINH[k])
    return out


def dev_mids(chia_path):
    return list(json.loads(Path(chia_path).read_text(encoding="utf-8"))["dev"])


def load_items(dau_vao, dap_an, chia, bo_nhan="bld2019"):
    """Danh sách câu dev theo thứ tự file đáp án: {mid, tinh_huong, menh_de, ngay_hoi, nhan_gold, can_cu}. Ném ValueError nếu sai lược đồ."""
    gold = sc.prepare_gold(sc.read_jsonl(dap_an), bo_nhan)
    inp = {r.get("mid"): r for r in sc.read_jsonl(dau_vao)}
    keep = set(dev_mids(chia))
    items = []
    for mid, g in gold.items():
        if mid not in keep:
            continue
        r = inp.get(mid) or {}
        items.append({"mid": mid, "tinh_huong": str(r.get("tinh_huong", "(thiếu trong eval_input)")), "menh_de": str(r.get("menh_de", "")),
                      "ngay_hoi": str(r.get("ngay_hoi") or ""), "nhan_gold": g["_nhan"], "can_cu": list(g["_cc"])})
    return items


def lan2_indices(n):
    """Khoảng LAN2_SO_CAU chỉ số cách đều, tất định."""
    if n <= LAN2_SO_CAU:
        return list(range(n))
    return [int(i * n / LAN2_SO_CAU) for i in range(LAN2_SO_CAU)]


class UnitText:
    """Chữ của đơn vị căn cứ (Điều kèm các đơn vị con) lấy từ kho đã parse; không có thì chỉ trả mã."""

    def __init__(self):
        self.cache = {}

    def units(self, doc_id):
        if doc_id not in self.cache:
            try:
                import parse
                self.cache[doc_id] = parse.load_units(doc_id)
            except Exception:  # noqa: BLE001  (thiếu data/processed: vẫn chạy, chỉ không có chữ)
                self.cache[doc_id] = {}
        return self.cache[doc_id]

    def text(self, uid):
        us = self.units(uid.split(".")[0])
        parts = [u for k, u in us.items() if k == uid or k.startswith(uid + ".")]
        txt = "\n".join(f"{u.get('number', '')} {u.get('heading', '')} {u.get('text', '')}".strip() for u in parts)
        return txt[:TEXT_MAX] + (" ..." if len(txt) > TEXT_MAX else "")


PAGE = """<!doctype html><html lang="vi"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>Gắn nhãn loại tri thức</title><style>
:root{--bg:#fff;--fg:#1c1c1e;--mut:#6b6f76;--bd:#d6d8dc;--ac:#1f6feb;--ok:#1a7f37}
@media(prefers-color-scheme:dark){:root{--bg:#16181c;--fg:#e8e9eb;--mut:#9aa0a8;--bd:#34383f;--ac:#58a6ff;--ok:#56d364}}
body{margin:0;background:var(--bg);color:var(--fg);font:16px/1.55 system-ui,sans-serif}
main{max-width:860px;margin:0 auto;padding:16px}
.bar{height:6px;background:var(--bd);border-radius:3px;overflow:hidden}.bar i{display:block;height:100%;background:var(--ac)}
.top{display:flex;justify-content:space-between;color:var(--mut);font-size:14px;margin:8px 0}
.box{border:1px solid var(--bd);border-radius:8px;padding:12px 14px;margin:10px 0}
.box h3{margin:0 0 6px;font-size:13px;color:var(--mut);font-weight:600;text-transform:uppercase;letter-spacing:.04em}
pre{white-space:pre-wrap;margin:0;font:inherit}
.btns{display:grid;grid-template-columns:repeat(auto-fill,minmax(190px,1fr));gap:8px}
button{font:inherit;text-align:left;border:1px solid var(--bd);background:var(--bg);color:var(--fg);border-radius:8px;padding:8px 10px;cursor:pointer}
button b{display:inline-block;min-width:1.4em;color:var(--ac)}button small{display:block;color:var(--mut);font-size:12px}
button.on{border-color:var(--ok);outline:2px solid var(--ok)}
.nav{display:flex;gap:8px;margin-top:10px}.nav button{text-align:center}
details{margin:4px 0}summary{cursor:pointer;color:var(--ac)}.hint{color:var(--mut);font-size:13px}
</style></head><body><main>
<div class="bar"><i id="pg" style="width:0"></i></div>
<div class="top"><span id="pos"></span><span id="mode"></span></div>
<div class="box"><h3>Câu hỏi</h3><pre id="q"></pre><div class="hint" id="ngay"></div></div>
<div class="box"><h3>Đáp án gold</h3><div id="gold"></div></div>
<div class="box"><h3>Căn cứ gold (bấm để xem chữ luật)</h3><div id="cc"></div></div>
<div class="btns" id="btns"></div>
<div class="nav"><button id="back">← Quay lại (Backspace)</button><button id="skip">Bỏ qua →</button><button id="clear">Xoá nhãn câu này (0)</button></div>
<p class="hint" id="rule"></p>
<p class="hint" id="msg"></p>
</main><script>
var NHAN=__NHAN__, LAN=__LAN__, UU="__UU__", cur=0, N=0, item=null;
function $(i){return document.getElementById(i)}
function api(u,o){return fetch(u,o).then(function(r){return r.json()})}
function show(i){api('/api/item?i='+i).then(function(d){
  if(d.xong){$('q').textContent='Hết danh sách. Chạy lệnh xuat để gộp nhãn.';$('btns').innerHTML='';return}
  item=d;cur=d.i;N=d.n;$('pos').textContent='Câu '+(d.i+1)+'/'+d.n+'  ·  đã gắn '+d.da_gan+'/'+d.n;
  $('pg').style.width=(100*d.da_gan/d.n)+'%';$('mode').textContent=LAN==2?'Lần 2 (không hiện nhãn cũ)':'Lần 1';
  $('q').textContent=d.tinh_huong+(d.menh_de?'\\n\\n'+d.menh_de:'');$('ngay').textContent=d.ngay_hoi?('Ngày hỏi: '+d.ngay_hoi):'';
  $('gold').textContent=d.nhan_gold;var cc=$('cc');cc.innerHTML='';
  if(!d.can_cu.length){cc.textContent='(căn cứ rỗng)'}
  d.can_cu.forEach(function(c){var de=document.createElement('details'),su=document.createElement('summary'),p=document.createElement('pre');
    su.textContent=c.id;p.textContent=c.text||'(không có chữ trong kho đã parse)';de.appendChild(su);de.appendChild(p);cc.appendChild(de)});
  var b=$('btns');b.innerHTML='';NHAN.forEach(function(n,k){var x=document.createElement('button');
    x.innerHTML='<b>'+(k+1)+'</b>'+n[1]+'<small>'+n[2]+'</small>';x.onclick=function(){set(n[0])};if(d.nhan===n[0])x.className='on';b.appendChild(x)});
  $('rule').textContent='Câu thuộc nhiều loại: chọn loại đứng trước trong '+UU;$('msg').textContent='';
})}
function set(k){api('/api/nhan',{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify({mid:item.mid,nhan:k})}).then(function(r){
  if(r.loi){$('msg').textContent=r.loi;return}show(cur+1)})}
function clr(){api('/api/nhan',{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify({mid:item.mid,nhan:null})}).then(function(){show(cur)})}
$('back').onclick=function(){show(Math.max(0,cur-1))};$('skip').onclick=function(){show(cur+1)};$('clear').onclick=clr;
document.addEventListener('keydown',function(e){if(e.key>='1'&&e.key<='8'&&item){set(NHAN[+e.key-1][0])}
  else if(e.key==='0'){clr()}else if(e.key==='Backspace'||e.key==='ArrowLeft'){e.preventDefault();show(Math.max(0,cur-1))}else if(e.key==='ArrowRight'){show(cur+1)}});
api('/api/vi_tri').then(function(r){show(r.i)});
</script></body></html>"""


class App:
    def __init__(self, items, label_path, lan, units=None):
        self.items = items
        self.idx = lan2_indices(len(items)) if lan == 2 else list(range(len(items)))
        self.label_path = Path(label_path)
        self.lan = lan
        self.units = units or UnitText()
        self.lock = threading.Lock()
        self.labels = read_labels(self.label_path)

    def n(self):
        return len(self.idx)

    def first_open(self):
        for pos, k in enumerate(self.idx):
            if self.items[k]["mid"] not in self.labels:
                return pos
        return 0

    def item(self, pos):
        if pos >= self.n():
            return {"xong": True}
        it = self.items[self.idx[pos]]
        mid = it["mid"]
        return {"i": pos, "n": self.n(), "mid": mid, "tinh_huong": it["tinh_huong"], "menh_de": it["menh_de"], "ngay_hoi": it["ngay_hoi"],
                "nhan_gold": it["nhan_gold"], "can_cu": [{"id": u, "text": self.units.text(u)} for u in it["can_cu"]],
                "nhan": self.labels.get(mid),
                "da_gan": sum(self.items[k]["mid"] in self.labels for k in self.idx)}

    def set_label(self, mid, nhan):
        if mid not in {self.items[k]["mid"] for k in self.idx}:
            return {"loi": "câu không thuộc danh sách"}
        if nhan is not None and nhan not in KEYS:
            return {"loi": "nhãn không hợp lệ"}
        with self.lock:
            append_label(self.label_path, mid, nhan)
            if nhan is None:
                self.labels.pop(mid, None)
            else:
                self.labels[mid] = nhan
        return {"ok": True}


def make_handler(app):
    html = PAGE.replace("__NHAN__", json.dumps(NHAN, ensure_ascii=False)).replace("__LAN__", str(app.lan)).replace("__UU__", UU_TIEN)

    class H(BaseHTTPRequestHandler):
        def log_message(self, *a):  # không ghi log truy cập
            pass

        def send(self, code, body, ctype):
            b = body.encode("utf-8")
            self.send_response(code)
            self.send_header("Content-Type", ctype + "; charset=utf-8")
            self.send_header("Content-Length", str(len(b)))
            self.send_header("Cache-Control", "no-store")
            self.end_headers()
            self.wfile.write(b)

        def jsend(self, obj, code=200):
            self.send(code, json.dumps(obj, ensure_ascii=False), "application/json")

        def do_GET(self):
            u = urllib.parse.urlparse(self.path)
            if u.path == "/":
                return self.send(200, html, "text/html")
            if u.path == "/api/vi_tri":
                return self.jsend({"i": app.first_open()})
            if u.path == "/api/item":
                try:
                    i = int(urllib.parse.parse_qs(u.query).get("i", ["0"])[0])
                except ValueError:
                    return self.jsend({"loi": "i"}, 400)
                return self.jsend(app.item(max(0, i)))
            self.jsend({"loi": "không có"}, 404)

        def do_POST(self):
            if urllib.parse.urlparse(self.path).path != "/api/nhan":
                return self.jsend({"loi": "không có"}, 404)
            try:
                n = int(self.headers.get("Content-Length", "0"))
                r = json.loads(self.rfile.read(n).decode("utf-8"))
                mid, nhan = r["mid"], r.get("nhan")
            except (ValueError, KeyError, TypeError):
                return self.jsend({"loi": "yêu cầu sai"}, 400)
            return self.jsend(app.set_label(mid, nhan))

    return H


def build_app(a, lan):
    items = load_items(a.dau_vao, a.dap_an, a.chia, a.bo_nhan)
    return App(items, files(a.dap_an, lan), lan)


def cmd_gan(a):
    try:
        P = resolve_paths(a)
    except (ValueError, OSError) as e:
        print("từ chối:", e)
        return 2
    if any(sc.in_repo(p) for p in P.values()):
        print("từ chối: file nằm trong gốc repo (AGENT_RULES 8.1); đặt ngoài repo")
        return 2
    print("dùng:", "; ".join(f"{k}={v}" for k, v in P.items()))
    a.dau_vao, a.dap_an, a.chia = (str(P[k]) for k in ("dau_vao", "dap_an", "chia"))
    try:
        app = build_app(a, a.lan)
    except (ValueError, KeyError, OSError):
        print("từ chối: file đáp án / chia sai lược đồ hoặc không đọc được (không in dòng sai)")
        return 2
    if not app.items:
        print("từ chối: không có câu dev nào")
        return 2
    srv = ThreadingHTTPServer(("127.0.0.1", a.cong), make_handler(app))
    print(f"{app.n()} câu (lần {a.lan}); nhãn lưu ở {app.label_path}")
    print(f"mở http://127.0.0.1:{srv.server_address[1]}  (Ctrl+C để dừng; mỗi lần bấm đã tự lưu)")
    try:
        srv.serve_forever()
    except KeyboardInterrupt:
        pass
    return 0


def cmd_xuat(a):
    try:
        P = resolve_paths(a, ("dap_an", "chia"))
    except (ValueError, OSError) as e:
        print("từ chối:", e)
        return 2
    if any(sc.in_repo(p) for p in P.values()):
        print("từ chối: file nằm trong gốc repo (AGENT_RULES 8.1)")
        return 2
    print("dùng:", "; ".join(f"{k}={v}" for k, v in P.items()))
    a.dap_an, a.chia = str(P["dap_an"]), str(P["chia"])
    rows = sc.read_jsonl(a.dap_an)
    keep = set(dev_mids(a.chia))
    l1 = read_labels(files(a.dap_an, 1))
    l2 = read_labels(files(a.dap_an, 2))
    dev = [r["mid"] for r in rows if r.get("mid") in keep]
    chua = [m for m in dev if m not in l1]
    out_path = Path(a.dap_an).with_name(Path(a.dap_an).stem + "_co_nhan.jsonl")
    if out_path.exists() and not a.ghi_de:
        print(f"từ chối: {out_path.name} đã có; thêm --ghi-de nếu muốn ghi đè")
        return 2
    with out_path.open("w", encoding="utf-8", newline="\n") as f:
        for r in rows:
            if r.get("mid") in l1:
                r = {**r, "loai_tri_thuc": l1[r["mid"]]}
            f.write(json.dumps(r, ensure_ascii=False) + "\n")
    print(f"đã gắn {len(dev) - len(chua)}/{len(dev)} câu dev; còn thiếu {len(chua)}; ghi {out_path.name}")
    cnt = collections.Counter(l1[m] for m in dev if m in l1)
    print(f"số giá trị khác nhau: {len(cnt)} (bộ chấm chỉ nhận tối đa 8; quá thì gộp hết thành 'khac')")
    for k in KEYS:
        print(f"    {k}: {cnt.get(k, 0)}")
    if l2:
        both = [m for m in l2 if m in l1]
        same = sum(l1[m] == l2[m] for m in both)
        print(f"độ trùng lần 1 và lần 2: {same}/{len(both)}" + (f" = {100.0 * same / len(both):.0f}%" if both else "") + "  (dưới 80% thì định nghĩa nhãn chưa đủ rõ)")
        diff = collections.Counter((l1[m], l2[m]) for m in both if l1[m] != l2[m])
        for (x, y), c in sorted(diff.items(), key=lambda kv: -kv[1]):
            print(f"    lần 1 {x} -> lần 2 {y}: {c}")
    else:
        print("chưa có lần 2: chạy `gan --lan 2` sau ít nhất một ngày")
    return 0


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    sub = ap.add_subparsers(dest="cmd", required=True)
    g = sub.add_parser("gan")
    g.add_argument("--thu-muc")
    g.add_argument("--dau-vao")
    g.add_argument("--dap-an")
    g.add_argument("--chia")
    g.add_argument("--bo-nhan", choices=sorted(sc.BO_KHOA), default="bld2019")
    g.add_argument("--lan", type=int, choices=[1, 2], default=1)
    g.add_argument("--cong", type=int, default=8765)
    x = sub.add_parser("xuat")
    x.add_argument("--thu-muc")
    x.add_argument("--dap-an")
    x.add_argument("--chia")
    x.add_argument("--ghi-de", action="store_true")
    a = ap.parse_args(argv)
    return cmd_gan(a) if a.cmd == "gan" else cmd_xuat(a)


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    sys.exit(main())
