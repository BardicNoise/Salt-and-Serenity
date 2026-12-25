# Salt & Serenity — Directional sailing ship sprites

This is an original, reusable sailing-view asset pack for the inherited vessel in Salt & Serenity. It is separate from the existing overhead/walkable deck assets. All assets share one orthographic model, scale, and ocean-surface anchor.

## The sprites

- `base/ship_n.png`, `ship_ne.png`, `ship_e.png`, `ship_se.png`, `ship_s.png`, `ship_sw.png`, `ship_w.png`, `ship_nw.png`: transparent individual sprites.
- `atlases/ship_base.png`: all eight base views in one sprite sheet.
- `atlases/upgrade_hull.png`: bronze reinforcing bands, plating fasteners and rope fenders.
- `atlases/upgrade_sail.png`: extra cream foresail and teal/gold sail embroidery.
- `atlases/upgrade_cabin.png`: raised skylight, chimney and exterior storage compartments.
- `atlases/upgrade_fishing.png`: stern crane, suspended hauling net and rod rack.
- `atlases/upgrade_livewell.png`: reinforced empty water tank, no fish baked in.
- `atlases/upgrade_lighting.png`: bow and stern brass lamps.
- `atlases/upgrade_providence.png`: teal crystal and brass focus assembly.
- `atlases/ship_full_upgrade_preview.png`: fully fitted boat, rendered as a single model from every angle. Use as a visual target or all-seven-installed special case, not as an overlay.
- `manifest.json`: exact paths, raw URLs, frame rectangles and placement instructions.
- `source/render_ship.py`: editable Blender 4.3 Python scene-generation source (optional; not needed at runtime).

## Runtime integration

The atlases are RGBA PNGs with eight 384×384 transparent cells, arranged four across and two down (1536×768 pixels), without spacing or margins. Cell order is N, NE, E, SE, S, SW, W, NW. Each individual base sprite is also 384×384. Ignore the unused transparent padding; **never auto-trim, individually resize, rotate, or mirror the cells.** The full-resolution common origin is pixel (192, 259), near the waterline at the vessel's center. Scale all layers as one group.

Determine the nearest heading from the boat's actual movement, not from an arbitrary visual rotation. If velocity is (vx, vy) in screen coordinates where +Y goes down, compute:

```js
const frame = ((Math.round(Math.atan2(vx, -vy) / (Math.PI / 4)) % 8) + 8) % 8;
const sx = (frame % 4) * 384;
const sy = Math.floor(frame / 4) * 384;
```

When stationary retain the last meaningful heading. Use existing boat speed/steering; add a small heading hysteresis if the frames flicker between sectors. Render the chosen base frame at the boat's ocean position, then the same frame from each installed upgrade's atlas. Use the same size and anchor and apply the exact same bob/rock animation to the whole layer group.

Suggested painter order: base, hull, livewell, cabin, providence, sail, fishing, lighting. The base geometry already masks the upgrade artwork where it would occlude it. Independent overlays can still cross one another, so use the complete fully-upgraded sheet if all seven upgrades are installed or refine the painter order for any overlapping combinations after checking them in-game.

The seven visual modules are independent toggles; they do **not** imply changes to existing price, tier, stat, item, inventory, or save logic. Bind each toggle to the corresponding installed upgrade from the existing data model. Tier 1 uses the base appearance; a purchased enhanced component can activate its module. This first pass contains one enhanced visual per category, not a separate artwork for every existing numerical tier. The deck view should use the same underlying installed-upgrade data but continue using its current component assets.

Do not draw waves, wake, UI, or impact decals into the ship sprites. Render the wake in its own layer at the trailing stern and orient it from velocity. Maintain the existing sailing controls and world-map systems.

Art direction: small stylized 3D-rendered 2D sprite, weathered jade hull, bronze/gold fittings, walnut working deck, warm amber cabin windows, ivory sail with teal jellyfish. The artwork was produced from a consistent original model rather than eight independently illustrated pictures, so the game can switch direction and add upgrades without perspective drift.
