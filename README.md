# GeoVault Maps — Video Skill (Approved v8 Style)

## AI AGENT: RENDER THE VIDEO, NOT JUST TOPICS
One command: `bash run.sh` — auto-installs dependencies and renders a real .mp4 in the approved v8 style.
Output: `builder/output/story/video.mp4` + `video-small.mp4` + `thumb.jpg` + `metadata.json`.
The old listicle builder is legacy only: `bash run.sh legacy <id>`.

## Approved v8 style (2026-12-20, user-approved — never change it)
- **One strong country story.** Numbering/list/"5 places" format is banned.
- **Animations everywhere, something new every second.** The frame is packed with layered map animations from start to finish. Every single second must introduce something new — a new highlight, border draw, route, arrow, pin drop, zoom punch, label pop, icon, count-up, split comparison, or camera move. No dead second, no static hold, no repeated visual beat. Layer animations together (camera move + highlight + label + icon/arrow at once) while keeping every label bold, readable, and inside the frame.
- **Camera: fast, smooth right-left rotation.** The camera continuously sweeps/rotates right, then left, alternating with each beat, at high speed with eased (smootherstep) starts and stops and log-zoom punches. Fast but silky: no shake, no vibration, no jitter, no sudden snap. The map never sits still.
- **Everything spoken appears as a map animation.** Whatever the voice says is shown happening on the map at that exact moment — every place, border, route, distance, direction, number, date, and comparison is highlighted, drawn, pointed to, or counted up (border draw, walker crossing, coins popping, count-ups, arrows, pins, waving flags, flying plane, lights on/off). Speaking over a static map, or showing text instead of the map animation, is a FAIL. Animated satellite map for the whole video, bright solid country/region fill, big bold labels, subtitle on every line.
- **Voice is fixed: Muse TTS 'Confident Trumpet'**, the same in every video, fast, pauses trimmed (line gap ~0.06s), exactly ONE voice track. If Muse TTS is unavailable, fallback: strong energetic male voice (like edge-tts en-US-GuyNeural +28%), fast, silence-trimmed. Christopher/Guy-slow/Boomy/deep-slow voices are banned. Tell the user clearly if the fallback is used.
- **Background music is OFF.** No music bed, intro, outro, or sting. SFX/scratch sounds are also banned. Clean voice only.
- Format 1080x1920, 40-55s, full-screen, no black bars, bright satellite (ESRI tiles).
- Hook in the first 2 seconds: a specific paradox ("One island. Two countries. Zero border guards!").

## Choosing a strong topic (a boring topic kills the channel)
The topic needs one shocking paradox plus a visual that can be shown on the map.
**Strong examples:** Saint Martin (one island, France + Netherlands, zero guards), Baarle (border through the middle of houses), Aral Sea (a sea that vanished), Africa splitting in two, Lake Nyos (a lake that erupted without fire), Lesotho (a country inside a country), Diomede (tomorrow is visible), Bir Tawil (land no country wants).
**Reject:** generic lists ("5 places..."), size/timezone trivia with no story, anything that cannot be animated on the map, repeat topics (check `skills/topics-used.txt`).

## Animations menu (use as many as possible in every video)
Country fill sweep/fade, border line draw-on with a glowing tip, count-up numbers, pin drops, waving flags, dashed route/arc draw, walker/vehicle dot with trail, coin/icon pops, arrows, pulsing rings (smooth, no shake), particles (snow/lights/sea sparkle), sun/moon travel, label fade-and-rise, split-screen comparisons, zoom punches, subtitle panel, progress bar.
Camera: fast smooth right-left rotation with smootherstep easing + log-zoom, alternating direction every beat — shake/jitter/snap are banned.

## Making a new topic
`builder/story_render.py` is the approved Saint Martin reference renderer.
For a new topic, build LINES (12-14 short lines, every line = one visual), polygons (lon/lat), camera KEYS, and one animation scene per line following the same pattern.
Storyboard second by second before rendering: write what new thing appears on the map in every second, and which way the camera rotates. No line and no second may be without a visual. Example script: `examples/story.json`.

## QC checklist (mandatory before delivery, zero glitches)
1. ffprobe: 1080x1920, 40-55s, one audio stream.
2. Extract a frame from every second: something new must be happening in each one; no label cut off or overlapping, subtitles in sync, satellite visible under the fill (no opaque blob), no glitch/white frame.
3. Camera check: right-left rotation is fast and smooth throughout — no shake, vibration, jitter, or dead still moment.
4. Sync check: everything spoken is shown as a map animation at that moment; nothing is only spoken or only written.
5. Audio: one Confident Trumpet voice, no long pauses, no background music.
6. Small copy 5-7MB. Fail = fix and re-render; never send a failed render.

## SEO
Title: specific paradox + emoji + #shorts. Description: hook + comment question + specific hashtags. Specific tags. Not made for kids, English (US), AI label ON.
