# Salt & Serenity — Hand-painted HD sailing sprite pack (v2)

This pack is a separate, upgraded visual treatment of the original directional sailing asset pack. It does not replace or delete the earlier version. Art follows the approved ship showcase: richer carved golden rails and brasswork, weathered dark green planks, walnut cabin and deck, amber windows, textured ivory sail with turquoise jellyfish, and matching detailed gear. 

## Use in Playground

Use the exact URLs and frame definitions in `manifest.json`. Switch every sailing atlas to v2 **together**. Do not mix the old 384px sheets with these new 512px sheets.

- Transparent 2048 × 1024 RGBA PNG sprite sheets.
- Eight 512 × 512 cells in a 4 × 2 grid.
- Top: N, NE, E, SE. Bottom: S, SW, W, NW.
- Common origin: x=256, y=345 in every cell; preserve all transparent padding.
- Compute the heading from current boat velocity; keep last heading while stationary.
- Base sprite and upgrade frames must share the same world position, destination size, anchor, and rocking/bobbing transform. Preserve gameplay, collision, upgrade data, deck view, map and saved progress.
- Draw in this order: base, hull, livewell, cabin, providence, sail, fishing, lighting.
- Preserve the existing installed-upgrade activation logic. This includes one new visual treatment for each of seven independent upgrade categories; it does not create or change numerical upgrade tiers.
- The all-upgrades sheet is an offline example composed from all seven overlays. Never add that atlas on top of the base; use it as a standalone full-upgrade sprite or visual reference.
- Keep wakes, reflection, foam, and water lapping separate. Do not bake ocean into ship art.

In code:

```js
const frameSize = 512;
const sx = (frameIndex % 4) * frameSize;
const sy = Math.floor(frameIndex / 4) * frameSize;
const originX = 256 / 512;
const originY = 345 / 512;
```

If the renderer previously used 384px frame source rectangles, update them to 512. Do not increase world physics size simply because the texture resolution increased; the destination size controls visual zoom.

## QA

The eight base frames and seven overlay sheets were registered against the initial 3D-based sprite pack, and the all-installed layer stack was visually inspected in all eight directions on a blue background. The southeast crane and lantern scales were adjusted after comparison. These illustrations are not mechanically identical across all angles and combinations; test actual gameplay, direction switching, and overlapping equipment before release. No game code was modified.
