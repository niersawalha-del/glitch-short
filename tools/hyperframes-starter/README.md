# GlitchTool Shorts: HyperFrames starter

HyperFrames (open source, free) renders HTML + GSAP animation to MP4 on your own machine.
Tested Dec 13, 2026: a 4 s 1080x1920 hook rendered in about 8 s, with smoother easing, real glow
and blur, and a built-in check for the Shorts/Reels safe zone. It replaces the slower PIL frame
renderer for motion graphics.

## Use
    npm install
    npx hyperframes check     # lint, layout, safe zone
    npx hyperframes render -o out.mp4
Set DO_NOT_TRACK=1 to skip usage telemetry.
Optional on a new machine: `npx hyperframes skills update` installs the HyperFrames skills for Claude.

## Rules for every GlitchTool Short (from the Dec 13 review)
- Frame 0 is the hook: the result, a face/GLITCH, or one bold line already on screen. Never a dark, empty or slow start.
- Something changes every 1-2 s; a new beat every 2-4 s.
- 20-25 s, one idea, few names. Payoff before the swipe.
- Words inside the safe box: 288-1248 px down, 120-888 px across.
- A reason to comment early (a one-word keyword or an A/B choice), not only at the end.
- Show real proof: the screen, the render, the result (like the reels from mr.pynk and with.bassam).

index.html here is the "AI hid its thoughts" hook test.
