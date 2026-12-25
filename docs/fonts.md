# Fonts

Every font or glyph sheet the build reads ends up inside the released patch, so its licence must allow that. One row
per file; a font with no known licence doesn't go into a release.

| File | Source (URL, version) | Licence | Redistributable in a patch | Used for | Changes made |
|---|---|---|---|---|---|
| fonts/6x12.bdf | X.Org misc-fixed 6x12, https://gitlab.freedesktop.org/xorg/font/misc-misc (ucs-fonts 1.32) | Public domain (COPYRIGHT line in the file) | yes | all game text | ASCII, em dash and ellipsis only; em dash cut from 6 to 5 px; spacing made proportional by tools/font.py |
| fonts/6x13B.bdf, 7x13B.bdf, 8x13B.bdf, 8x13O.bdf | X.Org misc-fixed, same source as 6x12 | Public domain (COPYRIGHT line in each file) | yes | redrawn pictures (gfx/text.tsv) | none |
| fonts/CrimsonText-SemiBold.ttf | Crimson Text, Google Fonts | SIL OFL 1.1 (fonts/CrimsonText-OFL.txt) | yes, drawn into a picture | radio call, image 409995 | none |
