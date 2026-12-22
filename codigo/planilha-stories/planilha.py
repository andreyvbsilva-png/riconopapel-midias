# planilha.py: sete stories da Planilha do Dia 5 (um por dia da semana), molde novo de 6,5 s.
# Uso: python3 planilha.py todos   (nao usa a voz; trilhas em mus/)
import sys, os
from semana2 import *
FECHO = [("Planilha do Dia 5 · R$ 37", 0), ("Menos que um delivery. Link na bio.", 0)]
def story(n, titulo, blocos, fundo, trilha, escuro=0.42, ss=4.0):
    """blocos = lista de (rotulo ou None, [linhas], cor do rotulo)."""
    def des(im, d):
        tag(d, 250); y0, y1 = boxlines(d, titulo, 64, 410); y = y1 + 44
        for rot, linhas, col in blocos:
            hh = (62 if rot else 26) + 54 * len(linhas) + 22; caixa(d, 80, y, 1000, y + hh)
            if rot: d.text((108, y + 14), rot, font=F(40), fill=col)
            for k, l in enumerate(linhas): d.text((108, y + (66 if rot else 26) + 54 * k), l, font=fit(l, 42, 840), fill=INK)
            y += hh + 16
        a0, a1 = boxlines(d, FECHO, 42, y + 92, fill=GREEN, pad=34, maxw=880)
        nota(d, a1 + 26, "Ferramenta de organização. Não traz recomendação de investimento.")
    out = f"out3/planilha-story-{n}.mp4"; os.makedirs("out3", exist_ok=True)
    real(out, [fundo], des, trilha, f"w3_p{n}", ss=ss, escuro=escuro)
S = {
 1: (lambda: story("1-seg", [("GANHA R$ 22 MIL.", 0), ("PODE GASTAR R$ 48 POR DIA.", 1)],
     [("O SALÁRIO JÁ CHEGA COM DONO", ["moradia, escola, carro,", "fatura e parcela."], RED),
      ("A PLANILHA FAZ ESSA CONTA", ["com o seu salário,", "em 2 minutos."], GREEN)], ("bg/273923.mp4", 1.0, 1920, 0), T2)),
 2: (lambda: story("2-ter", [("QUANDO A PARCELA ACABA,", 0), ("VOCÊ GANHA UM AUMENTO.", 1)],
     [("A ABA DE PARCELAS MOSTRA", ["quando cada uma termina", "e quanto sobra a mais", "em cada mês."], GREEN),
      (None, ["Dá pra ver o aumento chegando."], INK)], ("bg/368623.mp4", 0.3, 1920, 0), T1)),
 3: (lambda: story("3-qua", [("QUANTO VOCÊ PODE", 0), ("GASTAR HOJE?", 1)],
     [("NO DIA A DIA", ["você anota cada gasto", "e o teto do dia", "se ajusta sozinho."], GREEN),
      (None, ["Sem fazer conta de cabeça."], INK)], ("bg/140897.mp4", 3.0, 1920, 0), T2)),
 4: (lambda: story("4-qui", [("2 MINUTOS NO DIA", 0), ("EM QUE O SALÁRIO CAI", 1)],
     [("1.", ["Coloca o que entrou."], RED), ("2.", ["Coloca o que já tem dono."], RED),
      ("3.", ["Ela devolve quanto dá pra", "gastar por dia até o", "próximo pagamento."], GREEN)], ("bg/238823.mp4", 2.0, 1920, 0), T1)),
 5: (lambda: story("5-sex", [("PRA ONDE FOI", 0), ("O SEU SALÁRIO?", 1)],
     [("NO FIM DO MÊS", ["a planilha fecha a conta", "e guarda o histórico", "de 12 meses."], GREEN),
      (None, ["Você para de achar. Passa a saber."], INK)], ("bg/169826.mp4", 2.0, 1920, 0), T2)),
 6: (lambda: story("6-sab", [("FUNCIONA", 0), ("NO CELULAR", 1)],
     [("ONDE ABRE", ["Google Planilhas ou Excel."], GREEN), ("COMO CHEGA", ["Por e-mail, assim que o", "pagamento é aprovado."], GREEN),
      ("GARANTIA", ["7 dias."], GREEN)], ("bg/197530.mp4", 3.0, 1920, 0), T1)),
 7: (lambda: story("7-dom", [("O QUE VEM NA", 0), ("PLANILHA DO DIA 5", 1)],
     [("DIA 5", ["Quanto do salário já tem dono."], RED), ("DIA A DIA", ["Quanto dá pra gastar hoje."], GREEN),
      ("PARCELAS", ["Quando cada uma acaba."], GREEN), ("FECHAMENTO", ["12 meses de histórico."], GREEN)], ("bg/227567.mp4", 1.0, 1920, 0), T2)),
}
if __name__ == '__main__':
    for k in (S if sys.argv[1:] == ['todos'] else [int(a) for a in sys.argv[1:]]): S[k]()
