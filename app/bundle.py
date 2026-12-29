#!/usr/bin/env python3
"""ऐप के लिए गेम की फ़ाइलों की सूची बनाता है। वेबसाइट में कुछ भी बदलने के बाद, कमिट से पहले चलाएँ:  python3 app/bundle.py
app/index.txt = ऐप वाला पेज (फ़ॉन्ट और Three.js इंटरनेट की जगह ऐप से), app/list.txt = नंबर और हर फ़ाइल का SHA-256।
फ़ाइलें बदली हों तो नंबर अपने आप एक बढ़ता है; फ़ोन वाला ऐप यही नंबर देखकर नया गेम उतारता है।
--check: कुछ लिखे बिना बताता है कि सूची पुरानी तो नहीं। SHELL: ऐसा बदलाव जिसे पुराना ऐप चला ही न सके, तभी बढ़ाएँ (Updater.java में भी)।"""
import glob, hashlib, os, re, sys
SHELL = 1
os.chdir(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))

def page():
    s=open('index.html', encoding='utf-8').read()
    def r(a,b):
        nonlocal s
        assert s.count(a)==1,a
        s=s.replace(a,b)
    f=''.join("@font-face{font-family:'Baloo 2';font-weight:400 800;font-display:swap;src:url(vendor/baloo-2-%s-wght-normal.woff2) format('woff2');unicode-range:%s}"%q for q in (
     ('devanagari','U+0900-097F,U+1CD0-1CF9,U+200C-200D,U+20A8,U+20B9,U+20F0,U+25CC,U+A830-A839,U+A8E0-A8FF'),('latin-ext','U+0100-02BA,U+1E00-1E9F,U+1EF2-1EFF'),('latin','U+0000-00FF,U+2000-206F,U+20AC,U+2191,U+2193,U+2212,U+2215')))
    r('<link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Baloo+2:wght@500;700;800&display=swap" media="print" onload="this.media=\'all\'">','<style>'+f+'</style>')
    r('https://cdn.jsdelivr.net/npm/three@0.160.0/build/three.min.js','vendor/three.min.js')
    r(' href="https://github.com/TahirMansuri/Ride-Mania/raw/apk/ride-mania.apk"','')  # ऐप के अंदर ऐप का डाउनलोड नहीं
    return s.encode()

html = page()
def row(path, url, b): return '%s %d %s %s' % (hashlib.sha256(b).hexdigest(), len(b), path, url)
rows = [row('index.html', 'app/index.txt', html)]
rows += [row(f, f, open(f, 'rb').read()) for f in sorted(glob.glob('*.js'))]
rows += [row(f[4:], f, open(f, 'rb').read()) for f in sorted(glob.glob('app/vendor/*'))]
old = open('app/list.txt').read().split('\n') if os.path.exists('app/list.txt') else ['0 0']
n = int(old[0].split()[0])
new = old[1:] != rows or old[0] != '%d %d' % (n, SHELL)
if '--check' in sys.argv:
    print('सूची पुरानी है: python3 app/bundle.py चलाएँ' if new else 'सूची ठीक है, नंबर %d' % n); sys.exit(new)
if new:
    n += 1
    open('app/index.txt', 'wb').write(html)
    open('app/list.txt', 'w').write('\n'.join(['%d %d' % (n, SHELL)] + rows))
print('गेम का नंबर %d%s' % (n, ' (नया)' if new else ''))
