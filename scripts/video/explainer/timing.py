"""timing.py <naam>: woordtijden (faster-whisper) en mondenergie per frame (30 fps) uit audio/<naam>.mp3 -> timing/<naam>.json"""
import json, subprocess, sys, numpy as np
from faster_whisper import WhisperModel
n = sys.argv[1]
raw = subprocess.run(['ffmpeg', '-v', 'error', '-i', f'audio/{n}.mp3', '-f', 'f32le', '-ac', '1', '-ar', '16000', '-'], capture_output=True).stdout
x = np.frombuffer(raw, dtype=np.float32)
m = WhisperModel('medium', device='cpu', compute_type='int8')
segs, _ = m.transcribe(x, language='en', word_timestamps=True)
words = [{'w': w.word.strip(), 's': round(w.start, 3), 'e': round(w.end, 3)} for s in segs for w in s.words]
hop = 16000 // 30
env = [float(np.sqrt(np.mean(x[i:i + hop] ** 2))) for i in range(0, len(x), hop)]
mx = max(env) or 1
import os; os.makedirs('timing', exist_ok=True)
json.dump({'words': words, 'env': [round(e / mx, 3) for e in env], 'dur': len(x) / 16000}, open(f'timing/{n}.json', 'w'))
print(n, len(words), 'woorden', round(len(x) / 16000, 1), 's'); print(' '.join(w['w'] for w in words))
