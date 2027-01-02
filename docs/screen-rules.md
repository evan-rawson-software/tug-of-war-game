# Screen rules (2026-12-22)

One page of rules for every screen, taken from Evan's notes of 2026-12-21 (his items 1 to 7) and what he has said since. His words are beside
each rule. When you touch any screen, check it against this list. A rule that would change how the game plays is not a
screen fix: ask him.

| # | Rule | Evan's words |
|---|---|---|
| 1 | **Cut text that isn't needed.** If a line can go and the player can still play, it goes. | "try to reduce the amount of redundant or unnecessary text being shown to players when updating text in the game" |
| 2 | **Never say what an icon, a place or a title already shows.** No "crowns" beside the crown, no "at camp" at camp, no floor numbers. | "the icon is there already so it is redundant"; "the player knows they are at camp"; "that is clear from the icon" |
| 3 | **No instructions for the obvious.** No "pick a building", "choose a camp" or "tap to". The Guide teaches a new player once. | "this text is completely unnecessary" |
| 4 | **No walls of text.** Name, picture, a short line. The rest is on hover or click. | "way too much information presented in a wall of text that will make players balk" |
| 5 | **Rules live on the thing they belong to.** The player clicks it to read them. | "if the player wants to know the boss rules they can click on the bosses in the map to read them" |
| 6 | **One route to each function on a screen.** No second button for the same thing; no Close where clicking away closes. | "why is there a settings cog AND a menu with a settings option?"; "Remove the close button" |
| 7 | **Show it, don't write it.** Icons with tooltips, a model that moves, a footprint outline, not a word or an "XxY". | "display them ... as icons with hover tooltips"; "display a 2d outline of the building's grid footprint" |
| 8 | **Icons are the ones players know.** Filled red heart for health, sword for damage, target for range. No icon for something that doesn't matter. | "should just be a sword"; "an archery target style icon"; "don't display icons for Spawner or unit type" |
| 9 | **Choices that rule each other out sit side by side, in boxes.** | "displayed side by side in boxes so its clear that only 1 path can be selected" |
| 10 | **Buttons say what they do here.** "Fight" for a battle, not "Travel here". Only real buttons look like buttons. | "'travel here' should say 'fight' if its a battle"; "press any button looks like a button" |
| 11 | **Plain names players already know.** Deck, not Pool. Online Co-op. A building never has the same name as its unit. | "Pool is not the right word"; "Co-op should say Online Co-op"; "bonehurler is the name of the building that makes bonehurlers?" |
| 12 | **Keep the surprise.** The enemy's elements and buildings are not shown before the fight. | "which elements the enemy uses should be hidden" |
| 13 | **The screen never goes dark because you pressed something.** | "the whole screen goes dark. don't do that" |
| 14 | **Nothing jumps.** Boxes keep their size when their text changes; nothing appears and pushes the rest around. | "it is a bit jarring when the height of the box changes" |
| 15 | **No constant motion.** Things move because of what the player did, then stop. | "the moving yellow arrows ... give me motion sickness" |
| 16 | **Nothing is cut off, at any window size.** | "the QUIT button is cut off from the bottom" |
| 17 | **Text stays long enough to read.** | "the tips change too quickly" |
| 18 | **Art behind every screen, in the game's style.** No plain dark backgrounds. | "the current plain dark background is not good enough" |
| 19 | **Controls work the way the genre does.** | "research standard RTS controls and implement them" |
| 20 | **Everything on screen can be clicked, first time.** | "sometimes it is almost impossible to click on a building that is placed right behind another" |
| 21 | **On a small window, the Steam Deck's 1280x800, every capital and figure is at least 9 of its pixels tall.** Larger windows keep their sizes. See below. | "Yes, make them bigger" (2026-12-23) |
| 22 | **A button keeps its words and its place.** What can't be taken back asks in a box of its own (`main.ask()`, `godot/ui/core/ask.gd`): the question, what is lost, the safe answer first. No second press on the same button. An option that can't be used now is grey, not gone. | "I dont like having to double click", "I dont like menu options changing. I think there should be a separate confirmation dialog" (2026-12-31) |

## The least size of writing (rule 21)

Valve asks that no character be under 9 pixels tall at 1280x800 for a game to be Deck Verified. Prices were 5 to 7 there. In a
window less than 880 pixels high:

- `least()` in `godot/ui/theme/ui_theme.gd` gives every font size a floor: 23 units for Alegreya Sans and 20 for Cinzel at 1280x800.
  The Theme and the battle's own labels (`UI.fs()`) go through it. **A font size set by hand on a new control goes through it too**
  (`Theme_.least(20)`).
- Figures are the full-height ones there. Alegreya Sans's own 0, 1 and 2 are only as tall as an x, so a price would need a
  third more size, and room, to reach 9 pixels.
- What is measured is the height of the shortest capital or figure, as is usual for that rule. The body of a small letter, an x, is
  then 7 pixels tall.
- The tightest places set theirs another way there: a battle command drops the coin of a long price or takes a shorter word ("Next",
  "Fight"), the mine and the tower show their level as a bare number, and the narrow cards of the shops have their names in the
  narrower type, a long word a little condensed rather than broken.

`godot/ui/tests/small_screen_test.gd` walks every screen at 1280x800, with normal and extra large text, and fails on anything
smaller, and on a command or a card its writing doesn't fit. `godot/ui/tools/shots.gd -- --sizes` writes down every text of each picture with its place and height.

## What each screen became (2026-12-22)

- **Rewards:** no instructions; crowns won as an icon; one row of buildings, no reroll; "Take" and "Skip". The market's reroll sits above its buildings with its price.
- **Events:** the building and every faction and element on one screen, nothing cut off. The smith is the same "Upgrade one building" screen as the Forge.
- **Events (2027-01-02):** what one does stands on a board right under its name, in the largest writing on the screen ("the text of the event is small and can be easy to miss"). An event you only accept or leave has its name, its board and both buttons together in the middle of the screen; one that shows your deck has the board over the cards and its buttons at the bottom right, like every other screen. A cost has a red minus, a gain a green plus. A new event uses `_says()` in `godot/ui/screens/event.gd`; `event_text_test` checks it with full decks, four players and the largest text.
- **Deck (a grid called Inventory until 2026-12-24):** a card for each building and an empty place for each one it could still hold, your relics over them, with the chosen one's sheet beside them.
- **Pause, Settings, Run history, end of a run, Online Co-op, battle report, the Guide:** a fraction of the text, pictures and icons in its place, no darkening behind them, no layout jumps between tabs.
- **Battle report:** one list a side, no tables by type. Buildings are pictures, the columns are a sword (dealt), a shield (taken), a heart (healed) and a skull (kills); names, levels and paths are on hover, and shown for the row a controller is on. Since 2026-12-26 both bases stand side by side and every icon, number, bar and heading explains itself in a tooltip.
- **3D scenes behind the run screens:** the camera stands still and nothing on show spins.
- **Relics and boons (2026-12-26):** what one does stands once, in large letters in the panel beside the cards; the card has the picture, name and price ("Yes, move it").
- **Upgrades between battles (2026-12-26):** each card shows its new roll, health and damage beside the old, green when it goes up, and that is what it gets; so no window says it again afterwards (rule 2). Only the Oath of Three, whose upgrades come later, says "Rerolls to Great or better" and shows the numbers after it.
- **End of a run (2026-12-23):** one line under the title with the difficulty and, after a loss, what beat you ("Yes, one short line").
- **A fight's console (2026-12-25):** one bar for the two armies' health and each side's top three units by damage, with face, name and number (rules 1, 7), in co-op a column for each player in their colour; rows change places at most once a second and the box keeps its size (rule 14); enemy units only once met (rule 12). One verdict per matchup, a mark and a word, never two percentages.
- **Bounties (2026-12-25):** "+3" where an enemy fell (Evan's words), no word beside it; only what your team earns, so the lane isn't full of the enemy's. The battle report has both sides' totals, a coin and a number beside each tower.
- **Co-op, everyone's counts (2026-12-24):** one table instead of a list for each player: icons on top, faces at the side, numbers, no words (rules 2, 7). Every faction and element keeps its column whoever has it, so nothing moves as the team buys (rule 14).
- **Endless (2026-12-25):** one more mark in the row of tiers, set apart by a line, with your best floor beside its name. A run ends on the floor it reached ("Floor 27"), with "New best!" or the best one under it, not on "Run lost". The co-op host picks Normal or Endless beside the room code; the others see the one picked.
- **Big bonuses in a fight (2026-12-27):** the icon jumps out of the list with a number, "+8" or a sword and the damage; its name only the first time in a battle (rules 1, 7). Never two within 1.2 seconds at any speed, and nothing on the screen moves for them (rules 14, 15).
- **Bonuses (2027-01-02):** a building's sheet has only its own effects, and what the factions and elements give stands in a window of its own, one bonus at a time beside all the counts (rules 4, 5).
