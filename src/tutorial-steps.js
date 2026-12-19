// The Guide's chapters and steps: plain data, so it can be carried over to the Godot version as is.
//
// chapters: in the order a new player meets them. A chapter starts the first time its `screen` is on screen
//   (and `also`, if given), once every chapter named in `after` has run. It ends when its screen goes away.
// steps:
//   target   what to highlight: an anchor name (see anchors) or a CSS selector; none = a centred note
//   title    the note's heading (defaults to the chapter's)
//   text     the note, one or two short sentences
//   advance  'next' (default): the Next button; 'tap': tapping the highlighted thing also moves on
//   doText   a line under the note saying what to do (the highlight pulses)
//   until    an anchor: the step moves on by itself once it shows (it is present, whether or not it can be seen)
//   when     an anchor: the step is shown only if it is on screen (otherwise passed over)
// anchors: a name for each thing the Guide points at, with the selectors that find it, first match wins.
//   The data-tut names are the stable hooks; the other selectors are fallbacks for the current screens.
window.TUTORIAL_STEPS = {
  version: 1,
  anchors: {
    title:        ['[data-tut="title"]', '#screenTitle'],
    newRun:       ['[data-tut="new-run"]', '#btnNewRun'],
    settings:     ['[data-tut="settings"]', '#btnSettings'],

    draft:        ['[data-tut="draft"]', 'body[data-tut-screen="draft"] #screenRun'],
    draftCards:   ['[data-tut="draft-cards"]', '#runBody .offer'],
    draftReroll:  ['[data-tut="draft-reroll"]', '#btnRerollB'],
    draftTake:    ['[data-tut="draft-take"]', '#runBody .offer .take'],

    map:          ['[data-tut="map"]', '#screenMap'],
    hud:          ['[data-tut="run-hud"]', '#runHud .in'],
    lives:        ['[data-tut="lives"]', '#hudLives'],
    crowns:       ['[data-tut="crowns"]', '#hudCrowns'],
    pool:         ['[data-tut="pool"]', '#hudPool'],
    reachNode:    ['[data-tut="reach-node"]', '#mapField .node.reach', '#s3Map.on'],
    bossNode:     ['[data-tut="boss-node"]', '#mapField .node.boss', '#s3Map.on'],
    scout:        ['[data-tut="scout"]', '#mapSheet .box'],
    travel:       ['[data-tut="travel"]', '#btnTravel'],

    loadout:      ['[data-tut="loadout"]', '#screenLoadout'],
    loadScout:    ['[data-tut="load-scout"]', '#scout'],
    loadCards:    ['[data-tut="load-cards"]', '#cards .card'],
    warTable:     ['[data-tut="war-table"]', '#s3War.on'],
    loadFilters:  ['[data-tut="load-filters"]', '#filters'],
    loadStart:    ['[data-tut="load-start"]', '#btnStart'],

    build:        ['[data-tut="build"]', '#screenBattle #build'],
    gold:         ['[data-tut="gold"]', '#eco > .panel'],
    buildMenu:    ['[data-tut="build-menu"]', '#menu'],
    buildCard:    ['[data-tut="build-card"]', '#menu .bc'],
    // in 3D the flat grid is kept off screen and the stone board is tapped instead, so the board comes first
    grid:         ['[data-tut="grid"]', '#s3Board.on', '#grid'],
    tileReady:    ['#grid .cell.ok'],
    placed:       ['#grid .cell[aria-label*=", level "]'],
    mine:         ['[data-tut="mine"]', '#btnMine'],
    tower:        ['[data-tut="tower"]', '#btnTower'],
    bonuses:      ['[data-tut="bonuses"]', '#bonus'],
    startRound:   ['[data-tut="start-round"]', '#btnRound'],

    combat:       ['[data-tut="combat"]', '#combatBar'],
    lane:         ['[data-tut="lane"]', '#laneWrap'],
    towers:       ['[data-tut="towers"]', '#hud'],
    roundTimer:   ['[data-tut="round-timer"]', '#combatBar .bar'],
    speed:        ['[data-tut="speed"]', '#btnFast'],
    unitInfo:     ['[data-tut="unit-info"]', '#unitInfo'],

    report:       ['[data-tut="report"]', '#screenReport'],
    reportDamage: ['[data-tut="report-damage"]', '#report table'],

    reward:       ['[data-tut="reward"]', 'body[data-tut-screen="reward"] #screenRun'],
    rewardCards:  ['[data-tut="reward-cards"]', '#runBody .offer'],
    rewardUps:    ['[data-tut="reward-upgrades"]', '#runBody .ups'],
    rewardSkip:   ['[data-tut="reward-skip"]', '#btnSkip'],

    shop:         ['[data-tut="shop"]', 'body[data-tut-screen="shop"] #screenRun'],
    shopDeal:     ['[data-tut="shop-deal"]', '#runBody .stat.goldt'],
    shopSell:     ['[data-tut="shop-sell"]', '#runBody [data-sell]'],
    shopLeave:    ['[data-tut="shop-leave"]', '#btnLeaveNode'],

    event:        ['[data-tut="event"]', 'body[data-tut-screen="event"] #screenRun'],
    upgradeNode:  ['[data-tut="upgrade-node"]', 'body[data-tut-screen="upgrade"] #screenRun'],
  },
  chapters: [
    {
      id: 'welcome', title: 'Welcome', screen: 'newRun', doneLabel: 'Let\'s go',
      steps: [
        { title: 'Welcome to Tug of War', text: 'Place buildings on your base. Each round they send units up the lane to fight. Break the enemy tower before it breaks yours.' },
        { title: 'This guide', text: 'The first time you reach each screen, I\'ll point out what matters there. Skip it whenever you like; you can replay it from Settings.', target: 'settings' },
        { title: 'Start a run', target: 'newRun', advance: 'tap', doText: 'Tap New run.', text: 'A run is a climb through battles, markets and events to one boss. You get 3 lives.' },
      ],
    },
    {
      id: 'draft', title: 'Starting draft', screen: 'draft',
      steps: [
        { target: 'draftCards', text: 'These are buildings for your pool. You keep 4. Tap one to see its stats; the icons show its faction, element and type, and tapping an icon says what it means.' },
        { target: 'draftReroll', when: 'draftReroll', title: 'Free reroll', text: 'Don\'t like the offer? Your first reroll is free, once per run. It redraws the cards you haven\'t taken.' },
        { target: 'draftTake', advance: 'tap', doText: 'Take a building.', text: 'Mixing factions and elements matters later: bonuses count different buildings of the same tag.' },
      ],
    },
    {
      id: 'map', title: 'The run map', screen: 'map', after: ['draft'],
      steps: [
        { target: 'lives', title: 'Lives', text: 'Lose a battle and you lose a life. The run ends with no lives left, or if the boss beats you.' },
        { target: 'crowns', title: 'Crowns', text: 'Crowns are your run money. Spend them at markets and on rerolls.' },
        { target: 'pool', title: 'Your pool', text: 'Every building you own. Before each battle you choose up to 6 of them to bring.' },
        { target: 'bossNode', title: 'The boss', text: 'The whole map is visible from the start. The boss waits at the top.' },
        { target: 'reachNode', until: 'scout', doText: 'Tap a glowing camp to scout it.', title: 'Where to go', text: 'Glowing camps are where you can go next: battles, elites, markets, events and upgrades.' },
        { target: 'scout', title: 'Scouting', text: 'Battles show the enemy\'s factions, elements and tower life. Its buildings stay hidden.' },
        { target: 'travel', advance: 'tap', doText: 'Tap Travel here.', text: 'Pick your path. Elites are tougher fights that pay a relic.' },
      ],
    },
    {
      id: 'loadout', title: 'Loadout', screen: 'loadout',
      steps: [
        { target: 'loadScout', text: 'This is who you\'re about to fight. Bring buildings that answer it.' },
        { target: 'loadCards', text: 'Tap + Add to bring a building, up to 6, or tap its picture for its stats. Your base starts empty each battle; only your pool carries over.' },
        { target: 'warTable', when: 'warTable', title: 'War table', text: 'Your picks stand here as models. Tap one to take it back out.' },
        { title: 'Bonuses', text: '2, 4 or 6 different buildings of one faction or element switch on a bonus. Partners: a touching building of the same element from another faction.' },
        { target: 'loadStart', advance: 'tap', doText: 'Tap Start battle when you\'re ready.', text: 'The battle opens with a build phase, so you\'ll place these first.' },
      ],
    },
    {
      id: 'build', title: 'Build phase', screen: 'build',
      steps: [
        { target: 'towers', title: 'Two towers', text: 'Your tower\'s life is on the left, the enemy\'s on the right. Bring theirs to 0 to win.' },
        { target: 'gold', title: 'Gold', text: 'Gold is for this battle only. You earn more every round, and income grows each round.' },
        { target: 'buildMenu', title: 'Build', text: 'Your loadout. Tap a building to pick it for placing. Each extra copy costs more.' },
        { target: 'grid', until: 'placed', doText: 'Tap a glowing tile.', title: 'Your base', text: 'Place it on a glowing tile of your base. More tiles open each round.' },
        { target: 'grid', title: 'Upgrades', text: 'Tap a placed building to upgrade or sell it. Each level makes its units stronger. At level 4 you pick one of its two paths for this battle.' },
        { target: 'mine', title: 'Gold mine', text: 'The mine raises your income every round. It pays back slowly, so it suits a long fight.' },
        { target: 'tower', title: 'Tower upgrades', text: 'Adds max life and tower damage. It doesn\'t heal, so it\'s best bought early.' },
        { target: 'bonuses', title: 'Your bonuses', text: 'Bonuses you\'ve switched on show here, with how many more buildings the next step needs.' },
        { target: 'startRound', advance: 'tap', doText: 'Tap Start round.', title: 'Fight', text: 'Building is untimed. Start the round when you\'re ready.' },
      ],
    },
    {
      id: 'combat', title: 'Combat', screen: 'combat',
      steps: [
        { target: 'lane', title: 'The lane', text: 'Your tower is at the bottom, the enemy\'s at the top. Units march and fight on their own; you can\'t steer them.' },
        { target: 'lane', title: 'Look closer', text: 'Tap any unit to see its stats and its kills.' },
        { target: 'roundTimer', title: 'Round timer', text: 'A round lasts 20 seconds, then you build again. From round 8, overtime makes both armies hit harder each round.' },
        { target: 'speed', title: 'Speed', text: 'Speed the fight up here.' },
      ],
    },
    {
      id: 'report', title: 'Battle report', screen: 'report',
      steps: [
        { target: 'reportDamage', text: 'The report shows which buildings did the damage, what hit you, and the enemy\'s base. Use it to choose your next reward.' },
      ],
    },
    {
      id: 'reward', title: 'Rewards', screen: 'reward',
      steps: [
        { target: 'rewardCards', text: 'Take one reward: a new building for your pool...' },
        { target: 'rewardUps', when: 'rewardUps', text: '...or a head start for one you own: it arrives a level higher in every battle for the rest of the run.' },
        { target: 'rewardSkip', when: 'rewardSkip', text: 'Nothing you want? Skip it for crowns.' },
      ],
    },
    {
      id: 'shop', title: 'Market', screen: 'shop',
      steps: [
        { text: 'Markets sell buildings, relics and tower upgrades for crowns. Relics are only found here and from elites.' },
        { target: 'shopDeal', when: 'shopDeal', title: 'First market deals', text: 'Your first market has cheap deals. You can buy all of them if you can afford it.' },
        { target: 'shopSell', when: 'shopSell', title: 'Selling', text: 'Selling here is the only way to remove a building from your pool. Tap twice to sell.' },
        { target: 'shopLeave', text: 'Leave when you\'re done to head back to the map.' },
      ],
    },
    {
      id: 'event', title: 'Event', screen: 'event',
      steps: [ { text: 'Something happens on the road. Events can change a building\'s faction or element, or give it a head start.' } ],
    },
    {
      id: 'upgradeNode', title: 'Upgrade', screen: 'upgradeNode',
      steps: [ { text: 'One free head start: pick a building in your pool. It arrives a level higher in every battle for the rest of the run.' } ],
    },
  ],
};
