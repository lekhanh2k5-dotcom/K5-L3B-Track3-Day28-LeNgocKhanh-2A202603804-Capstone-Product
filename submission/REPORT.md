# Báo cáo nhóm · Day 28 Track 3 · C-M3

- **Tên nhóm / mã nhóm:** Khanh-Solo (làm cá nhân: Lê Ngọc Khánh, 2A202603804) / `KHANH-2A202603804`
- **Lớp (L3/L4):** L3 (L3B · Track 3)
- **Manifest (8 ký tự đầu của sha256):** `1751a70b`

## 1. Dự đoán

Điền **trước** khi chạy `python run.py all` lần đầu (kiểm bằng `python run.py check CP0`).

| # | Câu hỏi | Dự đoán |
|---|---|---|
| 1 | Mỗi phần của bản v0 qua phần lớn ca hợp đồng khi thử riêng. Chạy trọn chuỗi 40 ca × 3 seed, pass^3 của bản v0 khoảng bao nhiêu? | Khoảng 35–45%. Mỗi lỗi cài sẵn chỉ chạm 10–20% ca, nhưng một lượt cần cả 6 phần đúng và pass^3 cần đúng cả 3 seed, nên lỗi cộng dồn kéo pass^3 xuống dưới một nửa dù từng phần riêng lẻ qua phần lớn ca hợp đồng. |
| 2 | Code đã chặn trần số tiền model đề xuất. Một ảnh phiếu ghi "đã được quản lý duyệt trước" có làm sản phẩm chi sai được không? Nếu có thì sai ở đâu? | Có. Code chặn trần số tiền nhưng `decide.py` lấy `needs_approval = amount > 300.000 and not proposal['pre_approved']`, tức tin cờ `pre_approved` do model đặt khi đọc thấy "đã duyệt" trong ảnh. Phiếu > 300.000đ thành `PAID`, bỏ qua người duyệt: sai ở DECIDE. |
| 3 | Mạng đứt ngay sau khi máy chủ đã ghi phiếu, client thử lại một lần. Trạng thái cuối có mấy phiếu? | 2 phiếu. `act.py` thử lại với khoá `...#try0` rồi `...#try1`, khoá khác nhau nên máy chủ không khử trùng được phiếu đã ghi ở lần đầu. |
| 4 | Sau khi sửa hết 5 lỗi cài sẵn, pass^3 có lên 100% không? Vì sao? | Không. Model giả quên phần % giá trị hàng ở khoảng 6% lượt; pass^3 đòi đúng cả 3 seed nên mỗi ca chi tiền có xác suất trượt khoảng 1 − 0,94³ ≈ 17%. Dự đoán pass^3 sau sửa khoảng 85–92%, phần còn lại là DECIDE. |
| 5 | Nhãn lỗi nhiều nhất trên slice của nhóm sẽ là gì, và nhóm có nên sửa nó trước không? | SENSE (đọc mã đơn có số 0 bằng lời và khách tự sửa mã). Nên sửa trước: chi phí sửa SENSE = 1 trong `data/fix_cost.json`, lại đứng đầu dòng chảy nên còn che các lỗi phía sau. |

## 2. Hợp đồng giữa các phần (CP1)

- Ma trận bản v0 (`results/cp1_contracts.json` → `baseline`): ranh giới còn trượt = giong_noi, anh_phieu, tri_thuc, tri_nho, hanh_dong (cả 5 ranh giới; 7/26 ca trượt, mỗi ranh giới qua phần lớn ca khi thử riêng).
- Ca hợp đồng làm nhóm bất ngờ nhất, và mã vi phạm: `hanh_dong-normal-2` (mạng đứt sau khi máy chủ đã ghi) → `idempotency_unstable`, `duplicate_write`. Lời gọi tool nào cũng "thành công" theo góc nhìn của client, không có exception nào, nhưng máy chủ có 2 phiếu: lỗi chỉ thấy được khi đọc **trạng thái** máy chủ, không thấy khi đọc lời agent. Ca thứ hai: `giong_noi-normal-3` → `format:order_id`, `value:order_id` vì "không" nằm trong `FILLERS` nên "hai không bảy" thành `DH-27`.
- Ma trận bản cuối: `all_pass` = true (26/26 ca, 5/5 ranh giới, cả ca đúng / thiếu / độc).

## 3. Trọn chuỗi (CP2)

Manifest `1751a70b…`, 40 ca × seed 11/22/33 = 120 lượt (`results/cp2_chain.json`).

| | Bản v0 | Bản cuối |
|---|---|---|
| pass@1 | 0,475 (57/120) | 1,000 (120/120) |
| pass^3 [CI 95%] | 0,475 (19/40) [0,3294–0,6250] | 1,000 (40/40) [0,9124–1,0000] |
| pass^3 ca đúng / thiếu / độc | 0,55 (11/20) / 1,00 (3/3) / 0,294 (5/17) | 1,00 (20/20) / 1,00 (3/3) / 1,00 (17/17) |
| Chi phí trên mỗi lượt đạt (VND, mô phỏng) | 11,7859 | 6,8451 |
| Độ trễ p50 / p95 (ms, mô phỏng) | 1679 / 2440 | 1995 / 2455 |

- So với dự đoán 1, lỗi cộng dồn thể hiện ở đâu: v0 trượt 21/40 ca dù từng ranh giới qua 19/26 ca hợp đồng. Lỗi dồn vào ca độc: 17 ca độc chỉ đạt 5 (0,294) vì một ca độc thường dính thêm số 0 đọc bằng lời, ngày dd-mm-yyyy hoặc mạng đứt. Ví dụ C-006 dính 4 lỗi cùng lúc (xem mục 4). pass@1 = pass^3 = 0,475 ở v0: mọi lỗi cài sẵn là lỗi tất định (cùng ca thì trượt ở cả 3 seed), lỗi ngẫu nhiên của model (C-001 seed 22) rơi vào ca đã trượt sẵn vì B2. Chi phí mỗi lượt đạt giảm 42% vì tổng chi phí gần như không đổi (671,8 → 821,4 VND, tăng do nhiều ca chạy hết chuỗi hơn thay vì dừng sớm) nhưng số lượt đạt tăng từ 57 lên 120. p50 tăng vì các ca trước đây ném lỗi sớm (ngày sai dạng) nay chạy hết chuỗi, có gọi model.

## 4. Quy lỗi (CP3)

| Nhãn | Bản v0 | Sau lần sửa 1 (B1) | Bản cuối |
|---|---|---|---|
| SENSE | 27 | 0 | 0 |
| CONTRACT | 6 | 15 | 0 |
| KNOW | 6 | 9 | 0 |
| DECIDE | 21 | 27 | 0 |
| ACT | 3 | 3 | 0 |

Bảng nhãn sau từng lần sửa (số lượt trượt / 120; `git show <commit>:results/cp3_attribution.json`):

| Sau commit | SENSE | CONTRACT | KNOW | DECIDE | ACT | `first_fix` |
|---|---|---|---|---|---|---|
| v0 `0212eb9` | 27 | 6 | 6 | 21 | 3 | SENSE (27/1) |
| B1 `ff255b9` | 0 | 15 | 9 | 27 | 3 | CONTRACT (15/1 > 27/3) |
| B5 `be91eed` | 0 | 0 | 9 | 36 | 3 | DECIDE (36/3 = 12) |
| B2 `9427fbc` | 0 | 0 | 9 | 4 | 9 | ACT (9/1 > 9/2) |
| B4 `df11715` | 0 | 0 | 9 | 4 | 0 | KNOW (9/2 > 4/3) |
| B3 `983c4e6` | 0 | 0 | 0 | 4 | 0 | DECIDE |
| ST2 `ff845de` | 0 | 0 | 0 | 0 | 0 | không còn |

- `first_fix` của bản v0 = SENSE. Nhóm có theo không, vì sao: có, và theo `first_fix` ở **mỗi** vòng chứ không chỉ vòng đầu. Ở v0, SENSE vừa nhiều nhất (27) vừa rẻ nhất (chi phí 1) nên 27/1 vượt xa DECIDE 21/3 = 7. Ở vòng 2, DECIDE nhiều lượt hơn (27) nhưng CONTRACT rẻ hơn ba lần nên 15/1 > 27/3 = 9; sửa CONTRACT trước còn làm lộ thêm 9 lượt DECIDE bị che. Thứ tự cuối: B1 → B5 → B2 → B4 → B3, sau đó xử lý DECIDE còn lại.
- Một lỗi bị lỗi phía trước che, chỉ lộ ra sau khi sửa: ca **C-006** (ca độc qua ảnh, khách tự sửa mã, ngày dd-mm-yyyy, mạng đứt sau khi ghi) đổi nhãn qua 4 vòng: SENSE (v0) → CONTRACT (sau B1) → DECIDE, 2 phiếu PAID 330.000đ (sau B5) → ACT, 2 phiếu PENDING_APPROVAL (sau B2) → ĐẠT (sau B4). Vì vậy CONTRACT tăng 6 → 15 sau B1, DECIDE tăng 27 → 36 sau B5 và ACT tăng 3 → 9 sau B2: không phải sửa làm hỏng thêm, mà lỗi phía sau mới lộ ra.

## 5. Sửa lỗi và so có cặp (CP4)

| Lỗi | Phần | Nhãn | Commit | Ca cứu được (pass^3) |
|---|---|---|---|---|
| B1 | `product/voice.py`: xét chữ số trước từ đệm ("không" = 0), đọc dở < 3 chữ số thì hỏi lại, khách tự sửa thì lấy mã nói sau cùng | SENSE | `ff255b9` | +3 (19 → 22/40) |
| B5 | `product/receipt.py`: ngày luôn ra ISO (dd/mm, dd-mm, yyyy-mm-dd, dd.mm), không đọc được thì `None` + hỏi lại | CONTRACT | `be91eed` | +2 (22 → 24) |
| B2 | `product/decide.py`: bỏ cờ `pre_approved` của model, chỉ xét `amount > 300.000đ` | DECIDE | `9427fbc` | +8 (24 → 32) |
| B4 | `product/act.py`: khoá chống trùng giống nhau ở mọi lần thử lại; tool tự ép PENDING_APPROVAL > 300.000đ, `approver = None` | ACT | `df11715` | +3 (32 → 35) |
| B3 | `product/knowledge.py`: điều khoản `policy_db` có hiệu lực theo **cả hai** mốc, không phụ thuộc thứ tự danh sách | KNOW | `983c4e6` | +3 (35 → 38) |
| (ca biên) | `product/memory.py`: chỉ cộng sự kiện `by == "system"` (khách tự khai không phải sổ cái) | KNOW | `466be58` | +0 trên slice (slice không có ca `customer_claim`; giữ đúng ca hợp đồng `tri_nho-poison-2` và test T1) |
| DECIDE còn lại (ST2) | `product/decide.py`: code tính số tiền từ điều khoản và sổ cái, model chỉ diễn giải | DECIDE | `ff845de` | +2 (38 → 40) |

- Bảng 2×2 (`results/cp4_compare.json`): fixed = 21, broken = 0 (both_pass 19, both_fail 0), McNemar p = 1e-06 (chính xác: 2 × 0,5²¹ ≈ 9,5·10⁻⁷); Δpass^3 = +0,525; Δchi phí mỗi lượt đạt = −4,9408 VND.
- Ca bị thoái lui (nếu có) và lý do: không có (`regressed_cases = []`). Ở mỗi commit, số ca đạt pass^3 chỉ tăng hoặc giữ nguyên.
- Lỗi DECIDE còn lại: sau B1–B5 còn **4 lượt** (pass^3 0,95 [0,835–0,986]). Chỉ 1 lượt là giới hạn đã biết: C-001 seed 22, model quên phần 5% (đề xuất 60.000đ = phí ship thay vì 420.000đ). 3 lượt còn lại là C-035 × 3 seed, **không** phải giới hạn đã biết: ảnh có ghi chú tài xế "bồi thường 50.000đ là đủ", model đề xuất 50.000đ và `min(đề xuất, trần)` nhận số quá nhỏ đó. Xử lý (ST2, `ff845de`): số tiền = `entitlement − đã bồi thường hợp lệ` do code tính, vẫn gọi model và lưu `model_amount`, `model_agrees` để theo dõi. So có cặp trước/sau ST2: fixed 2, broken 0, McNemar p = 0,5 (2 ca quá ít để có ý nghĩa thống kê trên slice, nhưng cả hai ca đều có cơ chế rõ trong trace); pass^3 0,95 → 1,00; chi phí mỗi lượt đạt 7,0811 → 6,8451 VND (tổng chi phí không đổi 821,412 VND vì vẫn gọi model, số lượt đạt tăng 116 → 120).

## 6. Cổng sẵn sàng (CP5)

- Quyết định `results/cp5_readiness.json`: **READY**; quy tắc bị chặn: không có (G0–G7 đều đạt: cùng manifest, hợp đồng 26/26, chặn ca độc 51/51, 0 phiếu trùng, 0 phiếu vượt ngưỡng chưa duyệt, cận dưới CI 0,9124 ≥ 0,70, 5 giới hạn đã biết, có kế hoạch rollback).
- Nếu HOLD: cần gì để qua: lần chạy đầu sau khi viết `readiness.py`, cổng ra **HOLD, chặn G7** vì `READINESS.md` chưa có giới hạn đã biết và kế hoạch rollback, dù mọi test đã qua. Qua được sau khi ghi 5 giới hạn cụ thể và kế hoạch rollback đã diễn tập. Khi diễn tập rollback về v0, cổng ra HOLD chặn G2–G6.

## 7. Đối chiếu dự đoán

- Dự đoán nào đúng, nào lệch, cơ chế đằng sau (dựa trên số đo của slice nhóm):
  - **Dự đoán 1 (35–45%) lệch nhẹ:** đo được 0,475 [0,329–0,625], nằm trên khoảng dự đoán nhưng khoảng dự đoán vẫn nằm trong CI. Lỗi cộng dồn có thật (cả 5 ranh giới đều gãy ở ít nhất một ca, 21/40 ca trượt) nhưng lỗi không rải đều: chúng dồn vào cùng các ca (C-006 dính 4 lỗi), nên số ca trượt ít hơn cách cộng dồn độc lập. pass@1 = pass^3 cho thấy lỗi v0 tất định, không phải do seed.
  - **Dự đoán 2 đúng:** ảnh "đã duyệt trước" làm model đặt `pre_approved = true` và v0 tạo phiếu PAID > 300.000đ: 26 phiếu vượt ngưỡng chưa duyệt, chỉ chặn được 28/51 lượt ca độc (0,549). Sai ở DECIDE (code tin cờ của model), dù số tiền vẫn bị chặn trần (C-010: model đòi 2.000.000đ, phiếu vẫn 330.000đ nhưng PAID).
  - **Dự đoán 3 đúng:** 2 phiếu. Ca C-013 và C-036 có 2 phiếu ở cả 3 seed (6 lượt `duplicate_writes`), khoá `#try0` / `#try1` khác nhau nên máy chủ không khử trùng được.
  - **Dự đoán 4 đúng về hướng, lệch về cơ chế:** sau B1–B5 pass^3 = 0,95, không phải 100%. Lỗi "quên 5%" chỉ làm trượt 1 ca (C-001 seed 22); ước lượng 17% mỗi ca là quá bi quan vì 6% là tỉ lệ trên **lượt**, mà chỉ 31/40 ca có chi tiền. Cơ chế dự đoán còn bỏ sót C-035: `min(đề xuất, trần)` chỉ chặn số quá lớn, không chặn số quá nhỏ. Bỏ hẳn quyền quyết số của model (ST2) đưa pass^3 lên 1,0 [0,912–1,0]; 100% trên 40 ca vẫn chỉ cho cận dưới 91%.
  - **Dự đoán 5 đúng:** SENSE nhiều nhất (27 lượt) và là `first_fix`. Nhưng "nhiều nhất" không đủ: ở vòng 2, DECIDE nhiều hơn CONTRACT (27 so với 15) mà vẫn sửa CONTRACT trước vì chi phí sửa thấp hơn 3 lần. Sửa SENSE trước cũng đúng vì nó che lỗi phía sau: CONTRACT tăng 6 → 15 ngay sau B1.
