# Báo cáo Lab Day 27 · Dữ liệu tổng hợp và Sim-to-Real cho ca hiếm

- **MSHV:** 2A202603857
- **Họ và tên:** Nguyễn Lê Trọng Mạnh
- **Lớp (L3/L4):** L3

## 1. Dự đoán

Tôi giữ nguyên 5 dự đoán trước khi chạy thí nghiệm để đối chiếu với kết quả ở mục 6.

| # | Câu hỏi | Dự đoán |
|---|---|---|
| 1 | Khi chia tập ngẫu nhiên theo từng khung hình thay vì theo cảnh video (`scene_id`), Recall nhóm đêm mưa trên tập kiểm định sẽ thay đổi theo chiều nào và vì sao? | Recall đêm mưa có thể cao hơn khi chia theo khung. Hai khung liền nhau thường có cùng người và phông nền. Nếu mỗi khung vào một tập, mô hình đã thấy cảnh gần giống lúc huấn luyện nên điểm kiểm định dễ bị thổi phồng. |
| 2 | Nếu trộn thẳng lô dữ liệu AI sinh (`gen_pool`) chưa qua kiểm chứng nhãn vào tập huấn luyện, chuyện gì xảy ra với Recall đêm mưa và ban ngày? | So với chỉ dùng dữ liệu thật, tôi dự đoán Recall đêm mưa tăng nhẹ vì mô hình thấy thêm cảnh hiếm, còn Recall ban ngày giảm nhẹ vì dữ liệu ban ngày chiếm ít trọng số hơn. Nhãn sai có thể hạn chế mức cải thiện ở đêm mưa. |
| 3 | Lặp lại (oversample) 24 khung đêm mưa thật lên 15 lần có mang lại lượng thông tin tương đương 360 mẫu mới độc lập không? | Không. Mỗi khung xuất hiện 15 lần nhưng vẫn chỉ có 24 khung gốc. Nếu mỗi khung có cùng trọng số 15, cỡ mẫu hiệu dụng Kish là (24 × 15)² / (24 × 15²) = 24. |
| 4 | Trong hai cách sửa dữ liệu 3D Simulator: thêm nhiễu thật rộng (rớt tín hiệu 78 %, nhiễu biên độ ±340 %) hay thêm nhiễu khớp thống kê của log đêm mưa thật chưa gán nhãn, cách nào cho kết quả tốt hơn trên dữ liệu thật? | Tôi dự đoán cách thêm nhiễu theo log thật cho Recall đêm mưa cao hơn. Khi làm mất tới 78% tín hiệu, mô hình có thể mất cả những đặc trưng cần để nhận ra người đi bộ và xe đạp. |
| 5 | Khi tăng tỷ lệ dữ liệu tổng hợp sạch `α` lên rất cao (85 %), chỉ số nào sẽ cảnh báo hiện tượng quên nhóm cũ (catastrophic forgetting) trên tập kiểm định thật? | Tôi dự đoán F1 của nhóm `day_clear` giảm so với lúc α = 0. Nếu mô hình báo nhầm nhiều hơn, Precision sẽ giảm và kéo F1 xuống dù Recall vẫn cao. Tôi sẽ kiểm tra cả F1 và Recall ban ngày xem chỉ số nào giảm quá 4 điểm phần trăm. |

## 2. Kiểm toán ban đầu và rò rỉ cảnh (CP1)

Nếu chỉ nhìn Recall toàn tập là 87,58%, tôi sẽ khó nhận ra `det-v1` bỏ sót tới **27 trong 60 ca dương tính đêm mưa**. Trong 306 ca dương tính của tập kiểm định, riêng nhóm ban ngày quang đãng đã chiếm 180 ca. Mô hình nhận ra 172 ca trong nhóm này, kéo Recall chung lên cao.

| Cách chia | Số cảnh có mặt ở cả hai tập | Recall ban ngày | Recall đêm mưa | Macro Recall |
|---|---:|---:|---:|---:|
| Theo cảnh (`honest_split`) | 0 | 95,56% | 55,00% | 85,28% |
| Theo khung (`leaky_split`) | 216 | 97,22% | 95,45% | 96,14% |

Chỉ cần đổi cách chia tập, Recall đêm mưa đã tăng từ 55,00% lên 95,45%, chênh 40,45 điểm phần trăm. Khi chia theo khung, cả 432 khung kiểm định đều thuộc những cảnh mô hình đã thấy lúc huấn luyện. Hai khung liền nhau có thể cùng ghi lại một người đi qua cùng một phông nền. Vì thế, điểm kiểm định có thể cao ngay cả khi mô hình còn bỏ sót nhiều người ở những cảnh mới.

Hàm `group_scene_split` đưa tất cả khung của một cảnh vào cùng một tập. Sau khi chia lại, số cảnh chung giữa tập huấn luyện và tập kiểm định bằng 0.

![So sánh Recall theo nhóm và cách chia tập](../results/fig_cp1_slices.png)

## 3. Làm sạch dữ liệu AI sinh và cỡ mẫu hiệu dụng (CP2–CP3)

| Bước | Số mẫu loại hoặc không chọn | Số mẫu còn lại |
|---|---:|---:|
| Dữ liệu AI sinh ban đầu | 0 | 640 |
| Kiểm tra nhãn | 65 thiếu vật, 65 lệch hộp, 65 có vật thể chưa gán nhãn | 445 |
| Loại mẫu quá giống mẫu trong tập kiểm định | 22 | 423 |
| Khử mẫu gần trùng trong nhóm còn lại | 85 | 338 |
| Chọn mẫu theo độ bất định và hạn mức từng lớp | 198 ngoài ngân sách | 140 |

Một ảnh có thể vừa lệch hộp vừa có vật thể chưa gán nhãn. Để tránh đếm hai lần, bộ lọc chỉ ghi nhận lỗi đầu tiên theo thứ tự kiểm tra. Sau bước này, 445 trong 640 mẫu được giữ lại.

Trong 60 mẫu đã kiểm tra thủ công, cả 38 mẫu qua bộ lọc đều có nhãn đúng. Bộ lọc cũng loại được toàn bộ mẫu sai nhãn. Precision khi giữ mẫu sạch và Recall khi loại mẫu lỗi đều đạt 100% trên tập kiểm tay. Với chừng đó mẫu, tôi chưa thể kết luận cả 445 mẫu đều sạch.

Ở CP3, ngân sách chỉ cho phép chọn 140 mẫu. Bộ chọn ưu tiên những mẫu mà `v1` dự đoán với xác suất gần 0,5, đồng thời bảo đảm hạn mức tối thiểu cho từng lớp. Sang CP5, `run.py` dùng cả 338 mẫu AI đã làm sạch cùng 407 mẫu mô phỏng đã hiệu chỉnh. Đây là số mẫu ghi trong [tệp bàn giao](../results/candidate_v2.json).

![Số mẫu sau từng bước lọc và chọn theo ngân sách](../results/fig_cp3_funnel.png)

### Lặp 15 lần thì mô hình học thêm được bao nhiêu?

Tập huấn luyện của tôi có 12 khung đêm mưa và 672 khung ở các điều kiện khác. Khi mỗi khung đêm mưa có trọng số 15, tổng số lượt danh nghĩa là 672 + 12 × 15 = 852. Nếu cả 852 lượt là các mẫu độc lập có trọng số bằng nhau, cỡ mẫu hiệu dụng (ESS) cũng bằng 852.

Ở đây, 12 khung cũ đóng góp tới 180 lượt. Theo công thức Kish, ESS của toàn tập chỉ còn **852² / (672 + 12 × 15²) = 215,27**. Mô hình chú ý nhiều hơn đến những cảnh mưa đã có, nhưng vẫn chỉ thấy từng ấy cảnh.

## 4. Thu hẹp khoảng cách Sim-to-Real (CP4)

Trong 420 mẫu mô phỏng, 9 mẫu chứa NaN hoặc Inf và 4 mẫu có giá trị vượt ngưỡng. Sau khi loại 13 mẫu này, tôi so sánh trung bình từng kênh của dữ liệu mô phỏng với dữ liệu đêm mưa thật còn tín hiệu. Khoảng cách L2 giữa hai vector trung bình là 10,460683. Trong log thật, 17,99% giá trị bị mất tín hiệu (`dropout_p = 0.179911`).

| Cấu hình | Recall đêm mưa | Recall ban ngày | F1 ban ngày |
|---|---:|---:|---:|
| Chỉ dùng dữ liệu thật (`real_only`) | 55,00% | 95,56% | 96,90% |
| Mô phỏng chưa hiệu chỉnh (`raw_sim`) | 63,33% | 37,22% | 42,14% |
| Nhiễu rộng (`wide_dr`) | 55,00% | 95,00% | 96,07% |
| Nhiễu theo log thật (`targeted_dr`) | **98,33%** | 91,11% | 92,66% |

Trộn thẳng dữ liệu mô phỏng giúp Recall đêm mưa tăng 8,33 điểm phần trăm, nhưng Recall ban ngày từ 95,56% giảm xuống còn 37,22%. Dữ liệu mô phỏng có nhãn đúng mà vẫn gây ra vấn đề này vì các kênh đặc trưng lệch cả giá trị trung bình lẫn thang đo so với dữ liệu thật. Mô phỏng gốc cũng thiếu hiện tượng mất tín hiệu khi trời mưa.

Trong khi đó, `wide_dr` làm mất 78% tín hiệu, cao hơn bốn lần tỷ lệ đo được. Với mức nhiễu biên độ ±340%, mô hình dễ mất cả những đặc trưng giúp phân biệt người đi bộ và xe đạp với phông nền. Recall đêm mưa dừng ở 55,00%, bằng mức chỉ dùng dữ liệu thật.

Targeted DR tính trung bình và độ lệch chuẩn của từng kênh trên những giá trị còn tín hiệu. Sau khi căn chỉnh dữ liệu mô phỏng theo các thống kê đó, thuật toán mới cho một phần giá trị về 0 theo tỷ lệ đo được. Cách làm này tránh tính ảnh hưởng của mất tín hiệu hai lần.

So với mô phỏng gốc, Recall đêm mưa tăng 35 điểm phần trăm. Tuy nhiên, Recall ban ngày vẫn thấp hơn `v1` tới 4,44 điểm phần trăm. Mức giảm này vượt giới hạn 4 điểm của CP5. Tôi muốn biết liệu khi phối hợp cả hai nguồn dữ liệu, mô hình có giữ được mức cải thiện ban đêm mà vẫn đạt yêu cầu ban ngày hay không.

![So sánh bốn phương án dùng dữ liệu mô phỏng](../results/fig_cp4_sim_dr.png)

## 5. Tỷ lệ trộn, hiệu chuẩn và bàn giao det-v2 (CP5)

Tôi chọn **α = 0,30 và ngưỡng quyết định 0,50**. Với cùng tổng trọng số huấn luyện, dữ liệu thật chiếm 70% và dữ liệu tổng hợp chiếm 30%. Trên cùng tập kiểm định thật, số ca đêm mưa bị bỏ sót giảm từ 27 xuống 1. Ban ngày, số ca bỏ sót tăng từ 8 lên 15 và số báo động giả tăng từ 3 lên 9.

| Huấn luyện cùng tổng trọng số 684 | Recall đêm mưa | F1 ban ngày |
|---|---:|---:|
| `v1` chỉ dùng dữ liệu thật, α = 0 | 55,00% | 96,90% |
| Lặp khung đêm mưa thật ×15 rồi chuẩn hóa trọng số | 75,00% | 93,63% |
| Trộn AI chưa lọc và mô phỏng chưa hiệu chỉnh, α = 0,30 | 61,67% | 61,27% |
| `det-v2` dùng AI đã lọc và Targeted DR, α = 0,30 | **98,33%** | **93,22%** |

### Vì sao dừng ở 30% dữ liệu tổng hợp?

So với `v1`, cả F1 và Recall ban ngày đều chỉ được giảm tối đa 4 điểm phần trăm. Như vậy, F1 phải đạt ít nhất 92,90% và Recall phải đạt ít nhất 91,56%. Trong bốn tỷ lệ đáp ứng điều kiện này (0%, 10%, 20% và 30%), tỷ lệ 30% cho Recall đêm mưa cao nhất. Khi đó F1 ban ngày giảm 3,68 điểm phần trăm và Recall giảm 3,89 điểm phần trăm.

| α bị loại | Recall đêm mưa | Recall ban ngày | F1 ban ngày |
|---|---:|---:|---:|
| 45% | 98,33% | 90,00% | 91,78% |
| 65% | 100,00% | 86,67% | 88,64% |
| 85% | 100,00% | 77,22% | 81,05% |

Ở tỷ lệ 45%, mô hình vẫn bỏ sót một ca đêm mưa. Tăng lên 65% hoặc 85% giúp mô hình nhận ra cả 60 ca. Tuy nhiên, cả ba tỷ lệ trong bảng đều khiến F1 và Recall ban ngày xuống dưới mức cho phép.

Sau khi thử 15 ngưỡng, tôi giữ ngưỡng 0,50 cho `det-v2`. F1 đêm mưa đạt 99,16% và Precision ban ngày đạt 94,83%. Trong 180 ca âm tính ban ngày có 9 báo động giả, nên FPR bằng 9/180 = 5,00%, vừa chạm giới hạn. Sai số hiệu chuẩn xác suất ECE là 0,033207.

![Recall trên tập thật, tập lẫn ảnh sinh và ngưỡng bảo vệ ban ngày](../results/fig_cp5_mixing.png)

Nếu chọn theo đỉnh của đường nét đứt, tôi sẽ lấy α = 65% vì Recall trên tập này đạt 94,51%. Tuy nhiên, 240 mẫu tổng hợp trong đó đã được dùng để huấn luyện. Chỉ 60 mẫu còn lại là dữ liệu thật. Tỷ lệ này cũng khác hẳn điều kiện vận hành. Trên tập kiểm định thật, lựa chọn 65% khiến F1 ban ngày giảm 8,26 điểm phần trăm.

### Bốn lỗi cài sẵn

| Lỗi và vị trí | Hậu quả và cách sửa |
|---|---|
| B1 · `audit.optimism_gap` | Phép trừ bị đảo dấu nên điểm bị thổi phồng lại cho kết quả âm. Công thức đúng lấy Recall khi chia theo khung trừ Recall khi chia theo cảnh. |
| B2 · `label_trust.box_area` | Nếu cả chiều rộng và chiều cao của phần giao đều âm, tích của chúng lại dương. Hai hộp rời nhau vì thế vẫn có thể có IoU dương. Đặt từng kích thước âm về 0 trước khi nhân sẽ tránh lỗi này. |
| B3 · `sim_adapt.channel_mean_std` | Dùng chung một giá trị trung bình và một độ lệch chuẩn cho mọi kênh làm sai thang đo của từng kênh. Bản sửa tính riêng từng cột bằng `axis=0` và đặt độ lệch chuẩn tối thiểu là 10⁻⁶. |
| B4 · `mixing.expected_calibration_error` | Lấy trung bình đều khiến một nhóm chỉ có vài mẫu ảnh hưởng ngang với nhóm có hàng trăm mẫu. Khi tính ECE, mỗi nhóm cần có trọng số bằng tỷ lệ mẫu của nhóm đó trong toàn tập. |

## 6. Đối chiếu dự đoán và đề xuất cho Buổi 13

1. **Chia theo khung.** Đúng như dự đoán, Recall đêm mưa tăng từ 55,00% lên 95,45%. Cả tập kiểm định đều gồm các khung thuộc những cảnh mô hình từng thấy.
2. **Trộn trực tiếp dữ liệu AI.** Tôi dự đoán đúng mức giảm nhẹ của Recall ban ngày, từ 95,56% xuống 94,44%. Riêng đêm mưa, tôi đã đoán sai chiều. Recall giảm từ 55,00% xuống 45,00% khi chỉ bổ sung dữ liệu AI chưa lọc.
3. **Lặp mẫu.** Dự đoán đúng về lượng thông tin thu được. Ví dụ ở mục 1 xét riêng 24 khung, còn thí nghiệm dùng 12 khung đêm mưa và tính ESS trên toàn tập. Việc tăng trọng số cho cùng 12 khung khiến 852 lượt danh nghĩa chỉ tương đương 215,27 mẫu theo công thức Kish.
4. **Thêm nhiễu theo log thật.** Cách này giữ được nhiều tín hiệu hữu ích hơn như dự đoán. Recall đêm mưa đạt 98,33%, cao hơn 43,33 điểm phần trăm so với khi thêm nhiễu rộng.
5. **Quên nhóm cũ.** F1 ban ngày giảm 15,85 điểm phần trăm khi α = 85%, đúng với dự đoán. Ban đầu tôi chú ý đến nguy cơ báo nhầm. Kết quả cho thấy mô hình còn bỏ sót nhiều đối tượng hơn, với Recall giảm 18,33 điểm phần trăm.

### Nếu chỉ trộn dữ liệu AI thì sao?

Dự đoán 2 dễ bị đánh giá nhầm nếu chỉ nhìn vào mức 61,67% trong [kết quả CP5](../results/cp5_mixing.json). Ở phép đo đó, phần dữ liệu tổng hợp gồm cả `gen_pool` lẫn dữ liệu mô phỏng.

Để tách riêng ảnh hưởng của dữ liệu AI, Codex thực hiện thêm ba phép đo trên dữ liệu cá nhân. Cả ba cùng dùng `honest_val_mask`, trộn dữ liệu thật với dữ liệu AI ở α = 0,30 bằng `make_same_budget_mix`, huấn luyện bằng `train_detector_head` và đánh giá ở ngưỡng 0,50. Đây là kết quả bổ sung ngoài các tệp do `run.py all` tạo ra.

| Dữ liệu AI dùng để huấn luyện | Số mẫu AI | Recall đêm mưa | Recall ban ngày |
|---|---:|---:|---:|
| Toàn bộ dữ liệu gốc | 640 | 27/60 = 45,00% | 170/180 = 94,44% |
| Chỉ loại rò rỉ và gần trùng | 533 | 24/60 = 40,00% | 168/180 = 93,33% |
| Kiểm chứng nhãn rồi loại rò rỉ và gần trùng | 338 | 58/60 = 96,67% | 166/180 = 92,22% |

Dòng đầu trả lời câu hỏi về việc trộn thẳng, nhưng vẫn có mẫu rò rỉ từ tập kiểm định. Để đánh giá riêng bước kiểm chứng nhãn, tôi so sánh hai dòng cuối vì cả hai đã loại mẫu rò rỉ và gần trùng. Sau khi lọc nhãn, mô hình nhận ra thêm 34 ca đêm mưa và bỏ sót thêm 2 ca ban ngày. Với kết quả này, tôi sẽ kiểm tra độ tin cậy của nhãn trước khi ưu tiên những mẫu mà mô hình thấy khó.

### Đề xuất kiểm định vòng kín

Tôi đề xuất phát lại log của những cảnh chưa dùng để chọn α hay ngưỡng quyết định. Trên cùng tuyến đường và trong cùng điều kiện, cần so sánh `det-v2` với phiên bản cũ về số người đi bộ hoặc xe đạp bị bỏ sót, số lần phanh nhầm và thời gian phản ứng.

Tôi sẽ kiểm tra các cảnh ban ngày trước. FPR đã chạm 5% và Recall chỉ cao hơn mức tối thiểu khoảng 0,11 điểm phần trăm. Nếu FPR vượt 5% hoặc Recall giảm quá 4 điểm phần trăm so với mô hình gốc, tôi đề xuất giữ `v1` và thử lại α = 20% trước khi cân nhắc phát hành.
