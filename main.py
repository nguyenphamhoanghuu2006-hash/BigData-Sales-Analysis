import dask.dataframe as dd
from pathlib import Path

# Đường dẫn đến file dữ liệu
file = Path(__file__).parent / "data" / "transactions.csv"

# Kiểm tra dung lượng
size = file.stat().st_size / 1_000_000

print("===== THÔNG TIN DỮ LIỆU =====")
print(f"Dung lượng: {size:.2f} MB")

# Đọc dữ liệu bằng Dask
df = dd.read_csv(
    file.as_posix(),
    dtype=str,
    blocksize="32MB"
)

# Kiểm tra dữ liệu
print("Số cột:", len(df.columns))
print("Số phân vùng:", df.npartitions)

print("\n===== DANH SÁCH CÁC CỘT =====")
for column in df.columns:
    print(column)

print("\n===== 5 DÒNG ĐẦU TIÊN =====")
print(df.head().to_string())

print("\n===== TỔNG SỐ BẢN GHI =====")
print(f"{len(df):,} bản ghi")

# KIỂM TRA DỮ LIỆU BỊ THIẾU
print("\n===== DỮ LIỆU BỊ THIẾU =====")

missing = df.isnull().sum().compute()
print(missing)

# KIỂM TRA LOẠI GIAO DỊCH
print("\n===== LOẠI GIAO DỊCH =====")
print(df["Transaction Type"].value_counts().compute())

# KIỂM TRA LOẠI TIỀN TỆ
print("\n===== LOẠI TIỀN TỆ =====")
print(df["Currency"].value_counts().compute())

# KIỂM TRA THỜI GIAN
print("\n===== KHOẢNG THỜI GIAN =====")
print("Ngày bắt đầu:", df["Date"].min().compute())
print("Ngày kết thúc:", df["Date"].max().compute())

print("\n===== HOÀN THÀNH KIỂM TRA =====")