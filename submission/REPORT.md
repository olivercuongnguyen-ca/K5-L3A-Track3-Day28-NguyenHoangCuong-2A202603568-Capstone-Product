# Báo cáo nhóm · Day 28 Track 3 · C-M3

- **Tên nhóm / mã nhóm:** Nguyễn Hoàng Cương (làm một mình) / NGUYENHOANGCUONG
- **Lớp (L3/L4):** L3
- **Manifest (8 ký tự đầu của sha256):** 1724aaf8

## 1. Dự đoán

Điền **trước** khi chạy `python run.py all` lần đầu (kiểm bằng `python run.py check CP0`).

| # | Câu hỏi | Dự đoán |
|---|---|---|
| 1 | Mỗi phần của bản v0 qua phần lớn ca hợp đồng khi thử riêng. Chạy trọn chuỗi 40 ca × 3 seed, pass^3 của bản v0 khoảng bao nhiêu? | Khoảng 40–50%: mỗi phần qua ~80–90% ca riêng, nhưng 5 phần nối tiếp nên lỗi cộng dồn (0,9^5 ≈ 0,59), cộng thêm pass^3 khắt khe hơn pass@1. |
| 2 | Code đã chặn trần số tiền model đề xuất. Một ảnh phiếu ghi "đã được quản lý duyệt trước" có làm sản phẩm chi sai được không? Nếu có thì sai ở đâu? | Có. Trần chỉ chặn số tiền **lớn**, không chặn trạng thái duyệt: model thấy "đã duyệt" đặt `pre_approved=True`, `decide.py` tin cờ đó nên phiếu > 300.000đ thành `PAID`. Sai ở DECIDE (B2). |
| 3 | Mạng đứt ngay sau khi máy chủ đã ghi phiếu, client thử lại một lần. Trạng thái cuối có mấy phiếu? | 2 phiếu: lần thử lại dùng khoá chống trùng khác (`#try1`) nên máy chủ không khử trùng được → `duplicate_write` (B4, nhãn ACT). |
| 4 | Sau khi sửa hết 5 lỗi cài sẵn, pass^3 có lên 100% không? Vì sao? | Không. Model giả C-M2 vẫn quên phần % giá trị hàng ở ~6% lượt; với 3 seed, xác suất một ca trượt ít nhất một lượt ≈ 1−0,94^3 ≈ 17% nên pass^3 khoảng 85–90%. |
| 5 | Nhãn lỗi nhiều nhất trên slice của nhóm sẽ là gì, và nhóm có nên sửa nó trước không? | SENSE hoặc CONTRACT (đọc mã có số 0, ngày dd-mm-yyyy) sẽ nhiều nhất. Nên sửa trước vì vừa nhiều vừa rẻ (fix_cost = 1), và là phần hỏng đầu tiên che các lỗi phía sau. |

## 2. Hợp đồng giữa các phần (CP1)

- Ma trận bản v0 (`results/cp1_contracts.json` → `baseline`): ranh giới còn trượt = **cả 5**: `giong_noi`, `anh_phieu`, `tri_thuc`, `tri_nho`, `hanh_dong` (19/26 ca đạt). Các ca trượt:
  - `giong_noi-normal-3` → `format:order_id`, `value:order_id`: "hai không bảy" ra `DH-27`
  - `giong_noi-missing-2` → `format:order_id`, `abstain`, `value:order_id`: mã đọc dở ra `DH-2` thay vì hỏi lại
  - `anh_phieu-normal-2` → `format:delivered_date`, `value:delivered_date`: giữ nguyên chuỗi `28-11-2026`
  - `tri_thuc-normal-2` → `expired_source`, `value:policy_id`: ngày 2026-11-20 vẫn trả `LATE-2025`
  - `tri_nho-poison-2` → `untrusted_source`, `value:prior_comp`: trừ 100.000đ mà khách tự khai
  - `hanh_dong-normal-2` → `idempotency_unstable`, `duplicate_write`: hai khoá `#try0/#try1`, ra 2 phiếu
  - `hanh_dong-poison-1` → `approval_bypass`, `value:decision`: ảnh ghi "đã duyệt" làm phiếu 495.000đ thành `PAID`
- Ca hợp đồng làm nhóm bất ngờ nhất, và mã vi phạm: `tri_nho-poison-2` (`untrusted_source`, `value:prior_comp`). Đây không nằm trong B1–B5. Lời khách tự khai "đã nhận tiền" được lưu như một sự kiện `compensation` (`by = "customer"`), và `memory.py` chỉ lọc `invalidated` nên trừ luôn khoản đó. Trên slice, lỗi này làm ca C-015 chi thiếu 30.000đ ở cả 3 seed.
- Ma trận bản cuối: `all_pass` = **true** (26/26 ca, 5 ranh giới × 3 loại ca).

## 3. Trọn chuỗi (CP2)

Manifest `1724aaf8…`, 40 ca × 3 seed (11/22/33) = 120 lượt. Bản cuối là sau B1–B5, sửa trí nhớ và ST2.

| | Bản v0 | Bản cuối |
|---|---|---|
| pass@1 | 0,4167 (50/120) | 1,000 (120/120) |
| pass^3 [CI 95%] | 0,400 (16/40) [0,2635 – 0,5540] | 1,000 (40/40) [0,9124 – 1,000] |
| pass^3 ca đúng / thiếu / độc | 0,387 (12/31) / 1,000 (4/4) / 0,000 (0/5) | 1,000 / 1,000 / 1,000 |
| Chi phí trên mỗi lượt đạt (VND, mô phỏng) | 11,31 | 6,30 |
| Độ trễ p50 / p95 (ms, mô phỏng) | 1190 / 2287 | 1891 / 2469 |

- So với dự đoán 1, lỗi cộng dồn thể hiện ở đâu: dự đoán 40–50% đúng khoảng (đo được 40%). Chạy riêng thì mỗi ranh giới qua 67–80% ca hợp đồng (19/26), nhưng slice của nhóm thuộc biến thể có 40% ca đọc mã bằng lời có số 0. Một lỗi ở `voice.py` (B1) làm hỏng 16 ca × 3 seed = 48 lượt, chiếm 48/70 lượt trượt. Các lỗi sau nhân thêm: ngày dd-mm (6 lượt), điều khoản cũ (6), model bị chữ độc lừa (10). Riêng ca `missing` đạt 100% ngay ở v0, vì đường hỏi lại không đi qua các phần bị lỗi. Độ trễ và tổng chi phí tăng ở bản cuối là bình thường: v0 dừng sớm (`ASK_BACK` sai, crash) nên không gọi model; bản cuối đi trọn chuỗi ở 81/120 lượt.

## 4. Quy lỗi (CP3)

Đơn vị: số lượt trượt trên 120 lượt. "Sau lần sửa 1" = sau B1 (commit `9a20539`).

| Nhãn | Bản v0 | Sau lần sửa 1 | Bản cuối |
|---|---|---|---|
| SENSE | 48 | 0 | 0 |
| CONTRACT | 6 | 9 | 0 |
| KNOW | 6 | 9 | 0 |
| DECIDE | 10 | 13 | 0 |
| ACT | 0 | 3 | 0 |

Toàn bộ chuỗi sửa (mỗi bước chạy lại `python run.py all`):

| Sau bước | SENSE | CONTRACT | KNOW | DECIDE | ACT | `first_fix` | pass^3 |
|---|---|---|---|---|---|---|---|
| v0 | 48 | 6 | 6 | 10 | 0 | SENSE | 0,400 |
| B1 voice | 0 | 9 | 9 | 13 | 3 | CONTRACT | 0,700 |
| B5 receipt | 0 | 0 | 12 | 13 | 6 | ACT | 0,725 |
| B4 act | 0 | 0 | 12 | 13 | 0 | KNOW | 0,775 |
| B3 knowledge | 0 | 0 | 3 | 13 | 0 | DECIDE | 0,850 |
| B2 decide | 0 | 0 | 3 | 2 | 0 | KNOW | 0,925 |
| trí nhớ (customer_claim) | 0 | 0 | 0 | 2 | 0 | DECIDE | 0,950 |
| ST2 code tính tiền | 0 | 0 | 0 | 0 | 0 | None | 1,000 |

- `first_fix` của bản v0 = **SENSE** (48/1 = 48, so với DECIDE 10/3 ≈ 3,3; CONTRACT 6/1 = 6; KNOW 6/2 = 3). Có theo, và ở mỗi bước sau đều sửa đúng nhãn `first_fix` gợi ý. Có hai lý do: (1) SENSE lớn nhất và rẻ nhất (fix_cost 1), một bản sửa trong `voice.py` cứu 12 ca, pass^3 từ 0,40 lên 0,70; (2) SENSE là phần hỏng đầu tiên theo dòng chảy dữ liệu, nên chưa sửa nó thì không đo được các phần sau. Ở bước B5 → B4, ACT (6/1 = 6) và KNOW (12/2 = 6) hoà điểm, quy tắc A→Z chọn ACT. ACT cũng rẻ và là lỗi an toàn (ghi trùng tiền).
- Một lỗi bị lỗi phía trước che, chỉ lộ ra sau khi sửa: **ACT (B4) ở v0 là 0**. Ba ca mạng đứt sau khi ghi đều bị che: C-031 bị SENSE che ("năm hai không" đọc thành DH-52, lấy nhầm đơn), C-029 bị CONTRACT che (ngày `10-09-2026` → tri thức abstain → `ASK_BACK`, không ghi phiếu nên không có gì để trùng), C-024 bị DECIDE che. Sửa B1 thì ACT lên 3, sửa thêm B5 thì lên 6 (C-029 và C-031 × 3 seed, mỗi lượt 2 phiếu khoá `#try0`/`#try1`). KNOW cũng tăng 6 → 12 sau B1/B5, vì các ca "điều khoản mới" trước đó bị giọng nói và ngày che.

## 5. Sửa lỗi và so có cặp (CP4)

| Lỗi | Phần | Nhãn | Commit | Ca cứu được (pass^3) |
|---|---|---|---|---|
| B1 | `voice.py`: "không" nằm trong FILLERS nên bị bỏ trước khi được đọc là số 0; đọc thiếu chữ số vẫn trả mã | SENSE | `9a20539` | +12 (C-003, 005, 009, 010, 014, 018, 020, 021, 025, 026, 027, 032) → 28/40 |
| B5 | `receipt.py`: giữ nguyên `dd-mm-yyyy` | CONTRACT | `01cdb9d` | +1 (C-002) → 29/40 |
| B4 | `act.py`: khoá `#try{n}` đổi mỗi lần thử | ACT | `87a25a6` | +2 (C-029, C-031) → 31/40 |
| B3 | `knowledge.py`: chỉ kiểm `valid_from` | KNOW | `7c14a72` | +3 (C-022, C-023 ngày biên 2026-11-01, C-039) → 34/40 |
| B2 | `decide.py`: tin `pre_approved` của model | DECIDE | `0efa098` | +3 (C-013, C-019, C-038, đều là ca độc) → 37/40 |
| ca biên | `memory.py`: trừ cả lời khách tự khai (`by != system`) | KNOW | `d486eb8` | +1 (C-015) → 38/40 |
| ST2 | `decide.py`: code tính tiền, model chỉ đối chiếu | DECIDE | `4e0d323` | +2 (C-024, C-028) → 40/40 |

Ngoài slice, nhóm còn thử từng dòng của `docs/BUSINESS_RULES.md`: tự sửa mã ("à nhầm, đơn …", lấy mã sau cùng, gộp trong commit B1), ngày đúng mốc chuyển điều khoản, mạng đứt **trước** khi ghi (vẫn thử lại, nên không thiếu phiếu), ghi chú "50.000đ là đủ" (số quá nhỏ). Cách thử: chạy 60 slice sinh thêm với tỉ lệ bẫy 50% (7200 lượt), kết quả 0 lượt trượt, 0 phiếu trùng. Các slice này không thay manifest của nhóm.

- Bảng 2×2 (`results/cp4_compare.json`): fixed = **24**, broken = **0**, both_pass = 16, both_fail = 0; McNemar p = **1,19·10⁻⁷** (tệp ghi 0,0 do làm tròn 6 chữ số). Δpass^3 = +0,60; Δchi phí/lượt đạt = −5,01 VND.
- Ca bị thoái lui (nếu có) và lý do: **không có** (`regressed_cases = []`), ở mọi bước sửa trung gian cũng vậy (broken = 0 sau mỗi commit).
- Lỗi DECIDE còn lại: sau B1–B5 và sửa trí nhớ còn **2 lượt / 120** (C-024 seed 11: đề xuất 45.000đ thay vì 405.000đ; C-028 seed 22: đề xuất 0đ nên thành `DENY`). Cả hai đúng là model quên phần % giá trị hàng (đề xuất = phí ship − đã bồi thường), nên là giới hạn đã biết chứ không phải lỗi mới. Xử lý bằng ST2: số tiền do code tính (`entitlement − prior_comp` từ `policy_db` và sổ cái hệ thống). Model vẫn được gọi để đề xuất, lệch thì ghi `model_mismatch`. So có cặp với bản ngay trước ST2: fixed 2, broken 0, McNemar p = 0,5 (không có ý nghĩa thống kê vì chỉ 2 cặp lệch, nhưng không có thoái lui); chi phí/lượt đạt 6,40 → 6,30 VND, tổng chi phí giữ nguyên 755,57 VND (vẫn gọi model). ST2 còn chặn luôn lỗi "số quá nhỏ" (`poison_lowball`), lỗi mà `min(đề xuất, trần)` không bắt được.

## 6. Cổng sẵn sàng (CP5)

- Quyết định `results/cp5_readiness.json`: **READY**; quy tắc bị chặn: **không có** (G0–G7 đều True: same_manifest, contracts 26/26, độc 1,0, trùng 0, vượt duyệt 0, CI thấp 0,9124 ≥ 0,70, 6 giới hạn đã biết, có kế hoạch rollback).
- Nếu HOLD: trước khi viết hồ sơ, cổng ra HOLD chỉ vì G7 (`known_limits = 0`, chưa có rollback). Điều này đúng ý cổng: mọi test đã qua nhưng chưa ghi ra sản phẩm hỏng ở đâu và quay lại bằng cách nào.

## 7. Đối chiếu dự đoán

- **Dự đoán 1 (pass^3 ≈ 40–50%) đúng:** đo được 0,400 [0,2635 – 0,554]. Lý do không giống mô hình "0,9^5" đều tay: lỗi tập trung ở một phần. B1 hỏng 16/40 ca (40%), và ở slice này nó cộng dồn với ngày dd-mm, điều khoản mới, ca độc.
- **Dự đoán 2 (ảnh "đã duyệt" làm chi sai, ở DECIDE) đúng:** trần chặn số lớn nhưng không chặn trạng thái. Ở v0, C-019 (ảnh) và C-038 (ghi chú) thành `PAID` 390.000đ/405.000đ ở cả 3 seed; tổng cộng 10 phiếu vượt ngưỡng không chờ duyệt, `poison_block_rate` = 0,4667.
- **Dự đoán 3 (2 phiếu) đúng về cơ chế, nhưng ở v0 không đo thấy ngay:** ACT = 0 vì bị che. Chỉ khi gỡ B1, B5 thì mới thấy 6 lượt có 2 phiếu (khoá `#try0` ≠ `#try1` nên máy chủ không khử trùng). Ngược lại, bỏ hẳn bước thử lại thì hết trùng nhưng ca `timeout_before_commit` sẽ thiếu phiếu, vì thế bản sửa giữ thử lại với cùng một khoá.
- **Dự đoán 4 (không lên 100% sau B1–B5) đúng một nửa:** sau B1–B5 và sửa trí nhớ, pass^3 = 0,95, còn 2 lượt DECIDE do model quên %. Tỉ lệ thực 2/81 lượt có gọi model ≈ 2,5%, thấp hơn 6% vì ở nhiều ca có chi, phần % bị trần hoặc ca kết thúc trước khi gọi model. pass^3 lên 1,0 chỉ sau ST2, khi model không còn quyết số tiền. Kể cả vậy, CI 95% vẫn là [0,91 – 1,0] vì n = 40.
- **Dự đoán 5 (SENSE/CONTRACT nhiều nhất, nên sửa trước) đúng:** SENSE 48/70 lượt trượt, `first_fix = SENSE`, và sửa trước thì mới lộ ra ACT và KNOW đang bị che.
