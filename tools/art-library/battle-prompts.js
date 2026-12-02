// Battle tab (bghd1, Tom 2026-12-01): every battle background repainted at 2048 x 1152 for the Duo unfolded (landscape) first and a desktop second,
// all on ONE layout rule: the top third is backdrop (sky, water, walls), the bottom two thirds is solid walkable ground. The rule's numbers live in
// data/battle-stage-zones.json; tools/battle_zones_test.py checks these prompts against it and checks that every foot the game draws lands on the ground.
// Prompt rules kept (repo CLAUDE.md, Tom's preferences): short, each thing once, name only what should appear, never the words left or right,
// no era or pixel words, no reference pictures (a fresh area picture stands alone). Ids are bghd-<file>; the old bg-<file> entries are retired.
// bghdtwo1 (12-02): Grump Hollow and the dining room missed twice with the thing on the floor; their pond and dinner table now sit BEHIND
// the thing that forms the ground line (a mossy bank; a doorway in the back wall).
// An approval is baked by tools/sprite-bake/bake_battle_bg.py into bgs/hd/<file>.webp; the game switches to bgs/hd in card c-bghd-install.
const Z = require('../../data/battle-stage-zones.json');
if (Math.abs(Z.ground_line - 1 / 3) > .01) throw new Error('battle-prompts: the prompt says "one third of the way down"; change the words with the zone file');
const SAFE = Math.round((Z.zones.duo_safe.x[1] - Z.zones.duo_safe.x[0]) * 100 / 5) * 5;   // 70 (percent of the width the narrowest Duo shows)

const SHARED = (p) => `A painted battle background for a family adventure game: ${p.title}. One wide 16:9 landscape picture, ${Z.prompt_wh[0]} x ${Z.prompt_wh[1]}, painted edge to edge.

STYLE
Hand-painted and realistic, rich painterly detail, soft visible brushwork, soft warm light from high above. Colors slightly muted and contrast gentle: this is a backdrop. The place is empty, calm and still.

CAMERA
A high, distant, level camera looking down at about 35 degrees. The back scenery faces the camera straight on. The ground is one flat plane that recedes evenly, its texture the same size from front to back. Vertical edges stay vertical.

LAYOUT
- Top third: ${p.back}
- The very top edge is a calm, plain band of ${p.top}.
- One level ground line runs straight across the whole picture one third of the way down.
- Along the ground line, at the foot of the backdrop: ${p.base}
- Bottom two thirds: ${p.ground}. Solid, open, flat, walkable ground from edge to edge, evenly lit, mid brightness, gentle low-contrast texture.
- Along the bottom edge, a thin, slightly darker fringe of ${p.fringe}.
- The main landmark sits near the middle. Everything important stays inside the middle ${SAFE} percent of the width; the outer edges continue the scene.${p.words ? '\n\nWORDS\n' + p.words : ''}`;

// [file, group, title, top third, top edge, foot of the backdrop, ground, fringe, words (only where a sign is wanted)]
const LI = 'Long Island backgrounds', LA = 'Los Angeles backgrounds', P2 = 'Part 2 backgrounds';
const BG = [
['01-pond-town', LI, 'Pond Town, a sunny afternoon',
 'a narrow strip of still blue-green pond at the edge of a small Long Island town. On the far shore a white church steeple near the middle, a few cottages with red and grey roofs, oaks and dark evergreens. A big leafy oak stands at each outer edge, its canopy reaching the top. Soft blue sky with a few big gentle clouds.',
 'soft blue sky', 'the pond\'s near shore, a soft grassy bank with a few cattail tufts and a small wooden dock reaching into the water.',
 'a sunny meadow of short green grass with soft patches of worn sandy dirt', 'short grass and tiny wildflowers'],
['29-grump-hollow', LI, 'Grump Hollow, a mossy woodland pond in the afternoon',
 'a narrow strip of still dark-green pond water with lily pads, a few white water lilies and one long mossy log floating in it. On the far shore mossy boulders, ferns and old twisted oaks whose leafy canopies meet overhead, small patches of pale sky between the leaves, warm sunlight filtering through.',
 'leafy green canopy', 'a low mossy bank with reed and cattail tufts on top, running straight across the whole picture; the pond lies behind it.',
 'a wide forest clearing of packed brown earth and soft green moss', 'moss and small ferns'],
['03-school-classroom', LI, 'a Long Island elementary school classroom, daytime',
 'the classroom\'s back wall. A big green chalkboard near the middle with a wooden chalk tray and a round clock above it, a world map and bright paper posters on one side, tall sunny windows and a row of cubbies on the other.',
 'cream wall and ceiling trim', 'small wooden desks and chairs pushed against the back wall, a low bookshelf of picture books and a globe.',
 'a wide classroom floor of matte cream-grey vinyl tiles with faint seams', 'floor in soft shade'],
['04-school-cafetorium', LI, 'a school cafetorium with a stage',
 'a wooden stage across the back wall with a deep blue velvet curtain, gold fringe and painted gold stars. A long banner across the curtain. An American flag on a stand at one side of the stage.',
 'dark ceiling with soft hanging lights', 'the stage\'s front edge, and folded lunch tables and benches stacked against the walls.',
 'a big lunch room floor of matte sage-grey linoleum', 'floor in soft shade',
 'The banner reads TONIGHT! in bold cream capital letters, spelled exactly T, O, N, I, G, H, T and an exclamation mark.'],
['05-library-stacks', LI, 'the Hush Library stacks, warm and a little mysterious',
 'tall dark-wood bookshelves packed with leather books, a tall arched alcove with a wooden door near the middle between two glowing brass wall lamps, a rolling ladder against the shelves, warm amber light and faint dust in the air.',
 'dark wooden shelf tops', 'a neat stack of books and a small wooden step stool against the shelves.',
 'wide matte oak floorboards running across the picture, mid warm brown and softly worn', 'floorboards in soft shade'],
['06-library-reading-room', LI, 'the Hush Library reading room in the evening',
 'two tall arched windows showing deep blue twilight, bookshelves between them with an upper gallery railing, a brass chandelier glowing warmly near the top.',
 'dark wood ceiling', 'long wooden reading tables with green glass banker lamps and chairs against the back wall, and a big potted fern.',
 'wide matte oak floorboards running across the picture, mid warm brown', 'floorboards in soft shade'],
['07-moon-club', LI, 'the Moon Club, a cozy night club',
 'a small low stage at the back with a navy velvet curtain and a large gold crescent moon hanging near the middle between two gold stars, a small mirror ball, the room in deep plum and navy with warm gold accents.',
 'dark ceiling with strings of warm bulbs', 'the low stage\'s front edge, and small round cafe tables with chairs against the walls.',
 'a wide dance floor of matte dusky plum-grey wood, softly lit', 'floor in soft shade'],
['08-moon-club-dome', LI, 'the Moon Club\'s rooftop glass dome at night',
 'a great dome of glass panes on slim pale-blue steel ribs showing a deep blue starry sky with one bright four-point star near the middle, and a brass telescope on a tripod.',
 'dark starry sky through the glass', 'a low curved railing with softly glowing round lanterns along the deck\'s back edge, and a cushioned bench.',
 'a wide rooftop deck of matte blue-grey slate tiles in cool moonlight', 'slate in soft shade'],
['11-terminal-zero', LI, 'Terminal Zero, a small airport concourse at dusk',
 'a wall of floor-to-ceiling glass with slim dark-blue frames showing a runway, a slim control tower and two parked planes under a violet-to-orange sunset sky, and a departures board with soft amber rows.',
 'plain ceiling panels', 'rows of blue airport seats along the glass and a small cafe table.',
 'a wide concourse floor of matte grey-blue terrazzo', 'floor in soft shade'],
['12-gate-zero', LI, 'Gate Zero, an airport boarding gate at dusk',
 'tall windows showing a big airliner\'s nose and wing against a violet and orange sky, a hanging gate sign with a simple painted jet icon, and a flight board with amber rows.',
 'plain ceiling panels', 'the boarding desk with a small lamp, and a row of blue seats along the glass.',
 'a wide gate area floor of matte blue-grey carpet tile', 'carpet in soft shade'],
['18-dinner-table', LI, 'the family dining room at night, cozy and a touch sad',
 'a window with a starry sky and red curtains, a wide open doorway near the middle showing the set dinner table in the next room with a white tablecloth, two candles, plates and a bowl of food, four framed abstract pastel paintings and a string of small warm party lights.',
 'warm dim ceiling', 'a plain wooden baseboard running straight across the back wall, one third of the way down.',
 'a wide floor of matte medium-brown wooden planks in candle and lamp light', 'floorboards in soft shade'],
['02-griffith-park', LA, 'the Griffith Park overlook in Los Angeles at dusk',
 'the Griffith Observatory with its three copper domes on a brushy hill near the middle, the downtown skyline small and hazy on the horizon with windows just lighting up, and a big gnarled oak at one outer edge. The sky runs from violet through rose to warm peach.',
 'deep violet sky', 'a low rustic wooden rail fence along the overlook\'s far edge, dry brush beyond it.',
 'the overlook\'s open ground of dry packed earth, warm tan-pink in the dusk light, with sparse dry grass', 'dry grass tufts'],
['09-car-barn', LA, 'an old Los Angeles streetcar barn, warm and dusty',
 'three vintage red and cream streetcars parked side by side at the back, cast-iron columns, an open timber roof with high windows letting in soft golden light, and hanging work lamps.',
 'dark timber roof beams', 'the streetcars\' wheels at the back of the floor, a tool bench and a few oil drums.',
 'a wide floor of smooth warm-grey poured concrete with faint old stains', 'concrete in soft shade'],
['10-boiler-room', LA, 'the boiler room under the car barn',
 'a huge riveted copper boiler tank with gauges at one side, thick copper pipes with valve wheels across the wall, caged amber lamps, a small iron stair up to a catwalk, and soft wisps of steam, all in warm amber lamplight.',
 'dark smoky ceiling', 'valve stands and pipe ends along the foot of the wall.',
 'a wide floor of smooth warm grey-brown steel plates with faint rivet rows, matte, in even amber light', 'steel in soft shade'],
['13-studio-backlot', LA, 'a Hollywood studio backlot on a bright afternoon',
 'false-front western and city facades at one side, a tall cream stage building at the other with a big hand-painted sign, a wooden water tower near the middle, palm trees, blue sky with soft clouds.',
 'soft blue sky', 'prop crates and a rolled painted backdrop against the facades.',
 'a wide backlot of warm tan-grey packed ground', 'dusty ground in soft shade',
 'The sign on the stage building reads STAGE 7 in bold dark capital letters, with a small painted arrow under it.'],
['14-soundstage', LA, 'inside Stage 7, a vintage Hollywood soundstage',
 'a huge painted backdrop of a golden-hour old-time town street near the middle, framed by dark theatre flats and black drapes, tall studio lamps on stands at both outer edges, and a soft warm haze.',
 'dark rafters and catwalks', 'the lamp stands\' bases at the outer edges.',
 'a wide stage floor of smooth sealed warm tan-grey concrete', 'concrete in soft shade'],
['15-oak-park', LA, 'Oak Park, a hilltop park on a hazy afternoon',
 'two enormous old oaks at the outer edges, their branches meeting across the top and framing blue sky, soft haze and the Los Angeles skyline far in the distance.',
 'leafy oak branches', 'a wooden park bench and a low wooden fence along the far edge of the lawn.',
 'a wide hilltop lawn of dry golden-olive grass with soft dirt patches', 'dry grass'],
['16-inside-the-oak', LA, 'inside the great hollow oak',
 'curving carved walls of honey-brown wood grain rising to a rounded ceiling, many small warm lanterns, a wooden platform with a railing at the back, and a bright opening in the trunk near the middle showing green leaves and golden light.',
 'rounded wooden ceiling', 'moss and tiny mushrooms along the foot of the wall, and the bottom step of a small wooden stair.',
 'a wide floor of smooth, worn honey-brown wooden planks', 'planks in soft shade'],
['17-oak-crown-canopy', LA, 'the oak crown, a deck high in the great oak at sunset',
 'thick mossy branches arching across the top, a rose and violet sunset sky, treetops in the middle distance and a hazy Los Angeles skyline far below.',
 'mossy branches', 'a wooden railing with warm lanterns on its posts along the back of the deck.',
 'a wide deck of warm brown wooden planks', 'planks in soft shade'],
['27-terminal-infinity', P2, 'Terminal Infinity, a grand airport terminal where it is always dusk',
 'tall arched windows with plum frames across the back wall, a sky from deep violet through magenta to warm gold, five small towns on the horizon beyond the glass each under a tiny glowing glass dome, and warm sconces on the pillars.',
 'dark plum ceiling', 'plum wall panels with a gold stripe under the windows.',
 'a wide floor of matte dusty plum carpet', 'carpet in soft shade'],
['28-flight-zero-cabin', P2, 'Flight Zero, inside a passenger airplane cabin',
 'curved beige cabin panelling with four oval windows showing bright blue sky and white clouds, and overhead luggage bins along the top.',
 'beige overhead bins', 'the cabin wall\'s lower panel with a thin blue stripe.',
 'a wide open cabin floor of blue-grey carpet', 'carpet in soft shade'],
['25-subway-tunnel', P2, 'an old Los Angeles subway station',
 'a wall of cream glazed tile with a dark blue band, a rounded tunnel mouth near the middle leading into deep blue-grey shadow, and hanging work lamps with a warm glow.',
 'dark tiled ceiling', 'a sunken track bed with two steel rails along the foot of the tile wall, behind a yellow strip on the platform\'s edge.',
 'a wide station platform of matte grey-blue concrete', 'concrete in soft shade'],
['26-subway-chamber', P2, 'a raw rock chamber deep under the city',
 'rough brown rock walls, a tall slab of glowing amber set into the back wall to one side of the middle, glowing soft gold, and warm dust in the air.',
 'rough rock ceiling', 'old wooden timber supports and a coil of old cable against the rock.',
 'a wide floor of packed brown earth', 'earth in soft shade'],
['19-glass-tower', P2, 'the Glass Tower lobby in golden late afternoon, calm, elegant and a bit cold',
 'a wall of floor-to-ceiling glass with slim dark steel frames showing a pink-gold sky over rose and mauve city buildings far below.',
 'plain pale ceiling', 'a white stone planter with a small tree.',
 'a wide floor of matte blue-grey stone', 'stone in soft shade'],
['20-glass-tower-shelves', P2, 'the Glass Tower shelf archive at dusk, quiet and museum-like',
 'the same wall of glass with slim steel frames showing a violet and rose sky over a distant city with lit windows, faint gold dust in the air.',
 'plain pale ceiling', 'low glass display shelves along the foot of the glass holding softly glowing gold cups, books and trinkets.',
 'a wide floor of matte dusty violet stone', 'stone in soft shade'],
['21-glass-tower-vault', P2, 'the Glass Tower vault',
 'a heavy dark steel ceiling band across the top, the glass wall below it with a golden afternoon city view, deep shadow in the upper corners.',
 'dark steel', 'a square stone plinth near the middle holding a small round dark-iron orb under a pale blue glass case.',
 'a wide bare floor of matte blue-grey stone', 'stone in soft shade'],
['22-glass-tower-pinnacle', P2, 'the Glass Tower pinnacle, flooded with warm gold light',
 'a glass wall showing a sunset of gold, rose and violet over a distant city, and hundreds of fine golden threads hanging straight down from the ceiling in front of the glass, glinting softly and ending above the ground line.',
 'warm gold ceiling', 'the glass wall\'s bronze sill, one third of the way down.',
 'a wide floor of matte warm stone with a soft gold tint', 'stone in soft shade'],
['24-sorting-hall', P2, 'the Dead Letter Office sorting hall at night, quiet and a little lonely',
 'a back wall of dark pigeonholes in four tall rows, many holding cream and pale-blue envelopes, a few with red wax seals, and three hanging lamps with green glass shades casting soft circles on the wall.',
 'dark rafters', 'a slow conveyor belt carrying envelopes along the foot of the wall.',
 'a wide floor of matte grey-blue concrete', 'concrete in soft shade'],
['23a-forever-engine', P2, 'the Forever Engine, a vast hall inside a giant clockwork engine',
 'enormous brass gears of many sizes behind a wall of dim glass, the biggest ones cut off by the top edge, a warm amber glow behind the gears near the middle, deep plum walls and tiny gold motes in the air.',
 'dark brass gear rims', 'the bronze frame along the foot of the glass wall.',
 'a wide floor of matte dusky violet-grey stone with faint square seams', 'stone in soft shade'],
['23b-forever-engine-calm', P2, 'the Forever Engine at peace, after the thaw',
 'enormous brass gears turning slowly behind a wall of dim glass, a warm gentle amber glow, the hall a little brighter and warmer, and near the middle, seen through the glass among the gears, a cozy reading corner with a small brown armchair and a lit reading lamp.',
 'dark brass gear rims', 'the bronze frame along the foot of the glass wall.',
 'a wide floor of matte warm violet-grey stone with faint square seams', 'stone in soft shade'],
];
const entries = BG.map(([file, group, title, back, top, base, ground, fringe, words]) => ({
  id: 'bghd-' + file, tab: 'Battle', group, ar: Z.picture.ar, res: Z.picture.res, refs: [],
  title: file.split('-')[0] + ' ' + file.replace(/^[^-]+-/, '').split('-').map(w => w[0].toUpperCase() + w.slice(1)).join(' ') + ': battle background, HD (replaces bgs/' + file + '.webp)',
  prompt: SHARED({ title, back, top, base, ground, fringe, words }),
  bake: { script: 'bake_battle_bg.py', args: [file], src: 'tools/sprite-bake/src/bghd-' + file + '.png' }
}));
module.exports = { entries, BG, SHARED };
