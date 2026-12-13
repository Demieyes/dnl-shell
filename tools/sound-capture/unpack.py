# Opens a .dnlcap file from hook.js into a folder: mix0.webm, log.json and every decoded sound as a WAV
# named after its source file. Study material only.
#   python3 -I unpack.py <file.dnlcap> <out dir>
import json, os, struct, sys, wave
src, out = sys.argv[1], sys.argv[2]
os.makedirs(os.path.join(out, 'sounds'), exist_ok=True)
data = open(src, 'rb').read()
n = struct.unpack('<I', data[:4])[0]
parts = json.loads(data[4:4 + n])
pos = 4 + n
blobs = {}
for part in parts:
    blobs[part['name']] = data[pos:pos + part['size']]
    pos += part['size']
for name, blob in blobs.items():
    if name != 'sounds.pcm':
        open(os.path.join(out, name), 'wb').write(blob)
log = json.loads(blobs['log.json'])
pcm = blobs.get('sounds.pcm', b'')
seen = {}
for f in log['files']:
    if 'pcm' not in f:
        continue
    base = os.path.splitext(f['name'])[0] or f'sound{f["id"]}'
    seen[base] = seen.get(base, 0) + 1
    name = base if seen[base] == 1 else f'{base}-{seen[base]}'
    f['wav'] = f'sounds/{name}.wav'
    chunk = pcm[f['pcm']['offset']:f['pcm']['offset'] + f['pcm']['samples'] * 2]
    with wave.open(os.path.join(out, f['wav']), 'wb') as w:
        w.setnchannels(1); w.setsampwidth(2); w.setframerate(22050); w.writeframes(chunk)
json.dump(log, open(os.path.join(out, 'log.json'), 'w'), indent=1)
print(len(log['files']), 'sounds,', len(log['plays']), 'plays,', len(log['marks']), 'marks ->', out)
