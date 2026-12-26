"""Build all five OMENS II runners with Python 3.10+, NumPy and Pillow."""
from pathlib import Path
import io
import json
import zipfile

from PIL import Image

from omens_ii import dragon, scenes

ROOT = Path(__file__).resolve().parent
RUNNERS = [
    ('ink-dragon-ii', '묵룡 II · 여의주', 'Ink Dragon II · The Pearl', dragon.render, dragon.native, 13),
    ('divine-eye-ii', '신의 눈 II · 계시', 'Divine Eye II · Oracle', scenes.oracle, scenes.native, 9),
    ('last-impact-ii', '멸망의 순간 II · 충격파', 'Last Impact II · Shockwave', scenes.shock, scenes.native, 12),
    ('abyssal-dread-ii', '심해의 공포 II · 유인등', 'Abyssal Dread II · Lure', scenes.angler, scenes.native, 11),
    ('red-divide-ii', '일섬 II · 잔광', 'Red Divide II · Afterglow', scenes.divide, scenes.native, 0),
]


def png(frame):
    buf = io.BytesIO()
    frame.save(buf, format='PNG')
    return buf.getvalue()


def export():
    (ROOT / 'gallery').mkdir(exist_ok=True)
    for slug, ko, en, render, native, offset in RUNNERS:
        dest = ROOT / ('runcat-' + slug)
        dest.mkdir(exist_ok=True)
        frames = [native(render((i + offset) % 30, True)) for i in range(30)]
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
