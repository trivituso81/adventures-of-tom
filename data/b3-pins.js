'use strict';
// data/b3-pins.js — the Family Scrapbook's 20 Pins (spec v12.1 section 3, Stage D, build v12pins). Loads after data/b3-status.js, before engine/b3-core.js.
// A signature item is a piece of gear (data/party.js, engine/la.js, and the 7 new rows below) that also carries a passive. The item keeps its live stats, perk and slot.
// From chapter 7 (the Pocket's gate) the passive works while the item is worn. Win BATTLES_TO_PIN battles in a row of fights with it worn and the Pin is drawn into the
// Family Scrapbook for good: one person per Pin may wear it in their Pin slot, and the passive then works without the item. A passive never counts twice on one person.
// The spec's rows are printed here word for word in `text`; the numbers in the rows' rules are the same numbers. Row ids: `item` is the live item id and the Pin's id too.
// A row is a Quirk-shaped listener row (engine/b3-hooks.js: `on` and its fields, or `listen:[...]`), `mods` (engine/b3-core.js b3Mods), or a one-off rule (`custom`, `n`).
// `ch` is the chapter the item is found in; `found` says where, in the words the Scrapbook shows.
const B3_PIN_WINS=4;
const B3_PINS={
  lilyhat:{no:1,item:'lilyhat',name:'Lily Pad Hat',ch:1,found:'the Bog Toad',text:'A heal on one ally or on the party also makes the lowest-HP ally Stuffed for 1 turn.',
    on:'healed',carrier:'source',tgtOther:true,limit:'action',effects:[{op:'status',id:'stuffed',n:1,to:'lowestAlly'}]},
  hoodie:{no:2,item:'hoodie',name:'Pond Hoodie',ch:1,found:'the Pond Grump',text:'Starts every battle 15 ticks further ahead on the turn bar.',
    mods:[{stat:'startAhead',kind:'pin',v:15}]},
  bandana:{no:3,item:'bandana',name:'Dusty Bandana',ch:2,found:'the coyote',text:'The first enemy wind-up of each battle has 15% less Attack for 2 turns.',
    on:'foeTelegraph',limit:'battle',effects:[{op:'status',id:'pin_bandana',to:'attacker'}]},
  hubcap:{no:4,item:'hubcap',name:'Lucky Hubcap',ch:2,found:'Gridlock',text:'Stepping in for an ally, or soaking a hit whole with a shield, adds 5% to the Ruckus gauge.',
    listen:[{on:'intercept',carrier:'target',effects:[{op:'ruckus',n:5}]},{on:'afterHit',carrier:'target',from:'foe',soakWhole:true,effects:[{op:'ruckus',n:5}]}]},
  luckybobber:{no:5,item:'luckybobber',name:'Lucky Bobber',ch:3,found:'the Bobber',text:'Pulling or pushing a monster also splashes it with Drench for 15% of a standard hit.',
    on:'barMoved',carrier:'source',tgtFoe:true,effects:[{op:'splash',of:'standard',share:.15,flavor:'drench',to:'target'}]},
  slate:{no:6,item:'slate',name:'Chalk Slate',ch:4,found:'the Clapper Snapper',text:'Skills used in the first round cost 1 Pep less (never below 1).',
    mods:[{stat:'cost',kind:'pin',v:-1,when:{roundAtMost:1}}]},
  hallpass:{no:7,item:'hallpass',name:'Hall Pass',ch:5,found:'the Tardy Bell',text:'Changing rows or being pulled on the turn bar gives a shield of 10% of Max HP, once a round.',
    listen:[{on:'rowMoved',carrier:'target',limit:'round',limitKey:'pin_hallpass',effects:[{op:'shield',pct:.1,to:'self'}]},
      {on:'barMoved',carrier:'target',pulled:true,limit:'round',limitKey:'pin_hallpass',effects:[{op:'shield',pct:.1,to:'self'}]}]},
  pinkspoon:{no:8,item:'pinkspoon',name:'Tasting Spoon',ch:'bonus',found:'Brain Freeze',text:'The last hit of a multi-hit skill has 15% more Crit Rate.',
    mods:[{stat:'crit',kind:'pin',v:.15,when:{lastHit:true}}]},
  binoculars:{no:9,item:'binoculars',name:'Tiny Binoculars',ch:6,found:'the Twig Spy',text:'Stripping, inverting or stealing a monster’s buff refunds 1 Pep, once a round.',
    on:'buffStripped',carrier:'source',tgtFoe:true,limit:'round',effects:[{op:'pep',n:1,to:'self'}]},
  readglasses:{no:10,item:'readglasses',name:'Reading Glasses',ch:7,found:'the Know-It-All',text:'A Mix adds 4% more to the Ruckus gauge (9% in all).',
    on:'mix',inMix:true,effects:[{op:'ruckus',n:4}]},
  draftstopper:{no:11,item:'draftstopper',name:'Draft Stopper',ch:8,found:'the Draft',text:'Setting off a Detonation heals the attacker 10% of Max HP.',
    on:'detonation',carrier:'source',effects:[{op:'heal',pct:.1,to:'self'}]},
  corsage:{no:12,item:'corsage',name:'Wallflower Corsage',ch:9,found:'the Wallflower',text:'Crits on a Dazzled monster do 20% more damage.',
    mods:[{stat:'critDmg',kind:'pin',v:.2,when:{tgtHas:'dazzled'}}]},
  prioritytag:{no:13,item:'prioritytag',name:'Priority Tag',ch:10,found:'the Long Line',text:'Cannot be given Fatigue or lose Pep to a monster in rounds 1 and 2.',
    custom:'priorityTag',n:{rounds:2}},
  eyemask:{no:14,item:'eyemask',name:'Lounge Eye Mask',ch:10,found:'the Armrest Hog',text:'Ending a turn with 6 or more Pep heals the lowest-HP ally 8% of Max HP.',
    on:'turnEnd',carrier:'source',pepAtLeast:6,effects:[{op:'heal',pct:.08,to:'lowestAlly'}]},
  rosebud:{no:15,item:'rosebud',name:'Pressed Rosebud',ch:12,found:'Gridlock Prime',text:'Cleansing or reviving an ally gives both 20% more Defense for 2 turns.',
    listen:[{on:'cleansed',carrier:'source',tgtAlly:true,effects:[{op:'status',id:'pin_rosebud',to:'self'},{op:'status',id:'pin_rosebud',to:'target'}]},
      {on:'revive',carrier:'source',tgtAlly:true,effects:[{op:'status',id:'pin_rosebud',to:'self'},{op:'status',id:'pin_rosebud',to:'target'}]}]},
  brassloupe:{no:16,item:'brassloupe',name:'Pocket Loupe',ch:13,found:'the Dual-Coast Drill Worm',text:'A Pet Peeve hit does 15% more (1.65x in all).',
    mods:[{stat:'peeveAdd',kind:'pin',v:.15}]},
  goldshard:{no:17,item:'goldshard',name:'Gold Armor Shard',ch:14,found:'Warden Boppy',text:'Above 70% HP, pushes on this person are halved.',
    custom:'goldShard',n:{above:.7,share:.5}},
  teacup:{no:18,item:'teacup',name:'Porcelain Teacup',ch:15,found:'HUSH-9',text:'Two-flavor skills do 15% more damage.',
    mods:[{stat:'out',kind:'pin',v:.15,when:{twoFlavor:true}}]},
  lightmeter:{no:19,item:'lightmeter',name:'Brass Light Meter',ch:17,found:'the Archivist’s Twin Lenses',text:'Overpep adds no Recovery (100, not 110).',
    mods:[{stat:'overRec',kind:'pin',v:-10}]},
  deadletterstamp:{no:20,item:'deadletterstamp',name:'Dead-Letter Stamp',ch:19,found:'the Oblivion Censor',text:'Once a battle, causing a Break refunds 2 Pep.',
    on:'break',carrier:'source',limit:'battle',effects:[{op:'pep',n:2,to:'self'}]}
};
// Every row gets its id (the listener key). `no` is its place in the spec's table (the Scrapbook's order); `n` is the number a one-off rule reads, as on a Quirk row.
const B3_PIN_ORDER=Object.keys(B3_PINS).sort((a,b)=>B3_PINS[a].no-B3_PINS[b].no);
for(const k of B3_PIN_ORDER) { const P=B3_PINS[k]; P.id='pin_'+k; }
// The seven items the spec makes new (rows 08 and 15 to 20). Working names (Tom may rename them); the spec names no slot, so each is a Charm (my call, recorded in
// docs/handoff/v12pins.md). No stats and no perk: the Pin passive is all they do. Each is a certain drop of one monster of its chapter (data/*-monsters.js).
const B3_PIN_NEW={
  pinkspoon:{sell:18,name:'Tasting Spoon',icon:'\u{1F944}',slot:'Charm',color:'#f08fb0',desc:'The Sprinkle Gremlin swore it was just a taste. The spoon has seen things.'},
  rosebud:{sell:16,name:'Pressed Rosebud',icon:'\u{1F339}',slot:'Charm',color:'#c8566b',desc:'Pressed flat in a very long traffic jam. Still smells like somebody meant to say something.'},
  brassloupe:{sell:20,name:'Pocket Loupe',icon:'\u{1F50E}',slot:'Charm',color:'#b8923a',desc:'Fell out of the Drill Worm’s chip. Makes small complaints look gigantic.'},
  goldshard:{sell:22,name:'Gold Armor Shard',icon:'\u{1F6E1}\u{FE0F}',slot:'Charm',color:'#d4a82a',desc:'All that’s left of a very stubborn yard gate. Boppy says it never did anything wrong.'},
  teacup:{sell:20,name:'Porcelain Teacup',icon:'\u{1F375}',slot:'Charm',color:'#e8dfe4',desc:'Not one chip. The house got very quiet so it could stay that way.'},
  lightmeter:{sell:22,name:'Brass Light Meter',icon:'\u{1F4A1}',slot:'Charm',color:'#c9a24a',desc:'The Archivist measured everything with it. It says the room is fine. The room is fine.'},
  deadletterstamp:{sell:18,name:'Dead-Letter Stamp',icon:'\u{1F4EE}',slot:'Charm',color:'#8a5a44',desc:'It stamped RETURN TO SENDER on a lot of letters. This one says DELIVERED. It’s still wet.'}
};
// The two statuses the Pins add. Both are 2-turn statuses of a Pin's own, like any other row in data/b3-status.js.
Object.assign(B3_STATUS,{
  pin_bandana:{id:'pin_bandana',name:'Bandana Haze',kind:'debuff',group:null,dur:{n:2,unit:'turn'},mods:[{stat:'atk',kind:'pin_bandana',v:-.15}],flags:[],
    short:'DUSTY',color:'#c9463d',weight:3,desc:'A dusty bandana puffs sage in its face: 15% less Attack. 2 turns.'},
  pin_rosebud:{id:'pin_rosebud',name:'Rosebud',kind:'buff',group:null,dur:{n:2,unit:'turn'},mods:[{stat:'def',kind:'pin_rosebud',v:.2}],flags:[],
    short:'ROSEBUD',color:'#f08fb0',weight:3,desc:'A pressed rosebud wishes you well: 20% more Defense. 2 turns.'}
});
// The game's item table (data/party.js, engine/la.js) takes the seven new rows and marks all 20 items unsellable (`sig`: shop.js sells nothing with a sell value of 0, data/party.js sellValue).
// Their banner's IN BATTLE line says what the Pin does (data/item-defs.js ITEM_BATTLE). The simulator has no item table and skips this.
// The row's words as the middle of a sentence ("from chapter 7, ..."): first letter lowered; the one row that starts "Cannot" (Priority Tag) reads "the wearer can\u2019t" (the banner's contraction rule).
const b3PinSay=t=>/^Cannot\b/.test(t)?'the wearer can\u2019t'+t.slice(6):t.charAt(0).toLowerCase()+t.slice(1);
if(typeof items!=='undefined') {
  for(const k in B3_PIN_NEW) if(!items[k]) items[k]=Object.assign({sig:true},B3_PIN_NEW[k]);
  for(const k of B3_PIN_ORDER) { const it=items[k]; if(!it) continue; it.sig=true;
    if(typeof ITEM_BATTLE!=='undefined') ITEM_BATTLE[k]='Wear it: from chapter 7, '+b3PinSay(B3_PINS[k].text)+' Win '+B3_PIN_WINS+' fights with it on and it becomes a Pin in the Family Scrapbook.'; }
}
