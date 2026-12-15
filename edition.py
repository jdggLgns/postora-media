"""Publica los MP4 de las cuatro series de las 21 h, sin acceso a las redes."""
import hashlib
import json
import shutil
import subprocess
import sys
import venv
from datetime import date, timedelta
from functools import cache
from pathlib import Path
from tempfile import TemporaryDirectory

BASE = Path(__file__).resolve().parent
FIRST = date(2026, 12, 14)
START = {
    'clavalo': 'dcbb55f4631c46cdb3eb6e9777c3cbdf5746f7bfb036127c23b9816f990139a4',
    'ojo': '2e8d0f969358edc0755f0f3504f4e477dda7190918d529b71b204bb4157c08d4',
    'quiz': '132c42d52d191d05dd9f84fdf77c436a299329ab8991548e6abae58bb67360be',
    'ciencia': '05d2d748991771359f7ef358b548aa6adb49eb0e9bbb78014060ff6f737923fe',
}

@cache
def python_for_render():
    path = BASE / '.venv-night'
    venv.create(path, with_pip=True)
    python = str(path / 'bin' / 'python')
    subprocess.run([python, '-m', 'pip', 'install', '--only-binary=:all:',
                    'Pillow==11.3.0', 'numpy==2.2.6', 'imageio-ffmpeg==0.6.0'], check=True)
    return python

def edition(day, target=None):
    if day < FIRST:
        raise ValueError('Fecha anterior al estreno')
    if target is None:
        target = BASE / 'public' / 'retos' / day.isoformat()
    target.mkdir(exist_ok=True, parents=True)
    if day != FIRST:
        subprocess.run([python_for_render(), str(BASE / 'nightly.py'), day.isoformat()],
                       cwd=target, check=True)
    for topic, initial in START.items():
        mp4 = target / ('comentarios-' + topic + '-3.mp4')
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
        manifest = dict(ending='comentarios', day=day.isoformat(), topic=topic, size=len(data), sha256=digest)
        mp4.with_suffix('.json').write_text(json.dumps(manifest), encoding='utf8')
        print(day, topic, len(data), digest)

def prepare_editions(today):
    # Postora busca la edición con voz por fecha en Madrid desde las 08:00.
    edition(today)
    # Un fallo de la edición anticipada no debe bloquear los vídeos de hoy.
    tomorrow = today + timedelta(days=1)
    with TemporaryDirectory(dir=BASE) as folder:
        try:
            edition(tomorrow, Path(folder))
        except (ValueError, OSError, subprocess.CalledProcessError) as error:
            print(f'::warning::Sin edición anticipada para {tomorrow}. {error}', file=sys.stderr)
            return
        # Conservar los vídeos sin voz que render.mjs ya ha preparado.
        shutil.copytree(folder, BASE / 'public' / 'retos' / tomorrow.isoformat(), dirs_exist_ok=True)

if __name__ == '__main__':
    prepare_editions(date.fromisoformat(sys.argv[1]))
