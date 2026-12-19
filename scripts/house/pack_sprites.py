"""Repacks the kolobok sprites in assets/koloboks as small palette APNGs (same pixels, same timing).
Run once after adding a sprite: python scripts/house/pack_sprites.py"""
import io
from pathlib import Path

from PIL import Image

DIR = Path(__file__).resolve().parent / "assets" / "koloboks"


def frames_of(im):
    out = []
    for i in range(getattr(im, "n_frames", 1)):
        im.seek(i)
        out.append((im.convert("RGBA"), im.info.get("duration", 100)))
    return out


def timeline(frames):
    """Pixels shown at every 10 ms tick."""
    out = []
    for fr, dur in frames:
        clean = Image.new("RGBA", fr.size, (0, 0, 0, 0))
        clean.paste(fr, (0, 0), fr.getchannel("A"))       # whatever hides under full transparency does not count
        out += [clean.tobytes()] * max(1, round(dur / 10))
    return out


def pack(path):
    src = frames_of(Image.open(path))
    colours = sorted({c[:3] for fr, _ in src for c in fr.getdata() if c[3]})
    if len(colours) > 255:
        return None
    spare = next(c for c in ((255, 0, 255), (0, 255, 0), (1, 2, 3), (254, 1, 254)) if c not in colours)
    table = {c: i + 1 for i, c in enumerate(colours)}
    pal = list(spare) + [v for c in colours for v in c]
    out = []
    for fr, _ in src:
        p = Image.new("P", fr.size, 0)
        p.putpalette(pal)
        p.putdata([table[c[:3]] if c[3] else 0 for c in fr.getdata()])
        out.append(p)
    buf = io.BytesIO()
    out[0].save(buf, "PNG", save_all=True, append_images=out[1:], duration=[d for _, d in src], loop=0,
                disposal=0, blend=0, transparency=0, optimize=True)
    if timeline(frames_of(Image.open(io.BytesIO(buf.getvalue())))) != timeline(src):
        raise SystemExit(f"{path.name}: repacked frames differ")
    return buf.getvalue()


if __name__ == "__main__":
    before = after = 0
    for f in sorted(DIR.glob("*.png")):
        data = pack(f)
        before += f.stat().st_size
        if data and len(data) < f.stat().st_size:
            f.write_bytes(data)
        after += f.stat().st_size
    print(f"{before // 1024} KB -> {after // 1024} KB")
