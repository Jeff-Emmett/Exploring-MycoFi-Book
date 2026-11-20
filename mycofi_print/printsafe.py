"""Make a built interior safe for print-on-demand preflight (Lulu, KDP).

Lulu's 2026-11-19 upload report flagged: transparency, "very high volume of ink"
on Standard ink, a >600 ppi image, and finally "a problem we couldn't repair".
This pass removes every cause we could find in the file:

* ink_limit  - CMYK images and CMYK vector fills above TAC_LIMIT get partial grey-
               component replacement (CMY -> K), then proportional CMY reduction. Dark areas
               keep their look; total ink drops under the limit.
* plain_cmyk - the one [/Indexed [/DeviceN [Cyan Magenta Yellow] ...]] image is
               rewritten as plain DeviceCMYK (several RIPs/decoders reject it).
* zero_origin - MediaBox moved from (-9,-9) to (0,0); content shifted to match.
* assert_opaque - fails the build if any soft mask or constant alpha < 1 remains.
"""
from __future__ import annotations

import re

import fitz
import numpy as np
import pikepdf

TAC_LIMIT = 3.00           # 300% total area coverage: digital-press safe, barely visible.
                           # 240% (tried) visibly crushed dark photos (p41) and cannot fix
                           # Lulu's Standard-ink warning anyway: that is about coverage
                           # AREA - this book is full-bleed colour on every page.
GCR = 0.5                  # share of the excess removed by swapping CMY for K; full GCR
                           # turned dark greens black, none washed them grey

_NUM = r"(-?\d*\.?\d+)"
_CMYK_OP = re.compile(rf"(?<![\w.]){_NUM}\s+{_NUM}\s+{_NUM}\s+{_NUM}(\s+)(k|K)\b")


def limit_cmyk(a: np.ndarray, limit: float = TAC_LIMIT) -> np.ndarray:
    """a: (..., 4) floats in 0..1. Returns a copy with sum <= limit."""
    a = a.astype(np.float64).copy()
    c, m, y, k = (a[..., i] for i in range(4))
    excess = a.sum(-1) - limit
    over = excess > 0
    # GCR: swap r of each of C, M, Y for r of K; saves 2r of ink.
    r = np.minimum.reduce([np.where(over, excess * GCR / 2, 0), np.minimum(np.minimum(c, m), y), 1 - k])
    r = np.clip(r, 0, None)
    for i in range(3):
        a[..., i] -= r
    a[..., 3] += r
    # Whatever is still over: scale CMY down, keep K.
    cmy = a[..., :3].sum(-1)
    room = np.clip(limit - a[..., 3], 0, None)
    scale = np.where(cmy > room, room / np.maximum(cmy, 1e-9), 1.0)
    a[..., :3] *= scale[..., None]
    return a


def _fmt(v: float) -> str:
    s = f"{v:.4f}".rstrip("0").rstrip(".")
    return s or "0"


def _limit_ops(src: str) -> tuple[str, int]:
    n = 0

    def sub(m: re.Match) -> str:
        nonlocal n
        vals = np.array([float(g) for g in m.groups()[:4]])
        if vals.sum() <= TAC_LIMIT + 1e-6:
            return m.group(0)
        n += 1
        return " ".join(_fmt(v) for v in limit_cmyk(vals)) + m.group(5) + m.group(6)

    return _CMYK_OP.sub(sub, src), n


def _content_xrefs(doc: fitz.Document) -> set[int]:
    xs = {x for page in doc for x in page.get_contents()}
    for x in range(1, doc.xref_length()):
        if doc.xref_get_key(x, "Subtype")[1] == "/Form" or doc.xref_get_key(x, "PatternType")[1] == "1":
            xs.add(x)
    return xs


def _image_cs(doc: fitz.Document, x: int) -> str:
    cs = doc.xref_get_key(x, "ColorSpace")
    if cs[0] == "xref":
        return doc.xref_object(int(cs[1].split()[0]), compressed=True)
    return cs[1]


def _rewrite_cmyk(doc: fitz.Document, x: int, a: np.ndarray, w: int, h: int) -> None:
    doc.update_stream(x, a.astype(np.uint8).tobytes())          # Flate, lossless
    doc.xref_set_key(x, "ColorSpace", "/DeviceCMYK")
    doc.xref_set_key(x, "BitsPerComponent", "8")
    doc.xref_set_key(x, "Width", str(w))
    doc.xref_set_key(x, "Height", str(h))
    for key in ("Decode", "DecodeParms", "Intent"):
        doc.xref_set_key(x, key, "null")


def ink_limit(doc: fitz.Document) -> dict[str, int]:
    """Apply TAC_LIMIT to CMYK images and vector fills; convert DeviceN-indexed images."""
    stats = {"images": 0, "ops": 0}
    for x in range(1, doc.xref_length()):
        if doc.xref_get_key(x, "Subtype")[1] != "/Image" or doc.xref_get_key(x, "ImageMask")[1] == "true":
            continue
        cs = _image_cs(doc, x)
        if "/DeviceN" in cs:
            continue                                 # plain_cmyk() rewrites these
        try:
            pix = fitz.Pixmap(doc, x)
        except Exception as e:                       # noqa: BLE001
            raise SystemExit(f"image xref {x} does not decode: {e}")
        if pix.alpha:
            pix = fitz.Pixmap(pix, 0)
        if pix.colorspace is None or pix.colorspace.n != 4:
            continue
        a = np.frombuffer(pix.samples, np.uint8).reshape(pix.h, pix.w, 4)
        over = a.astype(np.int32).sum(-1).max() > TAC_LIMIT * 255 + 1
        if not over:
            continue
        _rewrite_cmyk(doc, x, np.rint(limit_cmyk(a / 255.0) * 255), pix.w, pix.h)
        stats["images"] += 1
    for x in _content_xrefs(doc):
        src = doc.xref_stream(x).decode("latin-1")
        new, n = _limit_ops(src)
        if n:
            doc.update_stream(x, new.encode("latin-1"))
            stats["ops"] += n
    return stats


def plain_cmyk(pdf: pikepdf.Pdf) -> int:
    """[/Indexed [/DeviceN [/Cyan /Magenta /Yellow] ...] hival lookup] images ->
    [/Indexed /DeviceCMYK hival lookup'] with K = 0. Same colours, no DeviceN."""
    n = 0
    for o in pdf.objects:
        if not (isinstance(o, pikepdf.Stream) and o.get("/Subtype") == "/Image"):
            continue
        cs = o.get("/ColorSpace")
        if not (isinstance(cs, pikepdf.Array) and cs[0] == "/Indexed"
                and isinstance(cs[1], pikepdf.Array) and cs[1][0] == "/DeviceN"):
            continue
        names = [str(v) for v in cs[1][1]]
        if names != ["/Cyan", "/Magenta", "/Yellow"]:
            raise SystemExit(f"image {o.objgen}: unhandled DeviceN colorants {names}")
        lut = cs[3].read_bytes() if isinstance(cs[3], pikepdf.Stream) else bytes(cs[3])
        cmy = np.frombuffer(lut, np.uint8).reshape(-1, 3)
        cmyk = np.concatenate([cmy, np.zeros((len(cmy), 1), np.uint8)], 1)
        o.ColorSpace = pikepdf.Array([pikepdf.Name.Indexed, pikepdf.Name.DeviceCMYK, cs[2],
                                      pikepdf.String(cmyk.tobytes())])
        n += 1
    return n


def zero_origin(pdf: pikepdf.Pdf) -> None:
    """Shift each page so its MediaBox starts at (0, 0); keep every box aligned."""
    for page in pdf.pages:
        x0, y0 = float(page.MediaBox[0]), float(page.MediaBox[1])
        if x0 == 0 and y0 == 0:
            continue
        page.contents_coalesce()
        page.contents_add(pikepdf.Stream(pdf, f"q 1 0 0 1 {_fmt(-x0)} {_fmt(-y0)} cm\n".encode()),
                          prepend=True)
        page.contents_add(pikepdf.Stream(pdf, b"\nQ\n"))
        for key in ("/MediaBox", "/CropBox", "/BleedBox", "/TrimBox", "/ArtBox"):
            if key in page.obj:
                b = [float(v) for v in page.obj[key]]
                page.obj[key] = pikepdf.Array([b[0] - x0, b[1] - y0, b[2] - x0, b[3] - y0])
        page.obj.CropBox = page.obj.MediaBox
        if len(page.obj.get("/Annots", [])):
            raise SystemExit("zero_origin: page has annotations; shift their /Rect too")


def assert_opaque(pdf: pikepdf.Pdf) -> None:
    """Fail the build on any transparency a printer would have to flatten."""
    problems = []
    for o in pdf.objects:
        if not isinstance(o, (pikepdf.Dictionary, pikepdf.Stream)):   # images are Streams
            continue
        if o.get("/Subtype") == "/Image" and o.get("/SMask") is not None:
            problems.append(f"{o.objgen} image soft mask")
        for key in ("/CA", "/ca"):
            if key in o and float(o[key]) < 1:
                problems.append(f"{o.objgen} {key}={float(o[key])}")
        if o.get("/SMask") is not None and str(o.get("/SMask")) != "/None" and o.get("/Type") == "/ExtGState":
            problems.append(f"{o.objgen} ExtGState soft mask")
        if o.get("/BM") not in (None, pikepdf.Name.Normal, pikepdf.Name.Compatible):
            problems.append(f"{o.objgen} blend mode {o.get('/BM')}")
    if problems:
        raise SystemExit("transparency left in print PDF: " + "; ".join(problems[:10]))
