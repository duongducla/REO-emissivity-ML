"""Phong cách hình thống nhất của nhóm (mặc định mô phỏng hình Origin nhóm đã dùng).

Dùng:
    from sci_plot import (set_style, new_figure, label_panels, save_all, COLORS, MARKERS,
                          direct_label, annotate_peaks, mark_phase, stack_spectra,
                          time_arrow, zero_lines, micrograph_panel, intensity_axis)
    set_style("rsc")                       # preset "nhom" (mặc định)
    fig, axes = new_figure("rsc", width="double", nrows=2, ncols=2, aspect=0.85)
    ...
    label_panels(axes)                     # (a), (b) đậm, bên trong góc trên trái
    save_all(fig, "Fig5_photocatalysis")   # PNG, TIFF 600 dpi, PDF, SVG

Đặc điểm phong cách "nhom" lấy từ bộ hình mẫu (xem references/phong-cach-nhom.md):
- Khung kín 4 cạnh; vạch chia hướng vào trong, chỉ ở trục dưới và trục trái, có vạch phụ.
- Tên trục chữ đậm, to hơn số trên trục khoảng 1,3 lần; số trên trục chữ thường.
- Nét dữ liệu mảnh; màu theo thứ tự Origin: đen, đỏ, xanh dương, xanh cổ vịt, hồng cánh sen...
- Ký hiệu đặc theo thứ tự Origin: vuông, tròn, tam giác lên, tam giác xuống, tam giác trái...
- Ưu tiên ghi tên mẫu trực tiếp cạnh đường (chữ đậm) thay cho chú giải; chú giải nếu có thì có khung.
- Phổ cường độ tùy ý (a.u.) không ghi số trên trục tung.
"""
from __future__ import annotations

from pathlib import Path

import matplotlib
import numpy as np

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402

CM = 1 / 2.54

# độ rộng (cm) theo nhà xuất bản: single / onehalf / double
WIDTHS_CM = {
    "rsc": {"single": 8.3, "double": 17.1},
    "acs": {"single": 8.25, "double": 17.78},
    "elsevier": {"single": 9.0, "onehalf": 14.0, "double": 19.0},
    # IOP (ANSN...): chưa ghi số vì chưa xác minh; dùng width_cm lấy từ hướng dẫn tác giả.
    "slide": {"single": 16.0, "double": 30.0},
    "report": {"single": 8.0, "double": 16.0},  # báo cáo khổ A4 tiếng Việt
}

# Thứ tự màu kiểu Origin (bảng "Standard"), giống bộ hình mẫu của nhóm.
COLORS_ORIGIN = ["#000000", "#FF0000", "#0000FF", "#008080", "#FF00FF",
                 "#808000", "#000080", "#8000FF", "#800000", "#FF8000"]
# Okabe-Ito: dùng khi cần chắc chắn phân biệt được với người mù màu (preset="okabe").
COLORS_OKABE = ["#000000", "#E69F00", "#56B4E9", "#009E73", "#D55E00",
                "#0072B2", "#CC79A7", "#F0E442"]
COLORS = COLORS_ORIGIN
# Thứ tự ký hiệu kiểu Origin.
MARKERS = ["s", "o", "^", "v", "<", ">", "D", "h", "*", "p"]
# Màu chữ chú thích trên ảnh hiển vi theo bộ hình mẫu.
MICRO_LABEL = "#FFE08A"   # nhãn (a), (b) trên ảnh SEM/TEM: vàng nhạt
MICRO_BAR = "white"       # thanh tỷ lệ và chữ tỷ lệ


def set_style(target="rsc", preset="nhom", font="Arial", base_size=None):
    """Đặt rcParams.

    preset="nhom": phong cách hình Origin của nhóm (mặc định).
    preset="okabe": như trên nhưng đổi bảng màu Okabe-Ito.
    Cỡ chữ gốc ~8 pt cho tạp chí (in đúng kích thước cột), 14 pt cho slide.
    """
    global COLORS
    size = base_size or (14 if target == "slide" else 8)
    COLORS = COLORS_OKABE if preset == "okabe" else COLORS_ORIGIN
    plt.rcParams.update({
        "font.family": "sans-serif",
        "font.sans-serif": [font, "Liberation Sans", "DejaVu Sans"],
        "font.size": size,
        "axes.labelsize": round(size * 1.3, 1),
        "axes.labelweight": "bold",
        "axes.titlesize": size,
        "xtick.labelsize": size,
        "ytick.labelsize": size,
        "legend.fontsize": size,
        "legend.frameon": True,
        "legend.fancybox": False,
        "legend.edgecolor": "black",
        "legend.framealpha": 1.0,
        "legend.borderpad": 0.3,
        "legend.handlelength": 1.8,
        "axes.linewidth": 1.0,
        "lines.linewidth": 0.9,
        "lines.markersize": 4.5,
        "lines.markeredgewidth": 0.6,
        "xtick.direction": "in",
        "ytick.direction": "in",
        "xtick.top": False,
        "ytick.right": False,
        "xtick.major.size": 4,
        "ytick.major.size": 4,
        "xtick.minor.size": 2,
        "ytick.minor.size": 2,
        "xtick.major.width": 1.0,
        "ytick.major.width": 1.0,
        "xtick.minor.visible": True,
        "ytick.minor.visible": True,
        "axes.prop_cycle": matplotlib.cycler(color=COLORS),
        "axes.xmargin": 0.03,
        "savefig.bbox": "tight",
        "savefig.pad_inches": 0.02,
        "pdf.fonttype": 42,   # nhúng font TrueType, chữ sửa được trong Illustrator/PowerPoint
        "ps.fonttype": 42,
        "svg.fonttype": "none",
        "mathtext.default": "regular",
    })


def new_figure(target="rsc", width="single", nrows=1, ncols=1, aspect=None, width_cm=None, **kw):
    """Tạo figure đúng độ rộng cột.

    aspect = cao/rộng của toàn hình; mặc định để mỗi panel gần vuông (như hình mẫu, tỷ lệ ~0,85).
    width_cm: đặt độ rộng tùy ý (cm), dùng cho tạp chí chưa có trong WIDTHS_CM.
    """
    w = (width_cm if width_cm else WIDTHS_CM[target][width]) * CM
    if aspect is None:
        aspect = 0.85 * nrows / ncols
    fig, axes = plt.subplots(nrows, ncols, figsize=(w, w * aspect), constrained_layout=True, **kw)
    return fig, axes


_LOC = {"upper left": (0.04, 0.96, "left", "top"), "upper right": (0.96, 0.96, "right", "top"),
        "lower left": (0.04, 0.04, "left", "bottom"), "lower right": (0.96, 0.04, "right", "bottom"),
        "outside": (-0.02, 1.02, "right", "bottom")}


def label_panels(axes, labels=None, loc="upper left", color="black", size_factor=1.5):
    """Gắn nhãn (a), (b)... chữ đậm, to, mặc định bên trong góc trên trái (như hình mẫu).

    loc: một vị trí cho mọi panel, hoặc danh sách vị trí theo từng panel
         ("upper left", "upper right", "lower left", "lower right", "outside").
    Sau khi lưu, mở ảnh kiểm tra: nhãn đè dữ liệu thì đổi loc cho panel đó.
    """
    flat = list(np.ravel(axes))
    labels = labels or [chr(ord("a") + i) for i in range(len(flat))]
    locs = loc if isinstance(loc, (list, tuple)) else [loc] * len(flat)
    fs = plt.rcParams["font.size"] * size_factor
    for ax, lb, lc in zip(flat, labels, locs):
        x, y, ha, va = _LOC[lc]
        ax.text(x, y, f"({lb})", transform=ax.transAxes, ha=ha, va=va,
                fontweight="bold", fontsize=fs, color=color, zorder=10)


def intensity_axis(ax, label="Intensity (a.u.)"):
    """Trục tung cường độ tùy ý: có tên trục, không số, không vạch (phổ XRD, Raman, UV-Vis xếp chồng)."""
    ax.set_ylabel(label)
    ax.set_yticks([])
    ax.tick_params(axis="y", which="both", left=False, right=False)


def direct_label(ax, x, y, text, color="black", ha="left", va="center", dx=0, dy=0, **kw):
    """Ghi tên mẫu cạnh đường/điểm (chữ đậm), thay cho chú giải."""
    ax.annotate(text, (x, y), xytext=(dx, dy), textcoords="offset points",
                ha=ha, va=va, fontweight="bold", color=color, **kw)


def annotate_peaks(ax, xs, ys, fmt="{:.0f}", dy=4, below=False, leader=False, **kw):
    """Ghi vị trí đỉnh (số đậm) tại các đỉnh hoặc cực tiểu (FTIR truyền qua: below=True).

    leader=True vẽ đường dẫn ngắn như hình mẫu UV-Vis (419 nm).
    """
    for x, y in zip(xs, ys):
        off = (0, -dy) if below else (0, dy)
        va = "top" if below else "bottom"
        if leader:
            ax.annotate(fmt.format(x), (x, y), xytext=(14, 10), textcoords="offset points",
                        fontweight="bold", ha="left", va="bottom",
                        arrowprops=dict(arrowstyle="-", lw=0.6, color="black"), **kw)
        else:
            ax.annotate(fmt.format(x), (x, y), xytext=off, textcoords="offset points",
                        ha="center", va=va, fontweight="bold", **kw)


def mark_phase(ax, xs, ys, symbol="*", dy=3, **kw):
    """Đánh dấu đỉnh của một pha bằng ký hiệu (*, ♦, ●...) trên phổ XRD; giải thích ký hiệu ở chú thích hình."""
    for x, y in zip(xs, ys):
        ax.annotate(symbol, (x, y), xytext=(0, dy), textcoords="offset points",
                    ha="center", va="bottom", fontweight="bold",
                    fontsize=plt.rcParams["font.size"] * 1.4, **kw)


def stack_spectra(ax, x_list, y_list, labels, offset=1.35, normalize=True, label_pos=0.03,
                  colors=None, headroom=0.35):
    """Vẽ phổ xếp chồng từ dưới lên (mẫu đầu danh sách ở dưới cùng).

    Tên mẫu chữ đậm đặt ngay dưới đường nền của mỗi phổ, trong khoảng trống giữa hai phổ
    (như hình mẫu XRD). Trục tung để chỗ trống phía trên cho ký hiệu pha (*).
    normalize: chuẩn hóa mỗi phổ về [0, 1] trước khi dịch (ghi rõ trong chú thích hình).
    Trả về danh sách độ dịch (ghi nhật ký) và hàm top(i) cho độ cao đỉnh phổ thứ i để đặt *.
    """
    colors = colors or COLORS
    ys = []
    for y in y_list:
        y = np.asarray(y, float)
        if normalize:
            y = (y - np.nanmin(y)) / (np.nanmax(y) - np.nanmin(y))
        ys.append(y)
    shifts = []
    xmin = min(np.nanmin(x) for x in x_list)
    xmax = max(np.nanmax(x) for x in x_list)
    for i, (x, y, lb) in enumerate(zip(x_list, ys, labels)):
        s = i * offset
        shifts.append(s)
        ax.plot(x, y + s, color=colors[i % len(colors)])
        base = s + np.nanpercentile(y, 5)
        ax.text(xmin + label_pos * (xmax - xmin), base - 0.05 * offset, lb, fontweight="bold",
                ha="left", va="top", color="black")
    ax.set_xlim(xmin, xmax)
    ax.set_ylim(-0.3 * offset, (len(ys) - 1) * offset + 1 + headroom)
    intensity_axis(ax)
    return shifts


def time_arrow(ax, x, y_top, y_bottom, label_top="0 min", label_bottom="140 min",
               cmap="jet_r", width=0.025, n=100):
    """Mũi tên dải màu chỉ chiều thời gian trên phổ theo thời gian (như hình mẫu quang xúc tác).

    x, y_top, y_bottom theo tọa độ trục (0-1). width: bề rộng thân mũi tên theo tọa độ trục.
    """
    cm = plt.get_cmap(cmap)
    ys = np.linspace(y_top, y_bottom + 0.06, n)
    for i in range(n - 1):
        ax.add_patch(plt.Rectangle((x - width / 2, ys[i + 1]), width, ys[i] - ys[i + 1],
                                   transform=ax.transAxes, color=cm(i / (n - 1)), lw=0, zorder=5))
    ax.add_patch(plt.Polygon([[x - width, y_bottom + 0.06], [x + width, y_bottom + 0.06],
                              [x, y_bottom]], closed=True, transform=ax.transAxes,
                             color=cm(1.0), lw=0, zorder=5))
    ax.text(x, y_top + 0.01, label_top, transform=ax.transAxes, ha="center", va="bottom",
            fontweight="bold")
    ax.text(x, y_bottom - 0.01, label_bottom, transform=ax.transAxes, ha="center", va="top",
            fontweight="bold")


def time_series_colors(n, cmap="jet_r"):
    """Màu cho n phổ theo thời gian, khớp với time_arrow."""
    cm = plt.get_cmap(cmap)
    return [cm(i / max(n - 1, 1)) for i in range(n)]


def zero_lines(ax, lw=0.8):
    """Đường x = 0 và y = 0 (đồ thị từ trễ VSM)."""
    ax.axhline(0, color="black", lw=lw, zorder=0)
    ax.axvline(0, color="black", lw=lw, zorder=0)


def cycle_separators(ax, xs, labels=None, y_text=0.55):
    """Đường đứt phân cách các chu kỳ tái sử dụng và nhãn 1st cycle, 2nd..."""
    for x in xs:
        ax.axvline(x, color="black", ls="--", lw=1.0)
    if labels:
        bounds = [ax.get_xlim()[0]] + list(xs) + [ax.get_xlim()[1]]
        for i, lb in enumerate(labels):
            xm = (bounds[i] + bounds[i + 1]) / 2
            ax.text(xm, y_text, lb, transform=ax.get_xaxis_transform(), ha="center",
                    fontweight="bold", fontsize=plt.rcParams["font.size"] * 0.9)


def micrograph_panel(ax, img, nm_per_px=None, bar_nm=None, bar_text=None, label=None,
                     bar_frac_pos=(0.95, 0.06), cmap="gray"):
    """Hiển thị ảnh SEM/TEM với thanh tỷ lệ trắng, chữ trắng đậm, nhãn (a) màu vàng nhạt.

    nm_per_px và bar_nm phải lấy từ thông tin của máy đo hoặc thanh tỷ lệ gốc; không tự đoán.
    """
    ax.imshow(img, cmap=cmap if np.ndim(img) == 2 else None)
    ax.set_axis_off()
    h, w = np.shape(img)[:2]
    fs = plt.rcParams["font.size"] * 1.5
    if label:
        ax.text(0.03, 0.97, f"({label})", transform=ax.transAxes, ha="left", va="top",
                color=MICRO_LABEL, fontweight="bold", fontsize=fs)
    if nm_per_px and bar_nm:
        L = bar_nm / nm_per_px
        x1 = w * bar_frac_pos[0]
        y = h * (1 - bar_frac_pos[1])
        ax.plot([x1 - L, x1], [y, y], color=MICRO_BAR, lw=3, solid_capstyle="butt")
        ax.text(x1 - L / 2, y - h * 0.03, bar_text or f"{bar_nm:g} nm", color=MICRO_BAR,
                ha="center", va="bottom", fontweight="bold", fontsize=fs)


def save_all(fig, stem, outdir=".", dpi=600, formats=("png", "tiff", "pdf", "svg", "emf")):
    """Lưu nhiều định dạng. TIFF nén LZW. EMF (dán vào PowerPoint/Word) chỉ xuất khi có Inkscape."""
    outdir = Path(outdir)
    outdir.mkdir(parents=True, exist_ok=True)
    paths = []
    for fmt in formats:
        p = outdir / f"{stem}.{fmt}"
        if fmt == "emf":
            import shutil
            import subprocess
            svg = outdir / f"{stem}.svg"
            if not svg.exists():
                fig.savefig(svg)
            ink = shutil.which("inkscape")
            if ink:
                subprocess.run([ink, str(svg), "--export-type=emf", f"--export-filename={p}"],
                               check=False, capture_output=True)
                if p.exists():
                    paths.append(p)
            continue
        kw = {"dpi": dpi} if fmt in ("png", "tiff", "jpg") else {}
        if fmt == "tiff":
            kw["pil_kwargs"] = {"compression": "tiff_lzw"}
        fig.savefig(p, **kw)
        paths.append(p)
    return paths
