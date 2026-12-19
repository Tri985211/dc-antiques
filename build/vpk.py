# -*- coding: utf-8 -*-
"""极简 VPK 读取器（pak01_dir.vpk + 分卷）。"""
import os
import struct
import lzma


class VPK:
    def __init__(self, dpath):
        self.dpath = dpath
        self.dir = os.path.dirname(dpath)
        with open(dpath, 'rb') as f:
            self.buf = f.read()
        magic, ver = struct.unpack_from('<II', self.buf, 0)
        if magic != 0x55AA1234:
            raise ValueError('not a VPK: %x' % magic)
        self.ver = ver
        hdr = 12 if ver == 1 else 28
        tree_size = struct.unpack_from('<I', self.buf, 8)[0]
        self.data_start = hdr + tree_size
        self.files = {}
        self._archives = {}
        p = hdr
        b = self.buf

        def rstr():
            nonlocal p
            e = b.index(b'\x00', p)
            s = b[p:e].decode('utf-8', 'replace')
            p = e + 1
            return s

        while True:
            ext = rstr()
            if not ext:
                break
            while True:
                path = rstr()
                if not path:
                    break
                while True:
                    name = rstr()
                    if not name:
                        break
                    crc, preload, arc, off, length, term = struct.unpack_from('<IHHIIH', b, p)
                    p += 18
                    pre = b[p:p + preload]
                    p += preload
                    full = ((path + '/' + name) if path else name) + '.' + ext
                    self.files[full] = (arc, off, length, pre)

    def _arc(self, idx):
        if idx not in self._archives:
            fn = os.path.join(self.dir, 'pak01_%03d.vpk' % idx)
            self._archives[idx] = open(fn, 'rb').read()
        return self._archives[idx]

    def read(self, path):
        arc, off, length, pre = self.files[path]
        data = pre
        if length:
            if arc == 0x7FFF:
                data += self.buf[self.data_start + off: self.data_start + off + length]
            elif arc == 0x7FFE:
                pass  # 只在目录里
            else:
                data += self._arc(arc)[off:off + length]
        if data[:4] == b'LZMA':
            return self._unlzma(data)
        return data

    @staticmethod
    def _unlzma(data):
        # LZMA + u32(?) + u32(实际大小) + 5 字节属性 + 原始流
        props = data[12:17]
        lc = props[0] % 9
        lp = (props[0] // 9) % 5
        pb = props[0] // 45
        dict_size = struct.unpack_from('<I', props, 1)[0]
        dec = lzma.LZMADecompressor(format=lzma.FORMAT_RAW, filters=[{
            'id': lzma.FILTER_LZMA1, 'lc': lc, 'lp': lp, 'pb': pb, 'dict_size': max(dict_size, 4096)}])
        return dec.decompress(data[17:])


if __name__ == '__main__':
    import sys
    v = VPK(sys.argv[1])
    print('files:', len(v.files))
    if len(sys.argv) > 2:
        d = v.read(sys.argv[2])
        print('read', sys.argv[2], len(d), 'bytes:', d[:80])
