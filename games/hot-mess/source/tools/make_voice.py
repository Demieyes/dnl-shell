"""The gator's lines: his voice out of his own talking clips (source/gator/say*.mp4, idle7.mp4), kept in step with the picture (nothing
trimmed from the front), evened out in level.   python3 games/hot-mess/source/tools/make_voice.py   (from the repo root)"""
import subprocess, os
G = 'games/hot-mess/'; os.makedirs(G + 'assets/audio', exist_ok=True)
CUT = {'saybig': 1.75}
for n in ('sayhi', 'idle7', 'sayone', 'sayshucks', 'saybonus', 'saybig', 'saymore', 'saymax'):
    t = CUT.get(n, 4.75); f = f'highpass=f=70,acompressor=threshold=-24dB:ratio=3:attack=6:release=120,loudnorm=I=-15:TP=-1.5:LRA=7,aresample=44100,alimiter=limit=0.63:level=0,afade=t=out:st={t - .12}:d=0.12'
    for ext, c in (('mp3', ['-c:a', 'libmp3lame', '-b:a', '128k']), ('webm', ['-c:a', 'libopus', '-b:a', '80k', '-ar', '48000'])):
        subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', f'{G}source/gator/{n}.mp4', '-vn', '-ac', '1', '-t', str(t), '-af', f, *c, f'{G}assets/audio/{n}.{ext}'], check=True)
    o = subprocess.run(['ffmpeg', '-i', f'{G}assets/audio/{n}.mp3', '-af', 'ebur128=peak=true', '-f', 'null', '-'], capture_output=True, text=True).stderr; print(n, [l.strip() for l in o.split('\n') if l.strip().startswith(('I:', 'Peak:'))][-2:], os.path.getsize(f'{G}assets/audio/{n}.mp3') // 1024, 'KB')
