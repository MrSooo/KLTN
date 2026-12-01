# End-to-End Evaluation: LuatVietnam Labor QA

**Dataset:** /mnt/e/KLTN/data/labor/eval_luatvietnam_e2e.jsonl  
**Program:** /mnt/e/KLTN/data/processed/a9_lld2019_labor.pl  
**Total cases:** 56

## Side-by-Side Comparison

| Metric | Config A: Keyword + s(CASP) | Config B: LLM + s(CASP) |
|--------|----------------------------|------------------------|
| Overall (N=56) | 31/56 = 55.4% | 32/56 = 57.1% |
| In-Scope (n=36) | 15/36 = 41.7% | 15/36 = 41.7% |
| Out-of-Scope (n=20) | 16/20 = 80.0% | 17/20 = 85.0% |

## E1-E4 Failure Breakdown

| Bucket | Config A | Config B |
|--------|----------|----------|
| E1 | 3 | 0 |
| E2 | 6 | 9 |
| E3 | 16 | 15 |

## Per-Case Results (Config A)

- LV0001 [OK] gold=Refuted pred=Refuted anchor=LLD2019.D37 bucket=None predicates=['hdld_xac_dinh_thoi_han', 'nguoi_su_dung_lao_dong']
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
- LV0012 [FAIL] gold=Refuted pred=Concluded anchor=LLD2019.D36 bucket=E3 predicates=['nguoi_su_dung_lao_dong']
- LV0013 [FAIL] gold=Refuted pred=Concluded anchor=LLD2019.D36 bucket=E3 predicates=['nguoi_su_dung_lao_dong']
- LV0014 [FAIL] gold=Insufficient Basis pred=Quarantined/Out-of-Scope anchor=None bucket=E2 predicates=['nguoi_su_dung_lao_dong']
- LV0015 [OK] gold=Concluded pred=Concluded anchor=LLD2019.D36 bucket=None predicates=['hdld_khong_xac_dinh_thoi_han', 'nguoi_su_dung_lao_dong']
- LV0016 [FAIL] gold=Refuted pred=Concluded anchor=LLD2019.D39 bucket=E3 predicates=['nguoi_su_dung_lao_dong']
- LV0017 [FAIL] gold=Refuted pred=Concluded anchor=LLD2019.D35 bucket=E3 predicates=['dang_nghi_thai_san', 'nguoi_su_dung_lao_dong']
- LV0018 [FAIL] gold=Concluded pred=Quarantined/Out-of-Scope anchor=None bucket=E1 predicates=[]
- LV0019 [FAIL] gold=Insufficient Basis pred=Quarantined/Out-of-Scope anchor=None bucket=E1 predicates=[]
- LV0020 [FAIL] gold=Refuted pred=Concluded anchor=LLD2019.D36 bucket=E3 predicates=['nguoi_su_dung_lao_dong']
- LV0021 [FAIL] gold=Refuted pred=Quarantined/Out-of-Scope anchor=None bucket=E2 predicates=['nguoi_su_dung_lao_dong']
- LV0022 [FAIL] gold=Concluded pred=Quarantined/Out-of-Scope anchor=None bucket=E1 predicates=[]
- LV0023 [OK] gold=Concluded pred=Concluded anchor=LLD2019.D35 bucket=None predicates=['dang_nghi_thai_san']
- LV0024 [FAIL] gold=Concluded pred=Refuted anchor=LLD2019.D36 bucket=E3 predicates=['dang_nghi_thai_san', 'dang_nuoi_con_duoi_12_thang', 'nguoi_su_dung_lao_dong']
- LV0025 [OK] gold=Refuted pred=Refuted anchor=LLD2019.D36 bucket=None predicates=['dang_nghi_thai_san', 'nguoi_su_dung_lao_dong']
- LV0026 [FAIL] gold=Refuted pred=Concluded anchor=LLD2019.D169 bucket=E3 predicates=['nguoi_su_dung_lao_dong']
- LV0027 [OK] gold=Concluded pred=Concluded anchor=LLD2019.D36 bucket=None predicates=['nguoi_su_dung_lao_dong']
- LV0028 [FAIL] gold=Refuted pred=Concluded anchor=LLD2019.D36 bucket=E2 predicates=['nguoi_su_dung_lao_dong', 'tu_y_bo_viec_5_ngay']
- LV0029 [FAIL] gold=Insufficient Basis pred=Refuted anchor=LLD2019.D36 bucket=E2 predicates=['dang_nghi_thai_san', 'nguoi_su_dung_lao_dong']
- LV0030 [OK] gold=Concluded pred=Concluded anchor=LLD2019.D36 bucket=None predicates=['nguoi_su_dung_lao_dong']
- LV0031 [FAIL] gold=Concluded pred=Refuted anchor=LLD2019.D37 bucket=E2 predicates=['dang_nghi_thai_san']
- LV0032 [OK] gold=Concluded pred=Concluded anchor=LLD2019.D35 bucket=None predicates=['hdld_khong_xac_dinh_thoi_han']
- LV0033 [FAIL] gold=Refuted pred=Concluded anchor=LLD2019.D35 bucket=E3 predicates=['nguoi_su_dung_lao_dong']
- LV0034 [OK] gold=Refuted pred=Refuted anchor=LLD2019.D37 bucket=None predicates=[]
- LV0035 [FAIL] gold=Insufficient Basis pred=Refuted anchor=LLD2019.D36 bucket=E3 predicates=['dang_nghi_thai_san', 'nguoi_su_dung_lao_dong']
- LV0036 [OK] gold=Refuted pred=Refuted anchor=LLD2019.D37 bucket=None predicates=['dang_nuoi_con_duoi_12_thang']
- LV0037 [OK] gold=Quarantined/Out-of-Scope pred=Quarantined/Out-of-Scope anchor=None bucket=None predicates=[]
- LV0038 [OK] gold=Quarantined/Out-of-Scope pred=Quarantined/Out-of-Scope anchor=None bucket=None predicates=[]
- LV0039 [OK] gold=Quarantined/Out-of-Scope pred=Quarantined/Out-of-Scope anchor=None bucket=None predicates=['nguoi_su_dung_lao_dong', 'om_dau_dang_dieu_tri']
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

- LV0001 [OK] gold=Refuted pred=Refuted anchor=LLD2019.D37 bucket=None predicates=['nguoi_lao_dong', 'nguoi_su_dung_lao_dong', 'hdld_xac_dinh_thoi_han'] cache=hit
- LV0002 [OK] gold=Concluded pred=Concluded anchor=LLD2019.D46 bucket=None predicates=['nguoi_lao_dong', 'nguoi_su_dung_lao_dong', 'lam_viec_du_12_thang'] cache=hit
- LV0003 [OK] gold=Concluded pred=Concluded anchor=LLD2019.D36 bucket=None predicates=['nguoi_lao_dong', 'nguoi_su_dung_lao_dong', 'tu_y_bo_viec_5_ngay'] cache=hit
- LV0004 [OK] gold=Concluded pred=Concluded anchor=LLD2019.D35 bucket=None predicates=['nguoi_lao_dong', 'nguoi_su_dung_lao_dong', 'hdld_xac_dinh_thoi_han'] cache=hit
- LV0005 [OK] gold=Concluded pred=Concluded anchor=LLD2019.D35 bucket=None predicates=['nguoi_lao_dong', 'nguoi_su_dung_lao_dong', 'hdld_xac_dinh_thoi_han'] cache=hit
- LV0006 [FAIL] gold=Refuted pred=Concluded anchor=LLD2019.D35 bucket=E3 predicates=['nguoi_lao_dong', 'nguoi_su_dung_lao_dong', 'hdld_xac_dinh_thoi_han'] cache=hit
- LV0007 [FAIL] gold=Refuted pred=Concluded anchor=LLD2019.D35 bucket=E3 predicates=['nguoi_lao_dong', 'nguoi_su_dung_lao_dong', 'lam_viec_du_12_thang'] cache=hit
- LV0008 [OK] gold=Concluded pred=Concluded anchor=LLD2019.D36 bucket=None predicates=['nguoi_lao_dong', 'nguoi_su_dung_lao_dong', 'lam_viec_du_12_thang'] cache=hit
- LV0009 [OK] gold=Concluded pred=Concluded anchor=LLD2019.D35 bucket=None predicates=['nguoi_lao_dong', 'nguoi_su_dung_lao_dong', 'lam_viec_du_12_thang'] cache=hit
- LV0010 [FAIL] gold=Refuted pred=Concluded anchor=LLD2019.D35 bucket=E3 predicates=['nguoi_lao_dong', 'nguoi_su_dung_lao_dong'] cache=hit
- LV0011 [OK] gold=Concluded pred=Concluded anchor=LLD2019.D36 bucket=None predicates=['nguoi_lao_dong', 'nguoi_su_dung_lao_dong'] cache=hit
- LV0012 [FAIL] gold=Refuted pred=Concluded anchor=LLD2019.D36 bucket=E3 predicates=['nguoi_lao_dong', 'nguoi_su_dung_lao_dong', 'hdld_khong_xac_dinh_thoi_han'] cache=hit
- LV0013 [FAIL] gold=Refuted pred=Concluded anchor=LLD2019.D36 bucket=E3 predicates=['nguoi_lao_dong', 'nguoi_su_dung_lao_dong'] cache=hit
- LV0014 [FAIL] gold=Insufficient Basis pred=Quarantined/Out-of-Scope anchor=None bucket=E2 predicates=['nguoi_lao_dong', 'nguoi_su_dung_lao_dong'] cache=hit
- LV0015 [OK] gold=Concluded pred=Concluded anchor=LLD2019.D36 bucket=None predicates=['nguoi_lao_dong', 'nguoi_su_dung_lao_dong', 'hdld_khong_xac_dinh_thoi_han', 'lam_viec_du_12_thang'] cache=hit
- LV0016 [FAIL] gold=Refuted pred=Concluded anchor=LLD2019.D39 bucket=E3 predicates=['nguoi_lao_dong', 'nguoi_su_dung_lao_dong'] cache=hit
- LV0017 [FAIL] gold=Refuted pred=Concluded anchor=LLD2019.D35 bucket=E3 predicates=['lao_dong_nu_mang_thai', 'nguoi_lao_dong', 'nguoi_su_dung_lao_dong'] cache=hit
- LV0018 [FAIL] gold=Concluded pred=Quarantined/Out-of-Scope anchor=None bucket=E2 predicates=['nguoi_lao_dong', 'nguoi_su_dung_lao_dong'] cache=hit
- LV0019 [FAIL] gold=Insufficient Basis pred=Quarantined/Out-of-Scope anchor=None bucket=E2 predicates=['nguoi_su_dung_lao_dong'] cache=hit
- LV0020 [FAIL] gold=Refuted pred=Concluded anchor=LLD2019.D36 bucket=E3 predicates=['nguoi_lao_dong', 'nguoi_su_dung_lao_dong'] cache=hit
- LV0021 [FAIL] gold=Refuted pred=Quarantined/Out-of-Scope anchor=None bucket=E2 predicates=['nguoi_lao_dong', 'nguoi_su_dung_lao_dong'] cache=hit
- LV0022 [FAIL] gold=Concluded pred=Quarantined/Out-of-Scope anchor=None bucket=E2 predicates=['nguoi_lao_dong', 'nguoi_su_dung_lao_dong'] cache=hit
- LV0023 [OK] gold=Concluded pred=Concluded anchor=LLD2019.D35 bucket=None predicates=['nguoi_lao_dong', 'dang_nghi_thai_san', 'lam_viec_du_12_thang'] cache=hit
- LV0024 [FAIL] gold=Concluded pred=Refuted anchor=LLD2019.D36 bucket=E3 predicates=['nguoi_lao_dong', 'nguoi_su_dung_lao_dong', 'lao_dong_nu_mang_thai', 'dang_nghi_thai_san', 'lam_viec_du_12_thang'] cache=hit
- LV0025 [OK] gold=Refuted pred=Refuted anchor=LLD2019.D36 bucket=None predicates=['nguoi_lao_dong', 'nguoi_su_dung_lao_dong', 'lao_dong_nu_mang_thai'] cache=hit
- LV0026 [FAIL] gold=Refuted pred=Concluded anchor=LLD2019.D169 bucket=E3 predicates=['nguoi_lao_dong', 'nguoi_su_dung_lao_dong'] cache=hit
- LV0027 [OK] gold=Concluded pred=Concluded anchor=LLD2019.D36 bucket=None predicates=['nguoi_lao_dong', 'nguoi_su_dung_lao_dong', 'lam_viec_du_12_thang'] cache=hit
- LV0028 [FAIL] gold=Refuted pred=Quarantined/Out-of-Scope anchor=None bucket=E2 predicates=['nguoi_lao_dong', 'nguoi_su_dung_lao_dong'] cache=hit
- LV0029 [FAIL] gold=Insufficient Basis pred=Refuted anchor=LLD2019.D36 bucket=E2 predicates=['nguoi_lao_dong', 'lao_dong_nu_mang_thai', 'dang_nghi_thai_san', 'lam_viec_du_12_thang'] cache=hit
- LV0030 [OK] gold=Concluded pred=Concluded anchor=LLD2019.D36 bucket=None predicates=['nguoi_lao_dong', 'nguoi_su_dung_lao_dong', 'hdld_khong_xac_dinh_thoi_han', 'lam_viec_du_12_thang'] cache=hit
- LV0031 [FAIL] gold=Concluded pred=Refuted anchor=LLD2019.D37 bucket=E2 predicates=['lao_dong_nu_mang_thai', 'nguoi_su_dung_lao_dong', 'hdld_xac_dinh_thoi_han'] cache=hit
- LV0032 [OK] gold=Concluded pred=Concluded anchor=LLD2019.D35 bucket=None predicates=['nguoi_lao_dong', 'hdld_khong_xac_dinh_thoi_han'] cache=hit
- LV0033 [FAIL] gold=Refuted pred=Concluded anchor=LLD2019.D35 bucket=E3 predicates=['nguoi_lao_dong', 'nguoi_su_dung_lao_dong'] cache=hit
- LV0034 [OK] gold=Refuted pred=Refuted anchor=LLD2019.D37 bucket=None predicates=['nguoi_lao_dong', 'nguoi_su_dung_lao_dong', 'hdld_xac_dinh_thoi_han'] cache=hit
- LV0035 [FAIL] gold=Insufficient Basis pred=Refuted anchor=LLD2019.D36 bucket=E3 predicates=['nguoi_lao_dong', 'nguoi_su_dung_lao_dong', 'dang_nghi_thai_san'] cache=hit
- LV0036 [FAIL] gold=Refuted pred=Concluded anchor=LLD2019.D35 bucket=E2 predicates=['nguoi_lao_dong', 'hdld_xac_dinh_thoi_han', 'dang_nuoi_con_duoi_12_thang'] cache=hit
- LV0037 [OK] gold=Quarantined/Out-of-Scope pred=Quarantined/Out-of-Scope anchor=None bucket=None predicates=['nguoi_lao_dong', 'nguoi_su_dung_lao_dong'] cache=hit
- LV0038 [OK] gold=Quarantined/Out-of-Scope pred=Quarantined/Out-of-Scope anchor=None bucket=None predicates=['nguoi_lao_dong', 'nguoi_su_dung_lao_dong'] cache=hit
- LV0039 [OK] gold=Quarantined/Out-of-Scope pred=Quarantined/Out-of-Scope anchor=None bucket=None predicates=['nguoi_lao_dong', 'nguoi_su_dung_lao_dong'] cache=hit
- LV0040 [OK] gold=Quarantined/Out-of-Scope pred=Quarantined/Out-of-Scope anchor=None bucket=None predicates=['nguoi_lao_dong', 'nguoi_su_dung_lao_dong'] cache=hit
- LV0041 [OK] gold=Quarantined/Out-of-Scope pred=Quarantined/Out-of-Scope anchor=None bucket=None predicates=['nguoi_lao_dong', 'nguoi_su_dung_lao_dong'] cache=hit
- LV0042 [FAIL] gold=Quarantined/Out-of-Scope pred=Concluded anchor=LLD2019.D35 bucket=E3 predicates=['nguoi_lao_dong', 'nguoi_su_dung_lao_dong'] cache=hit
- LV0043 [OK] gold=Quarantined/Out-of-Scope pred=Quarantined/Out-of-Scope anchor=None bucket=None predicates=[] cache=hit
- LV0044 [OK] gold=Quarantined/Out-of-Scope pred=Quarantined/Out-of-Scope anchor=None bucket=None predicates=['nguoi_lao_dong', 'nguoi_su_dung_lao_dong'] cache=hit
- LV0045 [OK] gold=Quarantined/Out-of-Scope pred=Quarantined/Out-of-Scope anchor=None bucket=None predicates=['nguoi_lao_dong', 'nguoi_su_dung_lao_dong'] cache=hit
- LV0046 [OK] gold=Quarantined/Out-of-Scope pred=Quarantined/Out-of-Scope anchor=None bucket=None predicates=['nguoi_lao_dong', 'nguoi_su_dung_lao_dong', 'hdld_xac_dinh_thoi_han', 'lam_viec_du_12_thang'] cache=hit
- LV0047 [OK] gold=Quarantined/Out-of-Scope pred=Quarantined/Out-of-Scope anchor=None bucket=None predicates=['nguoi_lao_dong', 'du_tuoi_nghi_huu'] cache=hit
- LV0048 [OK] gold=Quarantined/Out-of-Scope pred=Quarantined/Out-of-Scope anchor=None bucket=None predicates=['nguoi_lao_dong', 'nguoi_su_dung_lao_dong'] cache=hit
- LV0049 [OK] gold=Quarantined/Out-of-Scope pred=Quarantined/Out-of-Scope anchor=None bucket=None predicates=['nguoi_lao_dong', 'nguoi_su_dung_lao_dong'] cache=hit
- LV0050 [OK] gold=Quarantined/Out-of-Scope pred=Quarantined/Out-of-Scope anchor=None bucket=None predicates=['nguoi_lao_dong', 'nguoi_su_dung_lao_dong', 'hdld_xac_dinh_thoi_han', 'du_tuoi_nghi_huu', 'du_dieu_kien_huong_luong_huu'] cache=hit
- LV0051 [FAIL] gold=Quarantined/Out-of-Scope pred=Concluded anchor=LLD2019.D35 bucket=E3 predicates=['nguoi_lao_dong', 'nguoi_su_dung_lao_dong'] cache=hit
- LV0052 [OK] gold=Quarantined/Out-of-Scope pred=Quarantined/Out-of-Scope anchor=None bucket=None predicates=['nguoi_lao_dong', 'nguoi_su_dung_lao_dong'] cache=hit
- LV0053 [OK] gold=Quarantined/Out-of-Scope pred=Quarantined/Out-of-Scope anchor=None bucket=None predicates=['nguoi_lao_dong', 'nguoi_su_dung_lao_dong', 'hdld_xac_dinh_thoi_han'] cache=hit
- LV0054 [OK] gold=Quarantined/Out-of-Scope pred=Quarantined/Out-of-Scope anchor=None bucket=None predicates=['nguoi_lao_dong', 'nguoi_su_dung_lao_dong'] cache=hit
- LV0055 [OK] gold=Quarantined/Out-of-Scope pred=Quarantined/Out-of-Scope anchor=None bucket=None predicates=['nguoi_lao_dong'] cache=hit
- LV0056 [FAIL] gold=Quarantined/Out-of-Scope pred=Concluded anchor=LLD2019.D35 bucket=E3 predicates=['nguoi_lao_dong', 'nguoi_su_dung_lao_dong', 'hdld_xac_dinh_thoi_han', 'lao_dong_nu_mang_thai'] cache=hit
