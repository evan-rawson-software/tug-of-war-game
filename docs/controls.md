# Controls: controller, Steam Deck, keyboard

The control scheme. Evan asked for full controller play
with the layout chosen for him (2026-12-18: "Have an agent handle the controller and steam deck controls themselves"),
so everything below is Claude's choice and can be changed. Launch platforms are Windows, Linux and Steam Deck.

## Principles

- Every screen is fully playable with a controller, a mouse or touch, and the keyboard. Nothing needs the cursor.
- The D-pad or left stick moves a **focus highlight** (gold ring) between the things you can press; **A** presses.
  This works the same on every screen, so new screens get controller support for free.
- The other buttons are **shortcuts** to a button that is already on screen. They never do something the screen
  doesn't show, and the button they reach shows a **glyph badge** while a controller is in use.
- The game switches its prompts by the last input used: touch or mouse hides the ring and badges, and the Guide says "Tap" or "Click";
  a controller shows the ring and badges, and the Guide says "Press". The glyphs are always the Xbox and Steam Deck ones (A, B, X, Y);
  Settings > Controls says which PlayStation buttons (✕, ○, □, △) those are.
- Nothing that loses progress sits on a single button press. Quit stays a focused button, and a box asks first.

## The layout

| Button (Xbox / Steam Deck) | PlayStation | Action name | What it does |
|---|---|---|---|
| D-pad, left stick | same | `ui_up`, `ui_down`, `ui_left`, `ui_right` | Move the focus. Hold to repeat. On a slider, left and right change its value. |
| A | ✕ | `ui_accept` | Press the focused thing: a button, card, grid tile, map node, a building in a shop. |
| B | ○ | `ui_cancel` | Back: close a dialog or sheet, cancel placing, deselect, Done in Settings. With nothing to go back from in a run or a battle: the menu. Never quits a battle or run. |
| X | □ | `tow_inspect` | Battle build phase: pick up the building under the cursor, or the one selected. In a fight: select the next unit on the lane and show its stats (press again for the next one). Elsewhere: the screen's info button, if it has one. |
| Y | △ | `tow_alt` | The screen's second action: Turn while placing a building (each press is the next of its 1, 2 or 4 ways round), the next unit on the lane in the build phase with no card picked, your tower's target in a fight, Reroll in the starting shop or at a market. |
| LB / RB | L1 / R1 | `tow_tab_prev`, `tow_tab_next` | Switch tabs in Settings and Run history, and step through the commanders. Battle build phase: pick the previous or next building card to place. In a fight: your tower's previous or next target. |
| RT | R2 | `tow_speed` | Battle: the next speed (×1, ×2, ×4); in co-op, your vote for it. In the build phase of a Split Lane battle: the other lane for the card in hand or the building selected; of The Outpost: whether the building selected spawns there; of The Golden Blade: gives the building selected the blade. |
| Menu (☰) | Options | `tow_main` | The screen's main action, the gold button: Fight, New run, Begin run, Continue. |
| View (⧉) | Share / Create | `tow_settings` | Open or close Settings. |
| Right stick | same | `tow_look_x`, `tow_look_y` | Scroll the screen; in a battle, pan the camera. |
| LT held + right stick | L2 | `tow_view` | Battle: turn the camera, left or right. |
| R3 (press the right stick) | same | `tow_partner` | Co-op battle: close to the next teammate's base, then back. B goes back too. At their base, X opens their deck and relics. |
| L3 (press the left stick) | same | `tow_view_reset` | Battle: back to the usual view. |
| Back grips | | | Unused, free for later. |

Keyboard: arrow keys move the focus, Enter or Space presses, Escape is Back, Tab works as usual. In a
battle the arrow keys pan the camera instead: see the next section.
On the market's land screen the D-pad moves the piece over the board, LB and RB change it, Y turns it and Menu buys it where it lies; with a mouse
a click puts it on a tile, a right-click or R turns it.
Touch and mouse: a building goes down with one of its own tiles on the tile you point at, the one nearest its middle if that
fits, else the next nearest; the ghost shows where. A click places it; a tap shows the ghost first.

## Battle: keyboard and mouse

Evan, 2026-12-21: "WASD and arrow keys should pan the camera. research standard RTS controls and implement them". The keys
are in `godot/battle_ui/keys.gd`, by position on the keyboard (WASD is the same four keys on AZERTY); Settings > Controls
and the buttons show the letter printed there.

| Keys | What it does | Where it's standard |
|---|---|---|
| W A S D, arrow keys | Pan. Hold two for a diagonal; the speed follows the zoom | Arrows: StarCraft II, Age of Empires II and IV. WASD: Evan's ask |
| Mouse at the screen's edge | Pan (Settings: on or off, speed) | Warcraft III, Age of Empires II |
| Middle drag; left drag on the field | Pan | StarCraft II middle |
| Right drag | Turn the view, all the way round; let go near the usual angle and it goes there | Age of Empires IV and Company of Heroes 3 turn with a mouse drag too, with Alt held |
| [ and ] held | Turn the view left, right | Age of Empires IV |
| Mouse wheel | Zoom toward the pointer; in the build phase out to the whole lane | StarCraft II, Warcraft III |
| Click or drag on the minimap | Look there | Warcraft III, Age of Empires II |
| H | Your base | Age of Empires IV (StarCraft II and Warcraft III use Backspace, which sells here) |
| Space | The fight; in the build phase the whole lane | "Last event" in StarCraft II, Warcraft III, Age of Empires IV |
| Home | Reset the view: pan, zoom and angle. So does the compass on the minimap, there while the view is turned | StarCraft II; Age of Empires IV and Company of Heroes 3 use Backspace, which sells here |
| Click | Select the building or the unit you see (it lights up under the mouse); again on the same spot: the one behind it | |
| Shift+click | Place and keep placing | Shift queues orders in StarCraft II, Warcraft III, Age of Empires IV |
| Right-click, Esc, B | Cancel placing, deselect. Esc with nothing to cancel, or F10: the menu | StarCraft II, Warcraft III |
| 1 to 9, 0, Q, E | Pick a building (0 is the tenth); previous, next. With more than ten in hand, 0 turns to the next nine | |
| R, U, Z, C, M, Delete or Backspace | Turn, upgrade, path A, path B, pick up, sell | Delete: Age of Empires IV |
| G, T, F | Gold mine, tower, start the round | |
| N (build phase) | Open or close the last round's damage, like the Last round button over the map. It is open until you close it, and then stays closed until you open it again | |
| 1 to 6 (tower with no element yet) | Pick the tower's element; T opens the pick again, Esc leaves it for later | |
| L (Split Lane battles) | The other lane for the card in hand or the building selected, like the Lane button | |
| L (The Outpost's battles) | Whether the building selected spawns at the outpost, like the Outpost button | |
| L (The Golden Blade's battles) | Gives the building selected the blade, like the Blade button | |
| 1 to 8 (tower at level 3 with no faction yet) | Pick the tower's faction, the same way | |
| V (Ilvane, round 1) | Open or close the pick of her tower's element; 1 to 6 change it | |
| Y | Pick the land for sale this round, like its card; then it is placed like a building | |
| K (Fenja, after a round) | Open or close the row of enemies to tame; 1 to 3 pick one, again gives it back | |
| X | The next unit on the lane, in a fight and in the build phase | |
| Click your tower, or F (fight) | Select it, then click the enemy it should attack; again: Auto, back to the nearest | Selecting, then a target, as in StarCraft II and Warcraft III |
| Q, E (fight) | Your tower's previous, next target, by how near they are | |
| 1, 2, 4, T (fight) | Speed, next speed; in co-op, your vote for it | |
| P (co-op) | Close to the next teammate's base, then back; so does a click on a teammate's button under your gold, which shows the key. Esc, right-click or Home go back, H goes close to your own | |
| I (co-op) | A teammate's deck and relics: theirs whose base the view is at, else the first one's; again, or Esc, closes it. So does a click on the button with a deck of cards beside theirs. Q and E go to the next teammate's | |
| Shift+arrows, Enter | By keyboard alone: move the board's tile cursor, place or select there | |
| Tab, Shift+Tab | By keyboard alone: go through the HUD's buttons; Enter or Space presses | |

- A HUD button pressed with the mouse gives the keyboard back, so Space and Enter don't press it again.
- The camera's keys and the edge stop while a menu, a dialog, the report or a text field is up, and the edge also when the
  window isn't in front, a mouse button is held, or the last input was a touch or a controller. In full screen the mouse is
  kept on the game's monitor while edge panning is on.
- Turning the view: Evan, 2026-12-23: "I want to be able to rotate the camera". It had been left out because there is one lane. The way it works is
  Claude's choice: it turns freely, round the middle of the view, without tilting; the angle stays from round to round and every new battle
  starts at the usual one; each round's framing fits the lane or your base to the angle you have; the last boss's gate is shown from the usual
  angle, then yours comes back; the minimap doesn't turn. With Calm effects, Home jumps back instead of swinging. The D-pad and Shift+arrows step the way they
  point on the screen at any angle. Nothing of it reaches a co-op teammate. `godot/battle_ui/tests/turn_view_test.gd` checks all of this at twelve angles.
- Touch: two fingers twisting turn the view, and the compass on the minimap brings the usual one back.
- Left out: camera bookmarks (Ctrl+F5 to F8 in StarCraft II). H, Space, Home and the minimap reach the whole lane.
- Sources: [StarCraft II, Blizzard's guide](https://news.blizzard.com/en-us/article/6640645/game-guide-simplified-controls) and
  [its hotkeys](https://starcraft.fandom.com/wiki/Hotkey); Warcraft III, [Blizzard's special commands](https://classic.battle.net/war3/basics/specialcommands.shtml)
  and [a players' thread on moving the camera](https://us.forums.blizzard.com/en/warcraft3/t/how-do-people-typically-move-the-camera-in-rts-games/30467);
  Age of Empires II, [moving round the map](https://forums.ageofempires.com/t/how-to-navigate-the-map/66857.md); Age of Empires IV,
  [the shortcuts](https://ageofempires.com/news/aoeiv-shortcuts-revealed) and [the full list](https://dotesports.com/age-of-empires/news/all-controls-and-hotkeys-in-age-of-empires-iv-for-pc-and-console);
  Company of Heroes 3, [rotating the camera](https://primagames.com/tips/how-to-rotate-the-camera-company-of-heroes-3).
- `project.godot` binds A to `ui_accept` and B to `ui_cancel`: Godot 4.7 leaves both without a controller button.

## Per screen

| Screen | Controller flow |
|---|---|
| Splash and loading (Muster) | The main menu opens by itself when loading ends. Any button only brings the loading panel up sooner. Presses made on it, and in the first 0.6 seconds of the title screen, are dropped, so none of them starts a run. |
| Title | Focus starts on Continue run, or on New run while there is no run to continue (Continue run is grey then, and the focus passes it by). If nothing has it yet, the first press of A or the D-pad only shows it. A to choose. View opens Settings. |
| The box that asks (a new run over a saved one, Sell in the deck, Delete a saved co-op run, Clear history, Quit battle, Leave run, Report) | Focus starts on the safe answer, left; right is the other one. A chooses, B gives the safe answer. |
| Commander (before every new run) | The stick moves over the two rows, and each shows as it is reached; LB/RB step through them too. Down from the lower row is the difficulty: the stick shows a tier's rule, A chooses it, and up goes back to the chosen commander. Right of a row's last portrait, or X, is their building: its whole sheet shows beside it, and A opens it in a window. Menu begins the run, B goes back. |
| Run map | D-pad moves between the stops (a gold ring marks the one in focus) and the map follows; right stick scrolls the map; A opens a stop's pop-up; Menu presses its button (Fight, Shop and so on; in co-op, I'm ready, or Vote on a branching map); B closes it, and with nothing open opens the menu. |
| Starting shop | D-pad over the wares, A shows one, then its Buy button. Y uses the free reroll while there is one. Menu begins the run, and crowns left over come along. |
| Rewards | D-pad over the offered cards, A or Menu takes the chosen one; Skip is a button like any other, never on B. |
| Deck (and under the wares in both shops) | D-pad moves over the cards, and each shows its sheet as it is reached; A goes on to its Sell button, which asks first. In the window that swaps one of yours for a building on offer, A goes on to Swap, and so does Menu at once. B closes the window. |
| Bonuses (the top bar's button; in a battle, in the menu) | D-pad moves over the factions and elements, and each shows its bonus as it is reached. B closes it. |
| Battle, build phase | RB/LB pick the next or previous building card; the D-pad moves its see-through ghost over the 3D board's tiles (green-gold where it fits, red where it doesn't), A places it there and ends placing (RB/LB picks another card, its ghost on the nearest tiles where it fits); right stick pans the view, with LT held it turns it; Y turns the building; B cancels placing. A on a placed building selects it, then its Upgrade, Pick up and Sell buttons are next to it; X picks up the one under the cursor straight away, A puts it down (amber: it takes the place of what stands there, which goes to the hand), B leaves it in the hand. Y with no card picked reads the next unit on the lane, and the view goes to it; the D-pad brings the view back to the base with the unit still up, B closes it. Left of the gold mine is Last round, which opens and closes the last round's damage; up from it are its rows, and each says more. At the tower's first upgrade the focus goes to the six elements, at level 3 to the factions; B leaves the pick for later. The picked card, or the building under the cursor, is compared with the enemies met, beside the scouting list; a row of that list with the focus marks your cards and buildings that beat it. Menu starts the round. Keys and mouse are in the table above. Touch: a tap puts the ghost down, a second tap on the same spot or the Place button under it builds. |
| Battle, combat | Y selects your tower, RB and LB pick its next or previous target (also without Y first), Y again is Auto. X steps through units on the lane and shows the selected unit's stats (B closes them). RT changes the speed (in co-op, your vote for it). The D-pad goes to the damage rows, and each says its building and what it did in the battle. |
| Battle report, run end | Focus starts on the main button; A or Menu continues. On the battle report the D-pad also goes over everything above it, the rows of both lists, the column pictures, the bonuses, both bases, the towers and the bounties, and each opens its tooltip. |
| Market, events, Forge | D-pad over the items, A shows or picks one; in the market A on its Buy button buys the one shown and Y rerolls the buildings (Ilvane's New element opens a pick of a building, then an element); Menu leaves the market, and at the others presses the gold button (Upgrade, Accept, Change, Transform). Leaving those, which gives the prize up, is a button without a shortcut. |
| An upgrade's new roll, a unique building found | The new roll: A, B or Menu closes it. The unique: any button skips it. |
| A teammate's deck (co-op) | Between battles the D-pad goes up to the names on the team's strip, and A opens one; in a battle R3 to their base, then X. The D-pad goes over their buildings and up to their relics, and each shows as it is reached; LB/RB go to the next teammate; B closes it. |
| Online Co-op | Menu hosts, then in the room it is Ready or Start; Y invites friends; B goes back or leaves the room. The stick goes over the commanders, the teammates' too, and what each one does shows beside them; A picks yours. X is your starting building. |
| Settings | D-pad between sliders and buttons; left and right move a slider; LB/RB switch tabs; B or View closes it. |
| Run history | LB/RB switch Runs and Totals; A opens a run's details; B or Menu goes back to the title. |
| Tutorial | Its box holds the focus: A for Next, B to skip. |

## For screen code

- The actions above are in `project.godot`'s Input Map, with the keyboard keys beside the joypad buttons. `main.gd` hands them to
  the screen that is open (`screen.gd` `on_back`, `on_main`, `on_alt`, `on_info`, `on_tab`, `on_look`); the battle screen reads its own.
- Focus uses Godot's own navigation (`Control.focus_mode`) and one gold ring from the theme, so new screens get it for free.
  The War Map puts an invisible button over each stop, and the battle's board has its own tile cursor.
- Prompts follow the last input used.

## Not done yet

- Rumble, button remapping, and local co-op with one controller per player.
- Steam Input: an official controller configuration for Steam with these actions, and glyphs read from Steam
  (`getGlyphPNGForActionOrigin`), so every controller shows its own buttons.
- Valve's Deck Verified review checks controller support, correct glyphs, text legibility at 1280×800 and the on-screen keyboard
  (the co-op room code is typed). A physical controller and a real Steam Deck haven't been tried yet.
