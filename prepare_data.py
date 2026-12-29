import dask.dataframe as dd
from pathlib import Path
import time

start = time.perf_counter()

folder = Path(__file__).parent / "data"
file = folder / "transactions.csv"
output = folder / "sales_2024.csv"

print("===== CHUẨN BỊ DỮ LIỆU =====")

# Đọc dữ liệu bằng Dask
df = dd.read_csv(
    file.as_posix(),
    dtype=str,
    blocksize="32MB"
)

# Xử lý dữ liệu thiếu
df["Size"] = df["Size"].fillna("Unknown")
df["Color"] = df["Color"].fillna("Unknown")

# Chuẩn hóa kiểu dữ liệu
cols = [
    "Unit Price",
    "Discount",
    "Line Total",
    "Invoice Total"
]

for col in cols:
    df[col] = df[col].astype("float64")

df["Quantity"] = df["Quantity"].astype("int64")

# Chuẩn hóa thời gian
df["Date"] = dd.to_datetime(df["Date"])

# Lọc dữ liệu năm 2024
df = df[df["Date"].dt.year == 2024]

df["Year"] = df["Date"].dt.year
df["Month"] = df["Date"].dt.month
df["Day"] = df["Date"].dt.day

print("Đang xuất file dữ liệu...")

# Xuất thành một file CSV duy nhất
df.to_csv(
    output.as_posix(),
    single_file=True,
    index=False,
    encoding="utf-8"
)

# Kiểm tra file sau khi xuất
result = dd.read_csv(
    output.as_posix(),
    dtype=str,
    blocksize="32MB"
)

size = output.stat().st_size / 1_000_000
total = len(result)

print("\n===== KẾT QUẢ =====")
print("Tên file:", output.name)
print(f"Dung lượng: {size:.2f} MB")
print(f"Số bản ghi: {total:,}")
print("Số cột:", len(result.columns))

if size > 100 and 1_000_000 <= total <= 5_000_000:
    print("ĐẠT YÊU CẦU DỮ LIỆU")
else:
    print("CẦN KIỂM TRA LẠI")

end = time.perf_counter()

print(f"Thời gian: {end - start:.2f} giây")
print("===== HOÀN THÀNH =====")