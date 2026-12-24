"""Build all maps for the emptiest state project.

Geometry: U.S. Census Bureau 2024 cartographic boundary files (20m),
cb_2024_us_state_20m and cb_2024_us_county_20m. Downloaded on demand
into data/raw/geo/ (gitignored). Values come only from the processed
tables built by build_project.py. No finding or number changes here.

National maps use an Albers equal area projection for the mainland,
with Alaska and Hawaii as scaled insets at lower left, the standard
layout. Alaska is drawn smaller than true scale in the insets, and
every national map says so on the image.
"""
import os
import shutil
import urllib.request
import zipfile

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
import shapefile
from matplotlib.collections import PolyCollection
from matplotlib.colors import LinearSegmentedColormap, LogNorm, Normalize

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
GEO_DIR = os.path.join(ROOT, "data", "raw", "geo")
GEO_URLS = {
    "cb_2024_us_state_20m": "https://www2.census.gov/geo/tiger/GENZ2024/shp/cb_2024_us_state_20m.zip",
    "cb_2024_us_county_20m": "https://www2.census.gov/geo/tiger/GENZ2024/shp/cb_2024_us_county_20m.zip",
}
SOURCE_LINE = ("Source: Census Vintage 2024 population estimates (July 1, 2024), "
               "2024 Gazetteer land area, 2024 cartographic boundaries.")
NAVY = "#12355B"
CYAN = "#00A6C6"
TEAL = "#2A9D8F"
GOLD = "#E9C46A"
CORAL = "#E76F51"
GRAY_ZERO = "#E8EEF2"

DENSITY_CMAP = LinearSegmentedColormap.from_list(
    "empty_to_full", ["#F4FBFD", "#BDEFFB", "#5BC8DC", "#00A6C6", "#1D6FA5", NAVY])
EMPTY_CMAP = LinearSegmentedColormap.from_list(
    "empty_land", ["#EAF6FA", "#A8DADC", "#57B8A2", TEAL, "#1B6B5A"])


def ensure_geometry():
    os.makedirs(GEO_DIR, exist_ok=True)
    for name, url in GEO_URLS.items():
        shp = os.path.join(GEO_DIR, name + ".shp")
        if os.path.exists(shp):
            continue
        zpath = os.path.join(GEO_DIR, name + ".zip")
        print("downloading", url)
        urllib.request.urlretrieve(url, zpath)
        with zipfile.ZipFile(zpath) as z:
            z.extractall(GEO_DIR)


def albers(lon, lat, lon0=-96.0, lat0=37.5, lat1=29.5, lat2=45.5):
    """Albers equal area projection, degrees in, unit sphere out."""
    lon = np.radians(np.asarray(lon, dtype=float))
    lat = np.radians(np.asarray(lat, dtype=float))
    phi1, phi2, phi0, lam0 = map(np.radians, (lat1, lat2, lat0, lon0))
    n = 0.5 * (np.sin(phi1) + np.sin(phi2))
    theta = n * (lon - lam0)
    c = np.cos(phi1) ** 2 + 2 * n * np.sin(phi1)
    rho = np.sqrt(np.maximum(c - 2 * n * np.sin(lat), 0)) / n
    rho0 = np.sqrt(c - 2 * n * np.sin(phi0)) / n
    return rho * np.sin(theta), rho0 - rho * np.cos(theta)


def shape_polys(shape):
    """Yield (lon array, lat array) per polygon part, lon wrapped to -180..-60 side."""
    pts = np.array(shape.points, dtype=float)
    if len(pts) == 0:
        return
    parts = list(shape.parts) + [len(pts)]
    for a, b in zip(parts[:-1], parts[1:]):
        seg = pts[a:b].copy()
        if len(seg) < 3:
            continue
        seg[seg[:, 0] > 0, 0] -= 360.0  # Aleutian chain crosses the antimeridian
        yield seg[:, 0], seg[:, 1]


def load_shapes(name):
    reader = shapefile.Reader(os.path.join(GEO_DIR, name))
    out = []
    for rec, shp in zip(reader.iterRecords(), reader.iterShapes()):
        out.append((rec.as_dict(), list(shape_polys(shp))))
    return out


# Mainland projection frame, computed once from CONUS state shapes.
_FRAME = {}


def national_transform(state_shapes):
    """Return function mapping (abbr, lon, lat) to display xy with AK/HI insets."""
    if "fn" in _FRAME:
        return _FRAME["fn"]
    conus_x, conus_y = [], []
    for rec, polys in state_shapes:
        if rec["STUSPS"] in ("AK", "HI", "PR", "DC"):
            continue
        for lon, lat in polys:
            x, y = albers(lon, lat)
            conus_x += [x.min(), x.max()]
            conus_y += [y.min(), y.max()]
    x0, x1, y0, y1 = min(conus_x), max(conus_x), min(conus_y), max(conus_y)
    width, height = x1 - x0, y1 - y0

    def inset(abbr):
        # Project the state on its own center, then scale into a box.
        params = {"AK": dict(lon0=-152.0, lat0=64.0, lat1=55.0, lat2=65.0),
                  "HI": dict(lon0=-157.0, lat0=20.5, lat1=19.0, lat2=22.0)}[abbr]
        xs, ys = [], []
        for rec, polys in state_shapes:
            if rec["STUSPS"] != abbr:
                continue
            for lon, lat in polys:
                x, y = albers(lon, lat, **params)
                xs += [x.min(), x.max()]
                ys += [y.min(), y.max()]
        bx0, bx1, by0, by1 = min(xs), max(xs), min(ys), max(ys)
        if abbr == "AK":
            box_w = width * 0.30
            box_x, box_y = x0 + width * 0.005, y0 - height * 0.035
        else:
            box_w = width * 0.13
            box_x, box_y = x0 + width * 0.325, y0 - height * 0.035
        scale = box_w / (bx1 - bx0)
        return params, bx0, by0, scale, box_x, box_y

    insets = {a: inset(a) for a in ("AK", "HI")}

    def fn(abbr, lon, lat):
        if abbr in insets:
            params, bx0, by0, scale, box_x, box_y = insets[abbr]
            x, y = albers(lon, lat, **params)
            return box_x + (x - bx0) * scale, box_y + (y - by0) * scale
        return albers(lon, lat)

    _FRAME["fn"] = fn
    _FRAME["bounds"] = (x0, x1, y0 - height * 0.16, y1)
    return fn


def draw_national(ax, shapes, values, cmap, norm, transform,
                  edge="#ffffff", linewidth=0.35, highlight=None):
    """values: dict key -> value, key from keyfn record. highlight: set of keys."""
    polys, colors, hi_polys = [], [], []
    for rec, parts in shapes:
        abbr = rec["STUSPS"]
        if abbr in ("PR", "DC"):
            continue
        key = rec.get("_key", abbr)
        if key not in values:
            continue
        val = values[key]
        color = GRAY_ZERO if val is None else cmap(norm(val))
        for lon, lat in parts:
            x, y = transform(abbr, lon, lat)
            poly = np.column_stack([x, y])
            polys.append(poly)
            colors.append(color)
            if highlight and key in highlight:
                hi_polys.append(poly)
    ax.add_collection(PolyCollection(polys, facecolors=colors,
                                     edgecolors=edge, linewidths=linewidth))
    if hi_polys:
        ax.add_collection(PolyCollection(hi_polys, facecolors="none",
                                         edgecolors=GOLD, linewidths=2.4))
    x0, x1, y0, y1 = _FRAME["bounds"]
    ax.set_xlim(x0, x1)
    ax.set_ylim(y0, y1)
    ax.set_aspect("equal")
    ax.axis("off")


def finish(fig, ax, title, subtitle, cmap, norm, ticks, tick_labels,
           legend_label, filename, note=None, inset_note=True):
    import textwrap
    fig.patch.set_facecolor("white")
    ax.set_title(title, fontsize=17, fontweight="bold", color=NAVY,
                 loc="left", pad=44)
    ax.text(0.0, 1.012, "\n".join(textwrap.wrap(subtitle, 108)),
            transform=ax.transAxes, fontsize=10.5,
            color="#40586B", va="bottom", ha="left")
    sm = plt.cm.ScalarMappable(cmap=cmap, norm=norm)
    cbar = fig.colorbar(sm, ax=ax, orientation="horizontal", fraction=0.035,
                        pad=0.015, ticks=ticks, aspect=42)
    cbar.ax.set_xticklabels(tick_labels, fontsize=9)
    cbar.set_label(legend_label, fontsize=10, color=NAVY)
    cbar.outline.set_visible(False)
    foot = SOURCE_LINE + (" Alaska and Hawaii are insets, Alaska scaled down."
                          if inset_note else "")
    if note:
        foot = note + " " + foot
    fig.text(0.015, 0.012, foot, fontsize=7.8, color="#6C757D")
    out = []
    for folder in ("charts", os.path.join("docs", "charts")):
        path = os.path.join(ROOT, folder, filename)
        os.makedirs(os.path.dirname(path), exist_ok=True)
        fig.savefig(path, dpi=200, bbox_inches="tight", facecolor="white")
        out.append(path)
    plt.close(fig)
    print("map:", filename)
    return out


def label_winner(ax, transform, abbr, lon, lat, text, dx=0.0, dy=0.0):
    x, y = transform(abbr, np.array([lon]), np.array([lat]))
    ax.annotate(text, (float(x[0]), float(y[0])),
                xytext=(float(x[0]) + dx, float(y[0]) + dy),
                fontsize=11, fontweight="bold", color=NAVY,
                ha="center", va="center",
                bbox=dict(boxstyle="round,pad=0.35", fc="#FFF7E0",
                          ec=GOLD, lw=1.4),
                arrowprops=dict(arrowstyle="-", color=NAVY, lw=1.0))


def state_maps(state_shapes, metrics, transform):
    m = metrics[metrics["in_contest_50_states"]].set_index("state_abbr")
    made = []

    specs = [
        dict(col="raw_density", file="09_map_round1_raw_density.png",
             title="Round 1 map: empty on paper",
             subtitle="People per square mile of land, all 50 states. Pale means empty. Log scale, so Alaska and New Jersey can share one legend.",
             cmap=DENSITY_CMAP, norm=LogNorm(1, 1300),
             ticks=[1, 3, 10, 30, 100, 300, 1000],
             labels=["1", "3", "10", "30", "100", "300", "1,000"],
             legend="People per square mile of land (log scale)",
             winner=("AK", -152, 64, "Winner: Alaska\n1.30 per sq mi")),
        dict(col="lived_density_weighted", file="10_map_round2_lived_density.png",
             title="Round 2 map: empty where people actually live",
             subtitle="Lived density, the county density of the average resident. Alaska darkens, Wyoming stays palest. Log scale.",
             cmap=DENSITY_CMAP, norm=LogNorm(10, 4000),
             ticks=[10, 30, 100, 300, 1000, 3000],
             labels=["10", "30", "100", "300", "1,000", "3,000"],
             legend="Lived density, people per square mile (log scale)",
             winner=("WY", -107.5, 43.0, "Winner: Wyoming\nlived density 12.9")),
        dict(col="land_share_for_90pct_pct", file="11_map_round3_concentration.png",
             title="Round 3 map: how little land holds almost everyone",
             subtitle="Share of state land holding 90 percent of the people. Pale means concentrated, with most land left over.",
             cmap=DENSITY_CMAP, norm=Normalize(10, 100),
             ticks=[10, 25, 50, 75, 100],
             labels=["10%", "25%", "50%", "75%", "100%"],
             legend="Land share holding 90 percent of people",
             winner=("NV", -116.6, 39.5, "Winner: Nevada\n13.1% of land, 90.7% of people")),
    ]
    for spec in specs:
        values = m[spec["col"]].to_dict()
        fig, ax = plt.subplots(figsize=(11, 6.6))
        w = spec["winner"]
        draw_national(ax, state_shapes, values, spec["cmap"], spec["norm"],
                      transform, highlight={w[0]})
        label_winner(ax, transform, w[0], w[1], w[2], w[3],
                     dy=0.09 if w[0] != "AK" else 0.085)
        made += finish(fig, ax, spec["title"], spec["subtitle"], spec["cmap"],
                       spec["norm"], spec["ticks"], spec["labels"],
                       spec["legend"], spec["file"])

    # Round 4: zero states in gray, teal intensity for empty land share.
    values = {a: (None if v == 0 else v)
              for a, v in m["empty_land_share_pct"].items()}
    norm = Normalize(0, 90)
    fig, ax = plt.subplots(figsize=(11, 6.6))
    draw_national(ax, state_shapes, values, EMPTY_CMAP, norm, transform,
                  highlight={"AK"})
    label_winner(ax, transform, "AK", -152, 64,
                 "Winner: Alaska\n85.9% empty land", dy=0.085)
    made += finish(
        fig, ax, "Round 4 map: truly empty land",
        "Share of land in counties under 1 person per square mile. Teal means more empty land. Gray means none at all, which is 38 states.",
        EMPTY_CMAP, norm, [0, 10, 25, 50, 75, 90],
        ["0%", "10%", "25%", "50%", "75%", "90%"],
        "Land under 1 person per square mile, share of state",
        "12_map_round4_empty_land.png")
    return made


def national_county_map(county_shapes, counties, transform):
    values = dict(zip(counties["geoid"], counties["density_per_sq_mi"]))
    shapes = []
    for rec, parts in county_shapes:
        rec = dict(rec)
        rec["_key"] = rec["GEOID"]
        shapes.append((rec, parts))
    norm = LogNorm(0.03, 10000)
    fig, ax = plt.subplots(figsize=(11, 6.6))
    draw_national(ax, shapes, values, DENSITY_CMAP, norm, transform,
                  edge="none", linewidth=0)
    made = finish(
        fig, ax, "Where America actually lives",
        "Every county equivalent, 3,144 of them, colored by people per square mile. Pale is empty, navy is packed. Log scale.",
        DENSITY_CMAP, norm, [0.1, 1, 10, 100, 1000, 10000],
        ["0.1", "1", "10", "100", "1,000", "10,000"],
        "County density, people per square mile (log scale)",
        "13_map_county_density_national.png",
        note="District of Columbia and Puerto Rico are not shown, the contest is the 50 states.")
    return made


def state_county_map(county_shapes, counties, abbr, params, filename, title,
                     subtitle, legend, annotations, highlight_geoids=(),
                     highlight_color=None, binary=None):
    sub = counties[counties["state_abbr"] == abbr].set_index("geoid")
    norm = LogNorm(0.03, 3000)
    polys, colors, hi = [], [], []
    for rec, parts in county_shapes:
        if rec["STUSPS"] != abbr or rec["GEOID"] not in sub.index:
            continue
        row = sub.loc[rec["GEOID"]]
        if binary is not None:
            color = TEAL if rec["GEOID"] in binary else "#EAF2F6"
        else:
            color = DENSITY_CMAP(norm(max(row["density_per_sq_mi"], 0.03)))
        for lon, lat in parts:
            x, y = albers(lon, lat, **params)
            poly = np.column_stack([x, y])
            polys.append(poly)
            colors.append(color)
            if rec["GEOID"] in highlight_geoids:
                hi.append(poly)
    fig, ax = plt.subplots(figsize=(11, 6.8))
    ax.add_collection(PolyCollection(polys, facecolors=colors,
                                     edgecolors="#ffffff", linewidths=0.5))
    if hi:
        ax.add_collection(PolyCollection(
            hi, facecolors="none",
            edgecolors=highlight_color or GOLD, linewidths=2.6))
    ax.autoscale_view()
    ax.set_aspect("equal")
    ax.axis("off")
    xlim = ax.get_xlim(); span = xlim[1] - xlim[0]
    for lon, lat, text, dx, dy in annotations:
        x, y = albers(np.array([lon]), np.array([lat]), **params)
        ax.annotate(text, (float(x[0]), float(y[0])),
                    xytext=(float(x[0]) + dx * span, float(y[0]) + dy * span),
                    fontsize=10.5, fontweight="bold", color=NAVY,
                    ha="center", va="center",
                    bbox=dict(boxstyle="round,pad=0.35", fc="#FFF7E0",
                              ec=GOLD, lw=1.3),
                    arrowprops=dict(arrowstyle="-", color=NAVY, lw=1.0))
    if binary is not None:
        # No colorbar for a two-color map, explain in the subtitle instead.
        fig.patch.set_facecolor("white")
        import textwrap
        ax.set_title(title, fontsize=17, fontweight="bold", color=NAVY,
                     loc="left", pad=44)
        ax.text(0.0, 1.012, "\n".join(textwrap.wrap(subtitle, 108)),
                transform=ax.transAxes, fontsize=10.5,
                color="#40586B", va="bottom", ha="left")
        fig.text(0.015, 0.012, SOURCE_LINE, fontsize=7.8, color="#6C757D")
        out = []
        for folder in ("charts", os.path.join("docs", "charts")):
            path = os.path.join(ROOT, folder, filename)
            fig.savefig(path, dpi=200, bbox_inches="tight", facecolor="white")
            out.append(path)
        plt.close(fig)
        print("map:", filename)
        return out
    return finish(fig, ax, title, subtitle, DENSITY_CMAP, norm,
                  [0.1, 1, 10, 100, 1000],
                  ["0.1", "1", "10", "100", "1,000"], legend, filename,
                  note="Single state at true relative scale.", inset_note=False)


def winner_map(state_shapes, transform):
    colors = {"AK": TEAL, "WY": CYAN, "NV": CORAL}
    fig, ax = plt.subplots(figsize=(11, 6.6))
    polys, cols = [], []
    for rec, parts in state_shapes:
        abbr = rec["STUSPS"]
        if abbr in ("PR", "DC"):
            continue
        for lon, lat in parts:
            x, y = transform(abbr, lon, lat)
            polys.append(np.column_stack([x, y]))
            cols.append(colors.get(abbr, "#EAF2F6"))
    ax.add_collection(PolyCollection(polys, facecolors=cols,
                                     edgecolors="#ffffff", linewidths=0.5))
    x0, x1, y0, y1 = _FRAME["bounds"]
    ax.set_xlim(x0, x1)
    ax.set_ylim(y0, y1)
    ax.set_aspect("equal")
    ax.axis("off")
    label_winner(ax, transform, "AK", -152, 64,
                 "Alaska\nRounds 1 and 4", dx=0.055, dy=0.085)
    label_winner(ax, transform, "WY", -107.5, 43.0,
                 "Wyoming\nRound 2", dy=0.10)
    label_winner(ax, transform, "NV", -116.6, 39.5,
                 "Nevada\nRound 3", dx=-0.075, dy=-0.10)
    fig.patch.set_facecolor("white")
    ax.set_title("Three winners, one question", fontsize=17,
                 fontweight="bold", color=NAVY, loc="left", pad=44)
    ax.text(0.0, 1.012,
            "The emptiest state depends on what empty means. Each colored state won at least one round.",
            transform=ax.transAxes, fontsize=10.5, color="#40586B",
            va="bottom", ha="left")
    fig.text(0.015, 0.012,
              SOURCE_LINE + " Alaska and Hawaii are insets, Alaska scaled down.",
              fontsize=7.8, color="#6C757D")
    out = []
    for folder in ("charts", os.path.join("docs", "charts")):
        path = os.path.join(ROOT, folder, "17_map_three_winners.png")
        fig.savefig(path, dpi=200, bbox_inches="tight", facecolor="white")
        out.append(path)
    plt.close(fig)
    print("map: 17_map_three_winners.png")
    return out


def silhouettes(state_shapes):
    candidates = ["AK", "WY", "MT", "ND", "SD", "NM", "NV"]
    params = {"AK": dict(lon0=-152.0, lat0=64.0, lat1=55.0, lat2=65.0)}
    made = []
    for abbr in candidates:
        p = params.get(abbr, dict(lon0=-107.0, lat0=43.0, lat1=38.0, lat2=47.0))
        polys = []
        for rec, parts in state_shapes:
            if rec["STUSPS"] != abbr:
                continue
            for lon, lat in parts:
                x, y = albers(lon, lat, **p)
                polys.append(np.column_stack([x, y]))
        fig, ax = plt.subplots(figsize=(2.4, 1.8))
        ax.add_collection(PolyCollection(polys, facecolors=CYAN,
                                         edgecolors=NAVY, linewidths=0.8))
        ax.autoscale_view()
        ax.set_aspect("equal")
        ax.axis("off")
        for folder in (os.path.join("charts", "maps"),
                       os.path.join("docs", "maps")):
            path = os.path.join(ROOT, folder, f"candidate_{abbr}.png")
            os.makedirs(os.path.dirname(path), exist_ok=True)
            fig.savefig(path, dpi=160, bbox_inches="tight", transparent=True)
            made.append(path)
        plt.close(fig)
        print("silhouette:", abbr)
    return made


def main():
    ensure_geometry()
    metrics = pd.read_csv(os.path.join(ROOT, "data", "processed",
                                       "state_metrics_2024.csv"))
    counties = pd.read_csv(os.path.join(ROOT, "data", "processed",
                                        "counties_2024.csv"),
                           dtype={"geoid": str})
    counties["geoid"] = counties["geoid"].str.zfill(5)
    state_shapes = load_shapes("cb_2024_us_state_20m")
    county_shapes = load_shapes("cb_2024_us_county_20m")
    transform = national_transform(state_shapes)

    made = []
    made += state_maps(state_shapes, metrics, transform)
    made += national_county_map(county_shapes, counties, transform)
    made += state_county_map(
        county_shapes, counties, "AK",
        dict(lon0=-152.0, lat0=64.0, lat1=55.0, lat2=65.0),
        "14_map_alaska_counties.png",
        "Alaska up close: giant pale counties, one busy corner",
        "County equivalents by people per square mile, log scale. Gold outline is Yukon-Koyukuk, the emptiest county in America.",
        "County density, people per square mile (log scale)",
        annotations=[
            (-151.6, 65.4, "Yukon-Koyukuk\n5,099 people, 145,769 sq mi\n0.035 per sq mi", 0.06, 0.13),
            (-149.9, 61.2, "Anchorage\n39.1% of Alaskans", 0.22, -0.10),
        ],
        highlight_geoids={"02290"})
    made += state_county_map(
        county_shapes, counties, "NV",
        dict(lon0=-116.6, lat0=39.5, lat1=35.0, lat2=42.0),
        "15_map_nevada_counties.png",
        "Nevada up close: three counties hold almost everyone",
        "Teal counties are Carson City, Clark, and Washoe. Together they hold 90.7 percent of Nevada on 13.1 percent of its land. The pale rest is the empty part.",
        "",
        annotations=[
            (-115.1, 36.2, "Clark County (Las Vegas)\n73.4% of Nevada", 0.42, 0.05),
            (-119.8, 40.1, "Washoe County (Reno)", -0.28, 0.10),
            (-119.77, 39.16, "Carson City", -0.30, -0.02),
        ],
        binary={"32510", "32003", "32031"})
    made += state_county_map(
        county_shapes, counties, "WY",
        dict(lon0=-107.5, lat0=43.0, lat1=41.0, lat2=45.0),
        "16_map_wyoming_counties.png",
        "Wyoming up close: no big city spike anywhere",
        "County density, people per square mile, log scale. Even the busiest county is small, which is why Wyoming wins lived density.",
        "County density, people per square mile (log scale)",
        annotations=[
            (-105.0, 41.3, "Laramie County (Cheyenne)\nlargest, still only 17.3%", -0.16, 0.10),
            (-106.3, 42.9, "Natrona County (Casper)", 0.0, 0.12),
        ])
    made += winner_map(state_shapes, transform)
    made += silhouettes(state_shapes)
    print(f"maps built: {len(made)} files")
    return made


if __name__ == "__main__":
    main()
