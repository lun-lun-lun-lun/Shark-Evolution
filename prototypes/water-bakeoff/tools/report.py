"""Build recordings/index.html: every variant's clips and stills at each graphics level, with the
per-leg numbers from results_<label>.json. Open the page from disk in a browser.

Usage: python tools/report.py high low
"""

import html
import json
import statistics
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "recordings"
VARIANTS = ["Off", "M0", "M1", "M1s", "M2", "T"]
LEGS = ["deep", "skim", "watch", "follow", "above", "boost"]
LABELS = {
    "Off": "No water surface (baseline)",
    "M0": "Mesh tiles, tier 0: flat, ripple drift, splashes",
    "M1": "Tier 1: adds the bone swell",
    "M1s": "Tier 1 without ripple drift",
    "M2": "Tier 2: faster swell, adds ripples",
    "T": "Terrain water",
}


def summary_rows(label: str) -> list[str]:
    path = OUT / f"results_{label}.json"
    if not path.exists():
        return []
    results = json.loads(path.read_text())
    rows = []
    for variant in VARIANTS:
        legs = [r for r in results if r.get("variant") == variant]
        if not legs:
            continue
        fps = [float(r["fps"]) for r in legs]
        rows.append(
            "<tr>"
            f"<td>{label}</td><td>{variant}</td>"
            f"<td>{min(fps):.0f}–{max(fps):.0f}</td>"
            f"<td>{statistics.median(float(r['ft_p95']) for r in legs):.2f}</td>"
            f"<td>{max(float(r['ft_p99']) for r in legs):.2f}</td>"
            f"<td>{statistics.median(float(r['water_p95']) for r in legs):.3f}</td>"
            f"<td>{max(float(r['GraphicsTerrain']) for r in legs):.1f}</td>"
            f"<td>{max(float(r['TerrainVoxels']) for r in legs):.1f}</td>"
            "</tr>"
        )
    return rows


def main(labels: list[str]) -> None:
    sections = []
    for variant in VARIANTS:
        cells = []
        for label in labels:
            clip = OUT / label / f"{variant}.mp4"
            if clip.exists():
                cells.append(
                    f"<figure><figcaption>{label} graphics</figcaption>"
                    f"<video src='{label}/{variant}.mp4' controls preload='metadata'></video></figure>"
                )
        stills = []
        for leg in LEGS:
            for label in labels:
                still = OUT / label / f"{variant}_{leg}.png"
                if still.exists():
                    stills.append(
                        f"<figure><a href='{label}/{variant}_{leg}.png'><img src='{label}/{variant}_{leg}.png' loading='lazy'></a>"
                        f"<figcaption>{leg}, {label}</figcaption></figure>"
                    )
        sections.append(
            f"<section><h2>{variant}: {html.escape(LABELS[variant])}</h2>"
            f"<div class='clips'>{''.join(cells)}</div><div class='stills'>{''.join(stills)}</div></section>"
        )
    rows = [row for label in labels for row in summary_rows(label)]
    page = f"""<!doctype html>
<html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">
<title>Water bake-off</title>
<style>
:root {{ color-scheme: dark; --bg: #12161c; --panel: #1b222b; --text: #e6edf3; --muted: #9aa7b4; }}
body {{ margin: 0; padding: 16px; background: var(--bg); color: var(--text); font: 15px/1.5 system-ui, sans-serif; }}
h1 {{ margin: 0 0 4px; }} p {{ color: var(--muted); max-width: 70ch; }}
table {{ border-collapse: collapse; margin: 12px 0 24px; }}
td, th {{ padding: 4px 10px; border-bottom: 1px solid #2a333d; text-align: right; }}
td:nth-child(-n+2), th:nth-child(-n+2) {{ text-align: left; }}
section {{ background: var(--panel); border-radius: 8px; padding: 12px 16px; margin: 16px 0; }}
.clips {{ display: grid; grid-template-columns: repeat(auto-fit, minmax(320px, 1fr)); gap: 12px; }}
.stills {{ display: grid; grid-template-columns: repeat(auto-fill, minmax(200px, 1fr)); gap: 8px; margin-top: 12px; }}
video, img {{ width: 100%; border-radius: 4px; display: block; }}
figure {{ margin: 0; }} figcaption {{ color: var(--muted); font-size: 13px; }}
</style></head><body>
<h1>Water bake-off</h1>
<p>Each variant ran the same scripted route in Roblox Studio on this PC, once per graphics level. Studio numbers compare
variants with each other; they are not phone numbers. Water time is the water code's own Luau time per frame.</p>
<table><tr><th>Graphics</th><th>Variant</th><th>fps</th><th>Frame p95 (ms)</th><th>Frame p99 max (ms)</th>
<th>Water p95 (ms)</th><th>GraphicsTerrain (MB)</th><th>TerrainVoxels (MB)</th></tr>{''.join(rows)}</table>
{''.join(sections)}
</body></html>
"""
    (OUT / "index.html").write_text(page, encoding="utf-8")
    print(f"Wrote {OUT / 'index.html'}")


if __name__ == "__main__":
    main(sys.argv[1:] or ["high", "low"])
