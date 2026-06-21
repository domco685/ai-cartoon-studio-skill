# Voice (ElevenLabs)

- <CHARACTER_NAME> voice id: **`<ELEVENLABS_VOICE_ID>`**, model **`eleven_v3`**, format `mp3_44100_128`.
- Delivery tags (v3): `[cheerful] [hushed] [curious] [sad] [excited] [warm] [confident]
  [sheepish] [pause] [gasps]`. Elongate sounds in spelling ("Hiyaaa", "aaaall").
- Pacing ≈ 11 words / 10s with tags+pauses. Keep each shot ≤ ~13s. Long `...` ellipses read
  as real pauses (and are the main lip-sync risk later).

## Generate all shot lines (run from project root)
```bash
set -a; . ./.env; set +a   # ELEVENLABS_API_KEY (re-add if a linter cleared it)
python3 - <<'PY'
import os, json, urllib.request
KEY=os.environ["ELEVENLABS_API_KEY"]; VOICE="<ELEVENLABS_VOICE_ID>"; OUT="<EPDIR>/audio"
shots = { "shot01": "[cheerful] <SIGNATURE_GREETING> ...", }  # fill per script
import os; os.makedirs(OUT, exist_ok=True)
for n,t in shots.items():
    body=json.dumps({"text":t,"model_id":"eleven_v3"}).encode()
    req=urllib.request.Request(
        f"https://api.elevenlabs.io/v1/text-to-speech/{VOICE}?output_format=mp3_44100_128",
        data=body, method="POST",
        headers={"xi-api-key":KEY,"Content-Type":"application/json"})
    open(f"{OUT}/{n}.mp3","wb").write(urllib.request.urlopen(req).read()); print(n,"ok")
PY
for f in <EPDIR>/audio/shot*.mp3; do printf "%s " "$f"; afinfo "$f"|grep "estimated duration"; done
```

## Sound effects (e.g., wink chime)
```bash
curl -s -X POST "https://api.elevenlabs.io/v1/sound-generation" \
  -H "xi-api-key: $ELEVENLABS_API_KEY" -H "Content-Type: application/json" \
  -d '{"text":"short cute magical sparkle wink chime","duration_seconds":1.2}' -o audio/wink-chime.mp3
```
Reuse the same voice id forever so <CHARACTER_NAME> sounds identical across episodes.
