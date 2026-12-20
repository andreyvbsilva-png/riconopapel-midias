# semana.py: pecas da semana de 21 a 27/12/2026. Uso: . ./env.sh; python3 semana.py cartao|fds
import sys, rnp
from rnp import *
T1, T2 = "mus/t1.wav", "mus/t2.wav"
def rd(n, title, sub, L, R, win='R', **k): return dict(type='round', pill=f"ROUND {n}" if isinstance(n, int) else n, title=title, sub=sub, L=L, R=R, win=win, **k)
REGRA = "Ganha o round quem gasta menos."
SEGUE = "Segue: toda semana tem luta nova."
SC_CARTAO = {
 'hook': dict(type='hook', top="MESMO SALÁRIO.", q=[("QUEM ESTOURA", 0), ("O CARTÃO?", 1)], regra=REGRA),
 'r1': rd(1, "COMPRA POR IMPULSO", "no cartão, por mês", (2300, "!R$ 2.300", "compra na hora"), (1050, "R$ 1.050", "espera 48 horas"),
          det=[('s1', "+Espera 48 horas antes de comprar"), ('s2', "5 compras de R$ 250 não passam da espera")]),
 'r2': rd(2, "ASSINATURAS E APLICATIVOS", "por mês", (400, "!R$ 400", "tudo ativo"), (150, "R$ 150", "só o que usa"),
          det=[('s1', "+Cancelou 5 de R$ 50")]),
 'tang': dict(type='card', title="O QUE FICA NO BOLSO DELE", rows=[('a', "Compra por impulso", "R$ 1.250", 0), ('a', "Assinaturas", "R$ 250", 0),
              ('a', "Por mês", "R$ 1.500", 2), ('b', "Por dia: menos que um delivery", "R$ 50", 0), ('c', "Em um ano", "R$ 18.000", 2)]),
 'frase': dict(type='frase', a=[("O CARTÃO", 0), ("É O MESMO.", 0)], b=[("MUDA QUEM", 0), ("ESPERA DOIS DIAS.", 0)]),
 'cta': dict(type='cta', lines=[("QUAL COMPRA", 0), ("NÃO AGUENTAVA", 0), ("48 HORAS?", 0), ("COMENTA.", 0)], segue=SEGUE),
}
SC_FDS = {
 'hook': dict(type='hook', top="MESMO SALÁRIO.", q=[("QUEM VOLTA DO", 0), ("FERIADÃO DEVENDO?", 1)], regra=REGRA),
 'r1': rd(1, "ESCOLA E SAÚDE", "por mês", (6400, "R$ 6.400", "escola + saúde"), (6400, "R$ 6.400", "escola + saúde"), 'tie',
          det=[('s1', "O que não dá pra cortar, ele não corta")]),
 'r2': rd(2, "FIM DE SEMANA E LAZER", "por mês", (1500, "!R$ 1.500", "sem teto"), (800, "R$ 800", "com teto"),
          det=[('s1', "Ele sai todo fim de semana"), ('s2', "+Teto: 2 saídas de R$ 350 a menos")]),
 'tang': dict(type='card', title="O QUE OS R$ 700 VIRAM", rows=[('a', "Por mês", "R$ 700", 0), ('b', "Em um ano (700 x 12)", "R$ 8.400", 2),
              ('c', "IPVA + IPTU + matrícula", "R$ 8.800", 0), ('c', "Quase as 3 contas de janeiro", None, 2)]),
 'frase': dict(type='frase', a=[("O FERIADO", 0), ("É O MESMO.", 0)], b=[("MUDA QUEM DEFINIU", 0), ("O TETO ANTES.", 0)]),
 'cta': dict(type='cta', lines=[("QUAL É O TETO", 0), ("DO SEU FIM", 0), ("DE SEMANA?", 0), ("COMENTA.", 0)], segue=SEGUE),
}
def cartao(): montar("out/2026-12-22-rounds-cartao.mp4", "rot/cartao.txt", SC_CARTAO, "w_cartao", [T2])
def fds(): montar("out/2026-12-24-rounds-fim-de-semana.mp4", "rot/fds.txt", SC_FDS, "w_fds", [T1])

# ---------------- TREGUA DE NATAL (SEX 25/12), 9.6 s, sem narracao ----------------
def gorro(d, cx, cy, r):
    d.polygon([(cx - 0.86 * r, cy - 0.70 * r), (cx + 0.86 * r, cy - 0.70 * r), (cx + 0.62 * r, cy - 1.95 * r)], fill=RED, outline=INK)
    d.line([(cx - 0.86 * r, cy - 0.70 * r), (cx + 0.62 * r, cy - 1.95 * r), (cx + 0.86 * r, cy - 0.70 * r)], fill=INK, width=5, joint='curve')
    d.rounded_rectangle([cx - 1.0 * r, cy - 0.92 * r, cx + 1.0 * r, cy - 0.56 * r], radius=12, fill=CARD, outline=INK, width=5)
    d.ellipse([cx + 0.62 * r - 0.24 * r, cy - 1.95 * r - 0.24 * r, cx + 0.62 * r + 0.24 * r, cy - 1.95 * r + 0.24 * r], fill=CARD, outline=INK, width=5)
def tregua():
    wd = "w_tregua"; os.makedirs(wd, exist_ok=True); seg = 9.6; s = 1.1
    def tela(fase):
        im = paper('pauta'); d = ImageDraw.Draw(im); tag(d, 150)
        if fase == 0: boxlines(d, [("HOJE NÃO", 0), ("TEM LUTA.", 1)], 100, 380)
        else: boxlines(d, [("FELIZ", 0), ("NATAL.", 1)], 110, 380)
        l = boneco('L', s); r = boneco('R', s); xl = 120; xr = W - 120 - r.width; yt = 690
        im.paste(l, (xl, yt), l); im.paste(r, (xr, yt + 9), r)
        gorro(d, xl + 175 * s, yt + 92 * s, 67 * s); gorro(d, xr + 148 * s, yt + 9 + 78 * s, 67 * s)
        nome(d, 'L', xl + l.width / 2, yt + l.height + 16, 26); nome(d, 'R', xr + r.width / 2, yt + l.height + 16, 26)
        stamp(im, "TRÉGUA", GREEN, 540, 940, 46, -6)
        if fase == 2:
            boxlines(d, [("A luta volta amanhã:", 0), ("quanto custou", 0), ("o seu Natal?", 1)], 54, 1375)
            boxlines(d, [("Segue pra ver.", 0)], 46, 1582, fill=GREEN, pad=40)
        return im
    T = [tela(0), tela(1), tela(2)]; cuts = [3.0, 5.6]; N = round(seg * FPS); out = f"{wd}/video.mp4"
    enc = subprocess.Popen(['ffmpeg', '-y', '-loglevel', 'error', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}', '-r', str(FPS), '-i', '-',
                            '-c:v', 'libx264', '-preset', 'medium', '-crf', '20', '-profile:v', 'high', '-pix_fmt', 'yuv420p', out], stdin=subprocess.PIPE)
    B = [t.tobytes() for t in T]
    for n in range(N):
        t = n / FPS; enc.stdin.write(B[0 if t < cuts[0] else 1 if t < cuts[1] else 2])
    enc.stdin.close(); enc.wait()
    sfx_track([(0.05, 'gongo'), (cuts[0], 'sino'), (cuts[1], 'sino')], seg, f"{wd}/sfx.wav"); g = -19 - meanvol(T1)
    sh('ffmpeg', '-y', '-loglevel', 'error', '-i', out, '-ss', '4.0', '-i', T1, '-i', f"{wd}/sfx.wav", '-filter_complex',
       f"[1:a]volume={g:.1f}dB,afade=t=in:d=0.25,afade=t=out:st={seg - 0.6:.2f}:d=0.6[m];[2:a]aresample=48000,volume=-12dB,pan=stereo|c0=c0|c1=c0[f];[m][f]amix=inputs=2:duration=first:normalize=0[a]",
       '-map', '0:v', '-map', '[a]', '-c:v', 'copy', '-c:a', 'aac', '-b:a', '128k', '-ar', '48000', '-ac', '2', '-t', f"{seg:.3f}", '-movflags', '+faststart', "out/2026-12-25-tregua-de-natal.mp4")
    print("tregua ok")

# ---------------- LOOPS MUDOS ----------------
def rodape(d, y, t="Valores ilustrativos, sem rendimento."): ctext(d, 540, y, t, F(22, False), GREY)
def tabela():   # QUA 23/12
    meses = "JAN FEV MAR ABR MAI JUN JUL AGO SET OUT NOV DEZ".split(); GX, GY, CW, CH, GAP = 60, 566, 150, 80, 12
    rows = [("3 deliveries a menos por semana", "3 x R$ 80 x 4 semanas", "R$ 960"), ("2 jantares fora a menos", "2 x R$ 350", "R$ 700"), ("Compra por impulso", "a menos no mês", "R$ 840")]
    Y0, RH = 944, 104
    def des(im, d):
        tag(d, 150); boxlines(d, [("BORA JUNTAR", 0), ("R$ 30 MIL EM 2027?", 1)], 84, 350)
        ctext(d, 540, 508, "12 meses de R$ 2.500", F(32), GREY)
        for i, m in enumerate(meses):
            x = GX + (i % 6) * (CW + GAP); y = GY + (i // 6) * (CH + GAP)
            d.rectangle([x, y, x + CW, y + CH], fill=CARD, outline=INK, width=3); d.text((x + 10, y + 6), m, font=F(20), fill=GREY); ctext(d, x + CW / 2, y + 32, "2.500", F(34))
        ctext(d, 540, 762, "TOTAL: R$ 30.000", F(50), GREEN)
        d.rectangle([60, 852, 1020, 918], fill=INK); ctext(d, 540, 866, "A COLUNA QUE FALTA: DE ONDE SAI", F(36), PAPER)
        for i, (a, s_, v) in enumerate(rows):
            y = Y0 + i * RH; d.text((80, y + 10), a, font=fit(a, 38, 660), fill=INK); d.text((80, y + 58), s_, font=F(26, False), fill=GREY); d.text((1000 - tw(v, F(50)), y + 22), v, font=F(50), fill=INK)
        y = Y0 + 3 * RH + 6; dashes(d, 80, 1000, y); d.text((80, y + 26), "SOMA", font=F(44), fill=GREEN); v = "R$ 2.500 por mês"; d.text((1000 - tw(v, F(50)), y + 22), v, font=F(50), fill=GREEN)
        ctext(d, 540, y + 116, "São uns R$ 83 por dia:", F(38)); ctext(d, 540, y + 164, "o preço de um delivery.", F(38))
        y0, y1 = boxlines(d, [("Salva pra começar no dia 1º.", 0)], 46, 1556, fill=GREEN, pad=40, maxw=880); rodape(d, y1 + 26)
    st = [(48, GY - 10, 1032, GY + 2 * CH + GAP + 10), (250, 752, 830, 822)] + [(66, Y0 + i * RH + 2, 1014, Y0 + i * RH + 98) for i in range(3)] + [(66, Y0 + 3 * RH + 20, 1014, Y0 + 3 * RH + 92)]
    loop_mudo("out/2026-12-23-tabela-2027.mp4", des, st, T2, "w_tab", seg=9.6, kind='margem')
def natal():    # SAB 26/12
    rows = [("Presentão", "o console novo com o jogo", "R$ 5.550"), ("Presentes", "12 x R$ 400", "R$ 4.800"), ("Roupa nova", "4 x R$ 600", "R$ 2.400"), ("Ceia pra 12", "bancada sozinho", "R$ 1.800")]
    Y0, RH = 556, 108
    def des(im, d):
        tag(d, 150); boxlines(d, [("QUANTO CUSTOU", 0), ("O SEU NATAL?", 1)], 88, 350)
        for i, (a, s_, v) in enumerate(rows):
            y = Y0 + i * RH; d.text((90, y + 12), f"{i + 1}. {a}", font=F(42), fill=INK); d.text((90, y + 64), "   " + s_, font=F(26, False), fill=GREY); d.text((990 - tw(v, F(52)), y + 24), v, font=F(52), fill=INK)
        y = Y0 + 4 * RH + 6; dashes(d, 90, 990, y); d.text((90, y + 30), "SOMA", font=F(46), fill=RED); v = "R$ 14.550"; d.text((990 - tw(v, F(58)), y + 22), v, font=F(58), fill=RED)
        ctext(d, 540, y + 132, "Em 10x: R$ 1.455 por mês", F(50), RED); ctext(d, 540, y + 194, "até outubro. Uma parcela de carro.", F(34))
        ctext(d, 540, y + 290, "NATAL DE 2027 À VISTA:", F(36), GREEN); ctext(d, 540, y + 338, "R$ 40 por dia, desde hoje", F(52), GREEN)
        ctext(d, 540, y + 404, "um delivery de R$ 80 a menos a cada 2 dias", F(30))
        y0, y1 = boxlines(d, [("Soma o seu e comenta o total.", 0)], 46, 1560, fill=GREEN, pad=40, maxw=880); rodape(d, y1 + 26)
    yb = Y0 + 4 * RH + 6
    st = [(76, Y0 + i * RH + 4, 1004, Y0 + i * RH + 102) for i in range(4)] + [(76, yb + 16, 1004, yb + 96), (120, yb + 124, 960, yb + 240), (120, yb + 282, 960, yb + 446)]
    loop_mudo("out/2026-12-26-custo-do-natal.mp4", des, st, T1, "w_nat", seg=9.6, kind='pauta')
def casal():    # DOM 27/12
    c1 = [("3 deliveries", "a menos por semana", "R$ 960"), ("2 jantares fora", "a menos no mês", "R$ 700"), ("Impulso", "compras a menos", "R$ 840")]
    c2 = [("Assinaturas", "apps cancelados", "R$ 300"), ("6 almoços fora", "a menos, R$ 60 cada", "R$ 360"), ("Celular novo", "não trocou: parcela", "R$ 840"), ("10 cafés na rua", "com lanche, R$ 25 cada", "R$ 250"), ("Impulso", "compras a menos", "R$ 750")]
    CY0, CW, HB, BODY, TOT = 590, 470, 66, 430, 88
    def des(im, d):
        tag(d, 150); boxlines(d, [("CASAL: R$ 60 MIL", 0), ("EM 2027.", 1), ("Cada um com a sua tabela", 0)], 68, 372)
        for x0, tit, rows in ((60, "VOCÊ", c1), (550, "SEU PAR", c2)):
            sbox(d, x0, CY0, x0 + CW, CY0 + HB + BODY + TOT, fill=CARD, s=10); d.rectangle([x0, CY0, x0 + CW, CY0 + HB], fill=INK); ctext(d, x0 + CW / 2, CY0 + 14, tit, F(36), PAPER)
            rh = BODY / len(rows)
            for i, (a, s_, v) in enumerate(rows):
                y = CY0 + HB + i * rh + (rh - 66) / 2; fv = F(36); d.text((x0 + CW - 20 - tw(v, fv), y + 12), v, font=fv, fill=INK)
                d.text((x0 + 20, y - 2), a, font=fit(a, 32, CW - 56 - tw(v, fv)), fill=INK); d.text((x0 + 20, y + 40), s_, font=fit(s_, 22, CW - 56 - tw(v, fv), False), fill=GREY)
                if i: d.line([(x0 + 16, CY0 + HB + i * rh), (x0 + CW - 16, CY0 + HB + i * rh)], fill="#CFCBC2", width=2)
            yt = CY0 + HB + BODY; d.line([(x0, yt), (x0 + CW, yt)], fill=INK, width=4); ctext(d, x0 + CW / 2, yt + 20, "R$ 2.500 por mês", F(40), GREEN)
        yb = CY0 + HB + BODY + TOT
        ctext(d, 540, yb + 50, "JUNTOS: R$ 5.000 POR MÊS", F(46)); ctext(d, 540, yb + 112, "R$ 60.000 EM 2027", F(66), GREEN)
        ctext(d, 540, yb + 204, "R$ 83 por dia de cada um: um delivery.", F(34))
        y0, y1 = boxlines(d, [("Manda pra quem divide", 0), ("as contas com você.", 0)], 46, 1520, fill=GREEN, pad=40, maxw=880); rodape(d, y1 + 26)
    yb = CY0 + HB + BODY + TOT
    st = [(48, CY0 - 12, 542, yb + 22), (538, CY0 - 12, 1032, yb + 22), (190, yb + 42, 890, yb + 104), (190, yb + 108, 890, yb + 190)]
    loop_mudo("out/2026-12-27-casal-duas-tabelas.mp4", des, st, T2, "w_cas", seg=9.6, kind='quad')

if __name__ == '__main__':
    for a in sys.argv[1:]: globals()[a]()
