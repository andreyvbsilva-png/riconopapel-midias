#!/usr/bin/env python3
# rnp.py: montador dos Rounds (Rico no Papel), 1080x1920, 30 fps.
# Uso: ver semana.py. Requer ffmpeg, Pillow, numpy, Liberation Mono. Chaves em variaveis de ambiente
# ELEVEN_API_KEY e ELEVEN_VOICE_ID (valores no automacao.md, nunca no codigo).
import json, re, os, subprocess, base64, math, wave
import numpy as np
from PIL import Image, ImageDraw, ImageFont

W, H, FPS = 1080, 1920, 30
PAPER, INK, RED, GREEN, GREY, CARD, YEL = "#F4F1EA", "#141414", "#D8321F", "#1E6B4A", "#555555", "#FBF9F4", "#FFE45C"
FB = "/usr/share/fonts/truetype/liberation/LiberationMono-Bold.ttf"
FR = "/usr/share/fonts/truetype/liberation/LiberationMono-Regular.ttf"
_fc = {}
def F(size, bold=True):
    k = (int(size), bold)
    if k not in _fc: _fc[k] = ImageFont.truetype(FB if bold else FR, int(size))
    return _fc[k]
_m = ImageDraw.Draw(Image.new("RGB", (8, 8)))
def tw(t, f): return _m.textlength(t, font=f)
def fit(t, size, maxw, bold=True, mn=20):
    while size > mn and tw(t, F(size, bold)) > maxw: size -= 2
    return F(size, bold)
def COL(c): return {0: INK, 1: RED, 2: GREEN, 3: GREY}.get(c, c)
def pre(t):   # prefixo ! vermelho, + verde
    if t.startswith('!'): return t[1:], RED
    if t.startswith('+'): return t[1:], GREEN
    return t, INK
def ease(p): return 1 - (1 - min(1, max(0, p))) ** 3
STUDIO2 = "highpass=f=80,afftdn=nf=-30,agate=threshold=0.012:ratio=1.8:range=0.3:attack=4:release=180,equalizer=f=140:t=q:w=0.9:g=3,equalizer=f=400:t=q:w=1.0:g=-4,equalizer=f=850:t=q:w=1.4:g=-1.5,equalizer=f=3500:t=q:w=1.0:g=3,highshelf=f=9500:g=3.5,aexciter=amount=1.2:drive=5:freq=6500:ceil=16000,deesser=i=0.3:m=0.5:f=0.5:s=o,acompressor=threshold=-22dB:ratio=3:attack=8:release=120:makeup=2,acompressor=threshold=-14dB:ratio=2:attack=20:release=200:makeup=1,loudnorm=I=-16:TP=-1.5:LRA=6,alimiter=limit=0.84:level=disabled:attack=3:release=60"
def sh(*a, **k): return subprocess.run(list(a), check=True, **k)
def dur(f): return float(subprocess.check_output(['ffprobe', '-v', 'error', '-show_entries', 'format=duration', '-of', 'csv=p=0', f]))
def meanvol(f):
    e = subprocess.run(['ffmpeg', '-i', f, '-af', 'volumedetect', '-f', 'null', '-'], capture_output=True, text=True).stderr
    return float(re.search(r'mean_volume: (-?[\d.]+)', e).group(1))

# ---------------- roteiro ----------------
def parse(path):
    blocks = []; cur = None
    for line in open(path, encoding='utf-8'):
        line = line.rstrip('\n')
        if line.startswith('@'): cur = {'id': line[1:].strip(), 'items': []}; blocks.append(cur); continue
        if cur is None or not line.strip(): continue
        for m in re.finditer(r'\[([a-z]+)=([^\]]+)\]|\{([^|}]+)\|([^}]+)\}|(\S+)', line):
            if m.group(1): cur['items'].append(('dir', m.group(1), m.group(2)))
            elif m.group(3): cur['items'].append(('atom', m.group(3).split(), m.group(4)))
            else: cur['items'].append(('w', m.group(5)))
    return blocks
def spoken(b):
    return ' '.join(it[1] if it[0] == 'w' else ' '.join(it[1]) for it in b['items'] if it[0] in ('w', 'atom'))

# ---------------- voz ----------------
SR = 44100
def narrar(blocks, wd, gap=0.35, maxp=0.22):
    """Narra cada bloco (ElevenLabs, with-timestamps), trata (estudio 2) e devolve words=[palavra,t0,t1]."""
    os.makedirs(wd, exist_ok=True); texts = [spoken(b) for b in blocks]; words = []; off = 0.0; parts = []
    for i, b in enumerate(blocks):
        js = f"{wd}/tts_{b['id']}.json"
        if not os.path.exists(js):
            body = {"text": texts[i], "model_id": "eleven_multilingual_v2",
                    "voice_settings": {"stability": 0.4, "similarity_boost": 0.7, "style": 0.3, "use_speaker_boost": True, "speed": 1.15}}
            if i > 0: body["previous_text"] = texts[i - 1]
            if i + 1 < len(texts): body["next_text"] = texts[i + 1]
            json.dump(body, open(f"{wd}/req.json", "w"), ensure_ascii=False)
            sh('curl', '-sS', '--fail-with-body', '-X', 'POST',
               f"https://api.elevenlabs.io/v1/text-to-speech/{os.environ['ELEVEN_VOICE_ID']}/with-timestamps?output_format=mp3_44100_128",
               '-H', f"xi-api-key: {os.environ['ELEVEN_API_KEY']}", '-H', 'Content-Type: application/json', '-d', f"@{wd}/req.json", '-o', js)
        r = json.load(open(js)); open(f"{wd}/v{i}.mp3", 'wb').write(base64.b64decode(r['audio_base64']))
        sh('ffmpeg', '-y', '-loglevel', 'error', '-i', f"{wd}/v{i}.mp3", '-ar', '44100', '-ac', '1', f"{wd}/v{i}.wav")
        a = r['alignment']; ws = []; cur = ''; s = pe = None
        for c, x, y in zip(a['characters'], a['character_start_times_seconds'], a['character_end_times_seconds']):
            if c.isspace():
                if cur: ws.append([cur, s, pe]); cur = ''
            else:
                if not cur: s = x
                cur += c; pe = y
        if cur: ws.append([cur, s, pe])
        exp = texts[i].split(); ok = [w[0] for w in ws] == exp
        gaps = [(round(ws[k + 1][1] - ws[k][2], 2), ws[k][0]) for k in range(len(ws) - 1) if ws[k + 1][1] - ws[k][2] > 0.9]
        print(f"  bloco {b['id']}: {len(ws)} palavras,", 'bate' if ok else 'DIFERE', f"{len(ws) / ws[-1][2]:.2f} pal/s, pausas>0.9: {gaps}")
        assert ok
        # encurta pausas acima de maxp cortando o meio do silencio (voz sem alteracao)
        wv = wave.open(f"{wd}/v{i}.wav"); x = np.frombuffer(wv.readframes(wv.getnframes()), '<i2'); wv.close(); keep = []; pos = 0; cut = 0.0
        for k in range(len(ws) - 1):
            g = ws[k + 1][1] - ws[k][2]; ws[k][1] -= cut; ws[k][2] -= cut
            if g > maxp:
                a = ws[k][2] + cut + maxp / 2; e = a + (g - maxp); keep.append(x[pos:int(a * SR)]); pos = int(e * SR); cut += g - maxp
        ws[-1][1] -= cut; ws[-1][2] -= cut; keep.append(x[pos:]); x = np.concatenate(keep)
        wv = wave.open(f"{wd}/v{i}.wav", 'wb'); wv.setnchannels(1); wv.setsampwidth(2); wv.setframerate(SR); wv.writeframes(x.tobytes()); wv.close()
        words += [[w[0], round(w[1] + off, 3), round(w[2] + off, 3)] for w in ws]
        parts.append(f"{wd}/v{i}.wav"); off += dur(f"{wd}/v{i}.wav") + gap
    ins = []; flt = ''
    for i, p in enumerate(parts): ins += ['-i', p]; flt += f"[{i}:a]apad=pad_dur={gap if i + 1 < len(parts) else 0}[p{i}];"
    flt += ''.join(f"[p{i}]" for i in range(len(parts))) + f"concat=n={len(parts)}:v=0:a=1,{STUDIO2}[o]"
    sh('ffmpeg', '-y', '-loglevel', 'error', *ins, '-filter_complex', flt, '-map', '[o]', '-ar', '44100', '-ac', '1', f"{wd}/voz.wav")
    return words

# ---------------- efeitos sonoros (sintetizados) ----------------
def _t(d): return np.arange(int(SR * d)) / SR
def fx_gongo():
    t = _t(2.2); y = sum(a * np.sin(2 * np.pi * f * t) * np.exp(-t / d) for f, a, d in [(174, .5, .9), (246, .35, .7), (349, .25, .5), (523, .15, .35), (702, .1, .25)])
    return y * np.minimum(1, t / 0.004) * 0.5
def fx_sobe():
    t = _t(0.42); f = 180 + 420 * (t / 0.42) ** 1.5; return np.sin(2 * np.pi * np.cumsum(f) / SR) * np.sin(np.pi * t / 0.42) * 0.16
def fx_sino():
    t = _t(0.7); return (np.sin(2 * np.pi * 1318 * t) + .5 * np.sin(2 * np.pi * 1976 * t)) * np.exp(-t / .18) * 0.22
def fx_nocaute():
    t = _t(0.8); rng = np.random.default_rng(1)
    return (np.sin(2 * np.pi * (70 - 25 * t) * t) * np.exp(-t / .22) * .8 + rng.standard_normal(len(t)) * np.exp(-t / .03) * .25) * 0.7
def sfx_track(events, total, path):
    buf = np.zeros(int(SR * (total + 3))); gen = {'gongo': fx_gongo, 'sobe': fx_sobe, 'sino': fx_sino, 'nocaute': fx_nocaute}
    for t, k in events:
        y = gen[k](); i = int(t * SR); buf[i:i + len(y)] += y
    buf = np.clip(buf, -1, 1); w = wave.open(path, 'wb'); w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR)
    w.writeframes((buf * 32767).astype('<i2').tobytes()); w.close()

# ---------------- desenho ----------------
def paper(kind='pauta'):
    im = Image.new("RGB", (W, H), PAPER); d = ImageDraw.Draw(im)
    if kind == 'pauta':
        for y in range(54, H, 54): d.line([(0, y), (W, y)], fill="#E9E6DF", width=1)
    elif kind == 'margem':
        for y in range(60, H, 60): d.line([(0, y), (W, y)], fill="#DDE3EA", width=2)
        d.line([(58, 0), (58, H)], fill="#E7A39A", width=3)
    elif kind == 'quad':
        for y in range(0, H, 45): d.line([(0, y), (W, y)], fill="#DCEBE6", width=2)
        for x in range(0, W, 45): d.line([(x, 0), (x, H)], fill="#DCEBE6", width=2)
    return im
def sbox(d, x0, y0, x1, y1, fill=PAPER, outline=INK, width=5, s=10):
    d.rectangle([x0 + s, y0 + s, x1 + s, y1 + s], fill=INK); d.rectangle([x0, y0, x1, y1], fill=fill, outline=outline, width=width)
def dashes(d, x0, x1, y):
    for x in range(int(x0), int(x1), 26): d.line([(x, y), (min(x + 14, x1), y)], fill=INK, width=3)
def ctext(d, cx, y, t, f, fill=INK): d.text((cx - tw(t, f) / 2, y), t, font=f, fill=fill)
def tag(d, cy=132):
    f = F(26); t1, t2 = "RICO NO ", "PAPEL"; w = tw(t1 + t2, f); x = (W - w) / 2 - 20
    d.rectangle([x, cy - 26, x + w + 40, cy + 26], fill=PAPER, outline=INK, width=3)
    d.text((x + 20, cy - 15), t1, font=f, fill=INK); d.text((x + 20 + tw(t1, f), cy - 15), t2, font=f, fill=RED)
def boxlines(d, lines, size, cy, fill=PAPER, pad=44, lh=1.22, maxw=940, width=6):
    """lines=[(texto,cor)], caixa centralizada com sombra. Devolve (y0,y1)."""
    while size > 30 and max(tw(t, F(size)) for t, _ in lines) > maxw: size -= 2
    f = F(size); L = int(size * lh); bw = max(tw(t, f) for t, _ in lines) + 2 * pad; bh = L * len(lines) + pad
    x0 = (W - bw) / 2; y0 = cy - bh / 2; sbox(d, x0, y0, x0 + bw, y0 + bh, fill=fill, width=width, s=12); y = y0 + pad / 2
    for t, c in lines:
        ctext(d, W / 2, y, t, f, PAPER if fill in (GREEN, INK) and c == 0 else COL(c)); y += L
    return y0, y0 + bh
def stamp(im, text, color, cx, cy, size=46, ang=-8):
    f = F(size); w = int(tw(text, f)); s = Image.new("RGBA", (w + 64, size + 44), (0, 0, 0, 0)); d = ImageDraw.Draw(s)
    d.rounded_rectangle([3, 3, w + 60, size + 40], radius=8, fill=(251, 249, 244, 235), outline=color, width=6); d.text((32, 18), text, font=f, fill=color)
    s = s.rotate(-ang, expand=True, resample=Image.BICUBIC); im.paste(s, (int(cx - s.width / 2), int(cy - s.height / 2)), s)

_sp = {}
def boneco(side, scale):
    """Personagens originais. L = Parece rico (terno, oculos escuros, sacolas 10x e 12x). R = E rico no papel (camiseta, oculos, folha)."""
    k = (side, scale)
    if k in _sp: return _sp[k]
    S = 3 * scale; bw, bh = (350, 440) if side == 'L' else (345, 430); ox, oy = (75, 308) if side == 'L' else (1522, 322)
    im = Image.new("RGBA", (int(bw * S), int(bh * S)), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    def P(*pts): return [((x - ox) * S, (y - oy) * S) for x, y in pts]
    def Wd(w): return max(1, int(w * S))
    def circ(cx, cy, r, **kw): d.ellipse(P((cx - r, cy - r), (cx + r, cy + r)), **kw)
    if side == 'L':
        for a, b in (((178, 482), (128, 588)), ((322, 482), (372, 588))): d.line(P(a, b), fill=INK, width=Wd(36))
        circ(128, 590, 16, fill=CARD, outline=INK, width=Wd(5)); circ(372, 590, 16, fill=CARD, outline=INK, width=Wd(5))
        d.rectangle(P((205, 645), (238, 722)), fill=INK); d.rectangle(P((262, 645), (295, 722)), fill=INK)
        d.ellipse(P((183, 712), (243, 740)), fill=INK); d.ellipse(P((257, 712), (317, 740)), fill=INK)
        d.polygon(P((170, 470), (330, 470), (346, 650), (154, 650)), fill=INK)
        d.polygon(P((222, 471), (278, 471), (250, 545)), fill=CARD); d.polygon(P((243, 484), (257, 484), (264, 540), (250, 560), (236, 540)), fill=RED)
        circ(250, 400, 67, fill=INK); d.chord(P((183, 333), (317, 467)), -12, 192, fill=CARD); circ(250, 400, 67, outline=INK, width=Wd(6))
        d.polygon(P((205, 345), (265, 314), (310, 356), (250, 350)), fill=INK)
        d.rounded_rectangle(P((198, 386), (246, 418)), radius=Wd(8), fill=INK); d.rounded_rectangle(P((254, 386), (302, 418)), radius=Wd(8), fill=INK)
        d.line(P((184, 394), (316, 394)), fill=INK, width=Wd(5)); d.arc(P((232, 420), (278, 448)), 25, 155, fill=INK, width=Wd(5))
        for x0, tx in ((80, "10x"), (325, "12x")):
            d.arc(P((x0 + 22, 594), (x0 + 74, 652)), 180, 360, fill=INK, width=Wd(5))
            d.rectangle(P((x0, 625), (x0 + 95, 710)), fill=CARD, outline=INK, width=Wd(5))
            f = F(36 * S); d.text(((x0 + 47 - ox) * S - tw(tx, f) / 2, (648 - oy) * S), tx, font=f, fill=RED)
    else:
        for a, b in (((1596, 492), (1548, 588)), ((1748, 492), (1792, 566))):
            d.line(P(a, b), fill=INK, width=Wd(30)); d.line(P(a, b), fill=CARD, width=Wd(19))
        circ(1548, 590, 16, fill=CARD, outline=INK, width=Wd(5))
        d.rectangle(P((1625, 645), (1658, 722)), fill=INK); d.rectangle(P((1682, 645), (1715, 722)), fill=INK)
        d.ellipse(P((1603, 712), (1663, 740)), fill=INK); d.ellipse(P((1677, 712), (1737, 740)), fill=INK)
        d.polygon(P((1592, 473), (1750, 473), (1765, 648), (1577, 648)), fill=CARD)
        d.line(P((1592, 473), (1750, 473), (1765, 648), (1577, 648), (1592, 473)), fill=INK, width=Wd(6), joint='curve')
        d.rectangle(P((1693, 508), (1727, 541)), outline=INK, width=Wd(4)); d.line(P((1710, 484), (1710, 532)), fill=GREEN, width=Wd(9))
        circ(1670, 400, 67, fill=CARD); d.chord(P((1603, 333), (1737, 467)), 205, 335, fill=INK); circ(1670, 400, 67, outline=INK, width=Wd(6))
        for cx in (1643, 1697): circ(cx, 402, 19, fill=CARD, outline=INK, width=Wd(5)); circ(cx, 402, 5, fill=INK)
        d.line(P((1662, 400), (1678, 400)), fill=INK, width=Wd(5)); d.arc(P((1648, 425), (1692, 450)), 25, 155, fill=INK, width=Wd(5))
        pg = [(1768, 550), (1860, 567), (1838, 687), (1746, 668)]; d.polygon(P(*pg), fill=CARD); d.line(P(*pg, pg[0]), fill=INK, width=Wd(5), joint='curve')
        for i in range(3): d.line(P((1778, 578 + i * 20), (1842 - (22 if i == 2 else 0), 590 + i * 20 - (4 if i == 2 else 0))), fill=GREY, width=Wd(3))
        d.line(P((1772, 652), (1788, 666), (1826, 642)), fill=GREEN, width=Wd(7), joint='curve')
    im = im.resize((int(bw * scale), int(bh * scale)), Image.LANCZOS); _sp[k] = im; return im
def nome(d, side, cx, y, size=22):
    f = F(size)
    if side == 'L':
        t = "PARECE RICO"; w = tw(t, f); d.rectangle([cx - w / 2 - 12, y, cx + w / 2 + 12, y + size + 16], fill=INK); d.text((cx - w / 2, y + 7), t, font=f, fill=PAPER)
    else:
        a, b = "É RICO NO ", "PAPEL"; w = tw(a + b, f); d.rectangle([cx - w / 2 - 12, y, cx + w / 2 + 12, y + size + 16], fill=PAPER, outline=INK, width=3)
        d.text((cx - w / 2, y + 7), a, font=f, fill=INK); d.text((cx - w / 2 + tw(a, f), y + 7), b, font=f, fill=RED)
BASE = 1290
def dupla(im, d, scale=0.62, base=BASE, names=True):
    l = boneco('L', scale); r = boneco('R', scale)
    im.paste(l, (40, base - l.height + 4), l); im.paste(r, (W - 40 - r.width, base - r.height + 4), r)
    if names: nome(d, 'L', 40 + l.width / 2, base + 14); nome(d, 'R', W - 52 - r.width / 2, base + 14)
def placar(d, score, flash):
    f = F(24); y0, y1 = 196, 262; x = 110
    d.rectangle([x + 8, y0 + 8, 978, y1 + 8], fill=INK); d.rectangle([x, y0, 970, y1], fill=PAPER, outline=INK, width=4)
    ctext(d, 265, y0 + 20, "PARECE RICO", f); a, b = "É RICO NO ", "PAPEL"; w = tw(a + b, f)
    d.text((810 - w / 2, y0 + 20), a, font=f, fill=INK); d.text((810 - w / 2 + tw(a, f), y0 + 20), b, font=f, fill=RED)
    d.rectangle([440, y0, 640, y1], fill=GREEN if flash else INK); ctext(d, 540, y0 + 10, f"{score[0]} x {score[1]}", F(40), PAPER)
def caption(d, segs, cy=1500, maxw=900):
    toks = []
    for tx, c in segs:
        if c: toks.append((tx, c))
        else: toks += [(w, 0) for w in tx.split()]
    size = 58
    while True:
        f = F(size); sp = tw(" ", f); lines = [[]]; lw = 0
        for tx, c in toks:
            w = tw(tx, f)
            if lines[-1] and lw + sp + w > maxw: lines.append([]); lw = 0
            lw += (sp if lines[-1] else 0) + w; lines[-1].append((tx, c, w))
        if len(lines) <= 2 or size <= 40: break
        size -= 4
    lh = int(size * 1.22); ws = [sum(t[2] for t in l) + sp * (len(l) - 1) for l in lines]
    bw = max(ws) + 64; bh = lh * len(lines) + 36; x0 = (W - bw) / 2; y0 = cy - bh / 2; sbox(d, x0, y0, x0 + bw, y0 + bh, width=4, s=8); y = y0 + 18
    for l, lw_ in zip(lines, ws):
        x = (W - lw_) / 2
        for tx, c, w in l: d.text((x, y), tx, font=f, fill=COL(c)); x += w + sp
        y += lh

# ---------------- cenas ----------------
def c_hook(im, d, c, p):
    tag(d, 150); boxlines(d, [(c['top'], 0)], 92, 330)
    l = boneco('L', 0.9); r = boneco('R', 0.9); im.paste(l, (95, 560), l); im.paste(r, (W - 95 - r.width, 569), r)
    d.line([(540, 540), (540, 700)], fill=INK, width=4); d.line([(540, 840), (540, 1010)], fill=INK, width=4)
    d.ellipse([490, 720, 590, 820], fill=INK); ctext(d, 540, 738, "x", F(56), PAPER)
    nome(d, 'L', 95 + l.width / 2, 968, 26); nome(d, 'R', W - 95 - r.width / 2, 968, 26)
    nums = c.get('nums')
    for side, cx in (('L', 95 + l.width / 2), ('R', W - 95 - r.width / 2)):
        ctext(d, cx, 1030, c.get('sal', "R$ 25.000"), F(54)); ctext(d, cx, 1094, "por mês", F(28, False), GREY)
        if nums and side in p:   # numero da abertura: entra crescendo nos primeiros 3 segundos
            t, col = pre(nums[side][0]); e = ease(p[side]); f = F(int(44 + 26 * e)); w = tw(t, f) + 44; hh = f.size + 30; yb = 1150
            d.rectangle([cx - w / 2 + 8, yb + 8, cx + w / 2 + 8, yb + hh + 8], fill=INK); d.rectangle([cx - w / 2, yb, cx + w / 2, yb + hh], fill=CARD, outline=col, width=5)
            ctext(d, cx, yb + 12, t, f, col); ctext(d, cx, yb + hh + 18, nums[side][1], fit(nums[side][1], 26, 440, False), GREY)
    y0, y1 = boxlines(d, c['q'], 80, 1440 if nums else 1330)
    if c.get('regra'): ctext(d, 540, y1 + 44, c['regra'], F(36), INK)
def c_round(im, d, c, p):
    f = F(30); w = tw(c['pill'], f); d.rectangle([540 - w / 2 - 22, 312, 540 + w / 2 + 22, 366], fill=INK); ctext(d, 540, 322, c['pill'], f, PAPER)
    ctext(d, 540, 386, c['title'], fit(c['title'], 60, 980)); ctext(d, 540, 458, c.get('sub', ''), F(28, False), GREY)
    for i, (k, tx) in enumerate(c.get('det', [])):
        if k in p: t, col = pre(tx); ctext(d, 540, 506 + 48 * i, t, fit(t, 34, 1000), col)
    d.line([(50, BASE), (1030, BASE)], fill=INK, width=5); dupla(im, d)
    ctext(d, 540, BASE + 62, "Valores ilustrativos.", F(22, False), GREY)
    mx = max(c['L'][0], c['R'][0]); won = 'win' in p; wn = c.get('win')
    for side, x0 in (('L', 300), ('R', 570)):
        if side not in p: continue
        v, lab, sub = c[side]; h = max(12, int(480 * v / mx * ease(p[side]))); col = INK
        if won and wn in ('L', 'R'): col = GREEN if wn == side else RED
        elif lab.startswith('!'): col = RED
        d.rectangle([x0 + 8, BASE - h + 8, x0 + 218, BASE], fill=INK); d.rectangle([x0, BASE - h, x0 + 210, BASE], fill=col, outline=INK, width=4)
        ctext(d, x0 + 105, BASE - h - 96, lab.lstrip('!+'), F(46), col); ctext(d, x0 + 105, BASE - h - 42, sub, fit(sub, 26, 256, False), GREY)
    if won:
        tx = c.get('stamp', 'EMPATE' if wn == 'tie' else 'VENCE')
        if wn == 'tie': stamp(im, tx, INK, 540, 650, 46, -4)
        else: stamp(im, tx, GREEN, 915 if wn == 'R' else 165, 770 if tx == 'VENCE' else 720, 46 if tx == 'VENCE' else 40, -8)
def c_card(im, d, c, p):
    rows = c['rows']; x0, x1 = 70, 1010; rh = c.get('rh', 92); h = 118 + rh * len(rows) + 60; y0 = c.get('y', 400)
    sbox(d, x0, y0, x1, y0 + h, fill=CARD); d.text((x0 + 40, y0 + 30), c['title'], font=fit(c['title'], 36, x1 - x0 - 80), fill=INK); dashes(d, x0 + 40, x1 - 40, y0 + 88)
    y = y0 + 118
    for k, a, b, col in rows:
        if k is None or k in p:
            if b:
                fv = F(50); d.text((x1 - 40 - tw(b, fv), y), b, font=fv, fill=COL(col)); d.text((x0 + 40, y + 6), a, font=fit(a, 40, x1 - x0 - 110 - tw(b, fv)), fill=COL(col))
            else: d.text((x0 + 40, y + 4), a, font=fit(a, 44, x1 - x0 - 80), fill=COL(col))
        y += rh
    d.text((x0 + 40, y0 + h - 44), "Valores ilustrativos.", font=F(22, False), fill=GREY)
    d.line([(50, BASE), (1030, BASE)], fill=INK, width=5); dupla(im, d, 0.5)
def c_frase(im, d, c, p):
    boxlines(d, c['a'], 66, 700)
    if 'b' in p: boxlines(d, c['b'], 66, 930, fill=INK)
    d.line([(50, BASE), (1030, BASE)], fill=INK, width=5); dupla(im, d, 0.5)
def c_cta(im, d, c, p):
    boxlines(d, c['lines'], 80, 660, fill=GREEN, pad=60)
    boxlines(d, [(c['segue'], 0)], 38, 960, pad=36, width=4)
    d.line([(50, BASE), (1030, BASE)], fill=INK, width=5); dupla(im, d, 0.5)
TYPES = {'hook': c_hook, 'round': c_round, 'card': c_card, 'frase': c_frase, 'cta': c_cta}

# ---------------- linha do tempo e render ----------------
def q(t): return round(t * FPS) / FPS
def montar(nome_saida, roteiro, SC, wd, trilhas, tail=1.0, capsoff=('hook',), cap_y=1500):
    blocks = parse(roteiro); words = narrar(blocks, wd)
    units = []; dirs = []; wi = 0; pend = []
    for b in blocks:
        for it in b['items']:
            if it[0] == 'dir': pend.append((it[1], it[2])); continue
            t0 = words[wi][1]; dirs += [(k, v, t0) for k, v in pend]; pend = []
            if it[0] == 'w': units.append([it[1], t0, words[wi][2], 0, 0]); wi += 1
            else:
                n = len(it[1]); tx, col = pre(it[2]); units.append([tx, t0, words[wi + n - 1][2], {INK: 0, RED: 1, GREEN: 2}[col], 1]); wi += n
    TOTAL = q(words[-1][2] + tail)
    # legendas de 2 a 4 palavras
    chunks = []; cur = []
    def flush():
        nonlocal cur
        if cur: chunks.append(cur); cur = []
    for u in units:
        tx = u[0]; nw = sum(len(x[0].split()) for x in cur); nc = sum(len(x[0]) + 1 for x in cur)
        if u[4]:
            if cur and not (nw <= 2 and nc + len(tx) <= 22): flush()
            cur.append(u)
            if tx[-1] in '.?!:,': flush()
            continue
        if cur and (nw >= 4 or nc + len(tx) > 22): flush()
        cur.append(u)
        if tx[-1] in '.?!:' or (tx[-1] == ',' and sum(len(x[0].split()) for x in cur) >= 2): flush()
    flush(); i = 0
    while i < len(chunks) - 1:
        if chunks[i + 1][0][1] - chunks[i][0][1] < 0.4 and sum(len(x[0].split()) for x in chunks[i] + chunks[i + 1]) <= 6: chunks[i] += chunks.pop(i + 1)
        else: i += 1
    caps = [(q(c[0][1]), [(x[0], x[3]) for x in c]) for c in chunks]
    # cenas, revelacoes, placar, efeitos
    scenes = []; score = [(0.0, (0, 0))]; fx = []
    for k, v, t in dirs:
        if k == 's':
            t = 0.0 if t < 0.3 else q(max(0, t - 0.10)); scenes.append({'n': v, 't': t, 'rev': {}})
            if SC[v]['type'] == 'round': fx.append((t, 'gongo'))
        elif k == 'score': a, b = v.split('-'); score.append((0.0 if t < 0.3 else q(t), (int(a), int(b))))
        elif k == 'r':
            s = scenes[-1]; s['rev'][v] = q(t); c = SC[s['n']]
            if c['type'] == 'round' and v in ('L', 'R'): fx.append((q(t), 'sobe'))
            if v == 'win' and c['type'] == 'round':
                a, b = score[-1][1]; wn = c.get('win')
                if wn in ('L', 'R') and not c.get('nopoint'): score.append((q(t), (a + (wn == 'L'), b + (wn == 'R'))))
                fx.append((q(t), 'nocaute' if c.get('stamp') == 'NOCAUTE' else 'sino'))
    bg = paper(); cache = {}; N = round(TOTAL * FPS); out = f"{wd}/video.mp4"
    enc = subprocess.Popen(['ffmpeg', '-y', '-loglevel', 'error', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}', '-r', str(FPS), '-i', '-',
                            '-c:v', 'libx264', '-preset', 'medium', '-crf', '21', '-profile:v', 'high', '-pix_fmt', 'yuv420p', out], stdin=subprocess.PIPE)
    for n in range(N):
        t = n / FPS + 1e-6; s = [x for x in scenes if x['t'] <= t][-1]; c = SC[s['n']]
        p = {k: round(min(1, (t - tk) / 0.5), 2) for k, tk in s['rev'].items() if tk <= t}
        st, sc = [x for x in score if x[0] <= t][-1]; flash = st > 0 and t - st < 0.9
        cap = None
        if c['type'] not in capsoff:
            cc = [x for x in caps if x[0] <= t]; cap = cc[-1][1] if cc else None
        key = json.dumps([s['n'], s['t'], sorted(p.items()), sc, flash, cap], ensure_ascii=False)
        if key not in cache:
            im = bg.copy(); d = ImageDraw.Draw(im)
            if c['type'] not in ('hook', 'sheet'): tag(d); placar(d, sc, flash)
            TYPES[c['type']](im, d, c, p)
            if cap: caption(d, cap, c.get('cap_y', cap_y))
            cache[key] = im.tobytes()
        enc.stdin.write(cache[key])
    enc.stdin.close(); enc.wait()
    # audio: voz na frente, trilha 15 dB abaixo, efeitos baixos
    sfx_track(fx, TOTAL, f"{wd}/sfx.wav"); ins = []; flt = ''
    for i, tr in enumerate(trilhas): ins += ['-i', tr]
    if len(trilhas) > 1:
        prev = '[0]'
        for i in range(1, len(trilhas)): flt += f"{prev}[{i}]acrossfade=d=2:c1=tri:c2=tri[x{i}];"; prev = f"[x{i}]"
        sh('ffmpeg', '-y', '-loglevel', 'error', *ins, '-filter_complex', flt.rstrip(';'), '-map', prev, '-ar', '48000', '-ac', '2', f"{wd}/cama.wav")
    else: sh('ffmpeg', '-y', '-loglevel', 'error', '-i', trilhas[0], '-ar', '48000', '-ac', '2', f"{wd}/cama.wav")
    g = (meanvol(f"{wd}/voz.wav") - 15) - meanvol(f"{wd}/cama.wav")
    sh('ffmpeg', '-y', '-loglevel', 'error', '-i', out, '-i', f"{wd}/voz.wav", '-i', f"{wd}/cama.wav", '-i', f"{wd}/sfx.wav", '-filter_complex',
       f"[2:a]volume={g:.1f}dB,afade=t=in:d=0.4,afade=t=out:st={TOTAL - 1.0:.2f}:d=1.0[m];[1:a]aresample=48000,pan=stereo|c0=c0|c1=c0[v];"
       f"[3:a]aresample=48000,volume=-9dB,pan=stereo|c0=c0|c1=c0[f];[v][m][f]amix=inputs=3:duration=longest:normalize=0[a]",
       '-map', '0:v', '-map', '[a]', '-c:v', 'copy', '-c:a', 'aac', '-b:a', '128k', '-ar', '48000', '-ac', '2', '-t', f"{TOTAL:.3f}", '-movflags', '+faststart', nome_saida)
    json.dump({'total': TOTAL, 'scenes': [(s['n'], s['t']) for s in scenes], 'score': score, 'caps': [(t, ' '.join(x[0] for x in c)) for t, c in caps]},
              open(f"{wd}/info.json", 'w'), ensure_ascii=False, indent=0)
    print(f"{nome_saida}: {TOTAL:.1f} s, {len(cache)} telas, trilha {g:.1f} dB, menor legenda {min(b[0] - a[0] for a, b in zip(caps, caps[1:])):.2f} s")

# ---------------- loop mudo ----------------
def loop_mudo(nome_saida, desenha, paradas, trilha, wd, seg=9.6, kind='margem', ss=4.0):
    """desenha(im,d) pinta o texto parado numa camada transparente. paradas=[(x0,y0,x1,y1)] do marcador amarelo, em laco."""
    os.makedirs(wd, exist_ok=True); bg = paper(kind).convert("RGBA"); tx = Image.new("RGBA", (W, H), (0, 0, 0, 0)); desenha(tx, ImageDraw.Draw(tx))
    N = round(seg * FPS); per = N / len(paradas); out = f"{wd}/video.mp4"
    enc = subprocess.Popen(['ffmpeg', '-y', '-loglevel', 'error', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}', '-r', str(FPS), '-i', '-',
                            '-c:v', 'libx264', '-preset', 'medium', '-crf', '20', '-profile:v', 'high', '-pix_fmt', 'yuv420p', out], stdin=subprocess.PIPE)
    for n in range(N):
        i = int(n // per); f = (n - i * per) / per; a = paradas[i]; b = paradas[(i + 1) % len(paradas)]
        e = ease((f - 0.78) / 0.22) if f > 0.78 else 0; r = [a[j] + (b[j] - a[j]) * e for j in range(4)]
        im = bg.copy(); ImageDraw.Draw(im).rounded_rectangle(r, radius=10, fill=YEL); im.alpha_composite(tx); enc.stdin.write(im.convert("RGB").tobytes())
    enc.stdin.close(); enc.wait(); g = -19 - meanvol(trilha)
    sh('ffmpeg', '-y', '-loglevel', 'error', '-i', out, '-ss', str(ss), '-i', trilha, '-filter_complex',
       f"[1:a]volume={g:.1f}dB,afade=t=in:d=0.25,afade=t=out:st={seg - 0.35:.2f}:d=0.35[a]", '-map', '0:v', '-map', '[a]', '-c:v', 'copy',
       '-c:a', 'aac', '-b:a', '128k', '-ar', '48000', '-ac', '2', '-t', f"{seg:.3f}", '-movflags', '+faststart', nome_saida)
    print(f"{nome_saida}: {seg} s")
