import json
import time
import uuid
import random
import threading
from pathlib import Path
from urllib.parse import urlparse
from http.server import ThreadingHTTPServer, BaseHTTPRequestHandler

ROOT = Path(__file__).parent
INDEX = (ROOT / 'index.html').read_bytes()
HOST = '0.0.0.0'
PORT = 8000
STALE_SECONDS = 5.0
RESPAWN_HP = 100

players = {}
lock = threading.Lock()


def now():
    return time.time()


def cleanup_players():
    cutoff = now() - STALE_SECONDS
    for pid in [pid for pid, p in players.items() if p.get('time', 0) < cutoff]:
        players.pop(pid, None)


def random_spawn():
    return [2.5 + random.random() * 11.0, 2.5 + random.random() * 11.0]


class Handler(BaseHTTPRequestHandler):
    def log_message(self, format, *args):
        return

    def _send(self, code=200, content_type='application/json; charset=utf-8', body=b''):
        self.send_response(code)
        self.send_header('Content-Type', content_type)
        self.send_header('Cache-Control', 'no-store')
        self.send_header('Access-Control-Allow-Origin', '*')
        self.send_header('Access-Control-Allow-Headers', 'Content-Type')
        self.end_headers()
        self.wfile.write(body)

    def do_OPTIONS(self):
        self.send_response(204)
        self.send_header('Access-Control-Allow-Origin', '*')
        self.send_header('Access-Control-Allow-Headers', 'Content-Type')
        self.send_header('Access-Control-Allow-Methods', 'GET, POST, OPTIONS')
        self.end_headers()

    def do_GET(self):
        parsed = urlparse(self.path)
        if parsed.path in ('/', '/index.html'):
            self._send(200, 'text/html; charset=utf-8', INDEX)
            return
        self._send(404, body=b'{"error":"not found"}')

    def do_POST(self):
        parsed = urlparse(self.path)
        length = int(self.headers.get('Content-Length', '0') or '0')
        raw = self.rfile.read(length) if length else b'{}'
        try:
            data = json.loads(raw.decode('utf-8') or '{}')
        except Exception:
            data = {}

        if parsed.path == '/join':
            pid = uuid.uuid4().hex[:10]
            spawn = random_spawn()
            with lock:
                players[pid] = {
                    'id': pid,
                    'x': spawn[0],
                    'y': spawn[1],
                    'a': 0.0,
                    'hp': RESPAWN_HP,
                    'crouch': False,
                    'time': now()
                }
            self._send(200, body=json.dumps({'id': pid, 'spawn': spawn, 'hp': RESPAWN_HP}).encode('utf-8'))
            return

        if parsed.path == '/update':
            pid = data.get('id', '')
            with lock:
                cleanup_players()
                if pid in players:
                    p = players[pid]
                    p['x'] = float(data.get('x', p['x']))
                    p['y'] = float(data.get('y', p['y']))
                    p['a'] = float(data.get('a', p['a']))
                    p['hp'] = int(max(0, min(RESPAWN_HP, data.get('hp', p['hp']))))
                    p['crouch'] = bool(data.get('crouch', p.get('crouch', False)))
                    p['time'] = now()
                snapshot = {'players': list(players.values())}
            self._send(200, body=json.dumps(snapshot).encode('utf-8'))
            return

        if parsed.path == '/shoot':
            shooter = data.get('id', '')
            target = data.get('targetId', '')
            result = {'ok': True}
            with lock:
                cleanup_players()
                if shooter in players and target in players and shooter != target:
                    tp = players[target]
                    tp['hp'] = max(0, int(tp.get('hp', RESPAWN_HP)) - 25)
                    result['targetHp'] = tp['hp']
                    if tp['hp'] <= 0:
                        sx, sy = random_spawn()
                        tp['x'] = sx
                        tp['y'] = sy
                        tp['hp'] = RESPAWN_HP
                        tp['time'] = now()
                        result['respawn'] = {'id': target, 'x': sx, 'y': sy, 'hp': tp['hp']}
            self._send(200, body=json.dumps(result).encode('utf-8'))
            return

        self._send(404, body=b'{"error":"not found"}')


def main():
    server = ThreadingHTTPServer((HOST, PORT), Handler)
    print(f'Pool noodle LAN server running on http://0.0.0.0:{PORT}')
    print('Host opens http://localhost:8000')
    print('Other devices on the same Wi-Fi open http://HOST_IP:8000')
    server.serve_forever()


if __name__ == '__main__':
    main()
