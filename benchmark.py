import time
import psutil
import subprocess
import sys
import json
from pathlib import Path

folder = Path(__file__).parent
file = folder / "data" / "sales_2024.csv"

output = folder / "results"
output.mkdir(exist_ok=True)


# Hàm đo hiệu năng
def benchmark(method):
    import pandas as pd

    if method == "Dask":
        import dask.dataframe as dd

    process = psutil.Process()

    columns = ["Currency", "Line Total"]

    types = {
        "Currency": "str",
        "Line Total": "float64"
    }

    start = time.perf_counter()

    # Phương pháp 1: Pandas
    if method == "Pandas":
        df = pd.read_csv(
            file,
            usecols=columns,
            dtype=types
        )

        result = df.groupby(
            "Currency"
        )["Line Total"].sum()

    # Phương pháp 2: Chunk
    elif method == "Chunk":
        results = []

        for chunk in pd.read_csv(
            file,
            usecols=columns,
            dtype=types,
            chunksize=100000
        ):
            partial = chunk.groupby(
                "Currency"
            )["Line Total"].sum()

            results.append(partial)

        result = pd.concat(results).groupby(
            level=0
        ).sum()

    # Phương pháp 3: Dask
    elif method == "Dask":
        df = dd.read_csv(
            file.as_posix(),
            usecols=columns,
            dtype=types,
            blocksize="32MB"
        )

        result = df.groupby(
            "Currency"
        )["Line Total"].sum().compute(
            scheduler="threads"
        )

    else:
        raise ValueError("Phương pháp không hợp lệ")

    end = time.perf_counter()

    # Đo RAM tối đa của tiến trình trên Windows
    memory = process.memory_info().peak_wset / 1024**2

    return {
        "Method": method,
        "Time": round(end - start, 3),
        "RAM": round(memory, 2),
        "Revenue": {
            str(k): round(float(v), 2)
            for k, v in result.items()
        }
    }


if __name__ == "__main__":

    # Chạy từng phương pháp trong tiến trình riêng
    if len(sys.argv) > 1:
        print(json.dumps(benchmark(sys.argv[1])))

    else:
        import pandas as pd
        import matplotlib.pyplot as plt

        print("===== ĐÁNH GIÁ HIỆU NĂNG =====")
        print(f"Dung lượng: {file.stat().st_size / 1e6:.2f} MB")

        methods = ["Pandas", "Chunk", "Dask"]
        records = []
        reference = None

        # Thực nghiệm 3 lần
        for i in range(3):

            print(f"\n===== LẦN CHẠY {i + 1} =====")

            order = methods[i:] + methods[:i]

            for method in order:

                print(f"Đang chạy {method}...", flush=True)

                raw = subprocess.check_output(
                    [sys.executable, __file__, method],
                    text=True
                )

                data = json.loads(raw)

                if reference is None:
                    reference = data["Revenue"]

                if data["Revenue"] != reference:
                    raise ValueError(
                        "Kết quả doanh thu không khớp!"
                    )

                print(f"Thời gian: {data['Time']} giây")
                print(f"RAM tối đa: {data['RAM']} MiB")

                records.append({
                    "Method": method,
                    "Run": i + 1,
                    "Time": data["Time"],
                    "RAM": data["RAM"]
                })

        # Tạo bảng thống kê
        detail = pd.DataFrame(records)

        summary = (
            detail.groupby("Method")[["Time", "RAM"]]
            .mean()
            .reindex(methods)
            .round(3)
        )

        print("\n===== KẾT QUẢ TRUNG BÌNH =====")
        print(summary)

        print("\nCả 3 phương pháp có kết quả khớp nhau.")

        # Lưu kết quả
        detail.to_csv(
            output / "benchmark_detail.csv",
            index=False,
            encoding="utf-8-sig"
        )

        summary.to_csv(
            output / "benchmark_results.csv",
            encoding="utf-8-sig"
        )

        # Vẽ biểu đồ
        fig, axes = plt.subplots(
            1, 2, figsize=(14, 6)
        )

        colors = [
            "#E74C3C",
            "#3498DB",
            "#27AE60"
        ]

        # Biểu đồ thời gian
        bars1 = axes[0].bar(
            summary.index,
            summary["Time"],
            color=colors,
            width=0.6
        )

        axes[0].bar_label(
            bars1, fmt="%.3f", padding=5
        )

        axes[0].set_title(
            "SO SÁNH THỜI GIAN CHẠY",
            fontweight="bold"
        )

        axes[0].set_ylabel("Thời gian (giây)")
        axes[0].grid(axis="y", alpha=0.3)
        axes[0].margins(y=0.2)

        # Biểu đồ RAM
        bars2 = axes[1].bar(
            summary.index,
            summary["RAM"],
            color=colors,
            width=0.6
        )

        axes[1].bar_label(
            bars2, fmt="%.2f", padding=5
        )

        axes[1].set_title(
            "SO SÁNH RAM TIÊU THỤ TỐI ĐA",
            fontweight="bold"
        )

        axes[1].set_ylabel("RAM (MiB)")
        axes[1].grid(axis="y", alpha=0.3)
        axes[1].margins(y=0.2)

        fig.suptitle(
            "ĐÁNH GIÁ HIỆU NĂNG XỬ LÝ DỮ LIỆU LỚN",
            fontsize=17,
            fontweight="bold"
        )

        plt.tight_layout()

        plt.savefig(
            output / "benchmark.png",
            dpi=300,
            bbox_inches="tight"
        )

        print("\n===== HOÀN THÀNH BENCHMARK =====")

        plt.show()