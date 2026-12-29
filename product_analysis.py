import dask.dataframe as dd
import matplotlib.pyplot as plt
from pathlib import Path
import time

start = time.perf_counter()

folder = Path(__file__).parent
file = folder / "data" / "sales_2024.csv"

output = folder / "results"
output.mkdir(exist_ok=True)

print("===== PHÂN TÍCH SẢN PHẨM =====")

# Đọc dữ liệu
df = dd.read_csv(
    file.as_posix(),
    usecols=["Product ID", "Quantity", "Transaction Type"],
    dtype={
        "Product ID": "str",
        "Quantity": "int64",
        "Transaction Type": "str"
    },
    blocksize="32MB"
)

# Chỉ lấy giao dịch bán hàng
sales = df[df["Transaction Type"] == "Sale"]

# Tính tổng số lượng bán theo sản phẩm
products = (
    sales.groupby("Product ID")["Quantity"]
    .sum()
    .compute()
)

# Lấy 10 sản phẩm bán chạy nhất
top10 = products.nlargest(10)

print("\n===== TOP 10 SẢN PHẨM BÁN CHẠY =====")
print(top10)

print("\nTổng số sản phẩm khác nhau:", len(products))

# Lưu kết quả
top10.to_csv(
    output / "top10_products.csv",
    encoding="utf-8-sig"
)

# Vẽ biểu đồ
plt.figure(figsize=(12, 7))

bars = plt.barh(
    top10.index.astype(str),
    top10.values,
    color="#2980B9"
)

plt.gca().invert_yaxis()

plt.bar_label(
    bars,
    padding=5,
    fontsize=11
)

plt.title(
    "TOP 10 SẢN PHẨM BÁN CHẠY NHẤT NĂM 2024",
    fontsize=16,
    fontweight="bold"
)

plt.xlabel("Số lượng bán")
plt.ylabel("Mã sản phẩm")
plt.grid(axis="x", alpha=0.3)
plt.margins(x=0.15)
plt.tight_layout()

plt.savefig(
    output / "top10_products.png",
    dpi=300,
    bbox_inches="tight"
)

end = time.perf_counter()

print(f"\nThời gian xử lý: {end - start:.2f} giây")
print("Đã lưu kết quả thành công!")

plt.show()