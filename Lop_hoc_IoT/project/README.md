# Dựng lại lớp học Sóng

## Đề cương cuối kỳ TEL1482 gồm 16 câu

Mở `../on-thi/index.html` hoặc chọn **Ôn thi cuối kỳ TEL1482** trên trang lớp học. Bộ câu hỏi cuối kỳ có bốn nhóm A–D, mỗi nhóm bốn câu; đề thi lấy một câu mỗi nhóm, 75 phút, không dùng tài liệu. Trang mới có lời giải từng ý, bảng so sánh, phương trình, đồ thị BER và sơ đồ giám sát trạm sạc; các liên kết chỉ về bài tương ứng trong bộ 31 câu để đọc sâu.

Bản Word có phương trình chỉnh sửa được nằm ở `../tai-lieu/De_cuong_on_thi_TEL1482_16_cau_loi_giai_chi_tiet.docx`. PDF câu hỏi nguồn được giữ nguyên tại `../tai-lieu/Cau_hoi_on_tap_cuoi_ky_TEL1482.pdf`. Lời giải là tài liệu tự học, không phải đáp án chính thức của giảng viên.

Dữ liệu và chương trình tạo trang cùng bản Word nằm trong `tel1482`. Chạy `python tel1482/build.py` bằng môi trường có python-docx và Pillow. Bộ 31 câu, video và dữ liệu tự luyện cũ vẫn dùng được độc lập. Thay đổi dữ liệu cần tạo lại bản Word/trang HTML và kiểm tra hiển thị trước khi phát hành.

Mở `index.html` ở thư mục cha bằng Chrome hoặc Edge để học. Chạy trực tiếp từ ổ đĩa cũng phát được phim, chấm bài, mở bảng học và lưu vở ghi. Trình duyệt lưu tiến độ trên thiết bị đang sử dụng. Liên kết đọc sâu dẫn ra nguồn trên Internet.

## Nội dung và nguồn

- `course.json` chứa 31 câu theo hai bộ đề tiếng Việt và tiếng Anh, phần lý thuyết, bài vận dụng, đáp án và liên kết nguồn của từng câu. Các trường hợp minh họa trong bài 24 và 26 dùng để học phương pháp. Kết quả thật của nhóm cần đối chiếu báo cáo lớp.
- `speech1.json` đến `speech4.json` là kịch bản tiếng Việt. Dấu gạch đứng chia mỗi đoạn ở chỗ ngắt lời. Giọng tổng hợp cục bộ là Microsoft An (vi-VN).
- `captions.json` chứa sáu câu phụ đề mỗi bài. Phụ đề, lời giảng bấm để tua và chữ trên phim dùng ký hiệu viết như −105 dBm hoặc 12 mA·s, tương ứng cùng lời đọc trong kịch bản.
- `visuals1.json` đến `visuals4.json` chứa tiêu đề cảnh và dữ liệu minh họa. Các sơ đồ và đồ thị được dựng bằng mã. Phông chữ lấy từ Windows.
- `quiz.json` chứa các phương án tự kiểm. Phương án đầu là đáp án trước khi trộn. Bộ đếm trên thanh đầu trang ghi số bài đã trả lời đúng ít nhất một lần ở thẻ Tự kiểm.
- `study.json` chứa phần hiểu nhanh, câu tự luận, ba ý tự chấm ba ý tự đánh giá câu hỏi đề gốc, câu hỏi tiếng Anh nguyên văn và hai biến thể vận dụng cho mỗi bài. Lộ trình ôn có lượt chẩn đoán tám câu, lượt riêng cho bốn chương, đề 31 câu và lượt luyện câu còn vướng. Mỗi lượt lưu lựa chọn để tiếp tục sau khi mở lại trên cùng trình duyệt và cùng đường dẫn.
- `../assets/lab.js` và `lab-examples.js` chứa phép tính tương tác cho đủ 31 bài, giả định, đơn vị và kiểm tra đầu vào. Phần tra cứu tại chỗ giải thích ký hiệu và thuật ngữ theo từng bài. Lượt tự luận dùng đề gốc và ghi tự đánh giá độc lập với điểm trắc nghiệm. Bốn bài thực hành tổng hợp có dữ liệu và thang tự chấm. Có thể nhập số thập phân bằng dấu phẩy. Mỗi bài có phần đối chiếu lập luận sau khi tự giải.
- `../videos` chứa MP4, poster, phụ đề WebVTT và tệp JSON ghi mốc bắt đầu/kết thúc thật từng câu. Video MP4 có phụ đề trực tiếp trên hình.
- Cách tổ chức lớp học tham khảo [OpenMAIC](https://github.com/THU-MAIC/OpenMAIC). Lớp này dùng giao diện chạy ngoại tuyến và học liệu được dựng riêng từ đề ôn tập.

## Môi trường dựng phim

Đã dựng với Windows, PowerShell 7, Python 3.11.8, Pillow 12.2.0, NumPy 2.4.6, imageio-ffmpeg 0.8.2 và FFmpeg 9.0.2. PowerShell dùng System.Speech và giọng Microsoft An đã cài trên máy. Cần các thành phần này khi dựng lại phim. Khi mở lớp học chỉ cần trình duyệt và giữ nguyên các thư mục đi kèm.

Trong thư mục `project`, chạy các lệnh sau bằng PowerShell 7.

```powershell
1..4 | ForEach-Object { ./speak.ps1 -Part $_ }
python render.py 1 31 --jobs 3
python assemble.py
```

Thu âm từng câu vào thư mục tạm của Windows, sau đó dựng hình theo thời lượng âm thanh. Có thể thay hai chỉ số trong lệnh render để chỉ dựng lại một khoảng bài. Chạy lại assemble sau khi thay dữ liệu JSON nội dung, ngân hàng vận dụng, phương án trả lời hoặc thời lượng. Lớp phát H.264/AAC 1280 × 720 ở 25 hình/giây.

## Video chữa bài tổng hợp

Trong mục **Bài thực hành tổng hợp**, làm thử rồi mở **Xem video giải từng bước**. Mỗi ca có năm mốc chọn trực tiếp và lời giảng kèm dấu thời gian. Bốn phim trong `../ateliers` dùng dữ kiện của bốn ca viết. Dựng lại bằng các lệnh sau trong thư mục `project`.

```powershell
$voiceDir = Join-Path ([IO.Path]::GetTempPath()) 'song-workshop-voices'
$voiceIndex = Join-Path ([IO.Path]::GetTempPath()) 'song-workshop-voice.json'
python render_workshops.py --prepare-voice $voiceIndex
./speak_workshops.ps1 -Data $voiceIndex -Cache $voiceDir
python render_workshops.py --cache $voiceDir
```

## Bốn video chuyên sâu theo đề gốc

Mở `../chuyen-de/index.html`. Bốn tệp MP4 H.264/AAC có giọng đọc tiếng Việt, phụ đề trên hình và mốc chương MP4 ứng với đủ 31 câu. Bản WebVTT đi kèm mỗi phim. Dữ liệu gốc, đồ thị và mã dựng nằm ở `chuyen_de`. Dựng lại từ thư mục `project` bằng PowerShell.

```powershell
$lectureCache = Join-Path ([IO.Path]::GetTempPath()) 'song-chuyen-de-wav'
$lectureIndex = Join-Path ([IO.Path]::GetTempPath()) 'song-chuyen-de-voice.json'
python -B chuyen_de/voice.py $lectureIndex
./speak_workshops.ps1 -Data $lectureIndex -Cache $lectureCache
python -B chuyen_de/render_lectures.py --cache $lectureCache
```
