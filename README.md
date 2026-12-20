# GeoVault Maps — Video Skill (Approved v7 Style)

## ⚡ AI AGENT: VIDEO RENDER KARNA HAI, SIRF TOPICS NAHI
Ek command: `bash run.sh` — deps auto-install + approved v7 style ka asal .mp4 render.
Output: `builder/output/story/video.mp4` + `video-small.mp4` + `thumb.jpg` + `metadata.json`.
Purana listicle builder sirf legacy hai: `bash run.sh legacy <id>`.

## Approved style (2026-12-20, user-approved — kabhi change mat karo)
- **Ek hi tagdi country story.** Numbering/list/5-places format BAND.
- **Animated satellite map** poori video: smooth pan/zoom (vibration/shake bilkul nahi),
  country/region bright solid fill, bade bold labels, neeche subtitle har line par.
- **Har boli hui cheez map par animation me dikhao** — jo voice bole, wahi usi moment
  map par hota dikhe (border draw, walker cross, coins pop, count-up, arrows, pins,
  flags wave, plane fly, lights on/off). Sirf bolna + static map = FAIL.
- **Voice pakki: Muse TTS 'Confident Trumpet'** har video me same, fast, pauses
  trimmed (line gap ~0.06s), SIRF EK voice track. Muse TTS na mile to fallback:
  strong energetic male voice (edge-tts en-US-GuyNeural +28% jaisa), fast, silence-trim.
  Christopher/Guy-slow/Boomy/deep-slow voice BAND. User ko fallback saaf batao.
- **Background music BAND.** SFX/khar-khar BAND. Sirf saaf voice.
- Format 1080x1920, 40-55s, full-screen, black bars nahi, bright satellite (ESRI tiles).
- Hook pehle 2 sec: specific paradox ("One island. Two countries. Zero border guards!").

## Tagda topic kaise chune (boring topic = channel down)
Topic me ek shocking paradox + map par dikhane layak visual hona chahiye.
**Tagde examples:** Saint Martin (ek island, France+Netherlands, zero guards),
Baarle (border ghar ke beech se), Aral Sea (samundar gayab), Africa do hisso me
toot raha hai, Lake Nyos (bina aag phati lake), Lesotho (desh ke andar desh),
Diomede (kal dikhta hai), Bir Tawil (koi desh nahi chahta).
**Reject karo:** generic list ("5 places..."), sirf size/timezone trivia bina story ke,
jo map par animate na ho sake, repeat topic (`skills/topics-used.txt` check karo).

## Animations menu (har video me zyada se zyada use karo)
Country fill sweep/fade, border line draw-on glowing tip ke saath, count-up numbers,
pins drop, flags wave, dashed route/arc draw, walker/vehicle dot trail ke saath,
coins/icons pop, arrows, pulsing rings (slow, shake nahi), particles (snow/lights/sea
sparkle), sun/moon travel, label fade+rise, subtitle panel, progress bar.
Camera: smootherstep ease + log-zoom, lagatar smooth — zoom-pulse/jitter BAND.

## Naya topic banana
`builder/story_render.py` approved Saint Martin reference renderer hai.
Naye topic ke liye: LINES (12-14 chhoti lines, har line = ek visual), polygons
(lon/lat), camera KEYS, aur har line ke liye ek animation scene isi pattern par banao.
Har line ke saamne likho ki map par kya dikhega — koi line bina visual ke nahi.
Example script: `examples/story.json`.

## QC checklist (delivery se pehle lazmi, glitch bilkul nahi)
1. ffprobe: 1080x1920, 40-55s, ek audio stream.
2. Har scene ka frame nikalo: label kata/overlap nahi, subtitle sync, fill ke neeche
   satellite dikhe (opaque blob nahi), koi glitch/white frame nahi.
3. Audio: ek voice, bada pause nahi, music nahi.
4. Small copy 5-7MB. Fail = fix karke dobara render, fail wala kabhi mat bhejo.

## SEO
Title: specific paradox + emoji + #shorts. Description: hook + comment question +
specific hashtags. Tags specific. Not made for kids, English (US), AI label ON.
