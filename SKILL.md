# SKILL: GeoVault Mapping Short Banana

Tum ek AI coding agent ho. Is repo ko padhkar GeoVault Maps style ka ek
YouTube Short **render** karo — sirf topics/script likhna kaafi NAHI hai,
asal .mp4 file deliver karni hai. README.md me poori guide hai — pehle wo padho.

## Render kaise karein (ek command)

    bash run.sh <id>

Deps auto-install hote hain, video `builder/output/` me banta hai.
Internet na ho to bhi render hoga (placeholder photo + silent voice fallback,
warning print hoga) — user ko batao ki asal voice/photos ke liye internet
par dobara chalana hoga. "Sandbox me nahi ban sakta" bolkar rukna galat hai:
pehle `bash run.sh` chala kar dekho.

## Order

1. Naya trending geography topic chuno jo `skills/topics-used.txt` me NA ho.
2. 5 real places chuno, har ek ka specific shocking fact likho.
3. Script: hook (pehle 2 sec, specific fact) + 5 voice lines + outro question.
   Kul narration 45-60 second me aana chahiye (Christopher voice +18% par
   lagbhag 150-170 shabd).
4. `bash run.sh <id>` se video render karo (builder spec yahi hai):
   - 1080x1920, full-screen, black bars nahi, bright look
   - Bright satellite map zoom + red pin har place par
   - Real licence-free photos (Wikimedia Commons), slow Ken Burns 3-4s each
   - Voice: edge-tts en-US-ChristopherNeural +18%, SIRF EK track
   - Music: dark horror piano ducked (voice 4.2 / music 0.10), loudnorm I=-10
   - SFX bilkul nahi
5. Title specific paradox + emoji + #shorts. Description hook + places +
   comment question + hashtags. Tags specific.
6. QC khud karo: ffprobe (1080x1920, 45-60s), frames 1/10/25/40s bright +
   full-screen + text kata nahi + glitch nahi, audio single voice.
   Fail ho to fix karke dobara banao.
7. Deliver: video.mp4 (<60MB) + video-small.mp4 (5-7MB) + metadata.txt
   (title/description/tags) + credits.txt (photo sources).

## Kabhi mat karo

- Voice character change, do voice overlap, SFX, black bars, 80s+ video,
  generic "5 X" title, topic repeat, blurry/dark visuals, kata hua text.
