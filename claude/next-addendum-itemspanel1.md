# itemspanel1 (2026-12-08): the battle Items panel

Card c-itemspanel1; Tom's card t-itemspanel1 judges it. Files: `engine/b3-items.js` (state `B3IT`, groups `B3IT_G`, tabs `B3IT_TABS`, words `B3IT_W`, colours `B3IT_C`, sizes `B3IT_L`), `b3-items.css`, `art/ui/items/` (the kit's @2x pieces, white shapes tinted by mask; the 9-slice frame and ring are tinted on a canvas and set as page variables `--frame` and `--ring`), `tools/itemspanel_test.py`.

- Shows when `B3.menu==='items'` and `b3RadWant(g)` (wide screens; cfg.radial was removed by oldlist1). `b3RenderRadial` hands over to `b3RenderItems(g)`; the container is `#b3-itp` inside `#b3-bar`.
- Two states: `B3IT.stage` 'browse' and 'target'. Focus is `B3.sel`, the aimed target `B3.aimK`, as in the deck. Scroll `B3IT.sc` is always a multiple of 36 (a row), the viewport is 7 whole rows with a 36 px peek above and below.
- Previews: `b3itCards()` returns the targets (from `e.opts`) and what the item does to each (from `b3Preview` with the item's own effect data as a fallback); `b3itCardFx` and `b3itFoeFx` are read by `b3RenderCards` and `b3HudRows` (engine/b3-book.js). While the panel is open the cards show no aim glow and no forecast chips; an everyone item previews on all cards while focused.
- Input hooks: `b3itStart`, `b3itBack`, `b3itIdx`, `b3itTap`, `b3itDir`, `b3itA`, `b3itTabKey` (Q, E), `b3itPadTabs` (pad L and R). The panel owns its own pointer events (tap, drag with momentum, wheel, hover) and stops clicks from reaching the battle under it.
- Honest notes: a row's hit box is 44 px high but rows are 36 px apart, so neighbours' boxes overlap by 8 px and the nearest row centre wins; the Pep tab's icon is the buff icon on an orange block (no kit icon yet); the disabled row's name is a darker grey than the kit's example so it reads on the grey body.
- Never put a new item effect, category or wait value in this file: the words and numbers come from `b3ItemRow` (engine/b3-command.js) and `data/party.js`.
