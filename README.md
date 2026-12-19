# GeoVault Maps — Video Skill + Full Guide

## ⚡ AI AGENT: PEHLE YE PADHO — VIDEO RENDER KARNA HAI, SIRF TOPICS NAHI LIKHNE

Tumhara kaam **asal .mp4 video banana** hai. Sirf topics.json likhkar rukna FAIL hai.

**Ek command me sab hota hai** (deps auto-install + render):

    bash run.sh

Ye `builder/topics.json` ke pehle topic ka video banata hai.
Output: `builder/output/videoNN.mp4` + `videoNN-small.mp4` + thumbnail + metadata json.

Naya topic banana ho to `builder/topics.json` me nayi entry jodo (schema neeche /
`examples/topics.json` me ready example hai), phir `bash run.sh <id>` chalao.

**Internet nahi hai sandbox me?** Phir bhi render chalega:
- Photos na milein to builder bright placeholder image use karega (warning print hoga).
- edge-tts fail ho to silent voice fallback lagega (warning print hoga) —
  video ban jayega, lekin asal Christopher voice ke liye internet wale
  machine par dobara chalana hoga. User ko ye saaf batao, chhupao mat.
- Map (world.geojson) aur font repo me bundled hain, kuch download nahi chahiye.

Sirf ffmpeg + python3 machine par hona chahiye; baaki sab run.sh khud karega.

---

Ye repo GeoVault Maps (@GeoVaultDaily) YouTube channel ke daily mapping Shorts banane ki
poori skill aur guide hai. Kisi bhi AI coding agent ko ye repo de do — wo isi style me
video bana dega.

## Video kaisa hota hai (final style — ye kabhi change mat karo)

- **Format:** Vertical 1080x1920, 45-60 second, sharp HD, full-screen.
  Upar-neeche black bars/box BILKUL NAHI. Text sirf stroke/shadow ke saath visual par.
- **Topic:** Ek video = ek bada idea / specific paradox. Trending geography topic,
  English, USA audience. Pehle 2 second me specific fact wala HOOK
  (generic "watch till the end" kabhi nahi). Pehla frame bright, bada subject,
  3-4 shabd ka bada text.
- **Structure:** Hook intro -> 5 places (countdown style, "PLACE 1/5" dots ke saath)
  -> outro comment question. Har place: bright satellite map zoom + red pin,
  phir real photos slow Ken Burns zoom/pan 3-4 second each. Static image kabhi nahi,
  jitter kabhi nahi. Video overall thoda fast, boring nahi.
- **Voice (pakki):** edge-tts `en-US-ChristopherNeural`, rate `+18%`.
  Har video me bilkul same voice character. SIRF EK voice track — overlap kabhi nahi.
  Narration continuous, bina ruke. Voice sabse main aur sabse tez/loud.
- **Music (pakki):** Music A — dark horror piano, voice ke neeche ducked
  (builder me voice volume 4.2 / music volume 0.10), loudnorm I=-10.
  Phone speaker par sunai dena chahiye.
- **SFX BILKUL BAND:** boom/whoosh/wind/whisper/noise/khar-khar kuch nahi.
  Sirf saaf voice + Music A.
- **Images:** Licence-free real photos (Wikimedia Commons CC/public domain),
  high-res (1500px+ wide prefer), blurry reject. Full-screen cover-crop 1080x1920.
- **Map:** Bright satellite map (ESRI World Imagery style), zoom + red pin,
  realistic, zero glitch. Dark satellite + khaali red circle nahi.
- **Text:** On-screen text chhota, frame ke andar margin ke saath, kata hua kabhi nahi.

## Title / Description / Tags (SEO)

- Title: specific paradox/sawal + emoji + `#shorts`.
  Example: `This Lake Is Bright Pink 😱 #shorts`
  Generic "5 X 😱🌍" formula BAND hai — title sabse tagdi jagah par rakho.
- Description: pehli line hook, phir "In this video:" places list,
  phir comment question, phir hashtags.
- Tags: specific (jagah ke naam), generic spam tags (viral/trending/usa) nahi.
- Upload settings: Not made for kids, English (US), AI-generated content label ON,
  tagda thumbnail (bright photo + bada text + red circle).

## Kaise banaye (builder)

`builder/builder.py` asal production builder hai.

Sabse asaan: repo root se `bash run.sh <id>` — venv + deps (numpy, Pillow,
edge-tts) auto-install, phir render. Sirf ffmpeg + python3 pehle se chahiye.

Manual tareeqa: `pip install -r requirements.txt` phir
`python3 builder/builder.py <id>`.

1. `builder/topics.json` me entry banao — id, topic, head1, head2, thumb1,
   thumb2, hook, hook_card, outro, 5 places (country, lon, lat, title, sub,
   fact, caps, voice, search), yt_title, description, tags.
   Ready example: `examples/topics.json` (wahi builder/topics.json me bhi hai).
2. Chalao: `bash run.sh <id>` — video `builder/output/video<id>.mp4` me banega,
   saath me `video<id>-small.mp4` (chat copy), thumbnail aur metadata json.
3. Output folder badalna ho to `GEOVAULT_OUT=/path bash run.sh <id>`.

## QC — delivery se pehle LAZMI check

1. ffprobe: 1080x1920, duration 45-60s, audio hai.
2. Frames 1s / 10s / 25s / 40s nikaal kar dekho: bright, full-screen,
   black bar nahi, text kata nahi, glitch frame nahi.
3. Audio: ek hi voice track, overlap nahi, music sunai de, khar-khar nahi.
4. File size: main video 60MB se kam, small copy 5-7MB.
5. Ek bhi check fail = video dobara banao, fail wala kabhi mat bhejo/upload karo.

## Galtiyaan jo pehle ho chuki hain (dobara mat karo)

- Hook text frame se kata hua (margin + wrap lazmi).
- Neeche khaali dark band (image full 1080x1920 cover honi chahiye).
- Beech me white glitch frame (har frame exact 1080x1920 hona chahiye).
- Do voice overlap (sirf ek track).
- 80+ second lambi video (45-60s pakka).
- 500MB file (crf 20-23, maxrate cap).
- Topic repeat (topics-used list check karo — `skills/topics-used.txt`).

## Files

- `SKILL.md` — AI agent ke liye ek-page instruction (pehle ye padho).
- `skills/` — asal skill files jinse ye style bana hai.
- `run.sh` — one-command setup + render (AI agent yahi chalaye).
- `builder/builder.py` — production builder code (portable, offline fallback ke saath).
- `builder/topics.json` — ready-to-render example topic.
- `builder/world.geojson`, `builder/assets/` — bundled map + font.
- `examples/` — example topics + metadata.
