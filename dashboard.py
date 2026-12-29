"""Chạy trong thư mục BigData_Sales. Không cần máy chủ web."""
from pathlib import Path
import pandas as pd
import matplotlib.pyplot as plt

root = Path(__file__).resolve().parent
out = root / "results"
out.mkdir(exist_ok=True)
cols = ["Month", "Currency", "Product ID", "Line Total"]
parts = []
print("Đang tính doanh thu theo sản phẩm...")
for part in pd.read_csv(root/"data"/"sales_2024.csv", usecols=cols,
                        dtype={"Product ID": str}, chunksize=100_000):
    if part.isna().any().any():
        raise ValueError("Có dữ liệu thiếu trong các cột phân tích.")
    # Tiền trả hàng đã âm. Làm tròn đến đơn vị 1/100 trước khi cộng.
    part["cent"] = (part["Line Total"] * 100).round().astype("int64")
    parts.append(part.groupby(cols[:3])["cent"].sum())

detail = pd.concat(parts).groupby(level=[0, 1, 2]).sum()
products = detail.groupby(level=["Currency", "Product ID"]).sum().reset_index()
products["Revenue"] = products.pop("cent") / 100
products = products.sort_values(["Currency", "Revenue", "Product ID"],
                                ascending=[True, False, True])
monthly = detail.groupby(level=["Month", "Currency"]).sum().unstack(fill_value=0)/100
region = pd.read_csv(out/"region_revenue.csv")
freq = pd.read_csv(out/"customer_frequency.csv", index_col=0).iloc[:, 0]
if set(region["Currency"]) != set(monthly.columns):
    raise ValueError("Kiểm tra lại loại tiền trong region_revenue.csv")
for cur in monthly.columns:
    total = monthly[cur].sum()
    by_country = region.loc[region["Currency"] == cur, "Line Total"].sum()
    by_product = products.loc[products["Currency"] == cur, "Revenue"].sum()
    if max(abs(total-by_country), abs(total-by_product)) > 0.01:
        raise ValueError(f"Tổng {cur} không khớp. Chạy lại region_analysis.py và kiểm tra dữ liệu.")
    print(f"{cur}  {total:,.2f}  |  Khớp tổng theo tháng, sản phẩm và quốc gia")
products.to_csv(out/"product_revenue.csv", index=False, encoding="utf-8-sig", float_format="%.2f")

ink, blue, teal = "#142F48", "#2661AB", "#087C75"
plt.rcParams.update({"font.size": 10, "text.color": ink, "axes.labelcolor": ink,
                     "xtick.color": ink, "ytick.color": ink, "axes.spines.top": False,
                     "axes.spines.right": False, "axes.spines.left": False,
                     "axes.spines.bottom": False})
for cur in monthly.columns:
    line = monthly[cur].reindex(range(1, 13), fill_value=0)
    top = products[products.Currency == cur].head(10).iloc[::-1]
    countries = region[region.Currency == cur].sort_values("Line Total")
    fig, axes = plt.subplots(2, 2, figsize=(15, 9), facecolor="#EDF3F8")
    fig.subplots_adjust(left=.095, right=.965, top=.83, bottom=.08, wspace=.28, hspace=.34)
    fig.text(.055,.93, f"BÁN LẺ THỜI TRANG   /   2024   /   {cur}", fontsize=20, weight="bold")
    fig.text(.055,.885, f"Doanh thu sau trả hàng   {line.sum():,.2f} {cur}       •       Tháng cao nhất   T{line.idxmax()}       •       Mã sản phẩm dẫn đầu   {top.iloc[-1]['Product ID']}", fontsize=13)
    a,b,c,d = axes.flat
    for ax, title in zip(axes.flat, ["Doanh thu theo tháng · triệu "+cur,
            "10 mã sản phẩm có doanh thu cao nhất · "+cur,
            "Doanh thu theo quốc gia · triệu "+cur,
            "Tần suất mua · số khách trên toàn bộ thị trường"]):
        ax.set_title(title, loc="left", weight="bold", pad=10)
        ax.set_axisbelow(True)
        ax.tick_params(length=0, pad=6)
    a.plot(line.index, line.values/1e6, color=blue, marker="o", lw=2.5)
    a.set_xticks(range(1,13))
    a.grid(axis="y", color="#E3EBF2")
    a.margins(y=.15)
    def bars(ax, labels, values, color, fmt):
        rects = ax.barh(list(map(str,labels)), values, color=color, height=.59)
        ax.bar_label(rects, labels=[format(x,fmt) for x in values], padding=4, fontsize=9)
        ax.margins(x=.28, y=.06)
        ax.set_xticks([])
    bars(b, top["Product ID"], top["Revenue"], teal, ",.2f")
    bars(c, countries.Country, countries["Line Total"]/1e6, blue, ".2f")
    if len(countries)==1:
        c.set_ylim(-1.4,1.4)
    bars(d, freq.index[::-1], freq.values[::-1], "#8054AB", ",.0f")
    fig.text(.095,.023,"Ba biểu đồ doanh thu chỉ tính đồng tiền đã ghi ở tiêu đề. Tần suất mua tính theo số hóa đơn bán hàng riêng biệt của từng khách.", fontsize=10)
    fig.savefig(out/f"dashboard_{cur}.png", dpi=180)
    plt.close(fig)
print("Đã lưu bảng doanh thu sản phẩm và các dashboard tại", out)
