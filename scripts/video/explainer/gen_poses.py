"""gen_poses.py: maakt een klei-personage in meerdere standen met Gemini (gratis sleutel). Eerst de basis, daarna elke stand met de basis als referentie."""
import base64, json, os, re, sys, urllib.request
KEY = re.sub(r'^[A-Za-z_]*=', '', open(os.path.expanduser('~/.omnivaleur/gemini-gratis.txt')).read().strip())
MODEL = os.environ.get('GEMODEL', 'gemini-2.5-flash-image')
URL = f"https://generativelanguage.googleapis.com/v1beta/models/{MODEL}:generateContent?key={KEY}"
STYLE = ("Handmade claymation stop-motion character, plasticine texture with visible fingerprints, slightly lumpy, soft studio lighting. "
         "Friendly young man, messy dark brown hair, big round eyes, mustard-yellow chunky knit sweater, white collar. "
         "Waist-up, centered, facing the camera, on a plain flat light-grey background, nothing else in the frame, no text.")
POSES = {
  'base': "Standing relaxed, arms hanging naturally, mouth slightly open as if starting to talk.",
  'arms-wide': "Both arms stretched wide open to the sides, eyebrows raised, mouth open in surprise.",
  'serious': "Hands clasped together in front of his belly, serious worried expression, mouth slightly open.",
  'knowing': "One hand in his trouser pocket, the other hand relaxed, a knowing slightly smug smile, mouth slightly open.",
  'shrug': "Both palms turned up in a shrug, eyebrows raised, mouth open mid-sentence.",
  'point': "One arm stretched toward the camera, index finger pointing straight at the viewer, confident smile, mouth open.",
  'thumbs-up': "Thumbs up with one hand, big happy smile, eyes bright.",
  'chest': "One hand placed flat on his own chest, explaining sincerely, mouth open.",
}
def call(parts):
    body = json.dumps({"contents": [{"parts": parts}], "generationConfig": {"responseModalities": ["IMAGE"]}}).encode()
    req = urllib.request.Request(URL, data=body, headers={"content-type": "application/json"})
    d = json.load(urllib.request.urlopen(req, timeout=180))
    for p in d['candidates'][0]['content']['parts']:
        if 'inlineData' in p: return base64.b64decode(p['inlineData']['data'])
    raise SystemExit('geen beeld: ' + json.dumps(d)[:400])
only = sys.argv[1:] or list(POSES)
for n in only:
    out = f'poses/{n}.png'
    if os.path.exists(out): continue
    if n == 'base': parts = [{"text": STYLE + " " + POSES[n]}]
    else:
        ref = base64.b64encode(open('poses/base.png', 'rb').read()).decode()
        parts = [{"inlineData": {"mimeType": "image/png", "data": ref}}, {"text": "Same exact character, same clay style, same sweater, same face, same background and framing. New pose: " + POSES[n] + " No text."}]
    img = call(parts); open(out, 'wb').write(img); print('ok', out, flush=True)
