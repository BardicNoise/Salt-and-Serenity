SALT & SERENITY — MODULAR VESSEL V2
Both sprites are 1024 x 1536 RGBA PNGs. Do not crop or independently scale
them, including their transparent margins.

Draw order:
1. Ocean and existing independent water animation
2. deck_base.png (at ship origin)
3. Liv and equipment sprites depth-sorted by contact point on deck
4. bow_foreground.png (at the exact same ship origin and transform)
5. UI

The base contains the cabin, side rails and extended deck planks. The bow
is not baked into it. The bow overlay contains the foreground rail and
external bow hull. Both were visually checked together against a flat
blue background. The images are not pixel-identical to the earlier master.
Actual gameplay collision and visibility still need a live walking test.

First test with NO EQUIPMENT. Do not reuse the previous boat's collision
or foreground-mask coordinates. Trace a new walkable polygon inside the
side rails, below the cabin door and behind the inside bow rail; apply the
character footprint inset. Keep the engine crystal and all fishing gear
disabled until the empty deck walking test passes.
