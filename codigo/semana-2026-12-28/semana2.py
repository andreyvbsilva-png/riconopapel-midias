# semana2.py: revisao de 20/12 a noite (pesquisa de virais). Rounds com numero na abertura e sem empate;
# lacos novos com video real de fundo, 6,5 s, texto todo de uma vez. Uso: . ./env.sh; python3 semana2.py cartao fds split degraus dezmil
import sys, os, subprocess, rnp
from rnp import *
from semana import SC_CARTAO, SC_FDS, rd, SEGUE, T1, T2
SC_C2 = dict(SC_CARTAO); SC_C2['hook'] = dict(type='hook', top="MESMO SALÁRIO.", q=[("QUEM ESTOURA", 0), ("O CARTÃO?", 1)],
    nums={'L': ("!R$ 2.700", "impulso + assinaturas, por mês"), 'R': ("+R$ 1.200", "impulso + assinaturas, por mês")})
SC_F2 = dict(SC_FDS); SC_F2['hook'] = dict(type='hook', top="MESMO SALÁRIO.", q=[("QUEM VOLTA DO", 0), ("FERIADÃO DEVENDO?", 1)],
    nums={'L': ("!R$ 1.680", "fim de semana, por mês"), 'R': ("+R$ 980", "fim de semana, por mês")})
SC_F2['r1'] = rd(1, "JANTAR FORA", "por mês", (1050, "!R$ 1.050", "3 jantares"), (700, "R$ 700", "2 jantares"),
    det=[('s1', "Ele sai todo fim de semana"), ('s2', "+1 jantar de R$ 350 a menos no mês")])
SC_F2['r2'] = rd(2, "DELIVERY NO FIM DE SEMANA", "por mês", (630, "!R$ 630", "9 pedidos"), (280, "R$ 280", "4 pedidos"),
    det=[('s1', "+5 pedidos de R$ 70 a menos")])
def cartao(): montar("out2/2026-12-22-rounds-cartao-v2.mp4", "rot2/cartao.txt", SC_C2, "w2_cartao", [T2])
def fds(): montar("out2/2026-12-24-rounds-feriadao-v2.mp4", "rot2/fds.txt", SC_F2, "w2_fds", [T1])

# ---------------- LACOS COM VIDEO REAL DE FUNDO ----------------
SEG = 6.5
FIM = 0.0          # segundos de tela final ("segue o Rico no Papel" com seta para o botao). 0 desliga. Ligado, o arquivo sai com o sufixo -ig.
def tela_fim(im, d):
    d.rectangle([0, 0, W, H], fill=(0, 0, 0, 96)); tag(d, 240)
    y0, y1 = boxlines(d, [("SEGUE O", 0), ("RICO NO PAPEL", 1)], 84, 700)
    t = "Toda semana, um salário diferente."; f = F(34); w = tw(t, f); d.rectangle([540 - w / 2 - 24, y1 + 22, 540 + w / 2 + 24, y1 + 76], fill=YEL, outline=INK, width=3); ctext(d, 540, y1 + 30, t, f, INK)
    boxlines(d, [("O botão de seguir", 0), ("fica aqui embaixo", 0)], 44, 1175, fill=GREEN, pad=30, maxw=760)
    X = 640; pts = [(X - 24, 1290), (X + 24, 1290), (X + 24, 1510), (X + 84, 1510), (X, 1640), (X - 84, 1510), (X - 24, 1510)]
    d.polygon([(x + 7, y + 7) for x, y in pts], fill=INK); d.polygon(pts, fill=RED, outline=INK, width=5)
def real(nome_saida, fundos, desenha, trilha, wd, ss=4.0, escuro=0.34, larg=None):
    """fundos=[(arquivo, inicio, altura_escala, y_corte)] um (tela cheia) ou dois (tela dividida). desenha(im,d) pinta o texto numa camada transparente."""
    TOT = SEG + FIM
    if FIM: nome_saida = nome_saida.replace('.mp4', '-ig.mp4')
    os.makedirs(wd, exist_ok=True); tx = Image.new("RGBA", (W, H), (0, 0, 0, 0)); desenha(tx, ImageDraw.Draw(tx)); tx.save(f"{wd}/texto.png")
    fx = Image.new("RGBA", (W, H), (0, 0, 0, 0)); tela_fim(fx, ImageDraw.Draw(fx)); fx.save(f"{wd}/fim.png")
    ins = []; flt = ""; n = len(fundos); larg = larg or [W // n] * n
    for i, (f, t0, hs, yc, *o) in enumerate(fundos):
        xf = o[0] if o else 0.5; desce = o[1] if len(o) > 1 else 0; ins += ['-ss', str(t0), '-t', str(TOT + 0.5), '-i', f]; lw = larg[i]
        if desce:   # desce o quadro: o topo ganha um espelho desfocado do proprio video
            flt += (f"[{i}:v]fps={FPS},scale=-2:{hs},crop={lw}:{hs}:(iw-{lw})*{xf}:0,split[m{i}][t{i}];[t{i}]crop={lw}:{desce}:0:0,vflip,boxblur=24:2[tt{i}];"
                    f"[tt{i}][m{i}]vstack,crop={lw}:{H}:0:0,setsar=1,format=yuv420p,lutyuv=y=val*{1 - escuro:.2f}[b{i}];")
        else: flt += f"[{i}:v]fps={FPS},scale=-2:{hs},crop={lw}:{H}:(iw-{lw})*{xf}:{yc},setsar=1,format=yuv420p,lutyuv=y=val*{1 - escuro:.2f}[b{i}];"
    flt += ("[b0][b1]hstack=inputs=2[bg];" if n == 2 else "[b0]copy[bg];")
    flt += f"[bg][{n}:v]overlay=0:0:enable='lt(t,{SEG})'[v0];[v0][{n + 1}:v]overlay=0:0:enable='gte(t,{SEG})',format=yuv420p[v];"
    g = -17 - meanvol(trilha)
    flt += f"[{n + 2}:a]volume={g:.1f}dB,afade=t=in:d=0.2,afade=t=out:st={TOT - 0.3:.2f}:d=0.3[a]"
    sh('ffmpeg', '-y', '-loglevel', 'error', *ins, '-loop', '1', '-t', str(TOT), '-i', f"{wd}/texto.png", '-loop', '1', '-t', str(TOT), '-i', f"{wd}/fim.png", '-ss', str(ss), '-i', trilha, '-filter_complex', flt,
       '-map', '[v]', '-map', '[a]', '-r', str(FPS), '-c:v', 'libx264', '-preset', 'medium', '-crf', '20', '-profile:v', 'high', '-c:a', 'aac', '-b:a', '128k',
       '-ar', '48000', '-ac', '2', '-t', f"{TOT:.3f}", '-movflags', '+faststart', nome_saida)
    print(nome_saida, dur(nome_saida))
def caixa(d, x0, y0, x1, y1, fill=CARD, outline=INK, s=7, width=4):
    d.rectangle([x0 + s, y0 + s, x1 + s, y1 + s], fill=INK); d.rectangle([x0, y0, x1, y1], fill=fill, outline=outline, width=width)
def nota(d, y, t="Valores ilustrativos, sem rendimento."):
    f = F(22, False); w = tw(t, f); d.rectangle([540 - w / 2 - 14, y - 6, 540 + w / 2 + 14, y + 32], fill=PAPER); ctext(d, 540, y, t, f, GREY)

def _split(nome, rows, fundos, trilha, wd, final, rodape="Valores ilustrativos, sem rendimento.", pergunta=None):
    XL, XR, HW = 285, 795, 228
    def des(im, d):
        f = F(26); t1, t2 = "RICO NO ", "PAPEL"; w = tw(t1 + t2, f); x = 540 - w / 2 - 20; d.rectangle([x, 210, x + w + 40, 262], fill=PAPER, outline=INK, width=3)
        d.text((x + 20, 221), t1, font=f, fill=INK); d.text((x + 20 + tw(t1, f), 221), t2, font=f, fill=RED); d.line([(540, 286), (540, 1200)], fill=PAPER, width=4)
        for cx, t, fill, col in ((XL, "PARECE RICO", INK, PAPER), (XR, "É RICO NO PAPEL", PAPER, INK)):
            f = fit(t, 38, 2 * HW - 30); caixa(d, cx - HW, 290, cx + HW, 366, fill=fill, s=7); ctext(d, cx, 328 - f.size * 0.55, t, f, col)
        d.ellipse([500, 288, 580, 368], fill=RED, outline=INK, width=4); ctext(d, 540, 300, "x", F(44), PAPER)
        y = 392; RH, GAP = 100, 11
        for lab, a, ca, b, cb in rows:
            big = lab == final; rh = RH + (30 if big else 0)
            for cx, t, c in ((XL, a, ca), (XR, b, cb)):
                caixa(d, cx - HW, y, cx + HW, y + rh, outline=(INK if not big else COL(c)), width=(4 if not big else 7), s=6); d.text((cx - HW + 12, y + 8), lab, font=F(17), fill=GREY)
                ls = t.split('|'); fs = 31 if len(ls) > 1 else 44; yy = (y + 30 if len(ls) > 1 and not big else y + (rh + 18 - len(ls) * (fs + 5)) / 2 + (6 if big else 0))
                for k, l in enumerate(ls): f = fit(l, fs + (11 if big and k == 0 else 0), 2 * HW - 22); ctext(d, cx, yy + k * (fs + 5) - (9 if big and k == 0 else 0), l, f, COL(c) if c else INK)
            y += rh + GAP
        t = rodape; f = fit(t, 20, 900, False, 14); w = tw(t, f); d.rectangle([540 - w / 2 - 12, y + 4, 540 + w / 2 + 12, y + 40], fill=PAPER); ctext(d, 540, y + 9, t, f, GREY)
        if pergunta: boxlines(d, pergunta, 46, y + 132, fill=GREEN, pad=34, maxw=860)
    real(nome, fundos, des, trilha, wd, escuro=0.22, larg=[540, 540])

def split():    # SEG 21/12 19h: salario de R$ 25.000
    rows = [("SALÁRIO", "R$ 25.000", 0, "R$ 25.000", 0), ("CARRO", "0 km, parcela|de R$ 2.800", 1, "Seminovo|quitado", 2), ("APÊ", "Parcela|de R$ 6.500", 1, "Parcela|de R$ 5.000", 2),
            ("CARTÃO", "R$ 7.000|por mês", 1, "R$ 5.300|por mês", 2), ("GASTA NO MÊS", "R$ 25.000|ao todo", 1, "R$ 19.000|ao todo", 2),
            ("GUARDA", "Se sobrar:|R$ 0", 1, "R$ 6.000 no dia|que recebe", 2), ("EM 10 ANOS", "R$ 0|guardado", 1, "R$ 720 MIL|guardados", 2)]
    assert 2800 + 1500 + 1700 == 6000 == 25000 - 19000 and 6000 * 120 == 720000
    _split("out2/2026-12-21-parece-rico-x-rico-no-papel.mp4", rows, [("bg/307090.mp4", 0.6, 1920, 0, 0.78, 600), ("bg/197530.mp4", 3.0, 1920, 0)], T2, "w2_split", "EM 10 ANOS")

def split35():  # DOM 27/12 12h: o mesmo molde com salario de R$ 3.500
    rows = [("SALÁRIO", "R$ 3.500", 0, "R$ 3.500", 0), ("CELULAR", "Novo, parcela|de R$ 380", 1, "O de 3 anos,|quitado", 2), ("DELIVERY", "2 por semana:|R$ 480", 1, "1 por semana:|R$ 240", 2),
            ("CARTÃO", "R$ 900|por mês", 1, "R$ 620|por mês", 2), ("GASTA NO MÊS", "R$ 3.500|ao todo", 1, "R$ 2.600|ao todo", 2),
            ("GUARDA", "Se sobrar:|R$ 0", 1, "R$ 900 no dia|que recebe", 2), ("EM 1 ANO", "R$ 0|guardado", 1, "R$ 10.800|guardados", 2)]
    assert 380 + (480 - 240) + (900 - 620) == 900 == 3500 - 2600 and 900 * 12 == 10800 and 2 * 4 * 60 == 480
    _split("out2/2026-12-27-parece-rico-x-rico-no-papel-3500.mp4", rows, [("bg/238823.mp4", 2.0, 1920, 0, 0.5, 520), ("bg/368623.mp4", 0.3, 1920, 0, 0.55, 420)], T1, "w2_split35", "EM 1 ANO")

def aluguel():  # TER 22/12 19h: teste de polemica, comprar x alugar
    rows = [("SALÁRIO", "R$ 25.000", 0, "R$ 25.000", 0), ("APÊ DE R$ 1 MILHÃO", "Comprou|financiado", 1, "Mora de aluguel|num igual", 2),
            ("OS R$ 200 MIL", "Deu de|entrada", 1, "Continuam|guardados", 2), ("TODO MÊS", "Parcela|de R$ 9.500", 1, "Aluguel|de R$ 4.500", 2),
            ("GUARDA", "R$ 0", 1, "R$ 5.000 no dia|que recebe", 2), ("EM 10 ANOS", "R$ 0|guardado", 1, "R$ 800 MIL|guardados", 2),
            ("E O APÊ?", "Faltam 20 anos|de parcela", 0, "Não é dele", 0)]
    assert 9500 - 4500 == 5000 and 200000 + 5000 * 120 == 800000
    _split("out2/2026-12-22-comprar-ou-alugar.mp4", rows, [("bg/234918.mp4", 1.0, 1920, 0, 0.85, 420), ("bg/227567.mp4", 2.0, 1920, 0, 0.5, 300)], T2, "w2_alug", "EM 10 ANOS",
           rodape="Valores ilustrativos. Sem rendimento e sem valorização do imóvel.", pergunta=[("Quem tá certo?", 0), ("Comenta.", 0)])

def meses():    # TER 22/12 19h: a pessoa se coloca num degrau e comenta
    linhas = [("0:", "qualquer imprevisto vira parcela.", RED), ("1 MÊS:", "a oficina não vira parcela.", GREEN), ("3 MESES:", "o cartão para de ser plano B.", GREEN),
              ("6 MESES:", "perder o emprego assusta,|mas não desespera.", GREEN), ("12 MESES:", "você escolhe o trabalho.|Não o contrário.", GREEN)]
    def des(im, d):
        tag(d, 240); boxlines(d, [("QUANTOS MESES VOCÊ", 0), ("AGUENTA SEM SALÁRIO?", 1)], 60, 384)
        y = 520
        for a, b, col in linhas:
            ls = b.split('|'); hh = 66 + 48 * len(ls) + 18; caixa(d, 80, y, 1000, y + hh); d.text((108, y + 12), a, font=F(46), fill=col)
            for k, l in enumerate(ls): d.text((108, y + 68 + 48 * k), l, font=fit(l, 38, 820), fill=INK)
            y += hh + 14
        y0, y1 = boxlines(d, [("Em qual você está?", 0), ("Comenta o número.", 0)], 44, y + 78, fill=GREEN, pad=34, maxw=860)
        nota(d, y1 + 26, "1 mês = o que você gasta em um mês."); nota(d, y1 + 68, "Começa com R$ 50 por dia: um delivery a menos.")
    real("out2/2026-12-22-quantos-meses-sem-salario.mp4", [("bg/375113.mp4", 2.0, 1920, 0)], des, T1, "w2_meses", escuro=0.42)

def escolha():  # QUA 23/12 12h: pergunta de escolha, feita pra comentar
    ops = [("1.", "R$ 100 mil hoje"), ("2.", "R$ 1.500 por mês,|por 10 anos"), ("3.", "Salário 30% maior,|pra sempre"), ("4.", "Nunca mais pagar aluguel|nem parcela da casa")]
    def des(im, d):
        tag(d, 240); boxlines(d, [("VOCÊ SÓ PODE", 0), ("ESCOLHER UMA:", 1)], 72, 396)
        y = 560
        for n, t in ops:
            ls = t.split('|'); hh = 40 + 58 * len(ls); caixa(d, 80, y, 1000, y + hh); d.text((108, y + 20), n, font=F(50), fill=RED)
            for k, l in enumerate(ls): d.text((190, y + 22 + 58 * k), l, font=fit(l, 46, 740), fill=INK)
            y += hh + 18
        y0, y1 = boxlines(d, [("Comenta o número", 0), ("e o porquê.", 0)], 44, y + 80, fill=GREEN, pad=34, maxw=860)
    real("out2/2026-12-23-voce-so-pode-escolher-uma.mp4", [("bg/273923.mp4", 1.0, 1920, 0)], des, T2, "w2_esc", escuro=0.40)

def luxos():    # SEX 25/12 19h: lista sem numero nenhum, pra mandar pra alguem
    its = ["Abrir a fatura sem susto.", "Dormir tranquilo no dia 30.", "Dar presente à vista.", "Pagar o dentista sem parcelar.", "Viajar e voltar sem dívida.",
           "Dizer não pra um trabalho ruim.", "Janeiro sem aperto.", "Não precisar do limite do cartão."]
    def des(im, d):
        tag(d, 240); boxlines(d, [("8 LUXOS QUE", 0), ("NINGUÉM POSTA", 1)], 72, 396)
        y = 540; caixa(d, 80, y, 1000, y + 40 + 86 * len(its), s=8)
        for i, t in enumerate(its):
            yy = y + 30 + 86 * i; d.text((110, yy), f"{i + 1}.", font=F(42), fill=RED); d.text((180, yy), t, font=fit(t, 42, 760), fill=INK)
            if i: d.line([(104, yy - 16), (976, yy - 16)], fill="#CFCBC2", width=2)
        boxlines(d, [("Isso é ser rico no papel.", 0)], 46, y + 40 + 86 * len(its) + 84, fill=GREEN, pad=36, maxw=860)
    real("out2/2026-12-25-8-luxos-que-ninguem-posta.mp4", [("bg/247208.mp4", 0.5, 1920, 0)], des, T1, "w2_lux", escuro=0.42)

def _tabela(nome, titulo, vals, sai, fundo, trilha, wd):
    meses_ = "JAN FEV MAR ABR MAI JUN JUL AGO SET OUT NOV DEZ".split(); tot = sum(vals); br = lambda v: f"R$ {v:,}".replace(",", ".")
    def des(im, d):
        tag(d, 240); y0, y1 = boxlines(d, titulo, 68, 384)
        t = "Essa conta fecha. Pode somar."; f = F(32); w = tw(t, f); d.rectangle([540 - w / 2 - 22, y1 + 20, 540 + w / 2 + 22, y1 + 70], fill=YEL, outline=INK, width=3); ctext(d, 540, y1 + 28, t, f, INK)
        X = (80, 550); CW, RH, Y0 = 450, 72, y1 + 92
        for i, (m, v) in enumerate(zip(meses_, vals)):
            x = X[i // 6]; y = Y0 + (i % 6) * (RH + 10); caixa(d, x, y, x + CW, y + RH, s=6); d.text((x + 22, y + 13), m, font=F(38), fill=GREY)
            t = br(v); d.text((x + CW - 22 - tw(t, F(44)), y + 10), t, font=F(44), fill=INK)
        y = Y0 + 6 * (RH + 10) + 12; caixa(d, 80, y, 1000, y + 134, fill=INK); ctext(d, 540, y + 14, f"TOTAL: {br(tot)}", F(52), PAPER); ctext(d, 540, y + 82, f"Em casal: {br(2 * tot)}", F(34), YEL)
        y += 160; caixa(d, 80, y, 1000, y + 296); d.text((110, y + 16), "DE ONDE SAI", font=F(30), fill=RED)
        for k, l in enumerate(sai): d.text((110, y + 64 + 56 * k), l, font=fit(l, 40, 820), fill=INK)
        nota(d, y + 318, "Valores ilustrativos, sem rendimento.")
    real(nome, [fundo], des, trilha, wd, escuro=0.40); return tot

def dezmil():   # SAB 26/12 12h
    vals = [300 + 100 * i for i in range(12)]; assert sum(vals) == 10200 and 4 * 75 == 300 and 4 * 25 == 100
    _tabela("out2/2026-12-26-bora-juntar-10-mil-em-2027.mp4", [("BORA JUNTAR", 0), ("R$ 10 MIL EM 2027?", 1)], vals,
            ["Janeiro: 1 delivery a menos", "por semana (4 x R$ 75).", "Cada mês: + R$ 100. É um lanche", "de R$ 25 a menos por semana."], ("bg/140897.mp4", 3.0, 1920, 0), T2, "w2_dez")

def cincomil():  # reserva da semana de 28/12: a repeticao com valor menor
    vals = [200 + 40 * i for i in range(12)]; assert sum(vals) == 5040 and 4 * 50 == 200 and 4 * 10 == 40
    _tabela("out2/reserva-como-juntar-5-mil-em-2027.mp4", [("COMO JUNTAR", 0), ("R$ 5 MIL EM 2027", 1)], vals,
            ["Janeiro: 1 delivery a menos", "por semana (4 x R$ 50).", "Cada mês: + R$ 40. É um lanche", "de R$ 10 a menos por semana."], ("bg/169826.mp4", 2.0, 1920, 0), T1, "w2_cinco")

if __name__ == '__main__':
    for a in sys.argv[1:]: globals()[a]()
