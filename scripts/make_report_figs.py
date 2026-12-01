"""Figures of the final report. Every report figure lives once, in report/figs/.

    uv run python scripts/make_report_figs.py              -> all figures
    uv run python scripts/make_report_figs.py NAME [NAME]  -> only those (e.g. schematic method_flow)

One style for all of them: Arial, 8 pt, no title inside the picture (the caption carries it). Every figure is drawn
at the width it has on the page (WIDTH, a share of the 6.5 inch text width), so that 8 pt in the script is 8 pt in
print; report/tools/report2tex.py reads the same shares from report/figs/widths.json. Maps carry a north arrow and a
scale bar.

Inputs are the saved tables of the analysis (results/citywide/), the public boundaries and two files of the website
export (web/public/data/results/test_cells.json and street.json). Three things are not redrawn from raw data, because
the intermediate files were lost on 2026-11-07: the sealed-test scatter shows new construction only (the per-cell
values of the other two classes are gone), the split map rebuilds its 1 km squares from results/citywide/
splits_citywide.csv, and the height example re-arranges the four panels of the picture made by scripts/eval_height.py
(kept as report/figs/src/height_example_source.png).

Aggregated geography only (1 km squares, ZIP codes, 250 m cells) and house dots without addresses.
"""

import json
import sys
from pathlib import Path

import geopandas as gpd
import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402
import pandas as pd  # noqa: E402
from matplotlib.patches import FancyBboxPatch, Rectangle  # noqa: E402
from shapely.geometry import box  # noqa: E402

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "report/figs"
OUT.mkdir(parents=True, exist_ok=True)
S7 = ROOT / "results/citywide/stage7"
WEB = ROOT / "web/public/data/results"

FT = 0.3048006096                     # metres per US survey foot (EPSG:2272)
TEXT_IN = 6.5                         # text width of the report, inches
WIDTH = {"story_schematic": 0.72, "split_map": 0.5, "method_flow": 1.0, "height_example": 1.0,
         "round2_scatter": 0.45, "rq2_maps_250m": 1.0, "rq2_when_transit_income": 0.95,
         "rq3_time_to_detection": 0.6, "street_map": 0.6,
         "story_square": 0.7, "story_street": 0.8, "story_city": 1.0}
INK, GREY, LIGHT = "#1d2730", "#5b6770", "#c9d3dd"
BLUE, RED, GREEN = "#1f5f8b", "#d1495b", "#2a9d8f"
LAND = "#ece8df"
FS = 8

plt.rcParams.update({
    "font.family": "Arial", "font.size": FS, "axes.titlesize": FS, "axes.labelsize": FS, "xtick.labelsize": FS,
    "ytick.labelsize": FS, "legend.fontsize": FS, "legend.title_fontsize": FS, "axes.labelcolor": INK,
    "text.color": INK, "xtick.color": INK, "ytick.color": INK, "axes.edgecolor": INK, "axes.linewidth": 0.6,
    "xtick.major.width": 0.6, "ytick.major.width": 0.6, "axes.spines.top": False, "axes.spines.right": False,
    "axes.grid": True, "grid.color": "0.92", "grid.linewidth": 0.5, "axes.axisbelow": True, "legend.frameon": False, "legend.handlelength": 1.2, "legend.borderaxespad": 0.2, "legend.labelspacing": 0.3,
    "savefig.dpi": 400, "figure.dpi": 110,
})


def figure(name, height, **kw):
    """A figure as wide as it is printed."""
    return plt.subplots(figsize=(TEXT_IN * WIDTH[name], height), layout="constrained", **kw)


def save(fig, name):
    fig.savefig(OUT / f"{name}.png", facecolor="white")
    plt.close(fig)


def letter(ax, s, x=0.0, y=1.02):
    ax.text(x, y, f"({s})", transform=ax.transAxes, ha="left", va="bottom", fontweight="bold")


def north_and_scale(ax, km=5, corner=(0.96, 0.05)):
    """North arrow and scale bar in axes whose coordinates are US feet (EPSG:2272); corner = right end of the bar."""
    (x0, x1), (y0, y1) = ax.get_xlim(), ax.get_ylim()
    w, h = x1 - x0, y1 - y0
    L = km * 1000 / FT
    xr, yb = x0 + corner[0] * w, y0 + corner[1] * h
    ax.plot([xr - L, xr], [yb, yb], color=INK, lw=1.0, solid_capstyle="butt", zorder=6)
    for x in (xr - L, xr):
        ax.plot([x, x], [yb, yb + 0.012 * h], color=INK, lw=1.0, zorder=6)
    ax.text(xr - L / 2, yb + 0.02 * h, f"{km} km", ha="center", va="bottom", zorder=6)
    xa, ya = xr - L / 2, yb + 0.10 * h
    ax.annotate("", xy=(xa, ya + 0.09 * h), xytext=(xa, ya), zorder=6,
                arrowprops={"arrowstyle": "-|>", "color": INK, "lw": 1.0, "shrinkA": 0, "shrinkB": 0})
    ax.text(xa, ya + 0.10 * h, "N", ha="center", va="bottom", zorder=6)


def zip_codes():
    return gpd.read_file(ROOT / "data/raw/boundaries/zip_codes.geojson").to_crs(2272)


def cells_250m(keys):
    s = 250 / FT
    return [box(int(k.split("_")[0]) * s, int(k.split("_")[1]) * s, (int(k.split("_")[0]) + 1) * s,
                (int(k.split("_")[1]) + 1) * s) for k in keys]


def city_extent(ax, zips, pad=0.03):
    x0, y0, x1, y1 = zips.total_bounds
    ax.set_xlim(x0 - pad * (x1 - x0), x1 + pad * (x1 - x0))
    ax.set_ylim(y0 - pad * (y1 - y0), y1 + pad * (y1 - y0))
    ax.set_aspect("equal")
    ax.set_axis_off()


# ---------- Figure 1: what is seen from above and from the side ----------
def story_schematic():
    cases = [("Before", (2, 0, 2), None), ("New construction", (2, 3, 2), 1), ("Pop-up", (2, 0, 3), 2)]
    roof, lot = "#8a96a3", "#e9e3cf"
    fig, axes = figure("story_schematic", 2.5, nrows=2, ncols=3, gridspec_kw={"height_ratios": [1, 1.3]})
    for j, (title, storeys, changed) in enumerate(cases):
        top, side = axes[0, j], axes[1, j]
        for i, s in enumerate(storeys):
            # from above: a roof if built, a lot if vacant; the roof of a pop-up looks like the old roof
            fc = lot if s == 0 else (RED if (changed == i and j == 1) else roof)
            top.add_patch(Rectangle((i + 0.05, 0.1), 0.9, 1.5, fc=fc, ec="white", lw=1.2))
            if j == 2 and i == 2:
                top.add_patch(Rectangle((i + 0.05, 0.1), 0.9, 1.5, fc="none", ec=RED, lw=1.4, ls="--"))
            for k in range(s):
                new = (j == 1 and i == 1) or (j == 2 and i == 2 and k == 2)
                side.add_patch(Rectangle((i + 0.05, k * 0.8), 0.9, 0.8, fc=RED if new else roof, ec="white", lw=1.2))
        side.plot([-0.05, 3.05], [0, 0], color=GREY, lw=0.8)
        for ax in (top, side):
            ax.set_xlim(-0.05, 3.05)
            ax.set_aspect("equal")
            ax.axis("off")
        top.set_ylim(0, 1.7)
        side.set_ylim(-0.1, 2.5)
        top.set_title(title, pad=4)
    axes[0, 0].text(-0.2, 0.85, "From above", ha="right", va="center")
    axes[1, 0].text(-0.2, 1.2, "From the side", ha="right", va="center")
    save(fig, "story_schematic")


# ---------- Figure 2: study area, training and validation squares, sealed test ZIP codes ----------
def split_map():
    zips = zip_codes()
    test = pd.read_csv(ROOT / "results/citywide/splits_citywide_zips.csv", dtype={"zip": str}).query("test").zip
    zcol = next(c for c in zips.columns if zips[c].astype(str).isin(set(test)).sum() == len(test))
    b = pd.read_csv(ROOT / "results/citywide/splits_citywide.csv")
    k = 1000 / FT
    blocks = gpd.GeoDataFrame(b, crs=2272, geometry=[box(int(s.split("_")[0]) * k, int(s.split("_")[1]) * k,
                                                         (int(s.split("_")[0]) + 1) * k, (int(s.split("_")[1]) + 1) * k)
                                                     for s in b.block])
    mask = gpd.read_file(ROOT / "data/interim/study_area_mask.gpkg", layer="mask").to_crs(2272)
    fig, ax = figure("split_map", 3.3)
    zips.plot(ax=ax, color="white", edgecolor="0.72", lw=0.4)
    names = {"train": ("Training", BLUE), "val": ("Validation", GREEN), "test": ("Sealed test", RED)}
    for s, (lab, c) in names.items():
        gpd.clip(mask, blocks[blocks.split == s]).plot(ax=ax, color=c, lw=0, alpha=0.9)
        ax.fill([], [], color=c, label=lab)
    zips[zips[zcol].astype(str).isin(set(test))].boundary.plot(ax=ax, color=RED, lw=0.8)
    city_extent(ax, zips)
    ax.legend(loc="upper left", handlelength=1.2, borderaxespad=0.2)
    north_and_scale(ax)
    save(fig, "split_map")


# ---------- Figure 3: research workflow ----------
def method_flow():
    fig, ax = figure("method_flow", 2.45)
    ax.set_xlim(0, 16.6)
    ax.set_ylim(0, 6.2)
    ax.axis("off")
    ax.grid(False)
    tint = {BLUE: "#dce8f1", GREEN: "#d8efec", RED: "#f6dadd", GREY: "#e9ecef"}

    def node(xc, yc, w, text, col, h=1.15):
        ax.add_patch(FancyBboxPatch((xc - w / 2, yc - h / 2), w, h, boxstyle="round,pad=0.03,rounding_size=0.14",
                                    fc=tint[col], ec=col, lw=0.9))
        ax.text(xc, yc, text, ha="center", va="center", linespacing=1.25)
        return {"l": xc - w / 2 - 0.05, "r": xc + w / 2 + 0.05, "t": yc + h / 2 + 0.05, "b": yc - h / 2 - 0.05, "x": xc, "y": yc}

    def arrow(p, q, label=None, at=(0, 0.2)):
        ax.annotate("", xy=q, xytext=p, arrowprops={"arrowstyle": "-|>", "color": GREY, "lw": 0.9, "shrinkA": 0, "shrinkB": 0})
        if label:
            ax.text((p[0] + q[0]) / 2 + at[0], (p[1] + q[1]) / 2 + at[1], label, ha="center", va="center", color=GREY, style="italic")

    lidar = node(1.6, 5.2, 2.9, "LiDAR\n2018, 2022, 2025", BLUE)
    aerial = node(1.6, 3.1, 2.9, "Aerial imagery\nevery spring", BLUE)
    street = node(1.6, 1.0, 2.9, "Street-level imagery\nand permits", BLUE)
    labels = node(5.15, 5.2, 2.3, "Change labels\nper unit", GREY)
    model = node(5.15, 3.1, 2.3, "Change model\nDINOv3", GREY)
    test = node(8.35, 3.1, 2.3, "Sealed test\n2022 to 2025", GREY)
    yearly = node(11.75, 5.2, 2.7, "New construction\nby year", GREEN)
    search = node(11.75, 1.0, 2.7, "Street-level search\nGemini", RED)
    city = node(15.2, 5.2, 2.5, "Citywide analysis", GREEN)
    marked = node(15.2, 1.0, 2.5, "Buildings\nmarked taller", RED)
    arrow((lidar["r"], lidar["y"]), (labels["l"], labels["y"]))
    arrow((labels["x"], labels["b"]), (model["x"], model["t"]))
    arrow((aerial["r"], aerial["y"]), (model["l"], model["y"]))
    arrow((model["r"], model["y"]), (test["l"], test["y"]))
    arrow((test["r"], test["y"] + 0.3), (yearly["l"], yearly["y"] - 0.3), "passed", at=(-0.75, 0.25))
    arrow((test["r"], test["y"] - 0.3), (search["l"], search["y"] + 0.3), "failed", at=(-0.75, -0.25))
    arrow((street["r"], street["y"]), (search["l"], search["y"]))
    arrow((yearly["r"], yearly["y"]), (city["l"], city["y"]))
    arrow((search["r"], search["y"]), (marked["l"], marked["y"]))
    save(fig, "method_flow")


# ---------- Figure 4: single-image height model, one held-out patch ----------
def height_example():
    from PIL import Image
    src = Image.open(OUT / "src/height_example_source.png").convert("RGB")
    crops = [(13, 40, 276, 303), (329, 67, 539, 277), (581, 67, 791, 277), (959, 67, 1169, 277)]   # the four panels
    fig = plt.figure(figsize=(TEXT_IN * WIDTH["height_example"], 1.5))
    side, gap, bar = 1.18, 0.10, 0.07                      # inches: picture, space between pictures, colour bar
    H = fig.get_figheight()
    lefts = [0.03, 0.03 + side + gap, 0.03 + 2 * (side + gap), 0.03 + 3 * (side + gap) + 0.62]
    axes = [fig.add_axes([x / TEXT_IN, 0.08 / H, side / TEXT_IN, side / H]) for x in lefts]
    for ax, c, s in zip(axes, crops, "abcd"):
        ax.imshow(src.crop(c), extent=(0, 128, 0, 128), interpolation="lanczos")
        ax.set_axis_off()
        letter(ax, s)
    # the patch is 128 m across: scale bar and north arrow on the photograph
    a = axes[0]
    a.add_patch(Rectangle((66, 3), 59, 32, fc="white", ec="none", alpha=0.85))
    a.plot([70, 120], [8, 8], color=INK, lw=1.0, solid_capstyle="butt")
    a.text(95, 10, "50 m", ha="center", va="bottom")
    a.add_patch(Rectangle((4, 3), 18, 40, fc="white", ec="none", alpha=0.85))
    a.annotate("", xy=(13, 30), xytext=(13, 7), arrowprops={"arrowstyle": "-|>", "color": INK, "lw": 1.0, "shrinkA": 0, "shrinkB": 0})
    a.text(13, 31, "N", ha="center", va="bottom")
    for k, cmap, lo, hi, lab in ((2, "viridis", 0, 20, "Height (m)"), (3, "RdBu_r", -6, 6, "Error (m)")):
        cax = fig.add_axes([(lefts[k] + side + 0.06) / TEXT_IN, 0.08 / H, bar / TEXT_IN, side / H])
        cb = fig.colorbar(plt.cm.ScalarMappable(norm=plt.Normalize(lo, hi), cmap=cmap), cax=cax)
        cb.set_label(lab)
        cb.set_ticks(np.linspace(lo, hi, 5))
        cb.outline.set_linewidth(0.6)
        cax.grid(False)
    save(fig, "height_example")


# ---------- Figure 5: sealed test, new construction per 250 m cell ----------
def round2_scatter():
    d = json.load(open(WEB / "test_cells.json"))
    c = pd.DataFrame(d["cells"])
    g = c.groupby([c.lidar, c.model.round(1)]).size().reset_index(name="n")     # cells that share a pair of counts
    fig, ax = figure("round2_scatter", 2.85)
    m = max(c.lidar.max(), c.model.max()) + 1.5
    ax.plot([0, m], [0, m], color=GREY, lw=0.7, ls="--", zorder=1)
    ax.scatter(g.lidar, g.model, s=6 + 5 * np.sqrt(g.n), color=BLUE, alpha=0.6, lw=0, zorder=2)
    ax.set(xlim=(-1, m), ylim=(-1, m), xlabel="LiDAR count per 250 m cell", ylabel="Model estimate per 250 m cell")
    ax.set_aspect("equal")
    for n in (1, 10, 100):
        ax.scatter([], [], s=6 + 5 * np.sqrt(n), color=BLUE, alpha=0.6, lw=0, label=f"{n}")
    ax.legend(title="Cells", loc="upper left", labelspacing=0.5, borderpad=0.2)
    save(fig, "round2_scatter")
    print("  scatter:", len(c), "cells, r", d["r"], "totals", d["model_total"], d["lidar_total"])


# ---------- Figure 6: LiDAR-measured new construction and pop-ups per 250 m cell ----------
def rq2_maps_250m():
    c = pd.read_csv(S7 / "rq2_cells_250m.csv")
    c = gpd.GeoDataFrame(c, crs=2272, geometry=cells_250m(c.cell))
    zips = zip_codes()
    fig, axes = figure("rq2_maps_250m", 3.0, ncols=2)
    for ax, e, s in zip(axes, ("new", "popup"), "ab"):
        zips.plot(ax=ax, color="white", edgecolor="0.8", lw=0.3)
        c.plot(ax=ax, color=LIGHT, lw=0)
        g = c[c[f"{e}_rate"] > 0]
        g.plot(ax=ax, column=f"{e}_rate", cmap="YlOrRd", lw=0, vmin=0, vmax=float(g[f"{e}_rate"].quantile(0.99)), legend=True,
               legend_kwds={"shrink": 0.6, "label": "Per 1,000 units per year", "pad": 0.01})
        city_extent(ax, zips)
        letter(ax, s, y=0.95)
        north_and_scale(ax)
    for cax in fig.axes[2:]:
        cax.grid(False)
        for sp in cax.spines.values():
            sp.set_linewidth(0.6)
    save(fig, "rq2_maps_250m")


# ---------- Figure 7: timing, rail distance, income ----------
BANDS = ["< 400 m", "400–800 m", "800–1,600 m", "> 1,600 m"]
BAND_LABELS = ["Under 400", "400 to 800", "800 to 1,600", "Over 1,600"]


def rq2_when_transit_income():
    from matplotlib.patches import Patch
    yr = pd.read_csv(S7 / "rq2_yearly_new_shared_units.csv")
    rb = pd.read_csv(S7 / "rq2_rates_by_rail_distance.csv")
    q = pd.read_csv(S7 / "rq2_rates_by_income.csv")
    fig, axes = figure("rq2_when_transit_income", 4.6, nrows=2, ncols=2)
    a = axes.ravel()
    rate = "Per 1,000 units per year"
    years = {2019: "2019", 2020: "2020", 2022: "2021–22", 2023: "2023", 2024: "2024", 2025: "2025"}
    a[0].bar([years[y] for y in yr.year], yr.per_1000_per_year, color=[BLUE if m else LIGHT for m in yr.source == "model"], width=0.7)
    a[0].legend(handles=[Patch(color=BLUE, label="Model estimate"), Patch(color=LIGHT, label="LiDAR minus model estimates")])
    a[0].set(xlabel="Year", ylabel=rate, ylim=(0, 3.0))
    x = np.arange(len(BANDS))
    series = [(e, p, c, al) for e, al in (("new", 1.0), ("popup", 0.45)) for p, c in (("2018–2022", BLUE), ("2022–2025", GREEN))]
    for k, (e, p, c, al) in enumerate(series):
        d = rb[rb.period == p].set_index("rail_band").reindex(BANDS)
        a[1].bar(x + (k - 1.5) * 0.2, d[f"{e}_per_1000_per_year"], 0.2, color=c, alpha=al,
                 label=f"{'New construction' if e == 'new' else 'Pop-ups'}, {p}")
    a[1].set_xticks(x, BAND_LABELS)
    a[1].set(xlabel="Distance to the nearest rail stop (m)", ylabel=rate, ylim=(0, 3.0))
    a[1].legend()
    for ax, e in ((a[2], "new"), (a[3], "popup")):
        for k, (name, short, c) in enumerate((("baseline income 2015–19", "Baseline income", BLUE),
                                              ("real income change", "Change in real income", RED))):
            d = q[q.by == name]
            ax.bar(np.arange(5) + (k - 0.5) * 0.38, d[f"{e}_per_1000_per_year"], 0.38, color=c, label=short)
        ax.set_xticks(np.arange(5), ["Q1", "Q2", "Q3", "Q4", "Q5"])
        ax.set(xlabel="Quintile of block groups", ylabel=rate, ylim=(0, 3.0))
        ax.legend()
    for ax, s in zip(a, "abcd"):
        ax.grid(axis="x", visible=False)
        ax.get_legend().set(loc="upper right" if s == "b" else "upper left")
        letter(ax, s, x=0.0, y=1.03)
    save(fig, "rq2_when_transit_income")


# ---------- Figure 8: years from permit to visible construction ----------
def rq3_time_to_detection():
    tt = pd.read_csv(S7 / "rq3_time_to_detection.csv")
    fig, ax = figure("rq3_time_to_detection", 2.6)
    for (_, r), c in zip(tt.iterrows(), (BLUE, RED, GREEN, GREY)):
        ks = [k for k in range(0, 7) if r.issue_year + k <= 2025]
        ax.plot(ks, [100 * r[f"detected_within_{k}y"] for k in ks], "-o", ms=3, lw=1.2, color=c, label=f"{int(r.issue_year)}")
    ax.set(xlabel="Years after the permit was issued", ylabel="Permits with visible construction (%)", ylim=(0, 100))
    ax.legend(title="Year of issue", loc="lower right")
    save(fig, "rq3_time_to_detection")


# ---------- Figure 9: buildings seen taller in street-level photographs ----------
def street_map():
    pts = json.load(open(WEB / "street.json"))["points"]
    pts = gpd.GeoSeries(gpd.points_from_xy([p[0] for p in pts], [p[1] for p in pts]), crs=4326).to_crs(2272)
    hot = gpd.GeoSeries(cells_250m(pd.read_csv(ROOT / "results/citywide/stage8/hot_cells.csv").cell), crs=2272)
    zips = zip_codes()
    fig, ax = figure("street_map", 3.9)
    zips.plot(ax=ax, color="white", edgecolor="0.72", lw=0.4)
    hot.plot(ax=ax, color=LIGHT, edgecolor="none")
    pts.plot(ax=ax, color=RED, markersize=1.8, linewidth=0)
    city_extent(ax, zips)
    ax.scatter([], [], s=8, color=RED, lw=0, label="Building marked taller")
    ax.fill([], [], color=LIGHT, label="Cell with three or more flagged buildings")
    ax.legend(loc="upper left", handlelength=1.2, borderaxespad=0.2)
    north_and_scale(ax)
    save(fig, "street_map")
    print("  street map:", len(pts), "buildings,", len(hot), "cells")


# ---------- Story report: one square in two springs, one row of houses from the street, the city in three panels ----------
SITE = ROOT / "web/public/data"


def story_square():
    """Aerial photographs of one 256 m square (the site's scene s3, north up) in 2018 and 2025."""
    from PIL import Image
    fig, axes = figure("story_square", 2.3, ncols=2)
    for ax, year, s in zip(axes, (2018, 2025), "ab"):
        im = Image.open(SITE / f"scenes/s3/photo_{year}.webp").convert("RGB")
        ax.imshow(im)
        ax.set_axis_off()
        letter(ax, s, y=1.01)
    ax, px = axes[1], 1024 / 256                       # pixels per metre
    xr, yb, L = 1024 - 50, 1024 - 60, 50 * px
    box_ = Rectangle((xr - L - 34, yb - 250), L + 68, 290, fc="white", ec="none", alpha=0.85, zorder=5)
    ax.add_patch(box_)
    ax.plot([xr - L, xr], [yb, yb], color=INK, lw=1.0, solid_capstyle="butt", zorder=6)
    ax.text(xr - L / 2, yb - 14, "50 m", ha="center", va="bottom", zorder=6)
    ax.annotate("", xy=(xr - L / 2, yb - 200), xytext=(xr - L / 2, yb - 95), zorder=6,
                arrowprops={"arrowstyle": "-|>", "color": INK, "lw": 1.0, "shrinkA": 0, "shrinkB": 0})
    ax.text(xr - L / 2, yb - 200, "N", ha="center", va="bottom", zorder=6)
    save(fig, "story_square")


def story_street():
    """One row of houses in three street-level photographs (the stylised pictures published on the site)."""
    from PIL import Image
    fig, axes = figure("story_street", 1.83, ncols=3)
    for ax, year, s in zip(axes, (2016, 2018, 2019), "abc"):
        ax.imshow(Image.open(SITE / f"street/a_{year}.webp").convert("RGB"))
        ax.set_axis_off()
        letter(ax, s, y=1.01)
    save(fig, "story_street")


def story_city():
    """(a) new construction by year, (b) by distance to rail, (c) both kinds of growth by income. Every bar carries
    its value."""
    from matplotlib.patches import Patch

    def values(ax, bars):
        for b in bars:
            ax.text(b.get_x() + b.get_width() / 2, b.get_height() + 0.05, f"{b.get_height():.2f}", ha="center",
                    va="bottom", rotation=90)
    yr = pd.read_csv(S7 / "rq2_yearly_new_shared_units.csv")
    rb = pd.read_csv(S7 / "rq2_rates_by_rail_distance.csv")
    q = pd.read_csv(S7 / "rq2_rates_by_income.csv")
    q = q[q.by == "baseline income 2015–19"]
    fig, a = figure("story_city", 2.35, ncols=3, sharey=True)
    years = {2019: "2019", 2020: "2020", 2022: "2021\n–22", 2023: "2023", 2024: "2024", 2025: "2025"}
    values(a[0], a[0].bar([years[y] for y in yr.year], yr.per_1000_per_year,
                          color=[BLUE if m else LIGHT for m in yr.source == "model"], width=0.7))
    a[0].legend(handles=[Patch(color=BLUE, label="Model estimate"), Patch(color=LIGHT, label="LiDAR minus model")], loc="upper right")
    a[0].set(xlabel="Year", ylabel="Per 1,000 units per year", ylim=(0, 3.6), yticks=np.arange(0, 3.6, 0.5))
    x = np.arange(len(BANDS))
    for k, (p, c) in enumerate((("2018–2022", BLUE), ("2022–2025", GREEN))):
        d = rb[rb.period == p].set_index("rail_band").reindex(BANDS)
        values(a[1], a[1].bar(x + (k - 0.5) * 0.38, d["new_per_1000_per_year"], 0.38, color=c, label=p))
    a[1].set_xticks(x, ["Under\n400", "400 to\n800", "800 to\n1,600", "Over\n1,600"])
    a[1].set(xlabel="Distance to a rail stop (m)")
    a[1].legend(loc="upper right")
    for k, (e, name, c) in enumerate((("new", "New construction", BLUE), ("popup", "Pop-ups", RED))):
        values(a[2], a[2].bar(np.arange(5) + (k - 0.5) * 0.38, q[f"{e}_per_1000_per_year"], 0.38, color=c, label=name))
    a[2].set_xticks(np.arange(5), ["Q1", "Q2", "Q3", "Q4", "Q5"])
    a[2].set(xlabel="Income quintile of block groups")
    a[2].legend(loc="upper right")
    for ax, s in zip(a, "abc"):
        ax.grid(axis="x", visible=False)
        letter(ax, s, x=0.0, y=1.03)
    save(fig, "story_city")


FIGS = {"schematic": story_schematic, "split_map": split_map, "method_flow": method_flow, "height_example": height_example,
        "round2_scatter": round2_scatter, "rq2_maps_250m": rq2_maps_250m, "rq2_when_transit_income": rq2_when_transit_income,
        "rq3_time_to_detection": rq3_time_to_detection, "street_map": street_map,
        "story_square": story_square, "story_street": story_street, "story_city": story_city}

if __name__ == "__main__":
    for name in sys.argv[1:] or FIGS:
        FIGS[name]()
    json.dump(WIDTH, open(OUT / "widths.json", "w"), indent=1)
    print(*sorted(p.name for p in OUT.glob("*.png")))
