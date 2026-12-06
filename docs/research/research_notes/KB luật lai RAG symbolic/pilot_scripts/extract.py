from common import *
exec(open('recall.py').read().split("docs={}")[0])   # B, kids, full, dieu
def render(i):
    out=[]
    def rec(u,dep=0):
        x=B[u]; lab=u.split('.',2)[-1] if u.count('.')>=2 else ''
        if x['type']!='dieu': out.append(f"[{'.'.join(u.split('.')[2:])}] {x['text']}")
        elif x['text'].strip(): out.append('[Điều] '+x['text'])
        for k in kids[u]: rec(k,dep+1)
    rec(i); return B[i]['heading']+'\n'+'\n'.join(out)
SYS="Bạn mã hoá điều luật Việt Nam thành các quy phạm có cấu trúc. Chỉ trả về một JSON."
INS='''Điều luật dưới đây có các đơn vị đánh mã ([K1], [K1.a]...). Hãy liệt kê MỌI quy phạm (norm) mà điều luật nêu.
Quy tắc:
- Câu dẫn (kết thúc bằng ":") cùng các điểm con là MỘT quy phạm hoặc nhiều quy phạm: điều kiện / danh sách lấy từ các điểm con; "nguon" liệt kê mọi mã đơn vị đã dùng.
- Mọi chuỗi chữ trong "chu_the", "hanh_vi", "dieu_kien", "ngoai_le" PHẢI sao chép NGUYÊN VĂN, từng ký tự, từ điều luật (không diễn đạt lại, không ghép từ nhiều chỗ).
- "loai": quyen (được/có quyền) | nghia_vu (phải) | cam (không được/cấm) | mien (không phải/không cần) | trang_thai (hợp đồng/quan hệ chấm dứt, có hiệu lực, vô hiệu... trong các trường hợp) | dinh_nghia | muc_so (mức, thời hạn, tỷ lệ, khoảng) | thu_tuc | khac.
- "dieu_kien": danh sách nhóm {"kieu":"tat_ca"|"mot_trong","cac":["chữ nguyên văn",...]}. "ngoai_le": danh sách chữ nguyên văn ("trừ trường hợp...", "không áp dụng...").
- "dong": true nếu luật chỉ cho phép / chỉ áp dụng trong các trường hợp được liệt kê (liệt kê đóng, không có mục mở "trường hợp khác"), ngược lại false.
- "so": danh sách {"ten":"chữ nguyên văn gọi tên đại lượng","op":"<=" | ">=" | "=" | "khoang","gia_tri":số hoặc [số_dưới,số_trên],"don_vi":"ngày|tháng|năm|giờ|%|đồng|tuổi|..."}; bỏ qua nếu không có con số.
- Đoạn không chứa quy phạm (chỉ giới thiệu) thì bỏ qua. Không bịa.
Trả về: {"quy_pham":[{"nguon":[...],"loai":"...","chu_the":"..."|null,"hanh_vi":"...","dieu_kien":[...],"ngoai_le":[...],"dong":false,"so":[...]}]}

ĐIỀU LUẬT:
'''
def work(i):
    txt=render(i); t,sr=call(SYS,INS+txt,max_tokens=7000)
    p=pj(t); return {'dieu':i,'text':txt,'raw':t if p is None else '', 'stop':sr,'p':p}
ids=sorted(dieu,key=lambda s:int(s.split('.')[1][1:]))
out=open('extract_dieu.jsonl','w')
with cf.ThreadPoolExecutor(5) as ex:
    for r in ex.map(work,ids): out.write(json.dumps(r,ensure_ascii=False)+'\n'); out.flush()
