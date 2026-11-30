"""Thí nghiệm 30/11 (chủ đề tài cho phép): đầu ra dư dấu ngoặc của 7 lô BLLĐ do model hay do proxy ckey ghép luồng?
Ngoài repo, KHÔNG dùng llm_client hay data/llm_cache: gọi thẳng API, ghi mọi phản hồi thô vào ket_qua/.
Mỗi lô: 3 lần stream (ghi từng dòng SSE thô) + 3 lần không stream. temperature = 0, cùng system và user như lần chạy chính.

Cách đọc (ghi TRƯỚC khi chạy):
- không stream mà vẫn dư ngoặc -> không phải lỗi ghép luồng; do model (hoặc proxy dịch phía sau), chưa tách tiếp được bằng phía mình;
- chỉ stream mới dư -> nghi proxy ghép mảnh SSE sai; xem dòng SSE thô có mảnh lặp không;
- cả hai đều sạch cả 6 lần -> lỗi hiếm/ngẫu nhiên, ghi tần suất, không kết luận cơ chế.
Chạy: python -X utf8 -I chay.py <thư mục hộp cát BLLĐ>
"""
import json
import os
import sys
import time
import urllib.request
from pathlib import Path

LO = ["184", "527", "712", "829", "847", "866", "870"]
LAN = 3
BASE = "https://api.xah.io"  # = api.base_url trong docs/llm_config.md
MODEL = "deepseek-v4.1-flash"  # = api.model
OUT = Path(__file__).resolve().parent / "ket_qua"


def goi(system, user, stream):
    body = {"model": MODEL, "max_tokens": 32000, "system": system, "messages": [{"role": "user", "content": user}],
            "temperature": 0, "stream": stream}
    req = urllib.request.Request(BASE + "/v1/messages", data=json.dumps(body, ensure_ascii=False).encode("utf-8"), method="POST",
                                 headers={"Authorization": f"Bearer {os.environ['CKEY_API_KEY']}", "Content-Type": "application/json",
                                          "anthropic-version": "2023-06-01", "User-Agent": "llm-client/1.0"})
    with urllib.request.urlopen(req, timeout=240) as r:
        raw = r.read().decode("utf-8", "replace")
    if not stream:
        data = json.loads(raw)
        text = "".join(b.get("text", "") for b in data.get("content") or [] if b.get("type") == "text")
        return raw, text, (data.get("usage") or {}).get("output_tokens")
    text, n_out = "", None
    for line in raw.splitlines():
        if line.startswith("data:"):
            ev = json.loads(line[5:].strip())
            if ev.get("type") == "content_block_delta":
                text += (ev.get("delta") or {}).get("text", "")
            if ev.get("type") == "message_delta":
                n_out = (ev.get("usage") or {}).get("output_tokens", n_out)
    return raw, text, n_out


def main():
    d = Path(sys.argv[1])
    system = (d / "system.txt").read_text(encoding="utf-8")
    OUT.mkdir(exist_ok=True)
    tong = []
    for n in LO:
        user = (d / "lo" / f"{n}.json").read_text(encoding="utf-8")
        for stream in (True, False):
            for k in range(1, LAN + 1):
                f = OUT / f"{n}_{'stream' if stream else 'thuong'}_{k}.txt"
                if f.exists():  # chạy lại thì đi tiếp
                    rec = json.loads(f.read_text(encoding="utf-8"))
                else:
                    time.sleep(5)  # giãn cách như sandbox_api.GIAN_CACH
                    try:
                        raw, text, n_out = goi(system, user, stream)
                        try:
                            json.loads(text); ok = True
                        except ValueError:
                            ok = False
                        rec = {"lo": n, "stream": stream, "lan": k, "json_hop_le": ok, "token_ra": n_out, "chu": text, "tho": raw}
                    except Exception as e:  # lỗi tuyến: ghi lại, không thử lại
                        rec = {"lo": n, "stream": stream, "lan": k, "loi": repr(e)[:300]}
                    f.write_text(json.dumps(rec, ensure_ascii=False, indent=1), encoding="utf-8")
                tong.append(rec)
                print(n, "stream" if stream else "thuong", k, rec.get("json_hop_le", rec.get("loi")), rec.get("token_ra"), repr(rec.get("chu", ""))[-16:], flush=True)
    bang = {}
    for r in tong:
        key = (r["lo"], "stream" if r["stream"] else "thuong")
        bang.setdefault(key, []).append("ok" if r.get("json_hop_le") else ("LOI_TUYEN" if "loi" in r else "HONG"))
    print("\nTÓM TẮT (lô, cách gọi): kết quả 3 lần")
    for k in sorted(bang):
        print(k, bang[k])


if __name__ == "__main__":
    main()
