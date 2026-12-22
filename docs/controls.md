# Controls: controller, Steam Deck, keyboard

The control scheme for the browser demo (`src/gamepad.js`) and the Godot port. Evan asked for full controller play
with the layout chosen for him (2026-12-18: "Have an agent handle the controller and steam deck controls themselves"),
so everything below is Claude's choice and can be changed. Launch platforms are Windows, Linux and Steam Deck.

## Principles

- Every screen is fully playable with a controller, a mouse or touch, and the keyboard. Nothing needs the cursor.
- The D-pad or left stick moves a **focus highlight** (gold ring) between the things you can press; **A** presses.
  This works the same on every screen, so new screens get controller support for free.
- The other buttons are **shortcuts** to a button that is already on screen. They never do something the screen
  doesn't show, and the button they reach shows a **glyph badge** while a controller is in use.
- The game switches its prompts by the last input used: touch or mouse hides the ring and badges and shows "Tap" wording;
  a controller shows the ring, badges and "Press" wording. The glyphs follow the controller: Xbox and Steam Deck (A, B, X, Y),
  PlayStation (✕, ○, □, △), Switch Pro (positional: the bottom button is still "press").
- Nothing that loses progress sits on a single button press. Quit stays a focused button with its existing confirm.

## The layout

| Button (Xbox / Steam Deck) | PlayStation | Action name (Godot) | What it does |
|---|---|---|---|
| D-pad, left stick | same | `ui_up`, `ui_down`, `ui_left`, `ui_right` | Move the focus. Hold to repeat. On a slider, left and right change its value. |
| A | ✕ | `ui_accept` | Press the focused thing: a button, card, grid tile, map node, a building in a shop. |
| B | ○ | `ui_cancel` | Back: close a dialog or sheet, cancel placing, deselect, Done in Settings. Never quits a battle or run. |
| X | □ | `tow_inspect` | Battle: select the next unit on the lane and show its stats (press again for the next one). Elsewhere: the screen's info button, if it has one. |
| Y | △ | `tow_alt` | The screen's second action: Turn while placing a building (each press is the next of its 1, 2 or 4 ways round), Reroll in the starting shop or on a reward. |
| LB / RB | L1 / R1 | `tow_tab_prev`, `tow_tab_next` | Switch tabs: faction and element filters, reward tabs, market tabs. Battle build phase: pick the previous or next building card to place. |
| LT | L2 | `tow_view` | Battle: switch between the 3D and flat lane. |
| RT | R2 | `tow_speed` | Battle: fast-forward on or off. |
| Menu (☰) | Options | `tow_main` | The screen's main action, the gold button: Start battle, Start round, Travel, Continue. |
| View (⧉) | Share / Create | `tow_settings` | Open or close Settings. |
| Right stick | same | `tow_look_x`, `tow_look_y` | Scroll the screen; on 3D screens, turn or pan the camera. |
| L3, R3, back grips | | | Unused, free for later. |

Keyboard: arrow keys move the focus, Enter or Space presses, Escape is Back, Tab works as usual. In the Godot port's
battle the arrow keys pan the camera instead: see the next section. (LT, the flat lane, is the browser demo's only.)
Touch and mouse work as before. A tap places the building with one of its own tiles on the tapped tile, the one nearest its middle if that
fits, else the next nearest; the ghost shows where.

## Battle: keyboard and mouse (Godot port)

Evan, 2026-12-21: "WASD and arrow keys should pan the camera. research standard RTS controls and implement them". The keys
are in `godot/battle_ui/keys.gd`, by position on the keyboard (WASD is the same four keys on AZERTY); Settings > Controls
and the buttons show the letter printed there.

| Keys | What it does | Where it's standard |
|---|---|---|
| W A S D, arrow keys | Pan. Hold two for a diagonal; the speed follows the zoom | Arrows: StarCraft II, Age of Empires II and IV. WASD: Evan's ask |
| Mouse at the screen's edge | Pan (Settings: on or off, speed) | Warcraft III, Age of Empires II |
| Middle drag; left or right drag on the field | Pan | StarCraft II middle, Age of Empires II right |
| Mouse wheel | Zoom toward the pointer; in the build phase out to the whole lane | StarCraft II, Warcraft III |
| Click or drag on the minimap | Look there | Warcraft III, Age of Empires II |
| H | Your base | Age of Empires IV (StarCraft II and Warcraft III use Backspace, which sells here) |
| Space | The fight; in the build phase the whole lane | "Last event" in StarCraft II, Warcraft III, Age of Empires IV |
| Home | Reset the view | StarCraft II |
| Click | Select the building you see (it lights up under the mouse); again on the same spot: the one behind it | |
| Shift+click | Place and keep placing | Shift queues orders in StarCraft II, Warcraft III, Age of Empires IV |
| Right-click, Esc, B | Cancel placing, deselect. Esc with nothing to cancel, or F10: the menu | StarCraft II, Warcraft III |
| 1 to 8, Q, E | Pick a building; previous, next | |
| R, U, Z, C, Delete or Backspace | Turn, upgrade, path A, path B, sell | Delete: Age of Empires IV |
| G, T, F | Gold mine, tower, start the round | |
| 1, 2, 4, T, X (fight) | Speed, next speed, next unit | |
| Shift+arrows, Enter | By keyboard alone: move the board's tile cursor, place or select there | |
| Tab, Shift+Tab | By keyboard alone: go through the HUD's buttons; Enter or Space presses | |

- A HUD button pressed with the mouse gives the keyboard back, so Space and Enter don't press it again.
- The camera's keys and the edge stop while a menu, a dialog, the report or a text field is up, and the edge also when the
  window isn't in front, a mouse button is held, or the last input was a touch or a controller. In full screen the mouse is
  kept on the game's monitor while edge panning is on.
- Left out: camera bookmarks (Ctrl+F5 to F8 in StarCraft II) and rotation. There is one lane, and H, Space, Home and the minimap reach all of it.
- Sources: [StarCraft II, Blizzard's guide](https://news.blizzard.com/en-us/article/6640645/game-guide-simplified-controls) and
  [its hotkeys](https://starcraft.fandom.com/wiki/Hotkey); Warcraft III, [Blizzard's special commands](https://classic.battle.net/war3/basics/specialcommands.shtml)
  and [a players' thread on moving the camera](https://us.forums.blizzard.com/en/warcraft3/t/how-do-people-typically-move-the-camera-in-rts-games/30467);
  Age of Empires II, [moving round the map](https://forums.ageofempires.com/t/how-to-navigate-the-map/66857.md); Age of Empires IV,
  [the shortcuts](https://ageofempires.com/news/aoeiv-shortcuts-revealed) and [the full list](https://dotesports.com/age-of-empires/news/all-controls-and-hotkeys-in-age-of-empires-iv-for-pc-and-console).
- `project.godot` binds A to `ui_accept` and B to `ui_cancel`: Godot 4.7 leaves both without a controller button.

## Per screen

| Screen | Controller flow |
|---|---|
| Splash and loading (Muster) | It reads the pad itself: any face button or Start skips the splash or starts the game. The press that closes it isn't passed on to the title screen. |
| Title | Focus starts on Continue run or New run. A to choose. View opens Settings. |
| Run map | D-pad moves between the camps on the 3D road (a gold ring marks the one in focus); A scouts it (opens its sheet); Menu travels; B closes the sheet. Right stick looks along the road. |
| Starting shop | D-pad over the wares, A shows one, then its Buy button. Y uses the free reroll while there is one. Menu begins the run; with crowns left to spend it asks for a second press. |
| Rewards | D-pad over the offered cards, A takes one. Y rerolls. LB/RB switch reward tabs. |
| Inventory (and under the wares in both shops) | D-pad moves over the tiles, A lifts a building and puts it down, Y turns it, B puts it back. Moving past the grid's edge reaches the tray and then the rest of the screen. Keyboard: arrows, Enter, R, Escape. X, twice, sells the one under the ring (Godot). |
| Loadout (war table) | LB/RB switch the faction filter; D-pad over the cards, A adds or removes one; Menu starts the battle. |
| Battle, build phase | RB/LB pick the next or previous building card; the D-pad moves its see-through ghost over the 3D board's tiles (green-gold where it fits, red where it doesn't), A places it there and ends placing (RB/LB brings the last card back); right stick turns the view; Y turns it; B cancels placing. A on a placed building selects it, then its Upgrade and Sell buttons are next to it. Menu starts the round. Godot port: keys and mouse are in the table above. Touch: a tap puts the ghost down, a second tap on the same spot or the Place button under it builds. |
| Battle, combat | X steps through units on the lane and shows the selected unit's stats (B closes them). RT fast-forwards, LT switches 3D and flat. |
| Battle report, run end | Focus starts on the main button; A or Menu continues. |
| Market, events, anvil | D-pad over the items, A buys or picks; Y rerolls where there is a reroll; B or Menu leaves. |
| Settings | D-pad between sliders and buttons; left and right move a slider; LB/RB step through the choices in the Accessibility row in focus; B or View closes it. |
| Run history | LB/RB switch Runs and Totals; A opens a run's details; B or Menu goes back to the title. |
| Tutorial | Its box holds the focus: A for Next, B to skip. |

## For screen code (the browser demo)

- A dialog (`role=dialog`, `aria-modal`, `data-pad-layer`) keeps the focus inside it. To let the pad reach the page behind one, as the tutorial does on its tap-this steps, set `data-pad-layer="off"` on it.
- A screen that reads the pad itself takes it over while it shows: give its root `data-pad-off` (the Muster screen, `#muster`, is covered already). Buttons held when it closes stay ignored until they're let go.
- Tag buttons with `data-pad="main|back|alt|info|prev|next|speed|view|settings"` when the fallbacks guess wrong.
  The fallbacks: the gold button in the bottom bar is `main`; a button labelled ✕, Close, Cancel, Deselect, Back or Done is `back`;
  a button labelled Turn or Reroll is `alt`; a row with `role=group`, `role=tablist`, class `filters` or `data-pad-tabs` is what the bumpers switch.
- `data-pad-default` on the element that should get the focus when a screen opens.
- `data-pad-layer` on an overlay that should keep the focus inside it while it is open (dialogs with `role=dialog` already do).
- `data-pad-text="Press A on a node"` on a hint whose wording says "Tap": the text swaps while a controller is in use.
- `Pad.addTargets(fn)`: for things picked inside a 3D scene (map nodes, pedestals, grid tiles drawn in WebGL).
  `fn` returns `[{ id, label, rect, press() }]` with `rect` in screen pixels; they join the D-pad navigation like buttons.
- `Pad.on('info', fn)`: a screen handles an action itself; return `true` to stop the default.
- `Pad.setLook(fn)`: the right stick, `fn(dx, dy)` in pixels; return `true` when the screen used it.

## For the Godot port

- Create the input actions above in the Input Map with these names, bound to the joypad buttons in the table and to the keys
  in the Keyboard line. Godot's built-in `ui_*` actions cover moving focus; accept and cancel need A and B added.
- Use Godot's built-in focus navigation (`Control.focus_mode`, `focus_neighbor_*` only where the automatic choice is wrong)
  and one theme `StyleBox` for the gold focus ring, so every screen gets it.
- Things picked in a 3D scene (map nodes, pedestals, grid tiles) get a `Control` stand-in or a small focus manager that moves
  between them by screen position, the same as `Pad.addTargets` here.
- Prompt glyphs: switch on the last input device (`InputEventJoypadButton` vs mouse or touch). With Steam, read the glyph
  for each action from Steam Input (`getGlyphPNGForActionOrigin` through GodotSteam) so the Deck, Xbox, PlayStation and
  Switch controllers each show their own buttons.
- Steam Input: ship an official controller configuration for Steam (the gamepad template with the actions above),
  so the Deck and any controller work without the player setting anything up.
- Steam Deck screen: 1280×800. Design for 16:10 at that size, keep text readable at arm's length, and keep the
  bottom bar and the top bar clear of the content. Text entry, if any is added later, should open Steam's on-screen keyboard.
- Valve's Deck Verified review checks controller support, correct glyphs, text legibility at 1280×800 and the on-screen keyboard;
  this scheme is meant to pass all four.

## Not in the demo yet

- Rumble, button remapping, and local co-op with one controller per player (co-op is being built separately; controller 1 drives the menus for now).
