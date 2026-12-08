// Map Room picker groups: every playable map id sits in one category and one subcategory. A map the table does not
// know (a new room added to the game) falls into its region, then "Other", so the picker never loses a map.
const G = (cat, sub, ids) => ids.map((id) => [id, cat, sub]);

const LI = 'Long Island';
const LA = 'Los Angeles';
const BEYOND = 'Beyond the towns (Part 2)';

const TABLE = [
  ...G(LI, 'Outdoor areas', ['town', 'row', 'hollow', 'pier', 'reeds', 'sundial', 'schoolyard']),
  ...G(LI, 'Homes', ['grands', 'amyhouse', 'elliehouse']),
  ...G(LI, 'Shops and cafes', ['bakery', 'tea', 'shop', 'post', 'greenhouse', 'taxi']),
  ...G(LI, 'School', ['school', 'cafetorium']),
  ...G(LI, 'Libraries', ['library', 'stacks', 'readroom']),
  ...G(LI, 'Moon Club and Dome', ['moonclub', 'observatory', 'dome']),
  ...G(LI, 'Terminal Zero', ['terminal', 'gatezero']),
  ...G(LA, 'Outdoor areas', ['blvd', 'jpark', 'griffith', 'oakpark']),
  ...G(LA, 'Studio lot', ['studio', 'backlot', 'stage7', 'stageset', 'wardrobe']),
  ...G(LA, 'The Old Oak', ['oak', 'crown']),
  ...G(LA, 'Division Nine', ['carbarn', 'boiler']),
  ...G(LA, 'Food, shops and cabs', ['coffee', 'ramen', 'juicebar', 'nickels', 'creole', 'pupuseria', 'cinema', 'boards', 'lacab']),
  ...G(LA, 'Homes and towers', ['tomhouse', 'tomsuite', 'casa', 'loftlobby', 'lofts', 'tower', 'jordansam', 'dakota']),
  ...G(BEYOND, 'Airport and Concourse', ['flightzero', 'gate00', 'concourse']),
  ...G(BEYOND, 'Sub-Rail', ['subdepot', 'subtunnel', 'subchamber']),
  ...G(BEYOND, 'The Glass Tower', ['towerlobby', 'towerstairs', 'towershelves', 'towervault', 'towerpinnacle', 'deadletter']),
  ...G(BEYOND, 'Memory rooms', ['memgrace', 'memrose', 'memamy', 'memtnb']),
  ...G(BEYOND, 'The Core', ['stillcore', 'foreverheart']),
];

const BY_ID = Object.fromEntries(TABLE.map(([id, cat, sub]) => [id, [cat, sub]]));
const CAT_ORDER = [LI, LA, BEYOND, 'Other'];

export function mapGroupOf(m) {
  const g = BY_ID[m.id];
  if (g) return g;
  if (m.region === LI || m.region === LA) return [m.region, 'Other rooms'];
  return ['Other', 'Other rooms'];
}

// [{ cat, count, subs: [{ sub, maps: [map] }] }] in the order of TABLE (the story's order), unknown maps last.
export function groupMaps(maps) {
  const cats = [];
  const subOrder = [];
  for (const [, cat, sub] of TABLE) if (!subOrder.includes(cat + '|' + sub)) subOrder.push(cat + '|' + sub);
  const rank = (m) => {
    const i = TABLE.findIndex(([id]) => id === m.id);
    return i < 0 ? 1e6 : i;
  };
  for (const m of [...maps].sort((a, b) => rank(a) - rank(b))) {
    const [cat, sub] = mapGroupOf(m);
    let c = cats.find((x) => x.cat === cat);
    if (!c) cats.push((c = { cat, count: 0, subs: [] }));
    let s = c.subs.find((x) => x.sub === sub);
    if (!s) c.subs.push((s = { sub, maps: [] }));
    s.maps.push(m);
    c.count++;
  }
  cats.sort((a, b) => CAT_ORDER.indexOf(a.cat) - CAT_ORDER.indexOf(b.cat));
  return cats;
}

export function mapMatches(m, q) {
  const t = q.trim().toLowerCase();
  if (!t) return true;
  const [cat, sub] = mapGroupOf(m);
  return [m.id, m.name, cat, sub].some((x) => String(x).toLowerCase().includes(t));
}
