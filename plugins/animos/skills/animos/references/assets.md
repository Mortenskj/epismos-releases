# glTF asset workflow

## From a modeling tool to a checked candidate

1. Keep the authored file and first exported GLB. In Blender or another DCC, check units, pivots, transforms, normals, UVs, material names and any clips or morphs. Apply modifiers only where intended. Give interactive subparts stable identifiers. In a configurator, merging two same-looking parts can destroy selections.
2. Export glTF 2.0/GLB and open it in the Khronos Sample Viewer to isolate asset issues from application lighting. Run Khronos Validator. Read warnings and informational messages. An unsupported extension can sit beside zero validation errors.
3. Inspect the original. Identify the part of the cost you are fixing. Geometry compression, texture transfer size and resident GPU memory are independent levers. Save each candidate under a new name. On a tiny asset the decoder can cost more than the geometry saved.
4. For redundant geometry/materials try deduplication. Check names, selectable parts, clips, morph targets and skinning. For geometry transport compare Meshopt or Draco on representative assets and include decoder download and decode. For high texture residency investigate dimension limits and KTX2/Basis Universal. Test UASTC vs ETC1S with gradients, fine normals and block artifacts at the actual camera distances.
5. Configure only the dependencies the asset declares. With Three.js GLTFLoader, provide a matching Meshopt decoder for EXT_meshopt_compression, a DRACOLoader/decoder for Draco, and renderer-aware KTX2Loader/transcoder support for KTX2 textures. Host decoder and worker files under the deployed base path, same revision where applicable. Exercise their HTTP requests in a clean browser.
6. Compare both versions in the intended application with the same camera, exposure and light. Check bounds, triangle/primitive counts, animation, texture orientation, normal map sign where relevant, and material response. Fewer bytes alone cannot accept a change. Keep a tested rollback.

## Run the bundled local tools

For embedded single-file GLBs, use the optional Node toolkit under `../scripts/asset-tools/` relative to this reference. Copy its whole folder to your working project, preserving the lockfile, then run:
 
```sh
npm ci
npm run inspect -- original.glb
npm run meshopt -- original.glb candidate.glb
npm run check -- original.glb candidate.glb
```

The paths in these commands are relative to the working directory. The commands require Node 22 or later. The first command downloads pinned dependencies. Use fresh output filenames for conversions. The check loads each file with Khronos Validator and Three.js GLTFLoader plus MeshoptDecoder in Node. On supported files it reports validator issues, geometry statistics and their comparison. It exits nonzero on a validator error, loader failure or measured structural difference. It rejects external resources, images, and unsupported compression up front and points you to the browser path. This narrow probe cannot certify textures, skin deformation, animation playback, artistic equivalence, or runtime performance. Review its tolerances before applying it to an asset with intentionally changed geometry.

### Hold an asset that is too heavy

Set the limits per asset before modeling or importing, from what the weakest supported device carries in [your own measurement](performance.md), not from a general table. Then check the file you intend to ship:

```sh
npm run check -- candidate.glb --max-triangles 30000 --max-texture-edge 1024 --max-bytes 2000000
```

The numbers above only show the syntax. Give any subset of the limits. Over a limit, or a texture whose size cannot be read, is `HOLD` with a nonzero exit: reduce the asset, or have whoever set the limit raise it. A mesh placed twice counts twice. With a limit, a single textured or Draco file is accepted too. It is then measured from its JSON and image headers and not loaded (`"loaded": false`), so a `PASS` there says nothing about how it renders. With two files the limits apply to the candidate.

[glTF Transform CLI](https://gltf-transform.dev/cli) · [Khronos Sample Viewer](https://github.com/KhronosGroup/glTF-Sample-Viewer) · [glTF Validator](https://github.com/KhronosGroup/glTF-Validator) · [GLTFLoader](https://threejs.org/docs/pages/GLTFLoader.html) · [KTX2Loader](https://threejs.org/docs/pages/KTX2Loader.html)
