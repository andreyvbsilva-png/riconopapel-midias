# anuncio.py: reel de venda da Planilha do Dia 5 para turbinar no Instagram (22/12/2026). 7,5 s, molde novo.
import os, semana2
semana2.SEG = 7.5
from semana2 import *
def anuncio():
    titulo = [("SEU SALÁRIO CAI E SOME", 0), ("ANTES DO DIA 20?", 1)]
    blocos = [("O DINHEIRO JÁ CHEGA COM DONO", ["moradia, escola, carro,", "fatura e parcela."], RED),
              ("EM 2 MINUTOS, NO CELULAR", ["você vê quanto já tem dono", "e quanto dá pra gastar por dia."], GREEN)]
    fecho = [("Planilha do Dia 5 · R$ 37", 0), ("Menos que um delivery. 7 dias de garantia.", 0)]
    def des(im, d):
        tag(d, 250); y0, y1 = boxlines(d, titulo, 66, 410); y = y1 + 44
        for rot, linhas, col in blocos:
            hh = 62 + 54 * len(linhas) + 22; caixa(d, 80, y, 1000, y + hh)
            d.text((108, y + 14), rot, font=F(40), fill=col)
            for k, l in enumerate(linhas): d.text((108, y + 66 + 54 * k), l, font=fit(l, 42, 840), fill=INK)
            y += hh + 16
        a0, a1 = boxlines(d, fecho, 42, y + 92, fill=GREEN, pad=34, maxw=900)
        nota(d, a1 + 26, "Ferramenta de organização. Não traz recomendação de investimento.")
    os.makedirs("out3", exist_ok=True)
    real("out3/2026-12-22-planilha-anuncio.mp4", [("bg/368623.mp4", 0.3, 1920, 0)], des, T1, "w3_anuncio", ss=4.0, escuro=0.42)
if __name__ == '__main__': anuncio()
