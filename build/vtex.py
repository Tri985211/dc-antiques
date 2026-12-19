# -*- coding: utf-8 -*-
"""vtex_c 解码（DXT5 / 未压缩 RGBA），返回 PIL.Image(RGBA)。"""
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


def _dds_header(w, h, fourcc=b'DXT5'):
    hdr = bytearray()
    hdr += b'DDS '
    hdr += struct.pack('<I', 124)
    hdr += struct.pack('<I', 0x00081007)
    hdr += struct.pack('<I', h)
    hdr += struct.pack('<I', w)
    hdr += struct.pack('<I', 0)          # linear size
    hdr += struct.pack('<I', 0)          # depth
    hdr += struct.pack('<I', 0)          # mip count
    hdr += b'\x00' * 44                  # reserved
    # pixel format (32 bytes)
    hdr += struct.pack('<I', 32)
    hdr += struct.pack('<I', 4)
    hdr += fourcc
    hdr += struct.pack('<I', 0)
    hdr += struct.pack('<IIII', 0, 0, 0, 0)
    hdr += struct.pack('<I', 0x1000)     # caps
    hdr += struct.pack('<IIII', 0, 0, 0, 0)
    return bytes(hdr)


def decode_bytes(d):
    i = d.find(b'DATA')
    off, size = struct.unpack_from('<II', d, i + 4)
    h = off + 0x20
    ver, flags = struct.unpack_from('<HH', d, h)
    w, hh, depth = struct.unpack_from('<HHH', d, h + 20)
    flags2, mips = struct.unpack_from('<BB', d, h + 26)
    tail = len(d) - (off + size)
    if w == 0 or hh == 0:
        raise ValueError('zero size')
    if tail >= w * hh * 4 and (flags2 & 0x1c):
        px = d[tail and len(d) - w * hh * 4:]
        mode = 'BGRA' if flags2 == 0x1c else 'RGBA'
        return Image.frombytes('RGBA', (w, hh), px, 'raw', mode)
    blocks = ((w + 3) // 4) * ((hh + 3) // 4)
    px = d[len(d) - blocks * 16:]
    dds = _dds_header(w, hh) + px
    return Image.open(io.BytesIO(dds)).convert('RGBA')


def decode(tex_path, out_png=None, size=None, tile=None):
    d = _v().read(tex_path)
    im = decode_bytes(d)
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
