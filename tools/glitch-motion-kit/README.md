# GlitchTool motion kit (HyperFrames)

The "Claude makes motion graphics" look from the reels Nier sent on Dec 13, 2026 (mr.pynk, with.bassam),
rebuilt as editable HTML + GSAP. Free, renders locally: `npm install && DO_NOT_TRACK=1 npx hyperframes render -o out.mp4`.
`demo.mp4` (13.5 s, 1080x1920) shows every piece; `demo_frames.png` is a contact sheet.

## Pieces in index.html (copy the block you need)
| Piece | id | What it does |
| --- | --- | --- |
| App window | `#win` | Claude-style window, settles from a 3D tilt, warm glow |
| File drag | `#file` + `#cursor` | SKILL.md card pops in, cursor drags it into the prompt box |
| Prompt typing | `#typed`, `#send` | type-on with steps(), send button lights up in the accent |
| Code panel | `#code`, `#sel` | editor with orange tab, selection band walks lines, scroll |
| Audio orb | `#orbwrap`, `#gen` | glowing orb blooms, play icon, gradient label, progress bars |
| Comment CTA | `#cw`, `#bub`, `#send2` | "comment" rises, keyword bubble bounces, promise blurs in |
| Captions | `.cap` | mono chip, 2-4 words, inside the safe zone (x 120-780 below y 840) |
| Background life | `#glow`, `.dust` | warm glow + seeded drifting dust, never a still frame |
| Transitions | | whip up/left with blur (exit 0.26-0.3 s), blur-in arrivals, zoom-out blur |

Layout follows the reels: graphics in the top ~60%, bottom left free for a presenter (GLITCH clip).
GLITCH green-screen clip into the bottom half:

    ffmpeg -i out.mp4 -i glitch_greenscreen.mp4 -filter_complex \
      "[1:v]chromakey=0x00FF00:0.18:0.08,scale=1080:-1[g];[0:v][g]overlay=0:H-h" -c:a copy final.mp4

## How to ask Claude for a new motion (prompt formula)
Give every one of these, in numbers:
1. Exact words and line breaks. 2. Total length and when each part lands (sync to the voice timings).
3. Size and area (1080x1920, top half). 4. Colours as hex (1 ground, 1 text, 1-2 accents). 5. Font + weight.
6. Entry per element: pop, rise, blur-in, slide, type-on, flip, slam. 7. Where it enters from.
8. Speed + ease (arrive on expo.out, exit on power3.in, exits shorter). 9. Stagger (words 0.06-0.12 s).
10. The one emphasised word (pill or accent colour). 11. Hold and exit. 12. Background life. 13. Voice sync.
Ask for 2 mood-board directions (stills) before animating, then animate only the chosen one.

## Hook rules (Dec 13 review)
Frame 0 already carries the hook. Change every 1-2 s. 20-25 s. Comment prompt early. Show real proof.
Run `npx hyperframes check` before every render: it flags safe-zone, overlap, tiny text and short holds.
