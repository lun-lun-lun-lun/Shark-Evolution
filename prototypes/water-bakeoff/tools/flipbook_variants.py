"""Write assets/WaterFlipbook.model.json, the MaterialVariants that play the ripple frames.

Studio's 3D Importer uploads the textures in WaterFlipbook.glb and WaterFlipbookColour.glb
and gives them new asset ids, which only Studio knows. Print them by running this in
Studio's command bar with both imported models in Workspace (the importer puts a colour-only
material in MeshPart.TextureID, the others in a SurfaceAppearance):

    for _,m in {workspace.WaterFlipbook,workspace.WaterFlipbookColour} do for _,p in m:GetDescendants() do if p:IsA("MeshPart") then local sa=p:FindFirstChildOfClass("SurfaceAppearance") local e=sa and sa.EmissiveMaskContent print("FLIPBOOKID|"..p.Name.."|normal="..(sa and sa.NormalMap or "").."|rough="..(sa and sa.RoughnessMap or "").."|metal="..(sa and sa.MetalnessMap or "").."|color="..(sa and sa.ColorMap or p.TextureID).."|glow="..tostring(e and e.Uri)) end end end

then run this script. It reads the newest FLIPBOOKID lines from Studio's log and writes one
MaterialVariant per frame for the top of the water (base material Salt, WaterTop01...) and
one for the underside (Pebble, WaterUnder01...). The top ones also carry the frame's baked
colour map, the only ripples the lowest graphics level shows. All carry the white glow mask,
so the client can set a glow strength and tint. Rojo puts them in MaterialService, and the
client sets each water part's MaterialVariant to the frame that is due.

Usage: python tools/flipbook_variants.py [path to a Studio log]
"""

import json
import os
import re
import sys
from pathlib import Path

ASSETS = Path(__file__).resolve().parent.parent / "assets"
LINE = re.compile(
    r"FLIPBOOKID\|(Water\w+)\|normal=([^|]*)\|rough=([^|]*)\|metal=([^|]*)\|color=([^|]*)\|glow=([^|\s]*)"
)
# WaterConfig.FLIPBOOK_STUDS; the client sets it again at start, so tuning needs no new file.
STUDS_PER_TILE = 32
TOP_ROUGHNESS = "WaterRough02"
UNDER_ROUGHNESS = "WaterRough12"
GLOW = "WaterGlow"


def newest_log() -> Path:
    """The newest Studio log holding FLIPBOOKID lines; with several Studio windows open, the
    newest log isn't necessarily the right one."""
    logs = Path(os.environ["LOCALAPPDATA"]) / "Roblox" / "logs"
    candidates = sorted(logs.glob("*Studio*.log"), key=lambda p: p.stat().st_mtime, reverse=True)
    for log in candidates:
        if "FLIPBOOKID|" in log.read_text(encoding="utf-8", errors="replace"):
            return log
    sys.exit(f"No Studio log in {logs} holds FLIPBOOKID lines")


def read_ids(log: Path) -> dict[str, dict[str, str]]:
    ids: dict[str, dict[str, str]] = {}
    for line in log.read_text(encoding="utf-8", errors="replace").splitlines():
        match = LINE.search(line)
        if match:
            name, normal, rough, metal, colour, glow = match.groups()
            glow = "" if glow == "nil" else glow
            ids[name] = {"normal": normal, "rough": rough, "metal": metal, "colour": colour, "glow": glow}
    return ids


def variant(name: str, base: str, normal: str, colour: str, maps: dict[str, str], glow: str) -> dict:
    properties = {
        "BaseMaterial": base,
        "NormalMap": normal,
        "RoughnessMap": maps["rough"],
        "MetalnessMap": maps["metal"],
        "EmissiveMaskContent": glow,
        "EmissiveStrength": 0,
        "StudsPerTile": STUDS_PER_TILE,
    }
    if colour:
        properties["ColorMap"] = colour
    return {"name": name, "className": "MaterialVariant", "properties": properties}


def main() -> None:
    log = Path(sys.argv[1]) if len(sys.argv) > 1 else newest_log()
    ids = read_ids(log)
    frames = sorted(name for name in ids if name.startswith("WaterFrame"))
    colours = sorted(name for name in ids if name.startswith("WaterColour"))
    if not frames or any(name not in ids for name in (TOP_ROUGHNESS, UNDER_ROUGHNESS, GLOW)) or not ids[GLOW]["glow"]:
        sys.exit(f"No FLIPBOOKID lines for the frames, roughness maps and glow mask in {log}")
    if len(colours) != len(frames):
        sys.exit(f"Found {len(colours)} colour frames for {len(frames)} normal frames in {log}")
    glow = ids[GLOW]["glow"]
    children = []
    for index, (frame, colour) in enumerate(zip(frames, colours), start=1):
        normal = ids[frame]["normal"]
        children.append(variant(f"WaterTop{index:02d}", "Salt", normal, ids[colour]["colour"], ids[TOP_ROUGHNESS], glow))
        children.append(variant(f"WaterUnder{index:02d}", "Pebble", normal, "", ids[UNDER_ROUGHNESS], glow))
    model = {"className": "Folder", "children": children}
    out = ASSETS / "WaterFlipbook.model.json"
    out.write_text(json.dumps(model, indent=2) + "\n")
    print(f"Wrote {out}: {len(frames)} frames with colour maps from {log.name}")


if __name__ == "__main__":
    main()
