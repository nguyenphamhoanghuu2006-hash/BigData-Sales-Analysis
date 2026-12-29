import dask.dataframe as dd
import pandas as pd
import matplotlib.pyplot as plt
from pathlib import Path
import time

start = time.perf_counter()

folder = Path(__file__).parent
output = folder / "results"
output.mkdir(exist_ok=True)

print("===== PHÂN TÍCH KHU VỰC =====")

# Đọc dữ liệu bán hàng bằng Dask
df = dd.read_csv(
    (folder / "data" / "sales_2024.csv").as_posix(),
    usecols=["Store ID", "Line Total", "Currency"],
    dtype={
        "Store ID": "int64",
        "Line Total": "float64",
        "Currency": "str"
    },
    blocksize="32MB"
)

# Đọc thông tin cửa hàng
stores = pd.read_csv(folder / "data" / "stores.csv")

# Chuẩn hóa tên quốc gia
stores["Country"] = stores["Country"].replace({
    "United States": "Mỹ",
    "中国": "Trung Quốc",
    "Deutschland": "Đức",
    "United Kingdom": "Anh",
    "France": "Pháp",
    "España": "Tây Ban Nha",
    "Portugal": "Bồ Đào Nha"
})

# Tính doanh thu từng cửa hàng
store_revenue = (
    df.groupby(["Store ID", "Currency"])["Line Total"]
    .sum()
    .compute()
    .reset_index()
)

# Liên kết dữ liệu cửa hàng
data = store_revenue.merge(
    stores[["Store ID", "Country", "City"]],
    on="Store ID",
    how="left",
    validate="many_to_one"
)

if data["Country"].isna().any():
    raise ValueError("Có cửa hàng chưa xác định quốc gia")

# Tính doanh thu theo quốc gia và tiền tệ
revenue = (
    data.groupby(["Country", "Currency"])["Line Total"]
    .sum()
    .reset_index()
)

print("\n===== DOANH THU THEO QUỐC GIA =====")
print(revenue.to_string(index=False, float_format="{:,.2f}".format))

# Lưu bảng kết quả
revenue.to_csv(
    output / "region_revenue.csv",
    index=False,
    encoding="utf-8-sig"
)

# Vẽ biểu đồ theo từng loại tiền tệ
fig, axes = plt.subplots(2, 2, figsize=(14, 9))

currencies = ["USD", "CNY", "EUR", "GBP"]

colors = [
    "#2980B9",
    "#27AE60",
    "#E67E22",
    "#8E44AD"
]

for ax, currency, color in zip(
        axes.flat, currencies, colors):

    temp = revenue[
        revenue["Currency"] == currency
    ].sort_values("Line Total", ascending=False)

    bars = ax.bar(
        temp["Country"],
        temp["Line Total"] / 1_000_000,
        color=color,
        width=0.5
    )

    ax.bar_label(
        bars,
        fmt="%.2f",
        padding=5
    )

    ax.set_title(
        f"Doanh thu theo quốc gia - {currency}",
        fontweight="bold"
    )

    ax.set_ylabel(f"Triệu {currency}")
    ax.grid(axis="y", alpha=0.3)
    ax.margins(y=0.2)

fig.suptitle(
    "PHÂN TÍCH DOANH THU THEO QUỐC GIA NĂM 2024",
    fontsize=17,
    fontweight="bold"
)

plt.tight_layout()

plt.savefig(
    output / "region_revenue.png",
    dpi=300,
    bbox_inches="tight"
)

end = time.perf_counter()

print(f"\nThời gian xử lý: {end - start:.2f} giây")
print("Đã lưu kết quả thành công!")

plt.show()