# Báo cáo Lab Day 27 · Dữ liệu tổng hợp và Sim-to-Real cho ca hiếm

- **MSHV:** 2A202603857
- **Họ và tên:** Nguyễn Lê Trọng Mạnh
- **Lớp (L3/L4):** L3

## 1. Dự đoán

Các dự đoán dưới đây được lập trước khi chạy thí nghiệm. Mục 6 sẽ đối chiếu từng dự đoán với kết quả trên dữ liệu cá nhân.

| # | Câu hỏi | Dự đoán |
|---|---|---|
| 1 | Khi chia tập ngẫu nhiên theo từng khung hình thay vì theo cảnh video (`scene_id`), Recall nhóm đêm mưa trên tập kiểm định sẽ thay đổi theo chiều nào và vì sao? | Recall đêm mưa có thể cao hơn khi chia theo khung. Hai khung liền nhau thường có cùng người và phông nền. Nếu mỗi khung vào một tập, mô hình đã thấy cảnh gần giống lúc huấn luyện nên điểm kiểm định dễ bị thổi phồng. |
| 2 | Nếu trộn thẳng lô dữ liệu AI sinh (`gen_pool`) chưa qua kiểm chứng nhãn vào tập huấn luyện, chuyện gì xảy ra với Recall đêm mưa và ban ngày? | So với chỉ dùng dữ liệu thật, tôi dự đoán Recall đêm mưa tăng nhẹ vì mô hình thấy thêm cảnh hiếm, còn Recall ban ngày giảm nhẹ vì dữ liệu ban ngày chiếm ít trọng số hơn. Nhãn sai có thể hạn chế mức cải thiện ở đêm mưa. |
| 3 | Lặp lại (oversample) 24 khung đêm mưa thật lên 15 lần có mang lại lượng thông tin tương đương 360 mẫu mới độc lập không? | Không. Mỗi khung xuất hiện 15 lần nhưng vẫn chỉ có 24 khung gốc. Nếu mỗi khung có cùng trọng số 15, cỡ mẫu hiệu dụng Kish là (24 × 15)² / (24 × 15²) = 24. |
| 4 | Trong hai cách sửa dữ liệu 3D Simulator: thêm nhiễu thật rộng (rớt tín hiệu 78 %, nhiễu biên độ ±340 %) hay thêm nhiễu khớp thống kê của log đêm mưa thật chưa gán nhãn, cách nào cho kết quả tốt hơn trên dữ liệu thật? | Tôi dự đoán cách thêm nhiễu theo log thật cho Recall đêm mưa cao hơn. Khi làm mất tới 78% tín hiệu, mô hình có thể mất cả những đặc trưng cần để nhận ra người đi bộ và xe đạp. |
| 5 | Khi tăng tỷ lệ dữ liệu tổng hợp sạch `α` lên rất cao (85 %), chỉ số nào sẽ cảnh báo hiện tượng quên nhóm cũ (catastrophic forgetting) trên tập kiểm định thật? | Tôi dự đoán F1 của nhóm `day_clear` giảm so với lúc α = 0. Nếu mô hình báo nhầm nhiều hơn, Precision sẽ giảm và kéo F1 xuống dù Recall vẫn cao. Tôi sẽ kiểm tra cả F1 và Recall ban ngày xem chỉ số nào giảm quá 4 điểm phần trăm. |

## 2. Kiểm toán ban đầu và rò rỉ cảnh (CP1)

Khi chia theo cảnh, `det-v1` bỏ sót **27 trong 60 ca dương tính đêm mưa**. Recall toàn tập vẫn đạt 87,58% vì nhóm đêm mưa chỉ chiếm 60 trong 306 ca dương tính. Riêng nhóm ban ngày quang đãng có 180 ca dương tính và mô hình nhận ra 172 ca.

| Cách chia | Cảnh chung giữa train và validation | Recall ban ngày | Recall đêm mưa | Macro Recall |
|---|---:|---:|---:|---:|
| Theo cảnh (`honest_split`) | 0 | 95,56% | 55,00% | 85,28% |
| Theo khung (`leaky_split`) | 216 | 97,22% | 95,45% | 96,14% |

Khi chia theo khung, cả 432 khung kiểm định đều thuộc những cảnh đã xuất hiện trong tập huấn luyện. Mô hình có thể dựa vào phông nền quen thuộc. Độ thổi phồng Recall đêm mưa là **95,45% − 55,00% = 40,45 điểm phần trăm**. Hàm `group_scene_split` giữ các khung cùng cảnh ở cùng một phía, nên số cảnh chung về 0.

![So sánh Recall theo nhóm và cách chia tập](../results/fig_cp1_slices.png)

## 3. Làm sạch dữ liệu AI sinh và cỡ mẫu hiệu dụng (CP2–CP3)

| Bước | Số mẫu loại ở bước này | Số mẫu còn lại |
|---|---:|---:|
| Dữ liệu AI sinh ban đầu | 0 | 640 |
| Kiểm tra nhãn | 65 thiếu vật, 65 lệch hộp, 65 thừa vật chưa gán nhãn | 445 |
| Loại mẫu giống tập kiểm định | 22 | 423 |
| Khử mẫu gần trùng trong nhóm còn lại | 85 | 338 |
| Chọn mẫu theo độ bất định và hạn mức từng lớp | 198 ngoài ngân sách | 140 |

Mỗi mẫu lỗi chỉ được tính ở bước đầu tiên phát hiện lỗi. Trong 60 mẫu kiểm tay, cả 38 mẫu được giữ đều sạch và bộ lọc loại được toàn bộ mẫu bẩn. Precision của nhóm giữ lại và Recall loại mẫu bẩn đều đạt 100% trên tập kiểm tay. Kết quả này chưa đủ để khẳng định cả 445 mẫu đều sạch.

CP3 thử chọn 140 mẫu mà `v1` còn phân vân. Khi trộn ở CP5, `run.py` dùng đủ **338 mẫu AI đã làm sạch** và **407 mẫu mô phỏng đã hiệu chỉnh**, đúng với số lượng trong [tệp bàn giao](../results/candidate_v2.json).

![Số mẫu sau từng bước lọc và chọn theo ngân sách](../results/fig_cp3_funnel.png)

**Vì sao lặp mẫu có giới hạn?** Tập huấn luyện cá nhân có 672 khung khác và 12 khung đêm mưa. Gán trọng số 15 cho mỗi khung đêm mưa tạo ra 672 + 12 × 15 = 852 lượt danh nghĩa. Theo công thức Kish, ESS toàn tập bằng 852² / (672 + 12 × 15²) = **215,27**. Nếu có 852 mẫu độc lập với trọng số bằng nhau, ESS bằng 852. Lặp mẫu làm 12 khung này ảnh hưởng nhiều hơn đến mô hình nhưng không bổ sung cảnh mưa mới.

## 4. Thu hẹp khoảng cách Sim-to-Real (CP4)

Trong 420 mẫu mô phỏng, 9 mẫu chứa NaN hoặc Inf và 4 mẫu có giá trị vượt ngưỡng. Sau khi loại 13 mẫu này, khoảng cách L2 giữa hai vector trung bình là **10,460683**. Log đêm mưa thật có **17,99%** phần tử bị mất tín hiệu (`dropout_p = 0.179911`).

| Cấu hình | Recall đêm mưa | Recall ban ngày | F1 ban ngày |
|---|---:|---:|---:|
| Chỉ dùng dữ liệu thật (`real_only`) | 55,00% | 95,56% | 96,90% |
| Mô phỏng chưa hiệu chỉnh (`raw_sim`) | 63,33% | 37,22% | 42,14% |
| Nhiễu rộng (`wide_dr`) | 55,00% | 95,00% | 96,07% |
| Nhiễu theo log thật (`targeted_dr`) | **98,33%** | 91,11% | 92,66% |

Dữ liệu mô phỏng gốc lệch tâm, lệch thang đo và thiếu hiện tượng mất tín hiệu. Dù Recall đêm mưa tăng 8,33 điểm phần trăm, Recall ban ngày giảm đến 37,22%. Với `wide_dr`, tỷ lệ mất tín hiệu 78% cao hơn bốn lần mức đo được, cộng thêm nhiễu biên độ ±340% làm mất nhiều thông tin phân loại.

Targeted DR ước lượng trung bình và độ lệch chuẩn từng kênh trên các giá trị còn tín hiệu, rồi mới mô phỏng mất tín hiệu. Nhờ vậy các số 0 do mất tín hiệu chỉ được tính một lần. Recall đêm mưa tăng **35 điểm phần trăm** so với mô phỏng gốc. Tuy nhiên, Recall ban ngày giảm 4,44 điểm phần trăm so với `v1`, vượt giới hạn 4 điểm của CP5. Vì vậy cần đánh giá tiếp khi phối hợp cả hai nguồn.

![So sánh bốn phương án dùng dữ liệu mô phỏng](../results/fig_cp4_sim_dr.png)

## 5. Tỷ lệ trộn, hiệu chuẩn và bàn giao det-v2 (CP5)

**Chọn α = 0,30 và ngưỡng quyết định 0,50.** Trên cùng tập kiểm định thật, số ca đêm mưa bị bỏ sót giảm từ 27 xuống 1. Đổi lại, số ca ban ngày bị bỏ sót tăng từ 8 lên 15 và số báo động giả ban ngày tăng từ 3 lên 9.

| Huấn luyện cùng tổng trọng số 684 | Recall đêm mưa | F1 ban ngày |
|---|---:|---:|
| `v1` chỉ dùng dữ liệu thật, α = 0 | 55,00% | 96,90% |
| Lặp khung đêm mưa thật ×15 rồi chuẩn hóa trọng số | 75,00% | 93,63% |
| Trộn AI chưa lọc và mô phỏng chưa hiệu chỉnh, α = 0,30 | 61,67% | 61,27% |
| `det-v2` dùng AI đã lọc và Targeted DR, α = 0,30 | **98,33%** | **93,22%** |

### Ràng buộc ban ngày

Từ mức gốc, mỗi chỉ số được giảm tối đa 4 điểm phần trăm. F1 phải đạt ít nhất 92,90% và Recall phải đạt ít nhất 91,56%. Trong bốn tỷ lệ hợp lệ 0%, 10%, 20% và 30%, tỷ lệ 30% có Recall đêm mưa cao nhất. So với `v1`, F1 ban ngày giảm 3,68 điểm và Recall ban ngày giảm 3,89 điểm.

| α bị loại | Recall đêm mưa | Recall ban ngày | F1 ban ngày |
|---|---:|---:|---:|
| 45% | 98,33% | 90,00% | 91,78% |
| 65% | 100,00% | 86,67% | 88,64% |
| 85% | 100,00% | 77,22% | 81,05% |

Cả ba tỷ lệ đều vi phạm hai ràng buộc. Ở ngưỡng 0,50, `det-v2` đạt F1 đêm mưa **99,16%**, Precision ban ngày **94,83%** và FPR ban ngày **9/180 = 5,00%**, vừa chạm giới hạn. Sai số hiệu chuẩn xác suất ECE là **0,033207**.

![Recall trên tập thật, tập lẫn ảnh sinh và ngưỡng bảo vệ ban ngày](../results/fig_cp5_mixing.png)

Đường nét đứt dùng 240 mẫu tổng hợp lấy từ chính nguồn huấn luyện và 60 mẫu thật. Nếu chỉ tối đa hóa Recall trên tập này, ta sẽ chọn α = 65% vì đạt 94,51%. Lựa chọn đó làm F1 ban ngày giảm 8,26 điểm phần trăm trên dữ liệu thật. Tập lẫn ảnh sinh vừa chứa mẫu mô hình đã thấy, vừa đánh giá sai tỷ trọng các điều kiện vận hành.

### Bốn lỗi cài sẵn

| Lỗi và vị trí | Hậu quả và cách sửa |
|---|---|
| B1 · `audit.optimism_gap` | Phép trừ ngược dấu khiến mức thổi phồng dương thành âm. Lấy Recall chia theo khung trừ Recall chia theo cảnh. |
| B2 · `label_trust.box_area` | Hai cạnh âm nhân với nhau tạo diện tích dương giả, có thể làm tăng IoU của hai hộp rời nhau. Chặn từng cạnh ở 0 trước khi nhân. |
| B3 · `sim_adapt.channel_mean_std` | Dùng chung thống kê cho mọi kênh làm sai phép căn chỉnh đặc trưng. Tính theo từng cột với `axis=0` và chặn độ lệch chuẩn ở 10⁻⁶. |
| B4 · `mixing.expected_calibration_error` | Trung bình đều các nhóm xác suất làm nhóm ít mẫu ảnh hưởng quá lớn. Nhân sai số từng nhóm với tỷ lệ mẫu của nhóm đó. |

## 6. Đối chiếu dự đoán và đề xuất cho Buổi 13

1. **Chia theo khung — đúng.** Recall đêm mưa tăng từ 55,00% lên 95,45% khi toàn bộ khung kiểm định thuộc các cảnh đã xuất hiện trong tập huấn luyện.
2. **Trộn trực tiếp dữ liệu AI — đúng một phần.** Recall ban ngày giảm nhẹ từ 95,56% xuống 94,44% như dự đoán. Recall đêm mưa lại giảm từ 55,00% xuống 45,00%. Phép đo riêng bên dưới giúp tách ảnh hưởng của dữ liệu AI khỏi dữ liệu mô phỏng.
3. **Lặp mẫu — đúng.** Ví dụ dự đoán xét riêng 24 khung. Thí nghiệm cá nhân có 12 khung đêm mưa và tính trên toàn tập. ESS chỉ đạt 215,27 trên 852 lượt danh nghĩa.
4. **Nhiễu theo log thật — đúng.** Recall đêm mưa đạt 98,33%, cao hơn 43,33 điểm phần trăm so với nhiễu rộng. Tỷ lệ mất tín hiệu sát thực tế giúp giữ lại nhiều thông tin hơn.
5. **Quên nhóm cũ — đúng về F1.** Khi α = 85%, F1 ban ngày giảm 15,85 điểm phần trăm. Recall cũng giảm 18,33 điểm, nên mô hình còn bỏ sót nhiều đối tượng ban ngày.

### Đo bổ sung cho dự đoán 2

Đối chứng chưa lọc trong [kết quả CP5](../results/cp5_mixing.json) gộp cả hai nguồn tổng hợp. Để xét riêng `gen_pool`, phép đo bổ sung giữ nguyên `honest_val_mask`, chỉ trộn dữ liệu thật với dữ liệu AI ở α = 0,30 bằng `make_same_budget_mix`, huấn luyện bằng `train_detector_head` và đánh giá ở ngưỡng 0,50. Các dòng dưới đây được tính riêng trên dữ liệu cá nhân, ngoài kết quả chuẩn của `run.py all`.

| Phần dữ liệu AI đưa vào train | Số mẫu AI | Recall đêm mưa | Recall ban ngày |
|---|---:|---:|---:|
| Toàn bộ dữ liệu gốc | 640 | 27/60 = 45,00% | 170/180 = 94,44% |
| Chỉ loại rò rỉ và gần trùng | 533 | 24/60 = 40,00% | 168/180 = 93,33% |
| Kiểm chứng nhãn rồi loại rò rỉ và gần trùng | 338 | 58/60 = 96,67% | 166/180 = 92,22% |

Dòng đầu còn rò rỉ nên chỉ dùng để đối chiếu với tình huống trộn thẳng. So sánh hai dòng cuối, bộ lọc nhãn giúp nhận ra thêm 34 ca đêm mưa nhưng bỏ sót thêm 2 ca ban ngày. Điều này cho thấy cần kiểm chứng nhãn trước khi ưu tiên mẫu khó.

### Đề xuất kiểm định vòng kín

Chuyển `det-v2` sang bước phát lại log trên các cảnh mới, tách biệt với tập đã dùng để chọn α và ngưỡng. Chạy hai phiên bản trên cùng tuyến và cùng điều kiện, đếm số người hoặc xe đạp bị bỏ sót, số lần phanh nhầm và thời gian phản ứng. Ưu tiên kiểm tra các cảnh ban ngày vì FPR đã chạm 5% và Recall chỉ cao hơn mức sàn khoảng 0,11 điểm phần trăm. Nếu vượt giới hạn, giữ `v1` và thử lại α = 20% trước khi cân nhắc phát hành.
