"""Xuất bộ câu hỏi dev kèm đáp án, nhãn loại tri thức và kết quả hệ thống thành MỘT trang HTML dễ đọc, để chủ đề tài tự kiểm (chẩn đoán 06/12).

CHỈ CHỦ ĐỀ TÀI CHẠY trên gold thật, ở NGOÀI repo (AGENT_RULES 8.1). Chỉ dòng dev của file chia. Không mạng, không LLM, chỉ thư viện chuẩn.
Mỗi câu có một câu "Vì sao" bằng tiếng Việt do MÁY suy ra từ trace (không phải nhận định của LLM), cùng: hệ thống hiểu câu hỏi thành gì (dich_nguoc trong trace),
hệ thống trả lời và dẫn căn cứ nào, đáp án và căn cứ gold (kèm chữ luật), và các quy tắc KB đang có tại căn cứ gold.

Dùng:  python -X utf8 -I utils/xuat_dev_de_kiem.py --thu-muc <thư mục giấu> --dap-an <dap_an_v2.jsonl> --pred <eval_pred.jsonl> --kb-dir <thư mục KB khớp lần chạy>
           [--pred <lần chạy khác>]... [--them <file.jsonl>]... [--ra <dev_de_kiem.html>]
  KB phải là KB của CHÍNH lần chạy đó (băm .pl khớp), nếu không các cột phụ thuộc KB sai. Cột "vì sao" lấy theo --pred đầu tiên.
  --them: file jsonl có "mid"; mọi khoá khác thành dòng thêm (không cần biết lược đồ). Từ chối nếu đường dẫn nằm trong gốc repo."""
import argparse
import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "src"))  # -I không tự thêm thư mục script
sys.path.insert(0, str(ROOT / "utils"))
import question_answering_score as sc  # noqa: E402
import gan_nhan_tri_thuc as gn  # noqa: E402

THEM_MAX_CHAR = 600
KB_MAX_RULES = 5
PRED_VN = {"duoc": "ĐƯỢC", "phai": "PHẢI", "-phai": "KHÔNG PHẢI", "cam": "CẤM", "trang_thai": "TRẠNG THÁI", "muc": "MỨC", "khoang": "KHOẢNG THỜI GIAN", "ap_dung": "ÁP DỤNG"}
# nhóm "vì sao" (mã -> (nhãn ngắn, giải thích dài)); thứ tự = thứ tự hiện trong bộ lọc
VI_SAO = [
    ("dung_cc", "Đúng nhãn, đúng căn cứ", "Hệ thống trả đúng đáp án và dẫn đúng căn cứ gold."),
    ("dung_khac_cc", "Đúng nhãn nhưng căn cứ không khớp", "Đáp án trùng gold nhưng hệ thống dẫn Điều khác gold (hoặc gold không có căn cứ trong luật). Có thể đúng do may."),
    ("khong_luat", "Không trả lời: không có quy tắc khớp", "Hệ thống đã đọc câu hỏi nhưng không có quy tắc nào kết luận đúng 'việc' đang hỏi, nên bỏ qua."),
    ("khong_hieu", "Không trả lời: không rút ra được việc bị hỏi", "Bước đọc câu hỏi (B1) không cho ra kết quả hợp lệ, hoặc không xác định được 'việc' (X), hoặc bị cổng máy chặn."),
    ("sai_ung_vien", "Sai: đáp án đúng không nằm trong danh sách để chọn", "Khái niệm của quy tắc ở căn cứ gold không có trong danh sách ứng viên đưa cho LLM chọn, nên LLM không thể chọn đúng."),
    ("sai_hieu_lech", "Sai: hiểu lệch câu hỏi, dùng nhầm quy tắc", "Có ứng viên đúng trong danh sách nhưng hệ thống chọn khác, nên quy tắc áp dụng không phải quy tắc ở căn cứ gold."),
    ("sai_kb", "Sai: tới đúng Điều nhưng kết luận khác đáp án", "Hệ thống dùng đúng Điều/khoản gold nhưng quy tắc trong KB thiếu điều kiện hoặc ngoại lệ, hay dữ kiện rút từ câu hỏi chưa đủ."),
    ("sai_ngoai_kho", "Sai: gold không có căn cứ trong luật, hệ thống vẫn trả có/không", "Câu hỏi nằm ngoài BLLĐ 2019 hoặc luật không nói; đáp án đúng cần 'không đủ căn cứ' hoặc căn cứ rỗng."),
    ("sai_khac", "Sai nhãn, không rõ lý do", "Không có trace để máy biết nguyên nhân."),
]
LY_DO_KHONG_LUAT = {"khong_co_dau"}


def nice_unit(u):
    """BLLD_45-2019.D10.K1.a -> 'Điều 10 khoản 1 điểm a' (mã văn bản khác BLLĐ 2019 thì ghi trước trong ngoặc)."""
    parts = str(u).split(".")
    out = []
    for p in parts[1:]:
        if re.fullmatch(r"D\d+[a-z]?", p):
            out.append("Điều " + p[1:])
        elif re.fullmatch(r"K\d+[a-z]?", p):
            out.append("khoản " + p[1:])
        elif re.fullmatch(r"[a-zđ]\d?", p):
            out.append("điểm " + p)
        else:
            out.append(p)
    pre = "" if parts[0] == "BLLD_45-2019" else f"[{parts[0]}] "
    return pre + (" ".join(out) if out else parts[0])


def vi_sao(g, per):
    """(mã, câu giải thích) cho một câu ở một lần chạy; hoàn toàn từ số liệu máy."""
    nh = per.get("nhan_he")
    ly = per.get("ly_do") or ""
    ghi = ""
    if per.get("giai_doan") == "S1a_kb_khong_co_menh_de":
        ghi = " Ngoài ra KB không có quy tắc nào tại hay dưới căn cứ gold, nên khó có đường chứng minh tới đáp án."
    if nh is None:
        if ly in LY_DO_KHONG_LUAT:
            return "khong_luat", "Không trả lời. Hệ thống đọc xong câu hỏi nhưng không có quy tắc nào kết luận đúng việc đó." + ghi
        return "khong_hieu", f"Không trả lời. Bước đọc câu hỏi không ra kết quả hợp lệ (lý do kỹ thuật: {ly or 'thiếu dòng dự đoán'})." + ghi
    if nh == g["_nhan"]:
        if per.get("co_can_cu"):
            return "dung_cc", "Đúng đáp án và dẫn đúng căn cứ."
        if per.get("giai_doan") == "S0_can_cu_rong":
            return "dung_khac_cc", "Đúng đáp án. Gold không có căn cứ trong luật nên không tính được 'đúng có căn cứ'."
        return "dung_khac_cc", "Đúng đáp án nhưng dẫn Điều khác căn cứ gold, có thể đúng do may."
    t = per.get("tang")
    if t == "ngoai_BLLD2019_khong_can_cu":
        return "sai_ngoai_kho", "Sai. Gold không có căn cứ trong BLLĐ 2019 nhưng hệ thống vẫn trả có/không."
    if t == "tim_ung_vien":
        return "sai_ung_vien", "Sai. Khái niệm đúng không nằm trong danh sách ứng viên để LLM chọn." + ghi
    if t == "dich_cau_hoi":
        return "sai_hieu_lech", "Sai. Có ứng viên đúng nhưng hệ thống chọn khác, nên dùng nhầm quy tắc." + ghi
    if t == "KB":
        return "sai_kb", "Sai. Tới đúng Điều/khoản gold nhưng kết luận khác đáp án: quy tắc KB thiếu điều kiện/ngoại lệ hoặc dữ kiện chưa đủ."
    return "sai_khac", "Sai nhãn, không có trace để biết lý do." + ghi


def fmt_clause(kb, c):
    head = PRED_VN.get(c["pred"], c["pred"]) + ": " + " / ".join(kb.text(a) for a in c["args"])
    parts = []
    for lit in c["body"]:
        if lit is None:
            continue
        neg, pred, args = lit
        txt = " / ".join(kb.text(a) for a in args)
        if pred == "dk":
            parts.append(("không " if neg else "") + "điều kiện: " + txt)
        elif pred == "thuc_hien":
            parts.append(("không " if neg else "") + "đã làm: " + txt)
        else:
            parts.append(("không " if neg else "") + PRED_VN.get(pred, pred) + ": " + txt)
    return (head + ("  ←  " + "; ".join(parts) if parts else "")), c["don_vi"]


def kb_tai_gold(kb, gold_units):
    """Quy tắc KB tại hay dưới đơn vị gold; nếu không có thì quy tắc ở tổ tiên (ghi rõ)."""
    if kb is None:
        return {"co": [], "to_tien": [], "ghi": "không đọc được KB"}
    below, anc = [], []
    for c in kb.clauses:
        if any(sc.unit_match(g, c["don_vi"]) for g in gold_units):
            below.append(c)
        elif any(sc.unit_match(c["don_vi"], g) for g in gold_units):
            anc.append(c)
    def f(cs):
        out = [dict(zip(("quy_tac", "don_vi"), fmt_clause(kb, c))) for c in cs[:KB_MAX_RULES]]
        for r in out:
            r["don_vi"] = nice_unit(r["don_vi"])
        return out
    return {"co": f(below), "so_co": len(below), "to_tien": f(anc), "so_to_tien": len(anc), "ghi": ""}


def build_rows(gold, inp, runs, extras, kb=None, units=None):
    rows = []
    units = units or gn.UnitText()
    for mid, g in gold.items():
        r = inp.get(mid) or {}
        row = {"mid": mid, "tinh_huong": str(r.get("tinh_huong", "")), "menh_de": str(r.get("menh_de", "")), "ngay_hoi": str(r.get("ngay_hoi") or ""),
               "nhan_gold": g["_nhan"], "can_cu_gold": [{"id": nice_unit(u), "text": units.text(u)} for u in g["_cc"]],
               "loai_tri_thuc": g.get("_lt") or "", "nhieu_dieu": g.get("_nc") or "", "pham_vi": g["_pv"], "loai": g["_loai"],
               "ghi_chu": str(g.get("ghi_chu") or "")[:THEM_MAX_CHAR], "kb": kb_tai_gold(kb, g["_cc"]), "lan": [], "them": {}}
        for res in runs:
            per = (res.get("per") or {}).get(mid) or {}
            nh = per.get("nhan_he")
            ma, cau = vi_sao(g, per)
            vet = per.get("vet") or {}
            row["lan"].append({"nhan_he": nh or "", "dung_nhan": None if nh is None else nh == g["_nhan"], "dung_co_can_cu": nh is not None and nh == g["_nhan"] and bool(per.get("co_can_cu")),
                               "vi_sao": ma, "cau_vi_sao": cau, "he_hieu": str(vet.get("dich_nguoc") or ""), "can_cu_he": [nice_unit(u) for u in per.get("can_cu_he") or []],
                               "dau_khop": [nice_unit(u) for u in vet.get("dau_khop") or []]})
        for ten, by in extras:
            for k, v in (by.get(mid) or {}).items():
                if k != "mid":
                    row["them"][f"{ten}.{k}"] = (v if isinstance(v, str) else json.dumps(v, ensure_ascii=False))[:THEM_MAX_CHAR]
        rows.append(row)
    return rows


PAGE = """<!doctype html><html lang="vi"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>Dev để kiểm</title><style>
:root{--bg:#fff;--fg:#1c1c1e;--mut:#6b6f76;--bd:#d6d8dc;--ac:#1f6feb;--ok:#1a7f37;--bad:#cf222e;--wa:#9a6700;--bx:#f6f8fa}
@media(prefers-color-scheme:dark){:root{--bg:#16181c;--fg:#e8e9eb;--mut:#9aa0a8;--bd:#34383f;--ac:#58a6ff;--ok:#56d364;--bad:#ff7b72;--wa:#e3b341;--bx:#1e2127}}
body{margin:0;background:var(--bg);color:var(--fg);font:15px/1.55 system-ui,sans-serif}main{max-width:920px;margin:0 auto;padding:14px}
h2{margin:6px 0}.how{border:1px solid var(--bd);border-radius:8px;padding:8px 14px;background:var(--bx);font-size:14px}.how ol{margin:4px 0 4px 18px;padding:0}
.f{display:flex;flex-wrap:wrap;gap:8px;margin:10px 0}select,input{font:inherit;padding:5px 8px;border:1px solid var(--bd);border-radius:6px;background:var(--bg);color:var(--fg)}input{flex:1;min-width:200px}
.sm{display:flex;flex-wrap:wrap;gap:6px;margin:6px 0}.chip{border:1px solid var(--bd);border-radius:14px;padding:2px 10px;font-size:13px;cursor:pointer;background:var(--bg);color:var(--fg)}.chip.on{border-color:var(--ac);outline:2px solid var(--ac)}
.it{border:1px solid var(--bd);border-radius:10px;margin:12px 0;padding:10px 14px}.h{display:flex;gap:8px;align-items:baseline;flex-wrap:wrap}
.v{font-weight:600;margin:6px 0}.ok{color:var(--ok)}.bad{color:var(--bad)}.wa{color:var(--wa)}.mut{color:var(--mut);font-size:13px}
.tag{font-size:12px;border:1px solid var(--bd);border-radius:10px;padding:0 8px;color:var(--mut)}
.bx{border-left:3px solid var(--bd);padding:2px 10px;margin:6px 0}.bx b{font-size:12px;color:var(--mut);text-transform:uppercase;letter-spacing:.04em;display:block}
pre{white-space:pre-wrap;margin:2px 0;font:inherit}details{margin:3px 0}summary{cursor:pointer;color:var(--ac);font-size:14px}
</style></head><body><main><h2>Dev để kiểm</h2>
<div class="how"><b>Hệ thống trả lời một câu hỏi thế nào:</b><ol>
<li><b>B1</b> LLM đọc câu hỏi, chọn trong danh sách có sẵn: "ai" (chủ thể) và "việc" (hành vi), cộng các điều kiện đúng trong câu.</li>
<li><b>B2</b> s(CASP) tìm trong KB quy tắc có "đầu" khớp ai-việc đó rồi chứng minh.</li>
<li><b>B3</b> Máy gán nhãn: đúng / sai / không đủ căn cứ, kèm Điều đã dùng làm căn cứ.</li></ol>
"Vì sao" ở mỗi câu do máy suy ra từ dấu vết các bước này. "Đúng có căn cứ" = nhãn trùng đáp án VÀ Điều dẫn khớp căn cứ gold.</div>
<div class="sm" id="sm"></div>
<div class="f"><select id="lt"></select><input id="q" placeholder="tìm trong câu hỏi, mã câu, Điều..."></div>
<div class="mut" id="sum"></div><div id="list"></div></main><script>
var DATA=__DATA__,VS=__VS__,sel='';function $(i){return document.getElementById(i)}
function el(t,c,x){var e=document.createElement(t);if(c)e.className=c;if(x!==undefined)e.textContent=x;return e}
function vn(m){for(var i=0;i<VS.length;i++)if(VS[i][0]===m)return VS[i]}
var lts={};DATA.forEach(function(r){lts[r.loai_tri_thuc||'(chưa gắn)']=1});$('lt').innerHTML='<option value="">mọi loại tri thức</option>'+Object.keys(lts).sort().map(function(k){var o=document.createElement('option');o.textContent=k;return o.outerHTML}).join('');
function pass(r,ign){var l=r.lan[0]||{},t=(r.mid+' '+r.tinh_huong+' '+r.menh_de+' '+r.can_cu_gold.map(function(c){return c.id}).join(' ')).toLowerCase(),q=$('q').value.trim().toLowerCase(),lt=$('lt').value;
 if(lt&&(r.loai_tri_thuc||'(chưa gắn)')!==lt)return false;if(!ign&&sel&&l.vi_sao!==sel)return false;return !q||t.indexOf(q)>=0}
function box(tt,node){var b=el('div','bx');b.appendChild(el('b','',tt));b.appendChild(node);return b}
function pre(x){return el('pre','',x)}
function card(r){var l=r.lan[0]||{},c=el('div','it'),h=el('div','h');h.appendChild(el('b','',r.mid));if(r.loai_tri_thuc)h.appendChild(el('span','tag',r.loai_tri_thuc));h.appendChild(el('span','tag',r.nhieu_dieu));c.appendChild(h);
 var cls=l.dung_co_can_cu?'ok':l.dung_nhan?'wa':'bad';c.appendChild(el('div','v '+cls,(vn(l.vi_sao)||['',''])[1]+' — '+(l.cau_vi_sao||'')));
 c.appendChild(box('Câu hỏi',pre(r.tinh_huong+(r.menh_de?'\\n'+r.menh_de:'')+(r.ngay_hoi?'\\n(ngày hỏi '+r.ngay_hoi+')':''))));
 var g=el('div');g.appendChild(pre('Đáp án: '+r.nhan_gold));
 if(!r.can_cu_gold.length)g.appendChild(el('div','mut','Căn cứ: (rỗng, luật không nói hoặc ngoài BLLĐ 2019)'));
 r.can_cu_gold.forEach(function(x){var d=el('details'),s=el('summary','','Căn cứ: '+x.id);d.appendChild(s);d.appendChild(pre(x.text||'(không có chữ luật trong kho đã parse)'));g.appendChild(d)});c.appendChild(box('Đáp án đúng (gold)',g));
 var s=el('div');r.lan.forEach(function(x,i){var p=r.lan.length>1?'Lần '+(i+1)+': ':'';
  s.appendChild(pre(p+(x.nhan_he?'Trả lời: '+x.nhan_he+(x.dung_nhan?' ✓':' ✗'):'Không trả lời')+(x.can_cu_he.length?'  ·  Dẫn: '+x.can_cu_he.join('; '):'')));
  if(x.he_hieu)s.appendChild(pre('Hệ thống hiểu câu hỏi là: '+x.he_hieu));
  if(i>0&&x.cau_vi_sao)s.appendChild(el('div','mut',x.cau_vi_sao))});c.appendChild(box('Hệ thống làm gì',s));
 var k=el('div'),kb=r.kb;if(kb.ghi)k.appendChild(el('div','mut',kb.ghi));
 if(!kb.ghi&&!kb.co.length&&!kb.to_tien.length)k.appendChild(el('div','bad','KB không có quy tắc nào tại hay dưới căn cứ gold (cũng không ở Điều cha).'));
 kb.co.forEach(function(x){k.appendChild(pre('['+x.don_vi+'] '+x.quy_tac))});if(kb.so_co>kb.co.length)k.appendChild(el('div','mut','... và '+(kb.so_co-kb.co.length)+' quy tắc nữa'));
 if(!kb.co.length&&kb.to_tien.length){k.appendChild(el('div','wa','Chỉ có quy tắc ở Điều cha, không có tại chính căn cứ gold:'));kb.to_tien.forEach(function(x){k.appendChild(pre('['+x.don_vi+'] '+x.quy_tac))})}
 c.appendChild(box('Quy tắc KB đang có ở căn cứ gold',k));
 var ex=Object.keys(r.them);if(r.ghi_chu||ex.length){var d=el('details');d.appendChild(el('summary','','ghi chú thêm'));var t=[];if(r.ghi_chu)t.push('ghi_chu: '+r.ghi_chu);ex.forEach(function(e){t.push(e+': '+r.them[e])});d.appendChild(pre(t.join('\\n')));c.appendChild(d)}
 return c}
function draw(){var cnt={},n=0;DATA.forEach(function(r){if(pass(r,true)){var m=(r.lan[0]||{}).vi_sao;cnt[m]=(cnt[m]||0)+1}});
 var sm=$('sm');sm.innerHTML='';var all=el('span','chip'+(sel===''?' on':''),'Tất cả '+DATA.filter(function(r){return pass(r,true)}).length);all.onclick=function(){sel='';draw()};sm.appendChild(all);
 VS.forEach(function(v){if(!cnt[v[0]])return;var c=el('span','chip'+(sel===v[0]?' on':''),v[1]+': '+cnt[v[0]]);c.title=v[2];c.onclick=function(){sel=(sel===v[0]?'':v[0]);draw()};sm.appendChild(c)});
 var L=$('list');L.innerHTML='';DATA.forEach(function(r){if(pass(r,false)){n++;L.appendChild(card(r))}});$('sum').textContent=n+' câu hiển thị (theo lần chạy 1). Rê chuột lên nhãn để đọc giải thích.'}
$('lt').onchange=draw;$('q').oninput=draw;draw();
</script></body></html>"""


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--thu-muc")
    ap.add_argument("--dau-vao")
    ap.add_argument("--dap-an", required=True)
    ap.add_argument("--chia")
    ap.add_argument("--pred", action="append", required=True)
    ap.add_argument("--them", action="append", default=[])
    ap.add_argument("--bo-nhan", choices=sorted(sc.BO_KHOA), default="bld2019")
    ap.add_argument("--kb-dir", default=str(sc.KB_DIR_MAC_DINH))
    ap.add_argument("--ra")
    a = ap.parse_args(argv)
    try:
        P = gn.resolve_paths(type("A", (), {"thu_muc": a.thu_muc, "dau_vao": a.dau_vao, "chia": a.chia, "dap_an": a.dap_an}), ("dau_vao", "chia", "dap_an"))
    except (ValueError, OSError) as e:
        print("từ chối:", e)
        return 2
    out = Path(a.ra) if a.ra else Path(P["dap_an"]).with_name("dev_de_kiem.html")
    if any(sc.in_repo(p) for p in [*P.values(), *a.pred, *a.them, out]):
        print("từ chối: có đường dẫn nằm trong gốc repo (AGENT_RULES 8.1); đặt ngoài repo")
        return 2
    try:
        gold = sc.prepare_gold(sc.read_jsonl(P["dap_an"]), a.bo_nhan)
    except ValueError:
        print("từ chối: một dòng đáp án sai lược đồ; không in dòng đó")
        return 2
    keep = set(gn.dev_mids(P["chia"]))
    gold = {m: g for m, g in gold.items() if m in keep}
    if not gold:
        print("từ chối: không có câu dev nào")
        return 2
    inp = {r.get("mid"): r for r in sc.read_jsonl(P["dau_vao"])}
    import question_answering as qa
    try:
        kb = qa.KB(a.kb_dir, check_hash=False)
    except (OSError, ValueError):
        kb = None
        print("cảnh báo: không đọc được KB; cột tầng lỗi và quy tắc KB sẽ thiếu (truyền --kb-dir đúng KB của lần chạy)")
    runs = [sc.score_run(p, gold, kb) for p in a.pred]
    extras = []
    for p in a.them:
        by = {}
        for r in sc.read_jsonl(p):
            if isinstance(r, dict) and isinstance(r.get("mid"), str):
                by.setdefault(r["mid"], r)
        extras.append((Path(p).stem, by))
    rows = build_rows(gold, inp, runs, extras, kb)
    data = json.dumps(rows, ensure_ascii=False).replace("</", "<\\/")
    vs = json.dumps([[k, s, d] for k, s, d in VI_SAO], ensure_ascii=False)
    out.write_text(PAGE.replace("__DATA__", data).replace("__VS__", vs), encoding="utf-8", newline="\n")
    print(f"ghi {out} ({len(rows)} câu dev, {len(runs)} lần chạy). Mở bằng trình duyệt; file chứa chữ gold, đừng đưa vào repo.")
    return 0


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    sys.exit(main())
