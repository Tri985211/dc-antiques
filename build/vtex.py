# -*- coding: utf-8 -*-
"""vtex_c 解码（DXT5 / DXT1 / RGBA8888 / BGRA8888 / PNG），支持 panorama 的 YCoCg-DXT5。"""
import io
import struct

from PIL import Image

import vpk

_V = None


def _v():
    global _V
    if _V is None:
        _V = vpk.VPK(r'E:/Program Files/Steam/steamapps/common/dota 2 beta/game/dota/pak01_dir.vpk')
    return _V


def dds_header(w, h, fourcc=b'DXT5'):
    hd = bytearray()
    hd += b'DDS '
    hd += struct.pack('<I', 124)
    hd += struct.pack('<I', 0x00081007)
    hd += struct.pack('<I', h)
    hd += struct.pack('<I', w)
    hd += struct.pack('<I', 0)
    hd += struct.pack('<I', 0)
    hd += struct.pack('<I', 0)
    hd += b'\x00' * 44
    hd += struct.pack('<I', 32)
    hd += struct.pack('<I', 4)
    hd += fourcc
    hd += struct.pack('<I', 0)
    hd += struct.pack('<IIII', 0, 0, 0, 0)
    hd += struct.pack('<I', 0x1000)
    hd += struct.pack('<IIII', 0, 0, 0, 0)
    return bytes(hd)


def _ycocg(im):
    """panorama 的 YCoCg-DXT5：A=Y，RGB 存 Co/Cg（按 B 高位缩放）。"""
    import numpy as np
    a = np.asarray(im).astype(np.int32)
    y = a[..., 3]
    r, g, b = a[..., 0], a[..., 1], a[..., 2]
    scale = (b >> 3) + 1
    co = np.floor((r - 128) / scale)
    cg = np.floor((g - 128) / scale)
    out = np.empty_like(a)
    out[..., 0] = np.clip(y + co - cg, 0, 255)
    out[..., 1] = np.clip(y + cg, 0, 255)
    out[..., 2] = np.clip(y - co - cg, 0, 255)
    out[..., 3] = 255
    return Image.fromarray(out.astype('uint8'), 'RGBA')


def decode_bytes(d):
    i = d.find(b'DATA')
    off, size = struct.unpack_from('<II', d, i + 4)
    h = off + 0x20
    w, hh, depth = struct.unpack_from('<HHH', d, h + 20)
    fmt, mips = struct.unpack_from('<BB', d, h + 26)
    payload = d[off + size:]

    if fmt == 16:                      # PNG_RGBA8888：PNG 藏在 DATA 块内的某个位置
        k = d.find(b'\x89PNG')
        if k < 0:
            raise ValueError('PNG payload not found')
        return Image.open(io.BytesIO(d[k:])).convert('RGBA')
    if fmt in (4, 28):                 # RGBA8888 / BGRA8888
        px = payload[-w * hh * 4:]
        return Image.frombytes('RGBA', (w, hh), px, 'raw', 'BGRA' if fmt == 28 else 'RGBA')
    if fmt == 1:                       # DXT1
        need = ((w + 3) // 4) * ((hh + 3) // 4) * 8
        return Image.open(io.BytesIO(dds_header(w, hh, b'DXT1') + payload[-need:])).convert('RGBA')
    if fmt == 2:                       # DXT5
        need = ((w + 3) // 4) * ((hh + 3) // 4) * 16
        im = Image.open(io.BytesIO(dds_header(w, hh) + payload[-need:])).convert('RGBA')
        if b'YCoCg' in d[:off + size]:
            im = _ycocg(im)
        return im
    raise ValueError('unsupported vtex format %d' % fmt)


def decode(tex_path, out_png=None, size=None, tile=None):
    im = decode_bytes(_v().read(tex_path))
    if size:
        im = im.resize(size, Image.LANCZOS)
    if tile:
        bg = Image.new('RGBA', im.size, tuple(tile) + (255,))
        bg.alpha_composite(im)
        im = bg.convert('RGB')
    if out_png:
        im.save(out_png)
    return im


if __name__ == '__main__':
    import sys
    out = sys.argv[2] if len(sys.argv) > 2 else 'probe.png'
    im = decode(sys.argv[1], out)
    print('decoded', im.size, 'mode', im.mode, '->', out)
