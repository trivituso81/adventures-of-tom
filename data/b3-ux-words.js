'use strict';
// data/b3-ux-words.js: the words the Battle 3 screen adds to the rules' own text (build battleux1).
// Four small tables and nothing else (b3look removed B3_REACH: the tray names who a move reaches). A word is edited here and nowhere else; engine/b3-deck.js only fills the {placeholders}.
//   B3_KIND      what kind of move it is, said after its flavor ("Racket basic"): the slot of a Skill (basic, s1 to s4, cap), or revive.
//   B3_SIZE      how big the hit is, keyed by the move's `power`; `hits` is the line for a move that hits more than once ({n} hits).
//   B3_RUCKUS    the two Combos (Tag Team, Super Tag Team): the one `short` line and the full description. {a} is who is up, {p} their partner
//                (the row already says who with: B3_FORECAST.withP).
//   B3_FORECAST  what the tray says will happen, one line per thing the preview (engine/b3-preview.js) can report.
//                {n} {left} {max} {name} {who} {flavor} are filled in by engine/b3-deck.js.
// c-b3port2: the list of moves (engine/b3-book.js b3RenderList) says Weak! on a Pet Peeve row and has no Use bar, so the Use words are gone.
// b3look (claude/b3look-plan.md) put these in the menu's words: Combos, Primary, Secondary, sentence case, nothing said twice.
// battleux2 wrote the one-line `short` of every family move into data/b3-kit-*.js (checked by node tools/b3-sim.js check) and edited these words.
const B3_KIND={basic:'basic',s1:'skill',s2:'skill',s3:'skill',s4:'skill',cap:'capstone',revive:'revive'};
const B3_SIZE={light:'Light hit',standard:'Hit',heavy:'Heavy hit',capstone:'Huge hit',hits:'{n} hits'};
const B3_FORECAST={
  peeveTag:'Pet Peeve',
  recTag:'Try this',
  windingUp:'Winding up:',
  floorGoes:'{name} goes here',
  resist:'Resists {flavor}',
  dmg:'About {n} damage',
  ko:'Knocks it out',
  pips:'Composure down {n}, {left} left',
  brk:'BREAK!',
  det:'Sets off {name}',
  cancels:'Cancels {name}',
  heal:'+{n} HP',
  fullHp:'Already at full HP',
  shield:'+{n} shield',
  revive:'Back on their feet',
  noTarget:'No aim needed',
  aimHint:'Tap a monster to aim at it.',
  aimAlly:'Tap a family member to change.',
  noAim:'This move can’t aim here',
  noPeeves:'No Pet Peeves',
  peeves:'Pet Peeves',
  backRow:'Back row',
  back:'Back',
  marked:'Marked',
  nextTarget:'Next target',
  ko0:'KO',
  knockedOut:'Knocked out',
  nothingOn:'Nothing on {name} right now.',
  freeFrom:'Free from {who}.',
  family:'The family',
  fullList:'All details',
  close:'Close',
  cont:'Continue',
  endWin:'You win!',
  koStamp:'Knocked out!',
  tagIn:'{n} tag in!',
  tagIn1:'{n} tags in!',
  sameFour:'Same four!',
  repickTitle:'Pick your four',
  repickSub:'Phase {n} of 3. Tap one of your four to take them out, then tap who comes in.',
  repickNew:'Anyone new arrives at full HP with {pep} Pep.',
  repickMore:'Pick {n} more',
  repickIn:'In now',
  repickBench:'Bench',
  repickFresh:'Fresh',
  fullHp2:'Full HP',
  endEnd:'The fight ends here',
  pipsWord:'Composure',
  rowWord:'Row',
  frontRow:'Front',
  none:'None',
  pepWord:'Pep',
  combos:'Double Team',   // doubleteam1: the gauge's name (it was Combos)
  turns:'Turns',
  round:'Round',
  withP:'With {p}',
  skinWith:'{name} with {p}',
  details:'Details',
  exit:'Exit',
  winNow:'Win now',
  group:{ruckus:'Double Team',main:'Primary',pocket:'Secondary',any:'Anyone'},
  free:'Free',
  badge:{basic:'Basic',combo:'Double Team',any:'Anyone',free:'Free'},   // the badges on the list's wooden spine (card c-b3port2)
  weak:'Weak!',
  keysHint:'Up and down: move. Left and right: aim. Enter: use.',
  moreBelow:'More below',
  turnOf:'{n}’s turn!',   // the list's title on a wide screen (Tom 12-01)
  crest:{1:'Main',2:'Minor'},   // the medallion on the Main and the Minor (Pocket) Vibe crest (Tom 12-01: "the 1 ... MAIN, the 2 ... MINOR")
  pen:{main:'MAIN',minor:'MINOR'},penTip:{main:'Show the Main Vibe’s moves',minor:'Show the Minor moves'},   // v12ledger: the pennant on the list's left edge (spec 2.7): from chapter 7 it switches the same frame between the MAIN and the MINOR rows
  locked:'Unlocked at Level {n}',   // the dotted space of a Skill its Vibe's Rank has not unlocked yet (Tom 12-01, his words)
  use:'Use',
  ovName:'Overpep',ovCost:'+{n} Pep',ovOn:'Overpep is on for this move',ovHint:'Tap to add 2 Pep for a bigger move',   // v12overpep: the pill above Use (spec 2.7)
  // battlecmd1 (Tom 12-02, the command menu and the Items list; claude/battlecmd-plan.md)
  cmd:{moves:'Moves',combo:'Double Team',items:'Items',guard:'Guard',run:'Escape'},   // radialitems1 (Tom 12-05 19:53: "make sure the menu name is changed to Double Team"): the first menu's Combo ribbon is Double Team
  back:'Back',
  cmdNoCombo:'Needs {n}%',   // the Double Team ribbon's reason pill
  cmdNoPartner:'Monster is next',   // combogauge1: charged, but a Double Team needs a family member next on the turn bar
  bagEmpty:'Bag is empty',
  canRunBoss:'Can’t run from a boss',
  canRunNo:'Can’t run from this fight',
  runTitle:'Run away?',
  runLine:'You won’t earn XP or Vibe Points.',
  runKeep:'Keep Fighting',
  runGo:'Escape',
  gotAway:'Got away!',
  guardName:'Guard',
  itCat:{heal:'Heal',revive:'Revive',boost:'Boost',throw:'Throw'},
  itEveryone:'Everyone',
  itUseAll:'Use on everyone',
  itFull:'{n} is at full HP',
  itDog:'{n} won’t eat it',
  itPepFull:'{n} has full Pep',
  itAllFull:'Everyone is at full HP',
  itNoKo:'Nobody is knocked out',
  itAllPep:'Everyone has full Pep',
  itLeft:'x{n}'
};
const B3_RUCKUS={
  double:{short:'Both Basics on one monster, extra strong.',desc:'{a} and {p}, who is next on the turn bar, both use their Basic on one monster at +50% power. No Pep, and {p} still gets their own turn.'},
  full:{short:'Both use their best Skill, free.',desc:'{a} and {p}, who is next on the turn bar, both fire their best Primary Vibe Skill free, as one action. It can knock up to 4 Composure pips off. {p} still gets their own turn.'}
};
