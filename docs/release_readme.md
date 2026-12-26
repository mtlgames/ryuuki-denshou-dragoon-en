# Ryuuki Denshou: Dragoon - English translation v{VERSION}

Unofficial fan translation of **Ryuuki Denshou: Dragoon** (PS1, KSS, 1997, SLPS-01035). Not affiliated with KSS.
No pre-patched images: you need your own dump of the Japanese disc.

## How to patch

The patch applies to Track 1 (the data track) only; Track 2 (audio) stays as it is.

1. Your Track 1 `.bin` must be exactly: {BASE}
2. `xdelta3 -d -s "<your Track 1>.bin" Dragoon_EN_v{VERSION}.xdelta "<patched Track 1>.bin"`
   (or any xdelta3 front end).
3. In a copy of your `.cue`, point Track 1 at the patched file.
4. Result: {PATCHED}

Start the game from a cold boot with your memory card save. Do not load emulator savestates made on the Japanese
disc or an older patch: they keep the old text and code in memory.

## What is translated

| Part | Status |
|---|---|
| Dialogue and story | Translated |
| Menus, items, skills, system messages | Translated |
| Pictures with text | Translated |
| Staff credits | Translated (some staff name readings are guesses) |
| Title logo | Left in Japanese (it already reads DRAGOON) |
| Opening movie and song | Left as is |

Tested in the PCSX-Redux emulator by automated tools and AI playtesters; not on real hardware.

## Credits and notes

Translated with extensive AI assistance (Claude by Anthropic). Corrections welcome as issues on the project page:
https://github.com/mtlgames/ryuuki-denshou-dragoon-en
