import re, sys, json


def parse_kv(text):
    lines = []
    for ln in text.splitlines():
        out = []
        i = 0
        inq = False
        while i < len(ln):
            c = ln[i]
            if c == '"':
                inq = not inq
                out.append(c)
            elif not inq and c == '/' and i + 1 < len(ln) and ln[i + 1] == '/':
                break
            else:
                out.append(c)
            i += 1
        lines.append(''.join(out))
    toks = re.findall(r'"((?:[^"\\]|\\.)*)"|([{}])|([^\s{}"]+)', '\n'.join(lines))
    stream = []
    for q, b, w in toks:
        if b:
            stream.append(('brace', b))
        elif q:
            stream.append(('str', q))
        elif w:
            stream.append(('str', w))
    n = len(stream)

    def parse_block(i):
        d = {}
        while i < n:
            t, v = stream[i]
            if t == 'brace' and v == '}':
                return d, i + 1
            if t == 'brace' and v == '{':
                i += 1
                continue
            key = v
            i += 1
            if i >= n:
                return d, i
            t2, v2 = stream[i]
            if t2 == 'brace' and v2 == '{':
                sub, i = parse_block(i + 1)
                d.setdefault(key, []).append(sub) if key in d else d.__setitem__(key, sub)
            else:
                if key in d and isinstance(d[key], list):
                    d[key].append(v2)
                elif key in d:
                    d[key] = [d[key], v2]
                else:
                    d[key] = v2
                i += 1
        return d, i

    root, i = parse_block(0)
    return root


if __name__ == '__main__':
    txt = open(sys.argv[1], encoding='utf-8-sig', errors='replace').read()
    kv = parse_kv(txt)
    root = kv.get('DOTAAbilities', kv)
    items = {k: v for k, v in root.items() if isinstance(v, dict)}
    print('items:', len(items))
    json.dump(items, open(sys.argv[2], 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
