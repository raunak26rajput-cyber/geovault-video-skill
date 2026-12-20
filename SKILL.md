# SKILL: Make a GeoVault Approved v8 Video

Read README.md first. Render an actual .mp4 — writing only a topic/script is a FAIL.

1. Pick one strong single-story topic (README examples/reject rules; check for repeats).
2. Write 12-14 lines, then storyboard it second by second: EVERY second must bring something new on screen — a new highlight, border draw, route, arrow, pin drop, zoom punch, label pop, icon, number count-up, split comparison, or camera move. No dead second, no static hold, no repeated visual beat. Pack the frame with layered animations (map move + highlight + label + icon/arrow together), but keep every label readable and inside the frame.
3. Camera: fast, smooth right-left rotation throughout — sweep/rotate right, then left, alternating with each beat, with eased starts and stops. Speed is high, motion is silky: no shake, no vibration, no jerk, no sudden snap. Combine rotation with zoom-in/zoom-out punches so the map never sits still.
4. Everything spoken must appear as a map animation at the exact moment it is spoken: every place, border, route, distance, direction, number, date, and comparison gets highlighted, drawn, pointed to, or counted up on the map. Nothing may be spoken without being shown; text alone never substitutes for the map animation.
5. Voice: Muse TTS 'Confident Trumpet', exactly the same as before (fallback: energetic male, fast, silence-trimmed), one voice track only. Background music is OFF — no music bed, intro, outro, or sting at any point.
6. Watch the reference render with `bash run.sh`; build a new topic renderer following the `builder/story_render.py` pattern and render it.
7. Pass the README QC checklist, including a second-by-second check that something new happens every second and the right-left camera rotation stays fast and smooth. Any glitch/vibration/label-cut/dead second means fix + re-render.
8. Deliver video.mp4 + video-small.mp4 (5-7MB) + thumbnail + metadata.

Never do: numbering/list format, boring topic, background music, slow/deep voice, shake, static map, a dead second with nothing new, slow or jerky camera, speaking about something that is not shown in a map animation, repeating a topic.
