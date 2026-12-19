# CLAUDE.md

## Farmllower (팔로팜) reels — subtitle defaults

When making subtitled reel videos, ALWAYS (standing request from the owner):
- **Motion graphics on**: lines pop in with a stagger, highlighted words light up yellow with
  sparkles, and the final call-to-action line pulses.
- **Large subtitles**: hook ~132px, middle ~104px, ending ~106px with the CTA line up to 140px
  (auto-shrunk only to keep clear of the right-side Instagram buttons).
- Bold white Korean (Noto Sans CJK KR Black) with a dark green outline; highlights in warm yellow.
- Keep the right ~150px and bottom ~370px clear; don't cover 팜이, the crops or the box.
- Keep cuts, speed and the original audio unless asked otherwise (copy audio with `-c:a copy`).
- Align subtitle in/out to the actual narration (silence detection) when timecodes are given.

Tool: `scripts/reels/make_subs.py spec.json out.ass` (see the docstring; example spec in
`scripts/reels/specs/`). Render: `ffmpeg -i in.mp4 -vf ass=out.ass -c:v libx264 -crf 16
-preset slow -pix_fmt yuv420p -c:a copy out.mp4`. Needs `fonts-noto-cjk` installed.
Outputs go in `output/`.
