"""man.js बनाता है: दो असली जैसे इंसान (खिलाड़ी और गाड़ी का मालिक)। मूल मॉडल और कपड़े MakeHuman के हैं (CC0)।
चलाएँ:  python3 tools/pack_man.py  <Cricket-Mania का फ़ोल्डर>"""
import re, base64, struct, json, sys
src = sys.argv[1]
b = base64.b64decode(re.search(r'MEN = "([^"]+)', open(src + '/men.js').read()).group(1))
hl = struct.unpack('<I', b[:4])[0]; head = json.loads(b[4:4 + hl]); o0 = 4 + hl; out = bytearray(); M = {}
def r(v): return [round(x, 5) for x in v]
for name, key, lod in (('me', 'f1', 0), ('own', 'f2', 1)):
    m = head['models'][key]; l = m['lod'][lod]; n = l['n']; L = {'n': n, 't': l['t']}
    for k, size in (('p', n * 6), ('nn', n * 4), ('u', n * 4), ('j', n * 4), ('w', n * 4), ('k', n), ('i', l['t'] * 6)):
        while len(out) % 4: out.append(0)
        L[k] = len(out); out += b[o0 + l[k]:o0 + l[k] + size]
    M[name] = {'J': {k: r(v) for k, v in m['J'].items()}, 'grip': {s: {k: r(v) for k, v in g.items()} for s, g in m['grip'].items()}, 'bones': m['bones'], 'mn': m['mn'], 'mx': m['mx'], 'l': L}
uri = lambda f: 'data:image/webp;base64,' + base64.b64encode(open(f'{src}/{f}.webp', 'rb').read()).decode()
s = '/* दो असली जैसे इंसान: MakeHuman (CC0)। tools/pack_man.py से बने। */\nwindow.MAN=' + json.dumps({'m': M, 'bin': base64.b64encode(bytes(out)).decode(), 'tex': {'me': uri('s_f1'), 'own': uri('s_f2'), 'cloth': uri('c_civil'), 'folds': uri('folds')}}, separators=(',', ':')) + ';\nwindow.manReady&&manReady();\n'
open('man.js', 'w').write(s); print(len(s))
