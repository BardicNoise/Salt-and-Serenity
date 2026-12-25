# Salt & Serenity — approved menu and loading art

Four full-resolution portrait WebP images compressed at quality 96 for mobile use. The start title and button lettering are baked into the image. Do not redraw, duplicate, crop, stretch, restyle, or regenerate any artwork. Use the URLs and source-pixel hitboxes in manifest.json.

Use a full-screen, centered contain layout with a matching deep ocean fallback color. For a viewport of width W and height H, scale = min(W/941, H/1672), render width = 941*scale, height=1672*scale, offsetX=(W-width)/2 and offsetY=(H-height)/2. Convert source hitbox rectangles by the exact same scale and offsets. If DOM is used, position transparent, accessible buttons relative to the displayed image element. Use visible focus outlines only for keyboard navigation, not permanently. Preserve game initialization, saved progress, save-code workflow and settings; confirm before overwriting any existing save. Loading screens show the matching scene when a contextual load is known, otherwise rotate between the three. Preload the next screen as appropriate and dispose of the overlay after actual loading. No artificial wait. A minimal progress indicator may be drawn only over the naturally dark bottom area.

This commit only adds assets and instructions; no game runtime code was changed.
