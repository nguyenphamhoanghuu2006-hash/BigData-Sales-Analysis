import dask.dataframe as dd
import pandas as pd
import matplotlib.pyplot as plt
from pathlib import Path
import time

start = time.perf_counter()

folder = Path(__file__).parent
file = folder / "data" / "sales_2024.csv"

output = folder / "results"
output.mkdir(exist_ok=True)

print("===== PHÂN TÍCH KHÁCH HÀNG =====")

# Đọc dữ liệu
df = dd.read_csv(
    file.as_posix(),
    usecols=[
        "Customer ID",
        "Invoice ID",
        "Transaction Type"
    ],
    dtype=str,
    blocksize="32MB"
)

# Chỉ lấy giao dịch mua hàng
sales = df[df["Transaction Type"] == "Sale"]

# Đếm số hóa đơn khác nhau của mỗi khách hàng
customers = (
    sales.groupby("Customer ID")["Invoice ID"]
    .nunique()
    .compute()
)

print("\n===== THỐNG KÊ KHÁCH HÀNG =====")
print(f"Tổng số khách hàng: {len(customers):,}")
print(f"Số lần mua trung bình: {customers.mean():.2f}")
print(f"Số lần mua nhiều nhất: {customers.max()}")

# Phân nhóm khách hàng theo tần suất mua
groups = pd.cut(
    customers,
    bins=[0, 1, 3, 5, 10, float("inf")],
    labels=[
        "1 lần",
        "2-3 lần",
        "4-5 lần",
        "6-10 lần",
        "Trên 10 lần"
    ]
)

result = groups.value_counts(sort=False)

print("\n===== PHÂN NHÓM KHÁCH HÀNG =====")
print(result)

# Lưu kết quả
result.to_csv(
    output / "customer_frequency.csv",
    encoding="utf-8-sig"
)

# Vẽ biểu đồ
plt.figure(figsize=(12, 7))

colors = [
    "#3498DB",
    "#2ECC71",
    "#F1C40F",
    "#E67E22",
    "#9B59B6"
]

bars = plt.bar(
    result.index.astype(str),
    result.values,
    color=colors,
    width=0.6
)

plt.bar_label(
    bars,
    labels=[f"{v:,}" for v in result.values],
    padding=5,
    fontsize=11
)

plt.title(
    "PHÂN NHÓM KHÁCH HÀNG THEO TẦN SUẤT MUA NĂM 2024",
    fontsize=15,
    fontweight="bold"
)

plt.xlabel("Số lần mua hàng")
plt.ylabel("Số lượng khách hàng")
plt.grid(axis="y", alpha=0.3)
plt.margins(y=0.15)
plt.tight_layout()

plt.savefig(
    output / "customer_frequency.png",
    dpi=300,
    bbox_inches="tight"
)

end = time.perf_counter()

print(f"\nThời gian xử lý: {end - start:.2f} giây")
print("Đã lưu kết quả thành công!")

plt.show()