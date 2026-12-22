"""Run within Blender to create an original untextured GLB fixture."""
from pathlib import Path
import sys
import bpy

if '--' not in sys.argv or len(sys.argv[sys.argv.index('--') + 1:]) != 1:
    raise SystemExit("Usage: blender --background --python make_fixture.py -- new-file.glb")

outfile = Path(sys.argv[-1]).resolve()
if outfile.exists() or outfile.suffix.lower() != ".glb":
    raise SystemExit("Choose a new output path ending in .glb.")
bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.mesh.primitive_uv_sphere_add(segments=64, ring_count=32)
bpy.context.object.name = "ArchiveSphere"
bpy.ops.export_scene.gltf(filepath=str(outfile), export_format="GLB")
