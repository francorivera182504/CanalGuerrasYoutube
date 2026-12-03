"""Create and validate the local, under-10-MB upload copy. Never uploads."""
import json
import subprocess
from pathlib import Path

HERE = Path(__file__).resolve().parent
OUT = HERE.parents[2] / 'Render' / 'Shorts'
MASTER = OUT / 'S19_President.mp4'
UPLOAD = OUT / 'S19_upload.mp4'

def probe(path):
    return json.loads(subprocess.check_output([
        'ffprobe', '-v', 'error', '-show_format', '-show_streams',
        '-of', 'json', str(path)], text=True))

for crf, cap in [(26, []), (27, ['-maxrate', '1400k', '-bufsize', '2800k'])]:
    subprocess.run(['ffmpeg', '-y', '-loglevel', 'error', '-i', str(MASTER),
                    '-map', '0:v:0', '-map', '0:a:0', '-c:v', 'libx264',
                    '-preset', 'slow', '-crf', str(crf), '-pix_fmt', 'yuv420p',
                    '-tune', 'animation', *cap, '-c:a', 'aac', '-b:a', '128k',
                    '-movflags', '+faststart', str(UPLOAD)], check=True)
    if UPLOAD.stat().st_size < 10_000_000:
        break
assert UPLOAD.stat().st_size < 10_000_000, 'Upload exceeds 10 MB'
data = json.loads((HERE / 'validation.json').read_text())
data['export_crf'] = crf
data['exports'] = {}
for path in [MASTER, UPLOAD]:
    info = probe(path)
    video = next(s for s in info['streams'] if s['codec_type'] == 'video')
    audio = next(s for s in info['streams'] if s['codec_type'] == 'audio')
    duration = float(info['format']['duration'])
    assert 44.5 <= duration <= 55, duration
    last_word=max(w["e"] for w in json.loads((HERE / "timeline.json").read_text())["words"])
    assert duration-last_word <= 1.2+1/30, (duration,last_word)
    assert (video['width'], video['height']) == (1080, 1920)
    assert video['codec_name'] == 'h264' and video['pix_fmt'] == 'yuv420p'
    assert audio['codec_name'] == 'aac'
    # Decode every packet to catch incomplete or corrupt exports.
    subprocess.run(['ffmpeg', '-v', 'error', '-xerror', '-i', str(path),
                    '-f', 'null', '-'], check=True)
    data['exports'][path.name] = {
        'path': str(path), 'bytes': path.stat().st_size,
        'duration_seconds': duration, 'width': video['width'],
        'height': video['height'], 'fps': video['r_frame_rate'],
        'video': video['codec_name'], 'pixel_format': video['pix_fmt'],
        'audio': audio['codec_name'], 'full_decode': 'passed'}
(HERE / 'validation.json').write_text(json.dumps(data, indent=2), encoding='utf-8')
print(json.dumps(data['exports'], indent=2))
