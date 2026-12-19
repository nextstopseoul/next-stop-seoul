#!/usr/bin/env python3
"""Generate animated, large Korean subtitles (ASS) for 1080x1920 Farmllower reels.

Usage: python3 make_subs.py spec.json out.ass
Then:  ffmpeg -i in.mp4 -vf ass=out.ass -c:v libx264 -crf 16 -preset slow -pix_fmt yuv420p -c:a copy out.mp4

spec.json:
{
  "blocks": [
    {"start":0.0, "end":1.9, "kind":"hook", "lines":["팔로우하면","{내 밭}이 생김"]},
    {"start":2.15,"end":3.5, "kind":"mid",  "lines":["거기서 농사지으면,"], "bottom":1490},
    {"start":13.75,"end":17.23,"kind":"end","lines":["...","댓글에 ‘{귀농}’"]}
  ],
  "captions": [ {"start":2.15,"end":5.55,"text":"보조 문구", "y":1553} ]
}
{...} marks a highlighted (warm yellow) word. kind: hook/end = big, top of frame;
mid = bottom area (default bottom edge y=1545), max 2 lines. Optional per block:
"top" (hook/end top y), "bottom" (mid bottom y), "size" (base font size).
Safe zones: right ~150px and bottom ~370px are kept clear (Instagram UI).
Requires fonts-noto-cjk (Noto Sans CJK KR Black) and Pillow.
"""
import sys, json, re
from PIL import ImageFont

FONT = '/usr/share/fonts/opentype/noto/NotoSansCJK-Black.ttc'
SP = -2
WHITE, YEL, GRN = '&HFFFFFF&', '&H3DCBFF&', '&H164214&'
BASE = {'hook': 132, 'mid': 104, 'end': 112}
MAXW = {'hook': 960, 'mid': 900, 'end': 960}
CX = {'hook': 540, 'mid': 510, 'end': 540}
_fonts = {}

def W(t, s):
    if s not in _fonts:
        _fonts[s] = ImageFont.truetype(FONT, s, index=1)
    return _fonts[s].getlength(t) + SP * (len(t) - 1)

def segs(line):
    return [(m.group(1) or m.group(2), bool(m.group(1))) for m in re.finditer(r'\{([^}]*)\}|([^{]+)', line)]

def ts(t):
    cs = int(round(t * 100))
    return f"{cs//360000}:{cs//6000%60:02d}:{cs//100%60:02d}.{cs%100:02d}"

STAR = "m 50 0 b 56 36 64 44 100 50 b 64 56 56 64 50 100 b 44 64 36 56 0 50 b 36 44 44 36 50 0"

def main(spec_path, out):
    spec = json.load(open(spec_path, encoding='utf-8'))
    ev = []
    dlg = lambda layer, a, b, txt: ev.append(f"Dialogue: {layer},{ts(a)},{ts(b)},S,,0,0,0,,{txt}")

    def sparkle(t0, x, y, size, d, dur=700):
        dlg(5, t0, t0 + (d + dur) / 1000 + 0.05,
            f"{{\\an5\\pos({x:.0f},{y:.0f})\\bord3\\shad0\\3c{GRN}\\1c{YEL}\\fscx0\\fscy0"
            f"\\t({d},{d+dur//2},\\fscx{size:.0f}\\fscy{size:.0f}\\frz45)\\t({d+dur//2},{d+dur},\\fscx0\\fscy0\\frz90)\\p1}}{STAR}")

    for b in spec['blocks']:
        t0, t1, kind = b['start'], b['end'], b['kind']
        lines = [segs(l) for l in b['lines']]
        base = b.get('size', BASE[kind])
        sizes = []
        for ln in lines:
            s = base
            while W(''.join(x for x, _ in ln), s) > MAXW[kind]:
                s -= 2
            sizes.append(s)
        if kind == 'mid' or kind == 'hook':
            sizes = [min(sizes)] * len(sizes)
        elif len(sizes) > 1:  # end: last line (call to action) may stay bigger
            body = min(sizes[:-1])
            sizes = [body] * (len(sizes) - 1) + [max(sizes[-1], body)]
        lh = [s * 1.2 for s in sizes]
        cx = CX[kind]
        if kind == 'mid':
            y = b.get('bottom', 1545) - sum(lh) + lh[0] / 2 + (lh[0] - sizes[0]) / 2
        else:
            y = b.get('top', 215 if kind == 'hook' else 240) + lh[0] / 2
        bord = {'hook': 13, 'mid': 11, 'end': 12}[kind]
        dur = int((t1 - t0) * 1000)
        for i, ln in enumerate(lines):
            d = 90 * i
            full = ''.join(x for x, _ in ln)
            txt = ''
            for s, hl in ln:
                txt += (f"{{\\1c{WHITE}\\t({d+300},{d+460},\\1c{YEL})}}{s}{{\\1c{WHITE}\\t({d+300},{d+460},\\1c{WHITE})}}"
                        if hl else s)
            tag = (f"{{\\an5\\fs{sizes[i]}\\fsp{SP}\\bord{bord}\\shad6\\move({cx},{y+30:.0f},{cx},{y:.0f},{d},{d+220})"
                   f"\\fscx55\\fscy55\\alpha&HFF&\\t({d},{d+160},\\fscx108\\fscy108\\alpha&H00&)\\t({d+160},{d+280},\\fscx100\\fscy100)"
                   f"\\t({dur-170},{dur},\\alpha&HFF&\\fscx94\\fscy94)")
            if kind == 'end' and i == len(lines) - 1:
                tag += ''.join(f"\\t({k},{k+180},\\fscx106\\fscy106)\\t({k+180},{k+380},\\fscx100\\fscy100)"
                               for k in range(900, dur - 400, 900))
            dlg(1, t0, t1, tag + '}' + txt)
            for si, (s, hl) in enumerate(ln):
                if not hl:
                    continue
                lx = cx - W(full, sizes[i]) / 2 + (W(''.join(x for x, _ in ln[:si]), sizes[i]) if si else 0)
                wx = W(s, sizes[i]); sz = sizes[i]
                pts = [(lx - 26, y - sz * .5, 110, 330), (lx + wx + 22, y - sz * .6, 85, 470), (lx + wx * .6, y + sz * .62, 65, 600)]
                for (sx, sy, ss, dl) in pts:
                    sparkle(t0, sx, sy, ss, d + dl)
                if kind == 'end':
                    for rep in range(1, int((t1 - t0 - 0.8) / 0.9) + 1):
                        for (sx, sy, ss, dl) in pts:
                            sparkle(t0 + rep * 0.9, sx, sy, ss * .8, dl - 200)
            if i + 1 < len(lines):
                y += lh[i] / 2 + lh[i + 1] / 2

    for c in spec.get('captions', []):
        cs = c.get('size', 50)
        while W(c['text'], cs) > 880:
            cs -= 2
        dur = int((c['end'] - c['start']) * 1000)
        x, y = c.get('x', 510), c.get('y', 1553)
        dlg(0, c['start'], c['end'],
            f"{{\\an5\\fs{cs}\\fsp{SP}\\bord7\\shad3\\1c&HF0F8F0&\\move({x-40},{y},{x},{y},150,420)"
            f"\\alpha&HFF&\\t(150,420,\\alpha&H00&)\\t({dur-170},{dur},\\alpha&HFF&)}}{c['text']}")

    hdr = """[Script Info]
ScriptType: v4.00+
PlayResX: 1080
PlayResY: 1920
WrapStyle: 2
ScaledBorderAndShadow: yes

[V4+ Styles]
Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding
Style: S,Noto Sans CJK KR Black,100,&H00FFFFFF,&H00FFFFFF,&H00164214,&H780A2408,-1,0,0,0,100,100,0,0,1,10,5,5,0,0,0,1

[Events]
Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text
"""
    open(out, 'w', encoding='utf-8').write(hdr + '\n'.join(ev) + '\n')

if __name__ == '__main__':
    main(sys.argv[1], sys.argv[2])
