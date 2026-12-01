# End-to-End Evaluation: LuatVietnam Labor QA

**Dataset:** /mnt/e/KLTN/data/labor/eval_luatvietnam_e2e.jsonl  
**Program:** /mnt/e/KLTN/data/processed/a9_lld2019_labor.pl  
**Total cases:** 56

## Side-by-Side Comparison

| Metric | Config A: Keyword + s(CASP) | Config B: LLM + s(CASP) |
|--------|----------------------------|------------------------|
| Overall (N=56) | 28/56 = 50.0% | 31/56 = 55.4% |
| In-Scope (n=36) | 13/36 = 36.1% | 14/36 = 38.9% |
| Out-of-Scope (n=20) | 15/20 = 75.0% | 17/20 = 85.0% |

## E1-E4 Failure Breakdown

| Bucket | Config A | Config B |
|--------|----------|----------|
| E1 | 3 | 0 |
| E2 | 12 | 14 |
| E3 | 13 | 11 |

## Per-Case Results (Config A)

- LV0001 [FAIL] gold=Refuted pred=Concluded anchor=LLD2019.D39 bucket=E2 predicates=['hdld_xac_dinh_thoi_han', 'nguoi_su_dung_lao_dong']
- LV0002 [FAIL] gold=Concluded pred=Quarantined/Out-of-Scope anchor=None bucket=E2 predicates=['nguoi_su_dung_lao_dong']
- LV0003 [OK] gold=Concluded pred=Concluded anchor=LLD2019.D36 bucket=None predicates=['nguoi_su_dung_lao_dong', 'tu_y_bo_viec_5_ngay']
- LV0004 [OK] gold=Concluded pred=Concluded anchor=LLD2019.D35 bucket=None predicates=['hdld_xac_dinh_thoi_han', 'nguoi_su_dung_lao_dong']
- LV0005 [OK] gold=Concluded pred=Concluded anchor=LLD2019.D35 bucket=None predicates=['nguoi_su_dung_lao_dong']
- LV0006 [FAIL] gold=Refuted pred=Concluded anchor=LLD2019.D35 bucket=E3 predicates=['nguoi_su_dung_lao_dong']
- LV0007 [FAIL] gold=Refuted pred=Concluded anchor=LLD2019.D35 bucket=E3 predicates=['nguoi_su_dung_lao_dong']
- LV0008 [OK] gold=Concluded pred=Concluded anchor=LLD2019.D36 bucket=None predicates=['nguoi_su_dung_lao_dong']
- LV0009 [OK] gold=Concluded pred=Concluded anchor=LLD2019.D35 bucket=None predicates=['nguoi_su_dung_lao_dong']
- LV0010 [FAIL] gold=Refuted pred=Concluded anchor=LLD2019.D35 bucket=E3 predicates=['nguoi_su_dung_lao_dong']
- LV0011 [OK] gold=Concluded pred=Concluded anchor=LLD2019.D36 bucket=None predicates=['nguoi_su_dung_lao_dong']
- LV0012 [FAIL] gold=Refuted pred=Quarantined/Out-of-Scope anchor=None bucket=E2 predicates=['nguoi_su_dung_lao_dong']
- LV0013 [FAIL] gold=Refuted pred=Concluded anchor=LLD2019.D36 bucket=E3 predicates=['nguoi_su_dung_lao_dong']
- LV0014 [FAIL] gold=Insufficient Basis pred=Quarantined/Out-of-Scope anchor=None bucket=E2 predicates=['nguoi_su_dung_lao_dong']
- LV0015 [OK] gold=Concluded pred=Concluded anchor=LLD2019.D36 bucket=None predicates=['hdld_khong_xac_dinh_thoi_han', 'nguoi_su_dung_lao_dong']
- LV0016 [FAIL] gold=Refuted pred=Quarantined/Out-of-Scope anchor=None bucket=E2 predicates=['nguoi_su_dung_lao_dong']
- LV0017 [FAIL] gold=Refuted pred=Concluded anchor=LLD2019.D39 bucket=E2 predicates=['dang_nghi_thai_san', 'nguoi_su_dung_lao_dong']
- LV0018 [FAIL] gold=Concluded pred=Quarantined/Out-of-Scope anchor=None bucket=E1 predicates=[]
- LV0019 [FAIL] gold=Insufficient Basis pred=Quarantined/Out-of-Scope anchor=None bucket=E1 predicates=[]
- LV0020 [FAIL] gold=Refuted pred=Concluded anchor=LLD2019.D36 bucket=E3 predicates=['nguoi_su_dung_lao_dong']
- LV0021 [FAIL] gold=Refuted pred=Quarantined/Out-of-Scope anchor=None bucket=E2 predicates=['nguoi_su_dung_lao_dong']
- LV0022 [FAIL] gold=Concluded pred=Quarantined/Out-of-Scope anchor=None bucket=E1 predicates=[]
- LV0023 [OK] gold=Concluded pred=Concluded anchor=LLD2019.D35 bucket=None predicates=['dang_nghi_thai_san']
- LV0024 [FAIL] gold=Concluded pred=Refuted anchor=LLD2019.D36 bucket=E3 predicates=['dang_nghi_thai_san', 'dang_nuoi_con_duoi_12_thang', 'nguoi_su_dung_lao_dong']
- LV0025 [OK] gold=Refuted pred=Refuted anchor=LLD2019.D36 bucket=None predicates=['dang_nghi_thai_san', 'nguoi_su_dung_lao_dong']
- LV0026 [FAIL] gold=Refuted pred=Quarantined/Out-of-Scope anchor=None bucket=E2 predicates=['nguoi_su_dung_lao_dong']
- LV0027 [OK] gold=Concluded pred=Concluded anchor=LLD2019.D36 bucket=None predicates=['nguoi_su_dung_lao_dong']
- LV0028 [FAIL] gold=Refuted pred=Concluded anchor=LLD2019.D36 bucket=E2 predicates=['nguoi_su_dung_lao_dong', 'tu_y_bo_viec_5_ngay']
- LV0029 [FAIL] gold=Insufficient Basis pred=Concluded anchor=LLD2019.D39 bucket=E3 predicates=['dang_nghi_thai_san', 'nguoi_su_dung_lao_dong']
- LV0030 [FAIL] gold=Concluded pred=Quarantined/Out-of-Scope anchor=None bucket=E2 predicates=['nguoi_su_dung_lao_dong']
- LV0031 [FAIL] gold=Concluded pred=Refuted anchor=LLD2019.D37 bucket=E2 predicates=['dang_nghi_thai_san']
- LV0032 [OK] gold=Concluded pred=Concluded anchor=LLD2019.D35 bucket=None predicates=['hdld_khong_xac_dinh_thoi_han']
- LV0033 [FAIL] gold=Refuted pred=Concluded anchor=LLD2019.D35 bucket=E3 predicates=['nguoi_su_dung_lao_dong']
- LV0034 [OK] gold=Refuted pred=Refuted anchor=LLD2019.D37 bucket=None predicates=[]
- LV0035 [FAIL] gold=Insufficient Basis pred=Refuted anchor=LLD2019.D37 bucket=E2 predicates=['dang_nghi_thai_san', 'nguoi_su_dung_lao_dong']
- LV0036 [OK] gold=Refuted pred=Refuted anchor=LLD2019.D37 bucket=None predicates=['dang_nuoi_con_duoi_12_thang']
- LV0037 [OK] gold=Quarantined/Out-of-Scope pred=Quarantined/Out-of-Scope anchor=None bucket=None predicates=[]
- LV0038 [OK] gold=Quarantined/Out-of-Scope pred=Quarantined/Out-of-Scope anchor=None bucket=None predicates=[]
- LV0039 [FAIL] gold=Quarantined/Out-of-Scope pred=Refuted anchor=LLD2019.D37 bucket=E3 predicates=['nguoi_su_dung_lao_dong', 'om_dau_dang_dieu_tri']
- LV0040 [OK] gold=Quarantined/Out-of-Scope pred=Quarantined/Out-of-Scope anchor=None bucket=None predicates=['nguoi_su_dung_lao_dong']
- LV0041 [OK] gold=Quarantined/Out-of-Scope pred=Quarantined/Out-of-Scope anchor=None bucket=None predicates=['nguoi_su_dung_lao_dong', 'om_dau_dang_dieu_tri']
- LV0042 [FAIL] gold=Quarantined/Out-of-Scope pred=Concluded anchor=LLD2019.D35 bucket=E3 predicates=['nguoi_su_dung_lao_dong']
- LV0043 [OK] gold=Quarantined/Out-of-Scope pred=Quarantined/Out-of-Scope anchor=None bucket=None predicates=[]
- LV0044 [FAIL] gold=Quarantined/Out-of-Scope pred=Refuted anchor=LLD2019.D37 bucket=E3 predicates=['nguoi_su_dung_lao_dong', 'om_dau_dang_dieu_tri']
- LV0045 [OK] gold=Quarantined/Out-of-Scope pred=Quarantined/Out-of-Scope anchor=None bucket=None predicates=[]
- LV0046 [OK] gold=Quarantined/Out-of-Scope pred=Quarantined/Out-of-Scope anchor=None bucket=None predicates=['dang_nghi_phep']
- LV0047 [OK] gold=Quarantined/Out-of-Scope pred=Quarantined/Out-of-Scope anchor=None bucket=None predicates=['dang_nghi_phep', 'du_tuoi_nghi_huu']
- LV0048 [OK] gold=Quarantined/Out-of-Scope pred=Quarantined/Out-of-Scope anchor=None bucket=None predicates=['nguoi_su_dung_lao_dong']
- LV0049 [OK] gold=Quarantined/Out-of-Scope pred=Quarantined/Out-of-Scope anchor=None bucket=None predicates=['nguoi_su_dung_lao_dong', 'om_dau_dang_dieu_tri']
- LV0050 [OK] gold=Quarantined/Out-of-Scope pred=Quarantined/Out-of-Scope anchor=None bucket=None predicates=['du_dieu_kien_huong_luong_huu', 'nguoi_su_dung_lao_dong']
- LV0051 [FAIL] gold=Quarantined/Out-of-Scope pred=Concluded anchor=LLD2019.D35 bucket=E3 predicates=['nguoi_su_dung_lao_dong']
- LV0052 [OK] gold=Quarantined/Out-of-Scope pred=Quarantined/Out-of-Scope anchor=None bucket=None predicates=[]
- LV0053 [OK] gold=Quarantined/Out-of-Scope pred=Quarantined/Out-of-Scope anchor=None bucket=None predicates=['nguoi_su_dung_lao_dong']
- LV0054 [OK] gold=Quarantined/Out-of-Scope pred=Quarantined/Out-of-Scope anchor=None bucket=None predicates=['nguoi_su_dung_lao_dong', 'tu_y_bo_viec_5_ngay']
- LV0055 [OK] gold=Quarantined/Out-of-Scope pred=Quarantined/Out-of-Scope anchor=None bucket=None predicates=['nguoi_su_dung_lao_dong']
- LV0056 [FAIL] gold=Quarantined/Out-of-Scope pred=Refuted anchor=LLD2019.D37 bucket=E3 predicates=['dang_nghi_thai_san', 'lao_dong_nu_mang_thai', 'nguoi_su_dung_lao_dong', 'om_dau_dang_dieu_tri']

## Per-Case Results (Config B)

- LV0001 [FAIL] gold=Refuted pred=Concluded anchor=LLD2019.D39 bucket=E2 predicates=['nguoi_lao_dong', 'nguoi_su_dung_lao_dong', 'hdld_xac_dinh_thoi_han'] cache=hit
- LV0002 [OK] gold=Concluded pred=Concluded anchor=LLD2019.D46 bucket=None predicates=['nguoi_lao_dong', 'nguoi_su_dung_lao_dong', 'lam_viec_du_12_thang'] cache=hit
- LV0003 [OK] gold=Concluded pred=Concluded anchor=LLD2019.D36 bucket=None predicates=['nguoi_lao_dong', 'nguoi_su_dung_lao_dong', 'tu_y_bo_viec_5_ngay'] cache=hit
- LV0004 [OK] gold=Concluded pred=Concluded anchor=LLD2019.D35 bucket=None predicates=['nguoi_lao_dong', 'nguoi_su_dung_lao_dong', 'hdld_xac_dinh_thoi_han'] cache=hit
- LV0005 [OK] gold=Concluded pred=Concluded anchor=LLD2019.D35 bucket=None predicates=['nguoi_lao_dong', 'nguoi_su_dung_lao_dong', 'hdld_xac_dinh_thoi_han'] cache=hit
- LV0006 [FAIL] gold=Refuted pred=Concluded anchor=LLD2019.D35 bucket=E3 predicates=['nguoi_lao_dong', 'nguoi_su_dung_lao_dong', 'hdld_xac_dinh_thoi_han'] cache=miss
- LV0007 [FAIL] gold=Refuted pred=Concluded anchor=LLD2019.D35 bucket=E3 predicates=['nguoi_lao_dong', 'nguoi_su_dung_lao_dong', 'lam_viec_du_12_thang'] cache=miss
- LV0008 [OK] gold=Concluded pred=Concluded anchor=LLD2019.D36 bucket=None predicates=['nguoi_lao_dong', 'nguoi_su_dung_lao_dong', 'lam_viec_du_12_thang'] cache=miss
- LV0009 [OK] gold=Concluded pred=Concluded anchor=LLD2019.D35 bucket=None predicates=['nguoi_lao_dong', 'nguoi_su_dung_lao_dong', 'lam_viec_du_12_thang'] cache=miss
- LV0010 [FAIL] gold=Refuted pred=Concluded anchor=LLD2019.D35 bucket=E3 predicates=['nguoi_lao_dong', 'nguoi_su_dung_lao_dong'] cache=miss
- LV0011 [OK] gold=Concluded pred=Concluded anchor=LLD2019.D36 bucket=None predicates=['nguoi_lao_dong', 'nguoi_su_dung_lao_dong'] cache=miss
- LV0012 [FAIL] gold=Refuted pred=Concluded anchor=LLD2019.D35 bucket=E2 predicates=['nguoi_lao_dong', 'nguoi_su_dung_lao_dong', 'hdld_khong_xac_dinh_thoi_han'] cache=miss
- LV0013 [FAIL] gold=Refuted pred=Concluded anchor=LLD2019.D36 bucket=E3 predicates=['nguoi_lao_dong', 'nguoi_su_dung_lao_dong'] cache=miss
- LV0014 [FAIL] gold=Insufficient Basis pred=Quarantined/Out-of-Scope anchor=None bucket=E2 predicates=['nguoi_lao_dong', 'nguoi_su_dung_lao_dong'] cache=miss
- LV0015 [OK] gold=Concluded pred=Concluded anchor=LLD2019.D36 bucket=None predicates=['nguoi_lao_dong', 'nguoi_su_dung_lao_dong', 'hdld_khong_xac_dinh_thoi_han', 'lam_viec_du_12_thang'] cache=miss
- LV0016 [FAIL] gold=Refuted pred=Quarantined/Out-of-Scope anchor=None bucket=E2 predicates=['nguoi_lao_dong', 'nguoi_su_dung_lao_dong'] cache=miss
- LV0017 [FAIL] gold=Refuted pred=Concluded anchor=LLD2019.D39 bucket=E2 predicates=['lao_dong_nu_mang_thai', 'nguoi_lao_dong', 'nguoi_su_dung_lao_dong'] cache=miss
- LV0018 [FAIL] gold=Concluded pred=Quarantined/Out-of-Scope anchor=None bucket=E2 predicates=['nguoi_lao_dong', 'nguoi_su_dung_lao_dong'] cache=miss
- LV0019 [FAIL] gold=Insufficient Basis pred=Quarantined/Out-of-Scope anchor=None bucket=E2 predicates=['nguoi_su_dung_lao_dong'] cache=miss
- LV0020 [FAIL] gold=Refuted pred=Concluded anchor=LLD2019.D36 bucket=E3 predicates=['nguoi_lao_dong', 'nguoi_su_dung_lao_dong'] cache=miss
- LV0021 [FAIL] gold=Refuted pred=Quarantined/Out-of-Scope anchor=None bucket=E2 predicates=['nguoi_lao_dong', 'nguoi_su_dung_lao_dong'] cache=miss
- LV0022 [FAIL] gold=Concluded pred=Quarantined/Out-of-Scope anchor=None bucket=E2 predicates=['nguoi_lao_dong', 'nguoi_su_dung_lao_dong'] cache=miss
- LV0023 [OK] gold=Concluded pred=Concluded anchor=LLD2019.D35 bucket=None predicates=['nguoi_lao_dong', 'dang_nghi_thai_san', 'lam_viec_du_12_thang'] cache=miss
- LV0024 [FAIL] gold=Concluded pred=Refuted anchor=LLD2019.D36 bucket=E3 predicates=['nguoi_lao_dong', 'nguoi_su_dung_lao_dong', 'lao_dong_nu_mang_thai', 'dang_nghi_thai_san', 'lam_viec_du_12_thang'] cache=miss
- LV0025 [OK] gold=Refuted pred=Refuted anchor=LLD2019.D36 bucket=None predicates=['nguoi_lao_dong', 'nguoi_su_dung_lao_dong', 'lao_dong_nu_mang_thai'] cache=miss
- LV0026 [FAIL] gold=Refuted pred=Quarantined/Out-of-Scope anchor=None bucket=E2 predicates=['nguoi_lao_dong', 'nguoi_su_dung_lao_dong'] cache=miss
- LV0027 [OK] gold=Concluded pred=Concluded anchor=LLD2019.D36 bucket=None predicates=['nguoi_lao_dong', 'nguoi_su_dung_lao_dong', 'lam_viec_du_12_thang'] cache=miss
- LV0028 [FAIL] gold=Refuted pred=Quarantined/Out-of-Scope anchor=None bucket=E2 predicates=['nguoi_lao_dong', 'nguoi_su_dung_lao_dong'] cache=miss
- LV0029 [FAIL] gold=Insufficient Basis pred=Concluded anchor=LLD2019.D39 bucket=E3 predicates=['nguoi_lao_dong', 'lao_dong_nu_mang_thai', 'dang_nghi_thai_san', 'lam_viec_du_12_thang'] cache=miss
- LV0030 [OK] gold=Concluded pred=Concluded anchor=LLD2019.D35 bucket=None predicates=['nguoi_lao_dong', 'nguoi_su_dung_lao_dong', 'hdld_khong_xac_dinh_thoi_han', 'lam_viec_du_12_thang'] cache=miss
- LV0031 [FAIL] gold=Concluded pred=Refuted anchor=LLD2019.D37 bucket=E2 predicates=['lao_dong_nu_mang_thai', 'nguoi_su_dung_lao_dong', 'hdld_xac_dinh_thoi_han'] cache=miss
- LV0032 [OK] gold=Concluded pred=Concluded anchor=LLD2019.D35 bucket=None predicates=['nguoi_lao_dong', 'hdld_khong_xac_dinh_thoi_han'] cache=miss
- LV0033 [FAIL] gold=Refuted pred=Concluded anchor=LLD2019.D35 bucket=E3 predicates=['nguoi_lao_dong', 'nguoi_su_dung_lao_dong'] cache=miss
- LV0034 [OK] gold=Refuted pred=Refuted anchor=LLD2019.D37 bucket=None predicates=['nguoi_lao_dong', 'nguoi_su_dung_lao_dong', 'hdld_xac_dinh_thoi_han'] cache=miss
- LV0035 [FAIL] gold=Insufficient Basis pred=Refuted anchor=LLD2019.D37 bucket=E2 predicates=['nguoi_lao_dong', 'nguoi_su_dung_lao_dong', 'dang_nghi_thai_san'] cache=miss
- LV0036 [FAIL] gold=Refuted pred=Concluded anchor=LLD2019.D35 bucket=E2 predicates=['nguoi_lao_dong', 'hdld_xac_dinh_thoi_han', 'dang_nuoi_con_duoi_12_thang'] cache=miss
- LV0037 [OK] gold=Quarantined/Out-of-Scope pred=Quarantined/Out-of-Scope anchor=None bucket=None predicates=['nguoi_lao_dong', 'nguoi_su_dung_lao_dong'] cache=miss
- LV0038 [OK] gold=Quarantined/Out-of-Scope pred=Quarantined/Out-of-Scope anchor=None bucket=None predicates=['nguoi_lao_dong', 'nguoi_su_dung_lao_dong'] cache=miss
- LV0039 [OK] gold=Quarantined/Out-of-Scope pred=Quarantined/Out-of-Scope anchor=None bucket=None predicates=['nguoi_lao_dong', 'nguoi_su_dung_lao_dong'] cache=miss
- LV0040 [OK] gold=Quarantined/Out-of-Scope pred=Quarantined/Out-of-Scope anchor=None bucket=None predicates=['nguoi_lao_dong', 'nguoi_su_dung_lao_dong'] cache=miss
- LV0041 [OK] gold=Quarantined/Out-of-Scope pred=Quarantined/Out-of-Scope anchor=None bucket=None predicates=['nguoi_lao_dong', 'nguoi_su_dung_lao_dong'] cache=miss
- LV0042 [FAIL] gold=Quarantined/Out-of-Scope pred=Concluded anchor=LLD2019.D35 bucket=E3 predicates=['nguoi_lao_dong', 'nguoi_su_dung_lao_dong'] cache=miss
- LV0043 [OK] gold=Quarantined/Out-of-Scope pred=Quarantined/Out-of-Scope anchor=None bucket=None predicates=[] cache=miss
- LV0044 [OK] gold=Quarantined/Out-of-Scope pred=Quarantined/Out-of-Scope anchor=None bucket=None predicates=['nguoi_lao_dong', 'nguoi_su_dung_lao_dong'] cache=miss
- LV0045 [OK] gold=Quarantined/Out-of-Scope pred=Quarantined/Out-of-Scope anchor=None bucket=None predicates=['nguoi_lao_dong', 'nguoi_su_dung_lao_dong'] cache=miss
- LV0046 [OK] gold=Quarantined/Out-of-Scope pred=Quarantined/Out-of-Scope anchor=None bucket=None predicates=['nguoi_lao_dong', 'nguoi_su_dung_lao_dong', 'hdld_xac_dinh_thoi_han', 'lam_viec_du_12_thang'] cache=miss
- LV0047 [OK] gold=Quarantined/Out-of-Scope pred=Quarantined/Out-of-Scope anchor=None bucket=None predicates=['nguoi_lao_dong', 'du_tuoi_nghi_huu'] cache=miss
- LV0048 [OK] gold=Quarantined/Out-of-Scope pred=Quarantined/Out-of-Scope anchor=None bucket=None predicates=['nguoi_lao_dong', 'nguoi_su_dung_lao_dong'] cache=miss
- LV0049 [OK] gold=Quarantined/Out-of-Scope pred=Quarantined/Out-of-Scope anchor=None bucket=None predicates=['nguoi_lao_dong', 'nguoi_su_dung_lao_dong'] cache=miss
- LV0050 [OK] gold=Quarantined/Out-of-Scope pred=Quarantined/Out-of-Scope anchor=None bucket=None predicates=['nguoi_lao_dong', 'nguoi_su_dung_lao_dong', 'hdld_xac_dinh_thoi_han', 'du_tuoi_nghi_huu', 'du_dieu_kien_huong_luong_huu'] cache=miss
- LV0051 [FAIL] gold=Quarantined/Out-of-Scope pred=Concluded anchor=LLD2019.D35 bucket=E3 predicates=['nguoi_lao_dong', 'nguoi_su_dung_lao_dong'] cache=miss
- LV0052 [OK] gold=Quarantined/Out-of-Scope pred=Quarantined/Out-of-Scope anchor=None bucket=None predicates=['nguoi_lao_dong', 'nguoi_su_dung_lao_dong'] cache=miss
- LV0053 [OK] gold=Quarantined/Out-of-Scope pred=Quarantined/Out-of-Scope anchor=None bucket=None predicates=['nguoi_lao_dong', 'nguoi_su_dung_lao_dong', 'hdld_xac_dinh_thoi_han'] cache=miss
- LV0054 [OK] gold=Quarantined/Out-of-Scope pred=Quarantined/Out-of-Scope anchor=None bucket=None predicates=['nguoi_lao_dong', 'nguoi_su_dung_lao_dong'] cache=miss
- LV0055 [OK] gold=Quarantined/Out-of-Scope pred=Quarantined/Out-of-Scope anchor=None bucket=None predicates=['nguoi_lao_dong'] cache=miss
- LV0056 [FAIL] gold=Quarantined/Out-of-Scope pred=Concluded anchor=LLD2019.D35 bucket=E3 predicates=['nguoi_lao_dong', 'nguoi_su_dung_lao_dong', 'hdld_xac_dinh_thoi_han', 'lao_dong_nu_mang_thai'] cache=miss
