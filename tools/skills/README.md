# Skills for GlitchTool motion

## reanimate (MIT, by Niaz Morshed, github.com/NiazMorshed2007/reanimate)
Copies the motion of a reference (mp4, gif, screen recording, website) into our HyperFrames project,
then films the copy and compares frame by frame until timing and easing match.
Copy of skills/reanimate as installed Dec 13, 2026 (see its LICENSE).

On your PC (Mac/Linux; Windows via WSL): `npx skills add NiazMorshed2007/reanimate -g -a claude-code`,
then restart Claude Code. Needs Bun (`npm install -g bun`); the first run downloads ~250 MB.
Use: `/reanimate the motion in reel.mp4 from 0:02 to 0:05, into tools/glitch-motion-kit/index.html. Keep our words, colours and font.`

Cloud sessions: Playwright's own Chromium download is blocked there. After HyperFrames has rendered once,
link its Chrome where Playwright looks:
    mkdir -p /opt/pw-browsers/chromium_headless_shell-1248
    ln -sfn ~/.cache/hyperframes/chrome/chrome-headless-shell/linux-*/chrome-headless-shell-linux64 \
      /opt/pw-browsers/chromium_headless_shell-1248/chrome-headless-shell-linux64
    bash ~/.claude/skills/reanimate/scripts/setup.sh   # prints "ready"

## HyperFrames skills
`npx hyperframes skills update` installs them (hyperframes, cli, registry with ~450 blocks, media-use,
reverse-any-video, style-sampling).
