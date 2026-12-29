import dask.dataframe as dd
import dask
from pathlib import Path
import time

start = time.perf_counter()

# Đọc dữ liệu
file = Path(__file__).parent / "data" / "transactions.csv"

df = dd.read_csv(
    file.as_posix(),
    dtype=str,
    blocksize="32MB"
)

print("===== BẮT ĐẦU LÀM SẠCH DỮ LIỆU =====")

# 1. Xử lý dữ liệu bị thiếu
df["Size"] = df["Size"].fillna("Unknown")
df["Color"] = df["Color"].fillna("Unknown")

# 2. Chuyển đổi kiểu dữ liệu số
numeric_cols = [
    "Unit Price",
    "Quantity",
    "Discount",
    "Line Total",
    "Invoice Total"
]

for col in numeric_cols:
    df[col] = dd.to_numeric(df[col], errors="coerce")

# 3. Chuyển đổi ngày tháng
df["Date"] = dd.to_datetime(
    df["Date"],
    errors="coerce"
)

# 4. Tạo các cột thời gian
df["Year"] = df["Date"].dt.year
df["Month"] = df["Date"].dt.month
df["Day"] = df["Date"].dt.day

# 5. Kiểm tra kết quả
print("Đang xử lý dữ liệu, vui lòng chờ...")

missing, total, summary = dask.compute(
    df.isnull().sum(),
    df.shape[0],
    df.groupby("Transaction Type")["Line Total"].agg(
        ["min", "max"]
    )
)

print("\n===== DỮ LIỆU THIẾU SAU XỬ LÝ =====")
print(missing)

print("\n===== TỔNG SỐ BẢN GHI =====")
print(f"{total:,}")

print("\n===== KIỂM TRA GIÁ TRỊ GIAO DỊCH =====")
print(summary)

print("\n===== KIỂU DỮ LIỆU =====")
print(df.dtypes)

end = time.perf_counter()

print("\n===== THỜI GIAN XỬ LÝ =====")
print(f"{end - start:.2f} giây")

print("\n===== HOÀN THÀNH LÀM SẠCH =====")