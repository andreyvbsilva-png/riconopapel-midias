# mega.py: tres lacos de 6,5 s sobre a Mega da Virada 2026 (28/12/2026). Molde de semana2 (video real de fundo, texto de uma vez).
# Numeros conferidos em 28/12: aposta simples R$ 6, sena 1 em 50.063.860, apostas ate 22h de 31/12, sorteio 11h de 01/01/2027.
# Uso: python3 mega.py split chance planob
import os, sys
from math import comb
from semana2 import *
from semana2 import _split, _tabela
os.makedirs("out", exist_ok=True)
N = comb(60, 6); assert N == 50063860
br = lambda v: f"{v:,}".replace(",", ".")

def split():    # TER 29/12 12h: os dois sonham igual, um paga 25 vezes mais
    assert 25 * 6 == 150 == 3 * 50 and 150 - 6 == 144 and round(N / 25) == 2002554
    assert f"{(1 - 25 / N) * 100:.5f}" == "99.99995" and f"{(1 - 1 / N) * 100:.6f}" == "99.999998"
    rows = [("SALÁRIO", "R$ 3.500", 0, "R$ 3.500", 0), ("NA MEGA DA VIRADA", "25 jogos:|R$ 150", 1, "1 jogo:|R$ 6", 2),
            ("DE ONDE SAI", "3 pedidos de|delivery de R$ 50", 1, "1 cafezinho", 2), ("CHANCE DE GANHAR", "1 em|2 milhões", 0, "1 em|50 milhões", 0),
            ("CHANCE DE NÃO GANHAR", "99,99995%", 1, "99,999998%", 1), ("GUARDA", "R$ 0", 1, "R$ 144 no dia|que recebe", 2),
            ("ACORDA DIA 1º COM", "O sonho|e R$ 0", 1, "O mesmo sonho|e R$ 144", 2)]
    _split("out/2026-12-29-mega-da-virada-150-x-6.mp4", rows, [("bg/110366.mp4", 1.0, 1920, 0, 0.5), ("bg/14704.mp4", 1.0, 1920, 0, 0.5)], T2, "w_mega_split",
           "ACORDA DIA 1º COM", rodape="Chances oficiais da aposta simples. Jogo só para maiores de 18.", pergunta=[("Quanto você vai jogar?", 0), ("Comenta.", 0)])

def chance():   # QUA 30/12 12h: tabela que o publico confere
    linhas = [(6, "um cafezinho"), (7, "um almoço"), (8, "a conta de luz"), (9, "o mercado da quinzena"), (10, "um aluguel"), (15, "um carro usado"), (20, "um apartamento")]
    dados = [(n, comb(n, 6) * 6, round(N / comb(n, 6)), t) for n, t in linhas]
    assert [p for _, p, _, _ in dados] == [6, 42, 168, 504, 1260, 30030, 232560] and [c for _, _, c, _ in dados] == [50063860, 7151980, 1787995, 595998, 238399, 10003, 1292]
    assert f"{(1 - comb(20, 6) / N) * 100:.2f}" == "99.92"
    def des(im, d):
        tag(d, 240); y0, y1 = boxlines(d, [("QUANTO CUSTA AUMENTAR", 0), ("A CHANCE NA MEGA DA VIRADA?", 1)], 60, 380)
        t = "Chance de acertar as 6 dezenas."; f = F(30); w = tw(t, f); d.rectangle([540 - w / 2 - 22, y1 + 18, 540 + w / 2 + 22, y1 + 64], fill=YEL, outline=INK, width=3); ctext(d, 540, y1 + 25, t, f, INK)
        y = y1 + 84; RH = 88
        for n, p, c, tg in dados:
            caixa(d, 80, y, 1000, y + RH, s=6); d.text((104, y + 8), f"R$ {br(p)}", font=F(42), fill=INK)
            d.text((104, y + 56), f"{n} números · {tg}", font=F(22, False), fill=GREY)
            t = f"1 em {br(c)}"; f = F(40); d.text((976 - tw(t, f), y + 22), t, font=f, fill=RED)
            y += RH + 10
        y += 4; caixa(d, 80, y, 1000, y + 128, fill=INK); ctext(d, 540, y + 14, "R$ 232.560 NO JOGO:", F(40), PAPER); ctext(d, 540, y + 68, "99,92% de chance de não acertar.", fit("99,92% de chance de não acertar.", 38, 860), YEL)
        a0, a1 = boxlines(d, [("Quanto você vai jogar? Comenta.", 0)], 42, y + 128 + 74, fill=GREEN, pad=30, maxw=860)
        nota(d, a1 + 20, "Chances oficiais da sena. Jogo só para maiores de 18.")
    real("out/2026-12-30-mega-da-virada-quanto-custa-a-chance.mp4", [("bg/134014.mp4", 3.0, 1920, 0)], des, T1, "w_mega_chance", escuro=0.45)

def planob():   # SEX 01/01 12h: uma hora depois do sorteio das 11h
    vals = [280 + 40 * i for i in range(12)]; assert sum(vals) == 6000 == 1000 * 6 and 4 * 70 == 280 and 4 * 10 == 40
    _tabela("out/2027-01-01-plano-b-6-mil-em-2027.mp4", [("NÃO GANHOU NA MEGA?", 0), ("PLANO B: R$ 6 MIL EM 2027", 1)], vals,
            ["Janeiro: 1 delivery a menos", "por semana (4 x R$ 70).", "Cada mês: + R$ 40. É um lanche", "de R$ 10 a menos por semana."], ("bg/326677.mp4", 9.0, 1920, 0), T2, "w_mega_planob")

if __name__ == '__main__':
    for a in sys.argv[1:]: globals()[a]()
