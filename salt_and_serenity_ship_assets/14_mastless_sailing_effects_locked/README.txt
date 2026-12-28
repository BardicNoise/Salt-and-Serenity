SALT & SERENITY – LOCKED MASTLESS 13 DIRECTIONAL WATER & WARD PACK
=================================================================

REPOSITORY:
This folder contains the locked runtime files and integration prompt.
Original Mastless 13 sprites remain in their original folder.
The offline preview and original-art reference copies are distributed
separately in the downloaded ZIP and intentionally omitted here.

RUNTIME FILES:
- vessel_water_ward_manifest.json: direction-specific 1024px geometry, source
  sprite URLs & SHA256, exact atlas crops, pivot, wake points, ward overlay paths.
- mastless13Effects.mjs: drop-in renderer and world-space wake reference.
- foam/: 8 hull-contact and 8 bow displacement lossless WebP atlases.
  Each holds 12 distinct alpha frames, 4 columns x 3 rows (192 total frames).
- ward/: 8 full 1024x1024 transparent camera-matched ward overlays, physically
  mounted and depth-occluded by the original vessel model. Never move them.
- masks/: 8 exact alpha silhouette exclusion masks (white opaque on ship).
- PLAYGROUND_INTEGRATION.txt: paste into Playground AFTER upload.
Offline ZIP only: preview.html, reference/ and QA/ are for local verification.

CHOSEN DESIGN:
Water plane y = .025 model units, near the base of the original hull. The
existing y=.06 pivot is preserved (pixel 512,584.05); waterline geometry is
derived by intersecting the actual 3D model at the chosen plane, taking its
convex hull to remove mesh artifacts, and projecting with the exact original
38-degree orthographic camera. No PNG trimming/rotation/interpreted bounds.
The alpha silhouette additionally removes foam from deck openings and
otherwise opaque vessel. The ward is a new simplified 3D interpretation of
the approved pale-cyan crystal/brass/teal assembly for sailing distance only.
Mount center is model [0,.136,.35], radius .052 and height .164 model units.
The crystal is independent art, but its placement and occlusion are baked
into each exact full-canvas direction. Deck V2's approved artwork is unchanged.
The new wake renderer is procedural, one world-space trail; it is not a baked
stern sprite. It deliberately avoids bridging large emitter jumps.

VERIFICATION:
- All 8 original PNG SHA256 and model SHA256 matched the source manifest.
- Projected original mesh bounds matched PNG opaque bounds within 1 pixel.
- All 8 crystal overlays are 1024x1024 with nonempty alpha.
- All 16 atlases match their declared dimensions; all 192 frames contained
  nontransparent foam with zero intersection against the corresponding mask.
- All 8 corresponding fixed ward mounts & foam effects inspected in static
  visual compositing at original sprite coordinates.
- Node syntax + mock-context tests passed for 8 directions, moored/moving
  draw gates, one full-canvas ward, pivot/world stern transform, wake persistence,
  jump break, and stop/fade.
- No live Playground runtime was available. Local Chromium launcher lacked
  its executable, so the provided preview HTML was not visually run in a
  browser here. Static reference images were visually inspected, and the
  renderer's logic was tested in Node. Test in real Playground before release.
