# Kiểm thử lớp học IoT qua đêm

[Mở lớp học](Lop_hoc_IoT/index.html) · [Bản để mang sang máy khác](Lop_hoc_IoT_ngoai_tuyen.zip)

Bắt đầu lúc 28/11/2026 23:16:55 và kết thúc khung theo dõi lúc 29/11/2026 07:16:55 (UTC+7). Báo cáo được lập lúc 29/11/2026 07:16:57. Nhật ký ghi sự kiện thực tế của hai trình kiểm thử. Các lượt chạy cách nhau khoảng 20 phút.

## Phát bài, làm bài và lưu vở

- Có 24/24 vòng phát và học thử đạt. Số vòng còn thiếu là 0.
- Trình duyệt phát trọn 186 lượt video bài học, trải trên 31/31 bài. Mỗi lượt kết hợp phát tới cuối, làm câu tự kiểm và lưu rồi đọc lại ghi chú sau khi tải lại trang.
- Hai trình duyệt được dùng dưới dạng cửa sổ kiểm thử riêng. Các bộ máy đã ghi nhận gồm chrome.exe, msedge.exe.
- Đã phát trọn 4/4 phim chữa bài ở tốc độ thật trong lượt dành riêng cho bốn tình huống.

Một hồ sơ học riêng đã đóng và mở lại trình duyệt nhiều lần qua các giờ. Có 7 lần vào học đạt kiểm tra và 0 lần báo lỗi. Các lần quay lại đối chiếu đúng vị trí video, vở ghi, bản nháp tự luận và lựa chọn đang dở trong đề đầu vào.

## Lượt ôn nâng cao

Có 23 vòng đạt đầy đủ kể từ khi bộ kiểm thử nâng cao được bổ sung. Mỗi vòng dùng một bản cục bộ hoặc một bản vừa giải nén, đặt trình duyệt ở chế độ ngoại tuyến.

- labs_test.py — 23 lượt đã qua.
- oral_test.py — 23 lượt đã qua.
- review_test.py — 23 lượt đã qua.
- state_regression.py — 23 lượt đã qua.

- `oral_test` kiểm tra nguyên văn 31 câu theo cả hai đề và việc lưu, mở lại phần tự luận. Từ khi bổ sung video chữa bài, lượt này còn kiểm tra phát, tua và đọc lời giảng của bốn ca.
- `review_test` làm lượt đầu vào, trả lời sai và chưa biết, ôn lại câu yếu rồi làm hai đề 31 câu. Kết quả so với khóa đối chiếu độc lập.
- `labs_test` thay dữ liệu, thử các giá trị biên và đầu vào không hợp lệ ở cả 31 bài.
- `state_regression` kiểm tra bàn phím, lưu hai thẻ trình duyệt, dữ liệu cũ, trường hợp trình duyệt chặn lưu và thứ tự kết quả luyện gần nhất.

## Sai lệch và kiểm tra gói cuối

Có 2 lần thử báo lỗi trong toàn bộ nhật ký. Những vòng phát có lần báo lỗi: [1]. Những vòng ôn nâng cao có lần báo lỗi: []. Vòng đầu từng dùng bộ đối chiếu thiếu dữ kiện dự trữ của câu 1. Sau khi bổ sung điều kiện, chương trình chạy lại thay vì tính lần lỗi là đạt.

Đã đạt bộ kiểm tra cuối trên bản giải nén riêng. Đã đọc và so sánh SHA-256 toàn bộ 171 tệp trong ZIP với thư mục học, đồng thời kiểm tra CRC. Tệp ZIP có 30,592,857 byte. Kết quả phản ánh các thao tác trình duyệt và dữ liệu đã thử. Người học dùng lượt tự luận và bài vận dụng để tự đánh giá mức hiểu.

Câu 24 và 26 có ví dụ giả định. Dữ liệu, chỉ số và ngưỡng thực tế của nhóm cần đối chiếu với báo cáo trên lớp.
