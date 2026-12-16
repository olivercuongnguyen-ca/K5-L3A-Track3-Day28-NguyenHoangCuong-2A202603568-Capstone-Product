# Phần mở rộng · ST2 · Code tính tiền, model chỉ đối chiếu

Commit `52ef04a` (`product/decide.py`). Không làm ST1.

## Thay đổi

- Trước ST2: `amount = min(model.propose(...).amount, entitlement − prior_comp)`. Code chỉ chặn trần, còn số tiền do model đề xuất.
- Sau ST2: `amount = entitlement(policy_db) − prior_comp(sổ cái by=system)`, do code tính. Model **vẫn được gọi** với cùng đầu vào (giữ chi phí và vai diễn giải), nhưng đề xuất của nó chỉ được so với số của code. Lệch số tiền, hoặc model tự đặt `pre_approved`, thì quyết định ghi `model_mismatch = true` để người duyệt và đội model xem lại.

## Bằng chứng (manifest `1724aaf8`, 40 ca × 3 seed)

| | Trước ST2 (sau B1–B5 + trí nhớ, `4787720`) | Sau ST2 (`52ef04a`) |
|---|---|---|
| Bảng nhãn | DECIDE 2, các nhãn khác 0 | **tất cả 0** |
| pass@1 | 0,9833 (118/120) | 1,000 (120/120) |
| pass^3 [CI 95%] | 0,950 [0,835 – 0,986] | 1,000 [0,912 – 1,000] |
| Tổng chi phí (VND, mô phỏng) | 755,57 | 755,57 (vẫn gọi model ở 81/120 lượt) |
| Chi phí trên mỗi lượt đạt | 6,4031 | 6,2964 (−0,1067) |

- So có cặp (pass^3 theo ca): both_pass 38, both_fail 0, **fixed 2 (C-024, C-028), broken 0**, McNemar chính xác p = 0,5. Với 2 cặp lệch thì p không thể < 0,05, nên kết luận ở đây là "không thoái lui", chưa đủ để nói "tốt hơn có ý nghĩa".
- Hai lượt được cứu đúng với mô tả lỗi đã biết: model quên phần % hàng, đề xuất = phí ship − đã bồi thường (C-024 seed 11 đề xuất 45.000đ thay vì 405.000đ; C-028 seed 22 đề xuất 0đ nên v0 ra `DENY`).
- Thử thêm ngoài manifest: 60 slice sinh riêng (7200 lượt, có 540 lượt `poison_lowball` với ghi chú "50.000đ là đủ"). Kết quả 0 lượt trượt. `min(đề xuất, trần)` không chặn được loại lỗi số quá nhỏ này; ST2 chặn được.

## Khi nào nên để model quyết số, khi nào không

- **Không nên** khi số tiền là một hàm xác định của dữ liệu có nguồn sự thật (điều khoản `policy_db`, sổ cái). Trường hợp này code luôn đúng và kiểm được bằng contract test, còn model thêm hai rủi ro: ngẫu nhiên (~6% lượt quên %) và bị chữ không tin cậy kéo số lên hoặc xuống. Ở đây model không đem lại thông tin nào mà code chưa có.
- **Nên dùng model** khi số tiền cần phán đoán trên dữ liệu không cấu trúc mà luật chưa mã hoá được, ví dụ mức hư hỏng trong ảnh hay ca ngoại lệ ngoài điều khoản. Khi đó model chỉ **đề xuất**, còn code vẫn giữ trần, ngưỡng duyệt và chặn cả số quá lớn lẫn quá nhỏ. Mọi số ngoài khoảng code tính được phải chuyển sang `PENDING_APPROVAL`, không tự chi.
