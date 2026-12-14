"""Publica los MP4 de las cuatro series de las 21 h, sin acceso a las redes."""
import hashlib
import json
import shutil
import subprocess
import sys
import venv
from datetime import date
from pathlib import Path

BASE = Path(__file__).resolve().parent
FIRST = date(2026, 12, 14)
START = {
    'clavalo': '618635ba92b32ca881d5883c22d2a5414172fae656f39ae40a4bc69efd8c9323',
    'ojo': 'a1bdbe0c7877716d8e0879423d2ba5f1f658d3f1e43f5ba4d6592a1c5c379639',
    'quiz': 'c8d92065750f86f9114cc5c82480b021c0b0d7b3c56335ae3cb17a78c354bf67',
    'ciencia': '4df4b9a639c5a142c995c654328981ed468eb3b199d5a80e634c4ca026f3460f',
}

def python_for_render():
    path = BASE / '.venv-night'
    venv.create(path, with_pip=True)
    python = str(path / 'bin' / 'python')
    subprocess.run([python, '-m', 'pip', 'install', '--only-binary=:all:',
                    'Pillow==11.3.0', 'numpy==2.2.6', 'imageio-ffmpeg==0.6.0'], check=True)
    return python

def edition(day):
    if day < FIRST:
        raise ValueError('Fecha anterior al estreno')
    target = BASE / 'public' / 'retos' / day.isoformat()
    target.mkdir(exist_ok=True, parents=True)
    if day != FIRST:
        subprocess.run([python_for_render(), str(BASE / 'nightly.py'), day.isoformat()],
                       cwd=target, check=True)
    for topic, initial in START.items():
        mp4 = target / ('noche-' + topic + '-3.mp4')
        if day == FIRST:
            shutil.copyfile(BASE / (topic + '.mp4'), mp4)
        else:
            (target / (topic + '.mp4')).replace(mp4)
        data = mp4.read_bytes()
        digest = hashlib.sha256(data).hexdigest()
        if day == FIRST and digest != initial:
            raise ValueError('El estreno no coincide con su previsualización')
        if not (50000 < len(data) < 24000000 and data[4:8] == b'ftyp' and b'mp4a' in data and b'avc1' in data):
            raise ValueError('MP4 incompleto')
        manifest = dict(day=day.isoformat(), topic=topic, size=len(data), sha256=digest)
        mp4.with_suffix('.json').write_text(json.dumps(manifest), encoding='utf8')
        print(day, topic, len(data), digest)

if __name__ == '__main__':
    edition(date.fromisoformat(sys.argv[1]))
