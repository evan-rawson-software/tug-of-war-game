# Credits

## Music

All music is by **Tanner Helland**, from his free music collection at https://github.com/tannerhelland/free-music, used under the Creative Commons Attribution 4.0 licence (CC BY 4.0, https://creativecommons.org/licenses/by/4.0/). The licence allows use in a commercial game, including one sold on Steam, as long as the composer is credited as below.

| File | Track | Plays on |
|---|---|---|
| `src/music/menu.mp3` | Find You | Title screen |
| `src/music/map.mp3` | The Forest Awakes | Run map, and picking buildings for a battle |
| `src/music/camp.mp3` | Home | Markets, events, rewards and upgrades |
| `src/music/battle-1.mp3` | Cyaron's Gate | Battles (alternates with Dark Knight) |
| `src/music/battle-2.mp3` | Dark Knight | Battles (alternates with Cyaron's Gate) |
| `src/music/boss.mp3` | March of the Zargansk | The boss battle |
| `src/music/victory.mp3` | Find You (march remix) | A battle won |
| `src/music/defeat.mp3` | Hidden Tears | A battle lost |

Changes made to the original recordings: leading and trailing silence trimmed, loudness levelled to the same level (-18 LUFS), and re-encoded as 96 kbps MP3 files to keep downloads small on phones. The originals (FLAC, OGG and MP3) are in the collection linked above; a Godot or Steam build can take higher-quality copies from there under the same licence.

Only Tanner Helland's own compositions were taken. His collection also holds arrangements of other people's music (for example Final Fantasy and Castlevania pieces), which his licence can't cover, so none of those are used.

The same credits are shown in the game: Settings, then Credits (Music credits in the browser demo). The Godot version plays the same files from `godot/ui/music/`.

## Fonts

**Cinzel** by The Cinzel Project Authors and **Alegreya Sans** by The Alegreya Sans Project Authors, under the SIL Open Font License 1.1 (`godot/ui/fonts/OFL-Cinzel.txt`, `OFL-AlegreyaSans.txt`). The demo loads them from Google Fonts.

## Sound effects

The battle and interface sounds are made in code (`src/audio.js`, `godot/ui/core/game_audio.gd`) and need no credit.

## Software

The Godot Engine and GodotSteam, both under the MIT licence, and Valve's Steamworks SDK (see `godot/steam/README.md`). The browser demo uses three.js and PeerJS, both under the MIT licence.
