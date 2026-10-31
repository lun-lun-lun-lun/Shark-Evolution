"""studkit: build stud-style Roblox models in headless Blender.

Modules:
    geo        vector helpers, MeshBuilder and mesh primitives (pure Python)
    body       lofted bodies: stations, cross-section profiles, surface queries
    weights    skinning weight helpers
    uvpack     per-face UV islands at one texel density, palette swatches
    paint      numpy painter: base colour, plate variation, bevel, stamps
    blender_io Blender objects, materials, triangulation, FBX/.blend output
    render     poses, renders, comparison and pose sheets
    pipeline   runs a recipe end to end

See ../../references/toolkit.md for the recipe API.
"""
