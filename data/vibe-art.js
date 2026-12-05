'use strict';
// Vibe icons (deckfit2, Tom 12-01: "we need to create icons in the art library for every single vibe for every single character, so they can replace the stars that currently sit
// above the vibe name"): one painted icon per Vibe, art/ui/vibes/<vibe id>.webp, made in the Art Library (tab Props, group Vibe icons; tools/art-library/vibeart-prompts.js) and
// baked on approval by tools/sprite-bake/bake_item_sheet.py --set=vibe. The battle list's crest (engine/b3-book.js blVibeArt) shows the icon of a Vibe listed here, else the star.
const VIBE_ART_V='radialmenu1';
// Vibes that have a baked picture (bake_item_sheet.py rewrites this line; never edit by hand). The game asks for no other file.
const VIBE_ART=['amy_classroom', 'amy_fitness', 'amy_super', 'boppy_angler', 'boppy_dep', 'boppy_pepper', 'deedee_cook', 'deedee_neat', 'deedee_nurse', 'grace_craft', 'grace_squishy', 'grace_stage', 'justin_basement', 'justin_ref', 'justin_wire', 'nara_guard', 'nara_princess', 'nara_pup', 'olivia_mom', 'olivia_news', 'olivia_rope', 'rose_cozy', 'rose_prank', 'rose_sugar', 'tnb_boarder', 'tnb_potter', 'tnb_scream', 'tom_baker', 'tom_flier', 'tom_gamer'];
