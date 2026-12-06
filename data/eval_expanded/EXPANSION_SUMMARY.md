# Eval Expanded — Summary

**Total items:** 78

## Label Distribution

| Label | Count |
|---|---|
| ket_luan_duoc | 34 |
| bi_bac | 24 |
| chua_du_can_cu | 11 |
| khong_tra_loi | 9 |

## Temporal Split

| Period | Count |
|---|---|
| null (current) | 65 |
| Pre-2021 (BLLĐ 2012) | 7 |
| Post-2021 (BLLĐ 2019) | 6 |

## Source Domains

- https://baohiemxahoi.gov.vn
- https://dichvucong.gov.vn
- https://luatduonggia.vn
- https://luatminhkhue.vn
- https://molisa.gov.vn
- https://thuvienphapluat.vn

## Distinct BLLĐ 2019 Articles

53 articles: D20, D25, D26, D31, D34, D35, D36, D37, D39, D41, D42, D44, D48, D53, D96, D98, D99, D101, D102, D103, D104, D105, D107, D108, D111, D112, D113, D114, D115, D116, D119, D122, D123, D124, D125, D127, D128, D130, D138, D139, D143, D145, D146, D147, D149, D152, D155, D169, D177, D198, D200, D204, D207

## Deduplication Results

- Internal duplicates found: 4 (X-036/X-071/X-075 cluster, X-074/X-078 pair)
- Items dropped by merge_and_dedup: 3
- Cross-corpus overlaps with data/eval_dev/: 1 (X-047 quấy rối tình dục)

### Overlap Check vs data/eval_dev/

- 1 near-match found: X-047 (quấy rối tình dục) has Jaccard 0.66 overlap with eval_dev blld_questions
- No exact (nguon_url, ma_cau_hoi) collisions detected
- All 84 ma_cau_hoi IDs (MS-CI-001 through MS-CI-084) are unique

### Notes

- 78 items generated from 84 curated items (6 removed by generate_eval_expanded.py substring dedup)
- merge_and_dedup.py --dry-run identifies 4 additional near-duplicate pairs
- All sources are non-luatvietnam.vn Vietnamese legal/government domains
