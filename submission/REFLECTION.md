# Phản tư và khai báo sử dụng AI · Lab Day 27

## 1. Khai báo sử dụng công cụ AI

- Công cụ đã dùng là OpenAI Codex.
- Ở CP0, Codex hỗ trợ đọc yêu cầu, kiểm tra môi trường, soạn bản nháp 5 dự đoán kèm giải thích và chạy `python run.py check CP0`.
- Ở CP1, Codex giải thích hiện tượng rò rỉ cảnh, sửa dấu của `optimism_gap`, viết ba hàm còn thiếu trong `starter/audit.py` và chạy các kiểm thử CP1.
- Ở CP2, Codex sửa cách tính diện tích hộp và viết các hàm tính IoU, lọc nhãn theo thứ tự ưu tiên và đánh giá bộ lọc trên tập kiểm tay trong `starter/label_trust.py`.
- Ở CP3, Codex viết bốn hàm trong `starter/curation.py` để tính độ tương đồng cosine, loại mẫu rò rỉ và gần trùng, tính ESS và chọn mẫu theo độ bất định của mô hình với hạn mức cho từng lớp.
- Ở CP4, Codex sửa lỗi B3 trong `starter/sim_adapt.py` và viết các hàm lọc mẫu mô phỏng lỗi, ước lượng thống kê từ log đêm mưa thật và áp dụng Targeted DR.
- Ở CP5, Codex sửa cách tính ECE, viết các hàm trộn dữ liệu và chọn ngưỡng trong `starter/mixing.py`. Codex cũng viết `build_v2_recipe` để so sánh các nguồn dữ liệu, cân bằng trọng số lớp và hiệu chuẩn xác suất trên tập kiểm định thật.
- Ở CP6, Codex tổng hợp số liệu, tính thêm các đối chứng chỉ dùng `gen_pool` cùng dữ liệu thật và soạn bản nháp báo cáo, bao gồm phần phản tư này.

## 2. Kiểm chứng độc lập

Tôi đã tự chạy kiểm thử CP2 và các lệnh tạo kết quả, chấm thử trên máy. Bộ chấm công khai kiểm tra thứ tự lọc bằng bốn mẫu. Kết quả `R2.filter_label_trust` ghi nhận một mẫu được giữ, một mẫu thiếu vật, một mẫu lệch hộp và một mẫu thừa vật. Tổng bốn nhóm bằng số mẫu đầu vào. Trên dữ liệu cá nhân, kết quả trong [cp2_label_trust.json](../results/cp2_label_trust.json) cũng cho phép kiểm tra phép đếm này bằng 445 + 65 + 65 + 65 = 640.

Ở CP0, bản nháp của AI dự đoán Recall đêm mưa tăng nhẹ nếu trộn dữ liệu AI chưa kiểm chứng. Tôi đã đặt câu hỏi liệu Recall có thể giảm khi thêm nhiều ca khó. Kết quả trộn thô của CP5 đạt 61,67% nhưng có cả dữ liệu mô phỏng, nên riêng con số này chưa trả lời được câu hỏi. Trong phép đo bổ sung do Codex thực hiện với dữ liệu thật và `gen_pool` chưa lọc, Recall đêm mưa giảm từ 55% xuống 45%. Sau khi khử rò rỉ và gần trùng ở cả hai phương án, nhóm chưa kiểm chứng nhãn đạt 40% và nhóm có kiểm chứng nhãn đạt 96,67%. Vì vậy cần phân biệt độ khó của mẫu với độ tin cậy của nhãn khi giải thích kết quả.
