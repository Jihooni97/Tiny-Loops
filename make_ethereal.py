"""Build all transparent ETHEREAL runners with Python 3.10+, NumPy and Pillow."""
from pathlib import Path
import io
import json
import zipfile

from PIL import Image

from ethereal.atelier import native
from ethereal.clockwork import heart
from ethereal.fire import phoenix
from ethereal.raven import raven
from ethereal.serpent import serpent
from ethereal.tempest import horse
from ethereal.timeglass import timeglass

ROOT = Path(__file__).resolve().parent
RUNNERS = [
    ('ouroboros', '무한의 뱀', 'Ouroboros', serpent, 15),
    ('phoenix-reborn', '불사조', 'Phoenix Reborn', phoenix, 10),
    ('clockwork-heart', '기계 심장', 'Clockwork Heart', heart, 3),
    ('nevermore', '그림자 까마귀', 'Nevermore', raven, 17),
    ('shattered-time', '시간의 파편', 'Shattered Time', timeglass, 7),
    ('thunder-stallion', '뇌신의 군마', 'Thunder Stallion', horse, 0),
]


def png(frame):
    buf = io.BytesIO()
    frame.save(buf, format='PNG')
    return buf.getvalue()


def export():
    (ROOT / 'gallery').mkdir(exist_ok=True)
    for slug, ko, en, render, offset in RUNNERS:
        dest = ROOT / ('runcat-' + slug)
        dest.mkdir(exist_ok=True)
        frames = [native(render((i + offset) % 30)) for i in range(30)]
        assert len({im.tobytes() for im in frames}) == 30
        meta = {'author': 'Custom', 'type': 'color', 'displayName': {'ko': ko, 'en': en}, 'tags': []}
        entries = {'metadata.json': json.dumps(meta, ensure_ascii=False, indent=2).encode()}
        entries.update({f'frames/{slug}-frame-{i}.png': png(im) for i, im in enumerate(frames)})
        with zipfile.ZipFile(dest / (slug + '.zip'), 'w') as archive:
            for name, data in entries.items():
                archive.writestr(zipfile.ZipInfo(name), data, compress_type=zipfile.ZIP_DEFLATED)
        sheet = Image.new('RGBA', (72 * len(frames), 36))
        for i, im in enumerate(frames):
            sheet.paste(im, (72*i, 0))
        (ROOT / 'gallery' / (slug + '.png')).write_bytes(png(sheet))
        preview = [im.resize((432, 216), Image.Resampling.NEAREST) for im in frames]
        preview[0].save(dest / (slug + '-preview.png'), save_all=True, append_images=preview[1:],
                        duration=125, loop=0, blend=0, disposal=0)
        print(slug, (dest / (slug + '.zip')).stat().st_size, 'bytes')


if __name__ == '__main__':
    export()
