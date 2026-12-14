# Phản tư và khai báo sử dụng AI · Lab Day 27

## 1. Khai báo sử dụng công cụ AI

Tôi dùng OpenAI Codex trong suốt bài lab. Ở CP0, Codex giúp tôi đọc đề, kiểm tra môi trường, soạn bản nháp 5 dự đoán kèm giải thích và chạy `python run.py check CP0`.

Codex viết mã cho cả năm tệp trong bài và sửa bốn lỗi cài sẵn.

| Tệp | Phần Codex thực hiện |
|---|---|
| CP1 · `starter/audit.py` | Giải thích vì sao chia theo khung gây rò rỉ cảnh, sửa dấu của `optimism_gap`, viết ba hàm còn thiếu và chạy kiểm thử CP1. |
| CP2 · `starter/label_trust.py` | Sửa cách tính diện tích hộp, viết các hàm tính IoU, lọc nhãn theo thứ tự ưu tiên và đánh giá bộ lọc trên tập kiểm tay. |
| CP3 · `starter/curation.py` | Viết bốn hàm tính độ tương đồng cosine, loại mẫu rò rỉ và gần trùng, tính ESS và chọn mẫu theo độ bất định với hạn mức cho từng lớp. |
| CP4 · `starter/sim_adapt.py` | Sửa lỗi B3, viết các hàm loại mẫu mô phỏng lỗi, ước lượng thống kê từ log đêm mưa thật và áp dụng Targeted DR. |
| CP5 · `starter/mixing.py` | Sửa cách tính ECE, viết các hàm trộn dữ liệu và chọn ngưỡng. Trong thử thách mở, Codex viết `build_v2_recipe` để so sánh các nguồn dữ liệu, cân bằng trọng số từng lớp và hiệu chuẩn xác suất trên tập kiểm định thật. |

Ở CP6, Codex tổng hợp số liệu, thực hiện thêm các phép đo chỉ trộn `gen_pool` với dữ liệu thật và soạn bản nháp báo cáo cùng phần phản tư này. Tôi cũng dùng Codex với công cụ Humanizer để biên tập lại cả hai văn bản.

## 2. Kiểm chứng độc lập

Tôi tự chạy kiểm thử CP2, tạo kết quả và chấm thử trên máy. Một ảnh có thể mắc nhiều lỗi cùng lúc. Nếu bộ lọc tính ảnh đó vào cả hai nhóm, tổng số mẫu sau khi phân loại sẽ vượt quá số mẫu đầu vào.

Trong bài kiểm tra `R2.filter_label_trust`, bộ chấm công khai đưa vào bốn mẫu. Bộ lọc giữ một mẫu, loại một mẫu thiếu vật, một mẫu lệch hộp và một mẫu thừa vật. Trong [cp2_label_trust.json](../results/cp2_label_trust.json), 445 mẫu được giữ và mỗi nhóm lỗi có 65 mẫu. Cộng lại được 445 + 65 + 65 + 65 = 640, đúng bằng số mẫu ban đầu.

### Điều tôi còn băn khoăn ở dự đoán thứ hai

Trong bản nháp CP0, Codex dự đoán Recall đêm mưa sẽ tăng nhẹ. Lúc đọc đến đây, tôi lại nghĩ đến khả năng Recall giảm vì mô hình phải học thêm nhiều ca khó. Tôi giữ nguyên dự đoán ban đầu trong báo cáo để đối chiếu sau thí nghiệm.

Ở CP5, Recall đêm mưa đạt 61,67%, cao hơn mức 55% ban đầu. Thoạt nhìn, con số này có vẻ khớp với dự đoán trong báo cáo. Nhưng lần đó mô hình học từ cả dữ liệu AI lẫn dữ liệu mô phỏng. Khi Codex đo riêng trường hợp chỉ bổ sung `gen_pool` chưa lọc, Recall đêm mưa giảm từ 55% xuống 45%. Kết quả này phù hợp với điều tôi băn khoăn, dù chưa đủ để kết luận nguyên nhân là do có thêm nhiều ca khó.

Hai phép đo tiếp theo đều loại mẫu rò rỉ và gần trùng. Nếu bỏ qua bước kiểm chứng nhãn, Recall đêm mưa là 40%. Khi thêm bước này trước khi lọc trùng, Recall đạt 96,67%. Một cảnh khó vẫn có thể có nhãn đúng. Vì vậy, trước khi ưu tiên những mẫu mà mô hình còn phân vân, tôi cần biết nhãn của chúng có đáng tin hay không.
