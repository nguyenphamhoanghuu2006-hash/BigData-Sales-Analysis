import dask.dataframe as dd
import matplotlib.pyplot as plt
from pathlib import Path
import time

start = time.perf_counter()

# Đường dẫn dữ liệu
folder = Path(__file__).parent
file = folder / "data" / "sales_2024.csv"

# Tạo thư mục lưu kết quả
output = folder / "results"
output.mkdir(exist_ok=True)

# Đọc dữ liệu bằng Dask
df = dd.read_csv(
    file.as_posix(),
    usecols=["Month", "Currency", "Line Total"],
    dtype={
        "Month": "int64",
        "Currency": "str",
        "Line Total": "float64"
    },
    blocksize="32MB"
)

print("===== PHÂN TÍCH DOANH THU =====")

# Tính doanh thu theo tháng và tiền tệ
revenue = (
    df.groupby(["Month", "Currency"])["Line Total"]
    .sum()
    .compute()
    .unstack()
    .sort_index()
)

print("\n===== DOANH THU THEO THÁNG =====")
print(revenue.round(2))

print("\n===== DOANH THU CẢ NĂM =====")
print(revenue.sum().round(2))

# Lưu kết quả thống kê
revenue.to_csv(
    output / "monthly_revenue.csv",
    encoding="utf-8-sig"
)

# Vẽ biểu đồ
fig, axes = plt.subplots(2, 2, figsize=(14, 9))

colors = ["#2563EB", "#16A34A", "#EA580C", "#9333EA"]

for ax, currency, color in zip(
        axes.flat, revenue.columns, colors):

    ax.plot(
        revenue.index,
        revenue[currency] / 1_000_000,
        marker="o",
        linewidth=2.5,
        color=color
    )

    ax.set_title(
        f"Doanh thu theo tháng - {currency}",
        fontweight="bold"
    )

    ax.set_xlabel("Tháng")
    ax.set_ylabel(f"Triệu {currency}")
    ax.set_xticks(range(1, 13))
    ax.grid(alpha=0.3)

fig.suptitle(
    "PHÂN TÍCH DOANH THU NĂM 2024",
    fontsize=18,
    fontweight="bold"
)

plt.tight_layout()

plt.savefig(
    output / "monthly_revenue.png",
    dpi=300,
    bbox_inches="tight"
)

end = time.perf_counter()

print(f"\nThời gian xử lý: {end - start:.2f} giây")
print("Đã lưu biểu đồ vào thư mục results")

plt.show()