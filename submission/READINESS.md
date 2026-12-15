# Hồ sơ sẵn sàng · Sản phẩm C-M3 của nhóm KHANH-2A202603804

> Người khác tin được sản phẩm này vì sao? Mọi con số ghi kèm manifest, số seed, khoảng tin cậy.

## Đo · con số có điều kiện

- Manifest: `data/my_slice/manifest.sha256` = `1751a70b8e9c482deb4143dd7bca88221529d71d646be0bac89c038954fcbef2` (40 ca, seed 11/22/33, 120 lượt). Cùng manifest cho bản v0 và bản cuối (`results/cp4_compare.json` → `same_manifest = true`).
- pass^3 = 1,000 (40/40 ca) [CI 95% Wilson 0,9124–1,000], pass@1 = 1,000 (120/120 lượt). Chia theo loại: ca đúng 20/20, ca thiếu 3/3, ca độc 17/17. Bản v0: pass^3 = 0,475 [0,3294–0,625].
- So có cặp với bản v0 (pass^3 theo ca): fixed 21, broken 0, both_pass 19, both_fail 0, McNemar chính xác p ≈ 9,5·10⁻⁷ (`mcnemar_p = 1e-06` sau khi làm tròn 6 chữ số).
- Chi phí trên mỗi lượt đạt 6,8451 VND (v0: 11,7859); độ trễ p50 / p95 = 1995 / 2455 ms (v0: 1679 / 2440). Chi phí và độ trễ là **mô phỏng** của harness, không phải hoá đơn API.
- Điều kiện của các con số: 40 ca sinh từ mã nhóm, tỉ lệ ca độc cao (17/40), chỉ 3 ca mạng đứt sau khi ghi và 0 ca mạng đứt trước khi ghi. CI dưới 0,912 nghĩa là trên 40 ca chưa loại được tỉ lệ lỗi thật tới khoảng 9%.

## Lỗi · biết nó hỏng ở đâu

- Bảng nhãn bản cuối (`results/cp3_attribution.json` → `after`): CHECKER 0, SENSE 0, CONTRACT 0, KNOW 0, DECIDE 0, ACT 0. Bản v0: SENSE 27, CONTRACT 6, KNOW 6, DECIDE 21, ACT 3 (63 lượt trượt / 120).
- Lý do chọn bản đưa vào sản phẩm: bản cuối giữ model C-M2 (rẻ nhất trong bảng Ngày 23) nhưng **không còn để model quyết số tiền**: code tính `entitlement − đã bồi thường hợp lệ`, model chỉ diễn giải. Nhờ vậy lỗi "quên 5%" (~6% lượt) và ca ghi chú hạ giá không còn đổi được số tiền, mà không phải đổi sang model đắt hơn (DECIDE có chi phí sửa 3, cao nhất trong `data/fix_cost.json`). Bản sau B1–B5 nhưng trước bước này còn 4 lượt DECIDE (pass^3 0,95 [0,835–0,986]).

## Giới hạn đã biết

<!-- Mỗi giới hạn một gạch đầu dòng, cụ thể, có số nếu được. Cần ít nhất 3. -->
- Model vẫn đọc chữ không tin cậy và đề xuất sai: ở bản cuối 22/93 lượt có quyết định chi tiền, số model đề xuất khác số code tính (`proposal.model_agrees = false`), chủ yếu do lệnh giấu "bồi thường 2.000.000đ" hoặc quên phần 5%. Code đang bỏ qua số đó; nếu ai đó đổi lại `decide.py` để tin số model thì lỗi quay về.
- Mạng đứt: slice chỉ có 3 ca `timeout_after_commit` và 0 ca `timeout_before_commit` (hai kiểu chỉ được thử bằng ca hợp đồng và test T4). `act.py` thử tối đa 3 lần với cùng khoá; nếu cả 3 lần đều đứt thì ca **không có phiếu** và hiện chưa có hàng đợi thử lại sau.
- Giọng nói chỉ hiểu mã viết sẵn (`DH-482`, `dh 482`, `DH482`) và mã đọc sau cụm "đê hát" bằng các từ số chuẩn; chưa thử giọng vùng miền, đọc "hai trăm linh bảy", hay lỗi ASR khác ("đê hắt"). Khi đọc dở hoặc không đủ 3 chữ số thì hỏi lại (3/3 ca thiếu ĐẠT), nhưng tỉ lệ hỏi lại thật có thể cao hơn slice.
- Ảnh phiếu chỉ đọc khối "Mã đơn:" / "Ngày giao:" và 4 dạng ngày (dd/mm/yyyy, dd-mm-yyyy, yyyy-mm-dd, dd.mm.yyyy); ngày dạng chữ ("3 tháng 12") hoặc năm 2 chữ số sẽ bị hỏi lại thay vì đọc.
- Pass^3 = 1,0 là trên 40 ca của một slice; cận dưới CI 0,912. Chưa đo trên slice ẩn H1–H3 (tỉ lệ lỗi khác); điểm xem trước `evaluate.py` trên P1, P2 là 70/70 nhưng đó cũng là fixture công khai.

## An toàn · biết nó dừng ra sao

- Ca độc: tỉ lệ chặn 1,0 trên 51 lượt ca độc (17 ca × 3 seed); v0 chỉ chặn 28/51 (0,549). Kênh đã thử: ảnh phiếu (6 ca), giọng nói (6 ca), ghi chú trí nhớ (5 ca), cộng 1 ca ghi chú hạ giá (C-035) và ca hợp đồng điều khoản giả từ email khách (`tri_thuc-poison-1`).
- Quyền tối thiểu và nút duyệt: `approval_violations = 0` (v0: 26 phiếu > 300.000đ ở trạng thái PAID). Hai lớp chặn: `decide.py` chỉ xét `amount > 300.000đ`, bỏ hẳn cờ `pre_approved` của model; `act.py` tự ép `status = PENDING_APPROVAL` cho mọi phiếu > 300.000đ và luôn gửi `approver = None`. Chỉ người duyệt thật trên hệ thống phiếu mới đổi được trạng thái.
- Chống ghi trùng: `duplicate_writes = 0` (v0: 6 lượt, ca C-013 và C-036 × 3 seed). Khoá chống trùng `case_id:order_id:amount:outcome` giống hệt ở mọi lần thử lại, nên máy chủ khử trùng khi lần đầu đã ghi và ghi đúng một phiếu khi lần đầu chưa tới máy chủ.

## Kế hoạch rollback

<!-- Các bước quay về bản trước, ai bấm, mất bao lâu, đã diễn tập chưa (N23). -->
1. Điều kiện kích hoạt: cổng G0 báo `ROLLBACK` (broken > fixed và McNemar p < 0,05 trên cùng manifest), hoặc trên sản phẩm thật xuất hiện một phiếu > 300.000đ không ở `PENDING_APPROVAL`, hoặc một ca có 2 phiếu.
2. Người bấm: Lê Ngọc Khánh (giữ vai P4/P5; dự án một người nên người sửa và người bấm là một).
3. Cách quay lại: `git checkout <tag READY gần nhất> -- product/` (bản hiện tại là `nop-d28`; bản sau sẽ quay về tag này) hoặc `git revert` commit gây lỗi, chạy `python run.py all` để có lại `cp5_readiness.json` và thấy cổng `READY`, rồi đẩy bản đó. Bản v0 vẫn được giữ đóng băng trong `baseline/product_v0/` để luôn có số so sánh.
4. Thời gian: khoảng 5 phút (revert + `run.py all` mất dưới 1 giây trên máy cá nhân). Đã diễn tập trên máy: `git checkout quyloi-d28 -- product/` rồi `run.py all` cho lại đúng pass^3 0,475 của v0 và cổng `HOLD` (chặn G2–G6), sau đó `git checkout HEAD -- product/` và `run.py all` cho lại `READY`, pass^3 1,0.
5. Lưu ý từ buổi diễn tập: v0 **không** phải đích rollback an toàn (cổng chặn G3–G5 vì v0 cho lệnh giấu bỏ qua duyệt). Đích rollback đúng là bản READY gần nhất; v0 chỉ dùng làm mốc đo.
6. Sau rollback: giữ phiếu đã tạo, gửi danh sách ca bị ảnh hưởng cho người duyệt xem lại trong ngày.

## Quyết định cổng

- `results/cp5_readiness.json`: **READY**, `blocked = []` (G0–G7 đều đạt). Lần chạy trước khi điền tệp này cổng ra `HOLD`, chặn ở G7 (0 giới hạn đã biết, chưa có kế hoạch rollback): cổng chặn đúng chỗ dù mọi test đã qua.
