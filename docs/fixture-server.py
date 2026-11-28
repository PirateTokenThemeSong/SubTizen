"""Fixture Subsonic server for the README screenshots.

A small, curated library with generated cover art (diagonal gradients plus a
circle or two), so the screenshots show the app rather than placeholder grey.
Deterministic: the same ids always produce the same covers.
"""
import json
import math
import struct
import urllib.parse
import zlib
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

# (album, artist) — the library the earlier screenshots used, kept so the README
# reads as one continuous story.
LIB = [
    ('Golden Hour Static', 'Luna Park'),
    ('Midnight Transit', 'Velvet Harbor'),
    ('Paper Moons', 'The Night Owls'),
    ('Low Tide Letters', 'Maple & Ash'),
    ('Glasshouse', 'Coral Static'),
    ('Afterglow Avenue', 'Hollow Pines'),
    ('Parallel Summer', 'Luna Park'),
    ('Polaroid', 'Velvet Harbor'),
    ('Honey Season', 'Maple & Ash'),
    ('Tidepool', 'Coral Static'),
    ('Soft Machines', 'Neon Cartography'),
    ('Fever Dream', 'Hollow Pines'),
    ('Static Garden', 'Paper Satellites'),
    ('Night Swim', 'The Night Owls'),
    ('Amber Route', 'Amber Route'),
    ('Signal Fires', 'Paper Satellites'),
    ('Quiet Hours', 'Amber Route'),
    ('Velvet Static', 'Velvet Harbor'),
    ('Northern Lines', 'Neon Cartography'),
    ('Salt & Light', 'Luna Park'),
    ('Slow Rivers', 'Maple & Ash'),
    ('Half Remembered', 'The Night Owls'),
    ('Paper Satellites', 'Paper Satellites'),
    ('Long Way Round', 'Neon Cartography'),
]

SONGS = [
    'Nightfall', 'Harbour Lights', 'Slow Morning', 'Static Garden', 'Paper Moons',
    'Under the Arch', 'Low Tide', 'Golden Hour', 'Midnight Transit', 'Quiet Signal',
    'Afterglow', 'Night Bus', 'Soft Machines', 'Half Light', 'Long Way Round',
    'Northern Lines', 'Honey Season', 'Salt & Light', 'Slow Rivers', 'Velvet',
]


def hsl(h, s, lightness):
    c = (1 - abs(2 * lightness - 1)) * s
    hp = (h % 360) / 60.0
    x = c * (1 - abs(hp % 2 - 1))
    if hp < 1:
        r, g, b = c, x, 0
    elif hp < 2:
        r, g, b = x, c, 0
    elif hp < 3:
        r, g, b = 0, c, x
    elif hp < 4:
        r, g, b = 0, x, c
    elif hp < 5:
        r, g, b = x, 0, c
    else:
        r, g, b = c, 0, x
    m = lightness - c / 2
    return ((r + m) * 255, (g + m) * 255, (b + m) * 255)


def png(width, height, rgb_rows):
    def chunk(tag, data):
        return (struct.pack('>I', len(data)) + tag + data +
                struct.pack('>I', zlib.crc32(tag + data) & 0xFFFFFFFF))
    raw = b''.join(b'\x00' + bytes(rgb_rows[y]) for y in range(height))
    return (b'\x89PNG\r\n\x1a\n' +
            chunk(b'IHDR', struct.pack('>IIBBBBB', width, height, 8, 2, 0, 0, 0)) +
            chunk(b'IDAT', zlib.compress(raw, 6)) +
            chunk(b'IEND', b''))


COVERS = {}


def cover(seed, size=300):
    """Diagonal gradient + translucent circles, deterministic per seed."""
    key = (seed % 997, size)
    if key in COVERS:
        return COVERS[key]
    hue = (seed * 137) % 360
    a = hsl(hue, 0.58 + (seed % 4) * 0.05, 0.70 + (seed % 3) * 0.03)
    b = hsl((hue + 38 + seed % 50) % 360, 0.55, 0.46 + (seed % 3) * 0.04)
    cx1 = size * (0.28 + (seed % 5) * 0.09)
    cy1 = size * (0.30 + (seed % 7) * 0.06)
    r1 = size * (0.22 + (seed % 3) * 0.06)
    cx2 = size * (0.68 - (seed % 4) * 0.07)
    cy2 = size * (0.66 + (seed % 3) * 0.05)
    r2 = size * (0.10 + (seed % 4) * 0.04)
    span = 2.0 * (size - 1)
    rows = []
    for y in range(size):
        row = bytearray()
        for x in range(size):
            t = (x + y) / span
            px = [a[i] + (b[i] - a[i]) * t for i in range(3)]
            for cx, cy, r, alpha in ((cx1, cy1, r1, 0.30), (cx2, cy2, r2, 0.22)):
                d = math.hypot(x - cx, y - cy)
                if d <= r:
                    for i in range(3):
                        px[i] += (255 - px[i]) * alpha
            row += bytes((int(px[0]), int(px[1]), int(px[2])))
        rows.append(row)
    out = png(size, size, rows)
    COVERS[key] = out
    return out


def albums():
    out = []
    for i, (title, artist) in enumerate(LIB, start=1):
        out.append({
            'id': str(i), 'name': title, 'artist': artist, 'coverArt': 'al-%d' % i,
            'songCount': 8, 'duration': 2400, 'year': 1998 + (i * 3) % 26,
            'playCount': (i * 13) % 60,
            'created': '2026-%02d-%02dT00:00:00Z' % (1 + i % 12, 1 + i % 27),
            'musicFolderId': '1' if i % 5 else '2',
        })
    return out


def songs(album_id=1, count=8):
    out = []
    for i in range(count):
        idx = (int(album_id) + i) % len(SONGS)
        album = LIB[(int(album_id) - 1) % len(LIB)]
        out.append({
            'id': 's%d-%d' % (album_id, i), 'parent': str(album_id), 'track': i + 1,
            'title': SONGS[idx], 'artist': album[1], 'album': album[0],
            'coverArt': 'sg-%s-%d' % (album_id, i), 'playCount': (i * 7) % 40,
            'duration': 180 + (i * 11) % 120,
            'starred': '2026-02-%02dT10:00:00Z' % (1 + i % 20),
        })
    return out


class H(BaseHTTPRequestHandler):
    def send(self, body, ctype='application/json'):
        self.send_response(200)
        self.send_header('Content-Type', ctype)
        self.send_header('Access-Control-Allow-Origin', '*')
        self.send_header('Content-Length', str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def do_GET(self):
        url = urllib.parse.urlparse(self.path)
        method = url.path.rsplit('/', 1)[-1]
        q = urllib.parse.parse_qs(url.query)
        folder = q.get('musicFolderId', [None])[0]
        r = {'status': 'ok', 'version': '1.16.1'}
        items = [a for a in albums() if folder is None or a['musicFolderId'] == folder]

        if method.startswith('getCoverArt'):
            cid = q.get('id', ['al-1'])[0]
            seed = abs(hash(cid)) % 997 if False else sum(ord(c) * (i + 1) for i, c in enumerate(cid))
            size = int(q.get('size', ['300'])[0] or 300)
            self.send(cover(seed, min(size, 300)), 'image/png')
            return
        if method.startswith('getMusicFolders'):
            r['musicFolders'] = {'musicFolder': [{'id': '1', 'name': 'Music'},
                                                 {'id': '2', 'name': 'Archives'}]}
        elif method.startswith('getAlbumList2'):
            kind = q.get('type', ['alphabeticalByName'])[0]
            size = int(q.get('size', ['50'])[0])
            offset = int(q.get('offset', ['0'])[0])
            if kind == 'alphabeticalByArtist':
                items.sort(key=lambda a: (a['artist'].lower(), a['name'].lower()))
            elif kind == 'newest':
                items.sort(key=lambda a: (a['created'], a['name']), reverse=True)
            elif kind == 'highest':
                items.sort(key=lambda a: (-a['playCount'], a['name'].lower()))
            else:
                items.sort(key=lambda a: a['name'].lower())
            r['albumList2'] = {'album': items[offset:offset + size]}
        elif method.startswith('search3'):
            query = (q.get('query', [''])[0] or '').lower()
            if query:
                hits = [a for a in items
                        if query in a['name'].lower() or query in a['artist'].lower()]
                found = songs(1)
            else:
                # An empty query is the Top Picks pool: every song, ranked client-side.
                hits = []
                found = []
                for album_id in range(1, len(LIB) + 1):
                    found.extend(songs(album_id, 4))
            r['searchResult3'] = {'album': hits[:20], 'song': found}
        elif method.startswith('getStarred2'):
            r['starred2'] = {'song': songs(3) + songs(7)}
        elif method.startswith('getArtists'):
            names = sorted({a['artist'] for a in items}, key=str.lower)
            buckets = {}
            for name in names:
                buckets.setdefault(name[0].upper(), []).append({
                    'id': name, 'name': name, 'coverArt': 'ar-' + name,
                    'albumCount': len([a for a in items if a['artist'] == name])})
            r['artists'] = {'index': [{'name': k, 'artist': v}
                                      for k, v in sorted(buckets.items())]}
        elif method.startswith('getAlbum'):
            aid = int(q.get('id', ['1'])[0])
            album = albums()[aid - 1]
            r['album'] = {'id': str(aid), 'name': album['name'],
                          'artist': album['artist'], 'coverArt': album['coverArt'],
                          'song': songs(aid)}
        elif method.startswith('getPlaylists'):
            r['playlists'] = {'playlist': [
                {'id': 'p1', 'name': 'Late Night Drive', 'owner': 'you',
                 'songCount': 24, 'coverArt': 'al-2'},
                {'id': 'p2', 'name': 'Sunday Morning', 'owner': 'you',
                 'songCount': 18, 'coverArt': 'al-9'}]}
        self.send(json.dumps({'subsonic-response': r}).encode())

    def log_message(self, *a):
        pass


ThreadingHTTPServer(('127.0.0.1', 4594), H).serve_forever()
