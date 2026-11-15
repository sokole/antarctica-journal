#!/usr/bin/env python3
"""Generate the three static maps for the Map page (run once; needs internet the first time).

    pip install cartopy pillow
    python scripts/make_maps.py

Outputs (committed to the repo):
  src/assets/maps/journey-globe.jpg    globe (orthographic) view of the Denver -> Christchurch -> Antarctica route
  src/assets/maps/antarctica.jpg       Antarctica in polar stereographic projection, Ross Sea region at the top
  src/assets/maps/dry-valleys.jpg      north-up satellite close-up of Ross Island and the Dry Valleys
  src/data/map-points.json             where each place falls on each image (0-1 fractions), used to draw the
                                       "you are here" marker from site.json's currentStop

Base imagery (all free to use with credit):
  * NASA Blue Marble shaded relief + bathymetry, via NASA GIBS
  * Landsat Image Mosaic of Antarctica (LIMA), USGS/NASA/BAS, via the Polar Geospatial Center (PGC) composite basemap
Downloads are cached in scripts/.map-cache/ (git-ignored).
"""
from __future__ import annotations

import json
import urllib.request
from pathlib import Path

import cartopy.crs as ccrs
import matplotlib

matplotlib.use("Agg")
import matplotlib.patheffects as pe
import matplotlib.pyplot as plt
import numpy as np
from PIL import Image

Image.MAX_IMAGE_PIXELS = None

REPO = Path(__file__).resolve().parent.parent
CACHE = REPO / "scripts" / ".map-cache"
OUT = REPO / "src" / "assets" / "maps"
POINTS_JSON = REPO / "src" / "data" / "map-points.json"

# Places (lon, lat). Pyramid Trough is approximate (just north of The Pyramid, 78.35 S 163.5 E) - general location only.
PLACES = {
    "denver": (-104.67, 39.86),
    "christchurch": (172.53, -43.49),
    "scott-base": (166.77, -77.85),
    "mcmurdo": (166.67, -77.85),
    "fryxell": (163.18, -77.62),
    "pyramid-trough": (163.45, -78.30),
    "south-pole": (0.0, -90.0),
}

DPI = 100
HALO = [pe.withStroke(linewidth=4, foreground="white")]
HALO_DARK = [pe.withStroke(linewidth=4, foreground="#0b3954")]
RED = "#d1495b"
NAVY = "#0b3954"

GIBS_4326 = "https://gibs.earthdata.nasa.gov/wms/epsg4326/best/wms.cgi"
GIBS_3031 = "https://gibs.earthdata.nasa.gov/wms/epsg3031/best/wms.cgi"
PGC_LIMA = "https://overlord.pgc.umn.edu/arcgis/rest/services/imagery/ant_pgc_composite_mosaic/MapServer/export"
EPSG3031 = ccrs.SouthPolarStereo(true_scale_latitude=-71)


def fetch(name: str, url: str) -> Image.Image:
    CACHE.mkdir(parents=True, exist_ok=True)
    path = CACHE / name
    if not path.exists():
        print(f"  downloading {name} ...")
        req = urllib.request.Request(url, headers={"User-Agent": "antarctica-journal-map-maker"})
        with urllib.request.urlopen(req, timeout=180) as r:
            path.write_bytes(r.read())
    return Image.open(path).convert("RGB")


def frac(ax, fig, lon, lat):
    """Position of (lon, lat) on the saved image as 0-1 fractions from the top-left, or None if not visible."""
    x, y = ax.projection.transform_point(lon, lat, ccrs.Geodetic())
    if not np.isfinite(x) or not np.isfinite(y):
        return None
    px, py = ax.transData.transform((x, y))
    w, h = fig.get_size_inches() * fig.dpi
    fx, fy = px / w, 1 - py / h
    if 0.02 <= fx <= 0.98 and 0.02 <= fy <= 0.98:
        return [round(float(fx), 4), round(float(fy), 4)]
    return None


def label(ax, lon, lat, text, dx=0, dy=0, size=15, color=NAVY, weight="bold", ha="left", halo=HALO, **kw):
    ax.annotate(text, xy=(lon, lat), xycoords=ccrs.PlateCarree()._as_mpl_transform(ax), xytext=(dx, dy),
                textcoords="offset points", fontsize=size, color=color, fontweight=weight, ha=ha, va="center",
                path_effects=halo, **kw)


def dot(ax, lon, lat, color=NAVY, size=11):
    ax.plot(lon, lat, "o", ms=size, mfc=color, mec="white", mew=2.2, transform=ccrs.PlateCarree(), zorder=5)


def save(fig, name):
    OUT.mkdir(parents=True, exist_ok=True)
    path = OUT / name
    fig.savefig(path, dpi=DPI, pil_kwargs={"quality": 84, "optimize": True, "progressive": True})
    print(f"  wrote {path.relative_to(REPO)} ({path.stat().st_size // 1000} KB)")


def points_for(ax, fig, ids):
    return {k: p for k in ids if (p := frac(ax, fig, *PLACES[k])) is not None}


# ---------------------------------------------------------------------------------------------------------
def journey_globe():
    print("Globe map")
    img = fetch("bluemarble_4326.jpg",
                f"{GIBS_4326}?SERVICE=WMS&REQUEST=GetMap&VERSION=1.3.0&LAYERS=BlueMarble_ShadedRelief_Bathymetry"
                "&STYLES=&CRS=EPSG:4326&BBOX=-90,-180,90,180&WIDTH=4096&HEIGHT=2048&FORMAT=image/jpeg")
    proj = ccrs.Orthographic(central_longitude=-150, central_latitude=-22)
    fig = plt.figure(figsize=(10, 10), dpi=DPI, facecolor="#eaf4fb")
    ax = fig.add_axes([0.03, 0.03, 0.94, 0.94], projection=proj)
    ax.set_global()
    ax.imshow(np.asarray(img), origin="upper", extent=[-180, 180, -90, 90], transform=ccrs.PlateCarree(),
              interpolation="bilinear", regrid_shape=1600)
    ax.spines["geo"].set_edgecolor("#9cc3dc")
    ax.spines["geo"].set_linewidth(3)
    ax.gridlines(color="white", alpha=0.25, linewidth=0.6)
    # equator
    ax.plot(np.linspace(-180, 180, 361), np.zeros(361), transform=ccrs.Geodetic(), color="white", lw=1.4, ls="--", alpha=0.8)

    den, chc, sb = PLACES["denver"], PLACES["christchurch"], PLACES["scott-base"]
    for a, b in ((den, chc), (chc, sb)):
        ax.plot([a[0], b[0]], [a[1], b[1]], transform=ccrs.Geodetic(), color=RED, lw=4.5, ls=(0, (3, 1.6)),
                path_effects=[pe.withStroke(linewidth=7, foreground="white")])
    for p in (den, chc, sb):
        dot(ax, *p)
    label(ax, *den, "Denver,\nColorado", dx=-14, dy=-6, size=18, ha="right")
    label(ax, *chc, "Christchurch,\nNew Zealand", dx=-14, dy=0, size=17, ha="right")
    label(ax, *sb, "Antarctica", dx=14, dy=4, size=18)
    label(ax, -150, 0, "Equator", dx=0, dy=12, size=13, color="white", weight="normal", ha="center", halo=HALO_DARK)
    label(ax, -125, 8, "~7,700 miles", size=16, color=RED, ha="center")
    label(ax, 176, -63, "~2,400\nmiles", size=16, color=RED, ha="left")
    label(ax, -140, -30, "PACIFIC\nOCEAN", size=20, color="white", ha="center", halo=HALO_DARK, alpha=0.9)
    label(ax, 138, -25, "AUSTRALIA", size=13, color="white", ha="center", halo=HALO_DARK)
    fig.text(0.985, 0.012, "Base map: NASA Blue Marble", ha="right", fontsize=9, color="#4a5a66")
    save(fig, "journey-globe.jpg")
    pts = points_for(ax, fig, ["denver", "christchurch", "scott-base", "fryxell", "pyramid-trough"])
    plt.close(fig)
    return pts


# ---------------------------------------------------------------------------------------------------------
def antarctica():
    print("Antarctica map")
    r = 3_300_000
    img = fetch("bluemarble_3031.jpg",
                f"{GIBS_3031}?SERVICE=WMS&REQUEST=GetMap&VERSION=1.3.0&LAYERS=BlueMarble_ShadedRelief_Bathymetry"
                f"&STYLES=&CRS=EPSG:3031&BBOX={-r},{-r},{r},{r}&WIDTH=2400&HEIGHT=2400&FORMAT=image/jpeg")
    # Ross Sea / New Zealand side at the top, so "north" from McMurdo points up like on the close-up map.
    proj = ccrs.SouthPolarStereo(central_longitude=175, true_scale_latitude=-71)
    fig = plt.figure(figsize=(10, 10), dpi=DPI, facecolor="#eaf4fb")
    ax = fig.add_axes([0, 0, 1, 1], projection=proj)
    ax.set_extent([-2_950_000, 2_950_000, -2_950_000, 2_950_000], crs=proj)
    ax.imshow(np.asarray(img), origin="upper", extent=[-r, r, -r, r], transform=EPSG3031, interpolation="bilinear",
              regrid_shape=1800)
    gl = ax.gridlines(color="white", alpha=0.3, linewidth=0.6, ylocs=[-60, -70, -80])
    gl.xlocs = list(range(-180, 181, 30))

    # rectangle showing the close-up map area
    box_lon = [161.0, 169.2, 169.2, 161.0, 161.0]
    box_lat = [-77.2, -77.2, -78.6, -78.6, -77.2]
    ax.plot(box_lon, box_lat, transform=ccrs.Geodetic(), color=RED, lw=3)
    dot(ax, *PLACES["south-pole"], color="white", size=10)
    label(ax, *PLACES["south-pole"], "South Pole", dx=12, dy=-6, size=17)
    label(ax, 166.7, -77.5, "McMurdo Dry Valleys\n& Scott Base", dx=28, dy=8, size=17, color=RED)
    label(ax, 180, -81.5, "Ross Ice Shelf", size=15, color=NAVY, ha="center", weight="normal")
    label(ax, -178, -74.5, "ROSS SEA", size=18, color="white", ha="center", halo=HALO_DARK)
    label(ax, -5, -65.5, "SOUTHERN OCEAN", size=18, color="white", ha="center", halo=HALO_DARK)
    label(ax, -64, -70, "Antarctic\nPeninsula", size=14, color=NAVY, ha="center", weight="normal")
    label(ax, 80, -80, "EAST ANTARCTICA", size=18, color=NAVY, ha="center", weight="normal")
    label(ax, -110, -80, "WEST\nANTARCTICA", size=16, color=NAVY, ha="center", weight="normal")
    fig.text(0.5, 0.975, "↑  to New Zealand (about 2,400 miles)", ha="center", va="top", fontsize=17,
             fontweight="bold", color="white", path_effects=HALO_DARK)
    fig.text(0.985, 0.012, "Base map: NASA Blue Marble", ha="right", fontsize=9, color="white",
             path_effects=[pe.withStroke(linewidth=2, foreground="#0b3954")])
    save(fig, "antarctica.jpg")
    pts = points_for(ax, fig, ["scott-base", "fryxell", "pyramid-trough", "south-pole"])
    plt.close(fig)
    return pts


# ---------------------------------------------------------------------------------------------------------
def dry_valleys():
    print("Dry Valleys close-up map")
    # Fetch a generous square of LIMA in EPSG:3031 around the area, then reproject north-up.
    cx, cy = EPSG3031.transform_point(165.0, -77.95, ccrs.Geodetic())
    half = 140_000
    bbox = f"{cx - half:.0f},{cy - half:.0f},{cx + half:.0f},{cy + half:.0f}"
    img = fetch("lima_mcmurdo.jpg",
                f"{PGC_LIMA}?bbox={bbox}&bboxSR=3031&imageSR=3031&size=2400,2400&format=jpg&f=image")
    proj = ccrs.Stereographic(central_latitude=-90, central_longitude=165, true_scale_latitude=-71)
    w_m, h_m = 82_000, 66_000  # half-width / half-height of the map in metres
    ox, oy = proj.transform_point(165.0, -77.95, ccrs.Geodetic())
    fig = plt.figure(figsize=(12, 12 * h_m / w_m), dpi=DPI, facecolor="#eaf4fb")
    ax = fig.add_axes([0, 0, 1, 1], projection=proj)
    ax.set_extent([ox - w_m, ox + w_m, oy - h_m, oy + h_m], crs=proj)
    ax.imshow(np.asarray(img), origin="upper", extent=[cx - half, cx + half, cy - half, cy + half],
              transform=EPSG3031, interpolation="bilinear", regrid_shape=2400)

    for k in ("scott-base", "fryxell", "pyramid-trough"):
        dot(ax, *PLACES[k], color=RED if k != "scott-base" else NAVY, size=13)
    label(ax, *PLACES["scott-base"], "Scott Base\n(New Zealand)", dx=14, dy=-4, size=17)
    label(ax, *PLACES["fryxell"], "Lake Fryxell camp", dx=14, dy=0, size=17, ha="left", color=RED)
    label(ax, *PLACES["pyramid-trough"], "Pyramid Trough camp\n(about here)", dx=14, dy=0, size=17, color=RED)
    label(ax, 162.3, -77.38, "DRY VALLEYS", size=20, color=NAVY, ha="center")
    label(ax, *PLACES["fryxell"], "Taylor Valley", dx=0, dy=-24, size=14, color=NAVY, ha="center", weight="normal")
    label(ax, 165.0, -77.55, "McMurdo\nSound", size=17, color=NAVY, ha="center", weight="normal")
    label(ax, 167.3, -77.53, "Mount Erebus\n(volcano)", size=14, color=NAVY, ha="center", weight="normal")
    label(ax, 167.75, -77.68, "ROSS ISLAND", size=16, color=NAVY, ha="center")
    label(ax, 162.3, -78.10, "Royal Society\nRange", size=14, color=NAVY, ha="center", weight="normal")

    # scale bar: 20 miles
    sx0, sy0 = ox - w_m + 6_000, oy - h_m + 7_000
    miles20 = 20 * 1609.34
    ax.plot([sx0, sx0 + miles20], [sy0, sy0], color="white", lw=8, transform=proj, solid_capstyle="butt")
    ax.plot([sx0, sx0 + miles20], [sy0, sy0], color=NAVY, lw=4, transform=proj, solid_capstyle="butt")
    ax.text(sx0 + miles20 / 2, sy0 + 2_800, "20 miles", ha="center", fontsize=14, fontweight="bold", color=NAVY,
            path_effects=HALO, transform=proj)
    # north arrow
    ax.annotate("N", xy=(0.95, 0.93), xytext=(0.95, 0.83), xycoords="axes fraction", ha="center", fontsize=18,
                fontweight="bold", color=NAVY, path_effects=HALO,
                arrowprops=dict(arrowstyle="-|>", lw=3, color=NAVY))
    fig.text(0.995, 0.006, "Image: Landsat Image Mosaic of Antarctica (USGS, NASA, BAS) via Polar Geospatial Center",
             ha="right", va="bottom", fontsize=9, color=NAVY, path_effects=[pe.withStroke(linewidth=2.5, foreground="white")])
    save(fig, "dry-valleys.jpg")
    pts = points_for(ax, fig, ["scott-base", "fryxell", "pyramid-trough"])
    plt.close(fig)
    return pts


if __name__ == "__main__":
    points = {"journey-globe": journey_globe(), "antarctica": antarctica(), "dry-valleys": dry_valleys()}
    POINTS_JSON.write_text(json.dumps(points, indent=2) + "\n", encoding="utf-8")
    print(f"  wrote {POINTS_JSON.relative_to(REPO)}")
