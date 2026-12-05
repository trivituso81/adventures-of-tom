# Package P4 (card c-bcc7, build bcc7): visual system, responsive polish, regression pass

Spec sections: Visual system, Acceptance criteria. Architecture: D13. Read also `02-shared-invariants.md` and `90-integration-tests.md`. Starts after bcc6 shipped.

## Objective
One set of CSS variables carries the spec's colors, type and spacing; every view meets the spec's visual rules in portrait, landscape and a wide window; the whole acceptance list passes; Tom gets one play card for the look and feel.

## Instructions
1. In `build-history.css` define on `#buildlog`: `--bc-canvas:#10151E; --bc-surface:#1B222E; --bc-gold:#C5A96B; --bc-text:#F0F1F4; --bc-live:#69D5A0; --bc-building:#E4C779; --bc-action:#E6A16D; --bc-failed:#EA7D7D;` and replace the old hard-coded colors in the Builds screen with them (map each old value to the nearest token; keep the gold frame look). Status chips and the header already use the spec hex values.
2. Headings use a serif stack (`Georgia, "Times New Roman", serif`), body a readable sans stack, build ids monospace (existing).
3. Restrained borders, compact rows (56 px minimum already), clear hierarchy: headings above sections, no nested modals (checked by test).
4. Status is text or icon as well as color everywhere (I4): add a test that every status color is accompanied by text in the same element.
5. Run the whole `90-integration-tests.md` list; fix what fails inside this package's scope or write "ended without shipping" with the failing item.
6. Make the Tom card `t-bccplay` (it exists, waiting): rewrite its `next` to the exact check (see Instructions in the card), with the build name `bcc7`.

## Acceptance tests (B23)
1. Every color value in the Builds CSS that is a status color equals a token.
2. Computed heading font-family contains serif; build ids contain monospace.
3. No 44 px violations on any tab, sheet or panel, three widths (430, 860 landscape, 1280).
4. No horizontal scroll at 430 px on any tab.
5. The integration list passes.

## Definition of done
As P1 with `## bcc7`; Tom's card t-bccplay is open.

## Escalate when
A token mapping changes the look of a pill so much that contrast drops below 4.5:1; report the pair.

## Built notes
(not built yet)
