# Phân tích dữ liệu bán lẻ thời trang quy mô lớn năm 2024

## 1. Giới thiệu

Đồ án học phần Công nghệ phân tích dữ liệu lớn – Trường Đại học Nguyễn Tất Thành.

Đề tài sử dụng Python và Dask để xử lý, phân tích và trực quan hóa dữ liệu bán lẻ thời trang năm 2024.

## 2. Công nghệ sử dụng

- Python 3.12
- Pandas
- Dask
- NumPy
- Matplotlib
- Seaborn
- PyArrow
- Psutil
- PyCharm

## 3. Bộ dữ liệu

- Tên bộ dữ liệu: Global Fashion Retail Sales
- Dung lượng dữ liệu phân tích: 449,15 MB
- Số bản ghi: 3.150.961
- Số thuộc tính: 22
- Số cửa hàng: 35
- Số quốc gia: 7
- Thời gian phân tích: Năm 2024

[Tải bộ dữ liệu trên Kaggle](https://www.kaggle.com/datasets/ricgomes/global-fashion-retail-stores-dataset)

## 4. Chức năng chính

- Khảo sát và làm sạch dữ liệu.
- Phân tích doanh thu theo tháng.
- Xác định 10 sản phẩm bán chạy nhất.
- Phân nhóm khách hàng theo tần suất mua.
- Phân tích doanh thu theo quốc gia.
- Xây dựng Dashboard trực quan.
- So sánh hiệu năng xử lý dữ liệu.

## 5. Cấu trúc mã nguồn

| Tệp | Chức năng |
|---|---|
| main.py | Khảo sát dữ liệu |
| clean_data.py | Làm sạch dữ liệu |
| prepare_data.py | Chuẩn bị dữ liệu năm 2024 |
| revenue_analysis.py | Phân tích doanh thu |
| product_analysis.py | Phân tích sản phẩm |
| customer_analysis.py | Phân tích khách hàng |
| region_analysis.py | Phân tích khu vực |
| benchmark.py | Đánh giá hiệu năng |
| dashboard.py | Xây dựng Dashboard |
| results/ | Lưu kết quả phân tích |

## 6. Kết quả phân tích

### Doanh thu theo tháng

![Doanh thu](results/monthly_revenue.png)

### Top 10 sản phẩm bán chạy

![Sản phẩm](results/top10_products.png)

### Phân nhóm khách hàng

![Khách hàng](results/customer_frequency.png)

### Doanh thu theo quốc gia

![Khu vực](results/region_revenue.png)

### Dashboard tổng hợp

![Dashboard](results/dashboard_EUR.png)

## 7. Đánh giá hiệu năng

Kết quả trung bình sau 3 lần thực nghiệm trên tệp 449,15 MB.

| Phương pháp | Thời gian (giây) | RAM (MiB) |
|---|---:|---:|
| Pandas | 1.214 | 218.523 |
| Pandas Chunk | 1.419 | 106.890 |
| Dask | 1.330 | 1200.530 |

![Benchmark](results/benchmark.png)

Trong thử nghiệm này, Pandas có thời gian xử lý
trung bình thấp nhất. Pandas Chunk sử dụng ít RAM
nhất. Cả ba phương pháp cho kết quả tính toán
khớp nhau.

## 8. Hướng dẫn chạy chương trình

### Cài đặt thư viện

```bash
python -m pip install pandas "dask[dataframe]" numpy matplotlib seaborn pyarrow psutil scikit-learn
```

### Chuẩn bị dữ liệu

Tạo thư mục data trong thư mục dự án.
Tải và giải nén bộ dữ liệu Kaggle, sau đó đặt
các tệp CSV gốc vào thư mục data.

### Chạy lần lượt các chương trình

```bash
python main.py
python clean_data.py
python prepare_data.py
python revenue_analysis.py
python product_analysis.py
python customer_analysis.py
python region_analysis.py
python benchmark.py
python dashboard.py
```

## 9. Kết quả đầu ra

Các bảng thống kê CSV, biểu đồ PNG và Dashboard
được lưu trong thư mục results.
