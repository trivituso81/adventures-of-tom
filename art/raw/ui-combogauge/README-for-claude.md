# Double Team gauge: implementation notes
1. Build the gauge from layers/ at the right density: track-empty, the fill cropped to the charge (formula in manifest.json), track-frame, then both emblems (locked or unlocked).
2. The game draws the headline, READY/CHARGED tag and percent ABOVE everything, in its condensed italic font.
3. Play animations/fx/ on top of the live gauge (recommended). animations/full/ has the same animations with the track baked in.
   - Crossing 50% up: unlock-50 once, then loop-50 while READY.
   - Reaching 100%: unlock-100 once, then loop-100 while READY; use fill-aurora at 100% READY.
   - CHARGED (kept but not usable this turn): no animation, fill-normal, grey CHARGED tag.
   - Spending: relock emblems below their threshold instantly; no animation going down.
4. Animation canvas: 1280x300 @2x, track at offset (80,100), 30 fps. Use the .webm (alpha) or the 6-column sprite sheets.
5. Compare with combo-gauge-preview.mp4 and combo-gauge-mockup.png.
