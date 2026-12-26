"""1) blender --background --factory-startup --python sound_make.py   2) open http://127.0.0.1:8766 : it renders sound_synth.js and this script writes orilla/snd/*.mp3, then stops."""
import http.server, os, wave, tempfile, aud
H = os.path.dirname(os.path.abspath(__file__)); OUT = os.path.join(H, 'orilla', 'snd'); os.makedirs(OUT, exist_ok=True); RATE = {'music': 128000, 'waves': 96000, 'birds': 80000}; left = {'music', 'waves', 'wind', 'water', 'birds', 'night'}
PAGE = b"<!DOCTYPE html><title>sound</title><pre id=o>rendering...</pre><script src=synth.js></script><script>(async()=>{o.textContent=(await Promise.all(Object.keys(DRAW).map(make))).join('\\n')+'\\ndone'})()</script>"
class S(http.server.BaseHTTPRequestHandler):
    def do_GET(s):
        b = open(os.path.join(H, 'sound_synth.js'), 'rb').read() if s.path == '/synth.js' else PAGE; s.send_response(200); s.send_header('Content-Type', 'text/javascript' if s.path == '/synth.js' else 'text/html'); s.end_headers(); s.wfile.write(b)
    def do_POST(s):
        k, n = s.path.strip('/').split('/')
        if k not in left: s.send_error(404); return
        d = s.rfile.read(int(s.headers['Content-Length'])); w = os.path.join(tempfile.gettempdir(), 'orilla_' + k + '.wav')
        with wave.open(w, 'wb') as f: f.setnchannels(int(n)); f.setsampwidth(2); f.setframerate(44100); f.writeframes(d)
        aud.Sound(w).write(os.path.join(OUT, k + '.mp3'), 44100, int(n), aud.FORMAT_S16, aud.CONTAINER_MP3, aud.CODEC_MP3, RATE.get(k, 64000)); os.remove(w); left.discard(k); print('SND', k, os.path.getsize(os.path.join(OUT, k + '.mp3')), flush=True); s.send_response(200); s.end_headers()
    def log_message(s, *a): pass
srv = http.server.ThreadingHTTPServer(('127.0.0.1', 8766), S); srv.timeout = 1
while left: srv.handle_request()
import time; time.sleep(3); print('SND done', flush=True)
