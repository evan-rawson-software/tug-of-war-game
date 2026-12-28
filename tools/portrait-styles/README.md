# Magra in ten art styles
Samples only, nothing here is in the game. Evan, 2026-12-28: "Let's use a different art style for the commander portraits. Generate one of the commanders portraits using 10 different styles". The picked style is
then carried to all eight commanders; until he picks, this stays on the branch `portrait-styles`.

Order and numbers: 1 candlelit-oil, 2 broad-brush, 3 bold-cartoon, 4 storybook-wash, 5 clay-puppet, 6 carved-idol, 7 cut-paper, 8 chapel-glass, 9 war-poster, 10 old-woodcut.

Each folder has `final.png` (1024 x 1280, the bust on nothing), for some `back.png` (its own ground, behind it), and the scripts that make them; the header of the main script says how to run it and what another commander
needs. Needed: Python with bpy, numpy, scipy, scikit-image, opencv-python-headless and pillow; gcc for 1, 2 and 7. In every style another commander is a new drawing or sculpt; the line, wash, stroke, clay, wood,
paper, glass and print tools carry over.

Same pose for all, within about 40 px: crown top 25, brow tent (526, 52), eyes (513, 411) and (655, 400), nose tip (640, 470), mouth (600, 585), chin (620, 740), ear tips (97, 350) and (818, 303), disc (549, 1025);
`kit/guide.png` shows it. The commander card shows the top 892 of the 1280 rows, 260 px wide on a 1920 x 1080 screen, its foot under a dark band.

`kit/sheet.py OUT` (make `OUT/full size` first) builds the numbered sheet and the full-size pictures; `kit/card.py OUT.png a.png ...` shows portraits at card size beside the current one. `kit/style_row.gd` and
`kit/style_shots.gd` show them in the real commander screen: copy them to `godot/ui/tools/`, their headers say how to run them.
