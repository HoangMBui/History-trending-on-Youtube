# Dự đoán lượt xem video lịch sử trên YouTube

Sản phẩm cuối khóa CSA (MindX).

## Vấn đề
Học sinh, giáo viên và người làm nội dung nhỏ bỏ nhiều ngày để làm một video lịch sử mà không biết nên kỳ vọng bao nhiêu lượt xem, hay nên để ý điều gì.

## Câu hỏi thống kê
1. Số người đăng ký liên quan tới lượt xem mạnh đến đâu?
2. Kênh nhỏ có video vượt số người đăng ký của mình không?
3. Video dài bao nhiêu phút thì hay vượt mức thường của kênh?
4. Tiêu đề dạng câu hỏi có đi kèm nhiều lượt xem hơn không?

## Cách chạy
```bash
python3 -m venv .venv
source .venv/bin/activate        # Windows: .venv\Scripts\Activate.ps1
pip install -r requirements.txt
streamlit run app.py
```
Muốn huấn luyện lại thì chạy toàn bộ `notebooks/eda_and_model.ipynb`.

## Dữ liệu
4.918 video của 235 kênh thiên về lịch sử, lấy bằng YouTube Data API ngày 23/12/2026. Sau khi làm sạch còn 4.541 video của 195 kênh.

## Kết quả
| Mô hình | R² trên tập Test |
|---|---|
| Đơn biến (người đăng ký) | 0,87 |
| Đa biến, số thô | 0,26 |
| **Đa biến, có log** | **0,93** |

Trên những kênh mô hình chưa từng thấy, R² là 0,92. Nhưng khi chỉ so các kênh cùng cỡ, R² chỉ còn 0,02 đến 0,46: mô hình biết mức thường gặp của một cỡ kênh, không biết video nào sẽ nổi.

## Các file
| File | Nội dung |
|---|---|
| `data/raw_data.csv` | Dữ liệu gốc |
| `data/clean_data.csv` | Dữ liệu sạch, có cột mới |
| `data/sai_so.csv` | Khoảng sai số theo cỡ kênh |
| `notebooks/eda_and_model.ipynb` | Làm sạch, biểu đồ, mô hình |
| `utils.py` | Hàm dùng chung |
| `app.py` | Web Streamlit |
| `model.pkl` | Mô hình đã huấn luyện |
