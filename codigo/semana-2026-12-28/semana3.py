# semana3.py: pecas da semana de 28/12/2026 a 03/01/2027. Tres Rounds narrados com salario real e tres "Parece rico x E rico no papel".
# Uso: . ./env.sh; python3 semana3.py virada praia dia5 s2000 s5000 casal
import sys, os
from semana2 import *
from semana2 import _split
os.makedirs("out", exist_ok=True)
H3 = lambda sal, q, L, R: dict(type='hook', top="MESMO SALÁRIO.", sal=sal, q=q, nums={'L': L, 'R': R})
assert 600 + 350 == 950 and 250 + 100 == 350 and 950 - 350 == 600 == 350 + 250 and 600 / 30 == 20 and 950 / 5 == 190
SC_VIRADA = {
 'hook': H3("R$ 3.500", [("QUEM COMEÇA", 0), ("O ANO DEVENDO?", 1)], ("!R$ 950", "a virada, no cartão"), ("+R$ 350", "a virada, à vista")),
 'r1': rd(1, "ROUPA E FESTA", "na virada", (600, "!R$ 600", "roupa nova + festa"), (250, "R$ 250", "só a festa"),
          det=[('s1', "Ele também vai de branco"), ('s2', "+Com a roupa que já tinha: R$ 350 a menos")]),
 'r2': rd(2, "CEIA E BEBIDA", "na virada", (350, "!R$ 350", "bancou sozinho"), (100, "R$ 100", "rateou"), det=[('s1', "+Cada convidado levou um prato")]),
 'tang': dict(type='card', title="O QUE FICA NO BOLSO DELE", rows=[('a', "Roupa e festa", "R$ 350", 0), ('a', "Ceia e bebida", "R$ 250", 0), ('a', "Na virada", "R$ 600", 2),
              ('b', "Em janeiro: um almoço por dia", "R$ 20", 0), ('c', "O outro: 5x, até maio", "R$ 190", 1)]),
 'frase': dict(type='frase', a=[("A VIRADA", 0), ("É A MESMA.", 0)], b=[("MUDA QUEM", 0), ("PAGA ATÉ MAIO.", 0)]),
 'cta': dict(type='cta', lines=[("QUANTO VAI", 0), ("CUSTAR A SUA", 0), ("VIRADA?", 0), ("COMENTA.", 0)], segue=SEGUE),
}
assert 2000 + 1500 == 3500 and 1300 + 900 == 2200 == 200 * 11 and 3500 / 10 == 350 and 5 * 300 == 1500 and 5 * 180 == 900 and 300 - 180 == 120 and 3500 - 2200 == 1300 and 4 * 50 == 200
SC_PRAIA = {
 'hook': H3("R$ 5.000", [("QUEM VOLTA DA", 0), ("PRAIA DEVENDO?", 1)], ("!R$ 3.500", "5 dias de praia, em 10x"), ("+R$ 2.200", "5 dias de praia, à vista")),
 'r1': rd(1, "HOSPEDAGEM", "5 dias", (2000, "!R$ 2.000", "reservou em dezembro"), (1300, "R$ 1.300", "reservou em setembro"),
          det=[('s1', "É a mesma pousada"), ('s2', "+Reservou 3 meses antes: R$ 700 a menos")]),
 'r2': rd(2, "GASTO NA PRAIA", "5 dias", (1500, "!R$ 1.500", "R$ 300 por dia"), (900, "R$ 900", "R$ 180 por dia"),
          det=[('s1', "+Almoço do mercado, jantar fora"), ('s2', "R$ 120 a menos por dia")]),
 'tang': dict(type='card', title="O QUE MUDA NA MESMA PRAIA", rows=[('a', "A menos na viagem", "R$ 1.300", 2), ('b', "Guardou por mês", "R$ 200", 0),
              ('b', "Desde fevereiro: 1 delivery a menos por semana", None, 0), ('c', "O outro: 10x, até outubro", "R$ 350", 1)]),
 'frase': dict(type='frase', a=[("A PRAIA", 0), ("É A MESMA.", 0)], b=[("MUDA QUEM COMEÇOU", 0), ("EM FEVEREIRO.", 0)]),
 'cta': dict(type='cta', lines=[("SUA VIAGEM", 0), ("JÁ ESTÁ", 0), ("PAGA?", 0), ("COMENTA.", 0)], segue=SEGUE),
}
assert 1500 + 1300 + 400 == 3200 and 1500 + 900 + 200 == 2600 and 3500 - 3200 == 300 and 3500 - 2600 == 900 and 300 / 25 == 12 and 900 / 25 == 36 and 1300 - 900 == 4 * 100
SC_DIA5 = {
 'hook': H3("R$ 3.500", [("QUEM TEM DINHEIRO", 0), ("NO DIA 20?", 1)], ("!R$ 3.200", "já tem dono no dia 5"), ("+R$ 2.600", "já tem dono no dia 5")),
 'r1': rd(1, "FATURA DO CARTÃO", "por mês", (1300, "!R$ 1.300", "parcela tudo"), (900, "R$ 900", "só o que cabe"),
          det=[('s1', "+Parou de parcelar compra pequena"), ('s2', "4 compras de R$ 100 a menos")]),
 'r2': rd(2, "PARCELAS E CARNÊS", "por mês", (400, "!R$ 400", "celular + loja"), (200, "R$ 200", "só o celular"),
          det=[('s1', "+Quitou o carnê antes de comprar de novo")]),
 'tang': dict(type='card', title="O QUE SOBRA ATÉ O DIA 30", rows=[('a', "Aluguel e contas: os dois", "R$ 1.500", 0), ('b', "Parece Rico: sobram R$ 300", None, 1), ('b', "Por dia: um salgado", "R$ 12", 1),
              ('c', "É Rico no Papel: sobram R$ 900", None, 2), ('c', "Por dia: um almoço", "R$ 36", 2)]),
 'frase': dict(type='frase', a=[("O SALÁRIO", 0), ("É O MESMO.", 0)], b=[("MUDA QUANTO JÁ", 0), ("CHEGA COM DONO.", 0)]),
 'cta': dict(type='cta', lines=[("QUANTO DO SEU", 0), ("SALÁRIO JÁ", 0), ("TEM DONO?", 0), ("COMENTA.", 0)], segue=SEGUE),
}
def virada(): montar("out/2026-12-30-rounds-virada.mp4", "rot3/virada.txt", SC_VIRADA, "w3_virada", [T1])
def praia(): montar("out/2027-01-02-rounds-praia.mp4", "rot3/praia.txt", SC_PRAIA, "w3_praia", [T2])
def dia5(): montar("out/2027-01-03-rounds-dia-5.mp4", "rot3/dia5.txt", SC_DIA5, "w3_dia5", [T1])

PERG = [("Qual salário na próxima?", 0), ("Comenta e segue.", 0)]
def s2000():    # SEX 01/01 19h
    rows = [("SALÁRIO", "R$ 2.000", 0, "R$ 2.000", 0), ("CELULAR", "Novo, parcela|de R$ 220", 1, "O de 3 anos,|quitado", 2), ("LANCHE NA RUA", "Todo dia útil:|R$ 200", 1, "2 por semana:|R$ 80", 2),
            ("CARTÃO", "R$ 500|por mês", 1, "R$ 440|por mês", 2), ("GASTA NO MÊS", "R$ 2.000|ao todo", 1, "R$ 1.600|ao todo", 2),
            ("GUARDA", "Se sobrar:|R$ 0", 1, "R$ 400 no dia|que recebe", 2), ("EM 1 ANO", "R$ 0|guardado", 1, "R$ 4.800|guardados", 2)]
    assert 220 + (200 - 80) + (500 - 440) == 400 == 2000 - 1600 and 400 * 12 == 4800 and 20 * 10 == 200 and 8 * 10 == 80
    _split("out/2027-01-01-parece-rico-x-rico-no-papel-2000.mp4", rows, [("bg/307090.mp4", 0.6, 1920, 0, 0.78, 600), ("bg/197530.mp4", 3.0, 1920, 0)], T2, "w3_s2000", "EM 1 ANO", pergunta=PERG)
def s5000():    # SAB 02/01 19h
    rows = [("SALÁRIO", "R$ 5.000", 0, "R$ 5.000", 0), ("CARRO", "0 km, parcela|de R$ 1.400", 1, "Usado, parcela|de R$ 800", 2), ("DELIVERY", "3 por semana:|R$ 720", 1, "1 por semana:|R$ 240", 2),
            ("CARTÃO", "R$ 1.400|por mês", 1, "R$ 1.180|por mês", 2), ("GASTA NO MÊS", "R$ 5.000|ao todo", 1, "R$ 3.700|ao todo", 2),
            ("GUARDA", "Se sobrar:|R$ 0", 1, "R$ 1.300 no dia|que recebe", 2), ("EM 1 ANO", "R$ 0|guardado", 1, "R$ 15.600|guardados", 2)]
    assert (1400 - 800) + (720 - 240) + (1400 - 1180) == 1300 == 5000 - 3700 and 1300 * 12 == 15600 and 12 * 60 == 720 and 4 * 60 == 240
    _split("out/2027-01-02-parece-rico-x-rico-no-papel-5000.mp4", rows, [("bg/234918.mp4", 1.0, 1920, 0, 0.85, 420), ("bg/227567.mp4", 2.0, 1920, 0, 0.5, 300)], T1, "w3_s5000", "EM 1 ANO", pergunta=PERG)
def casal():    # DOM 03/01 12h
    rows = [("RENDA DO CASAL", "R$ 7.000", 0, "R$ 7.000", 0), ("MERCADO", "Sem lista:|R$ 1.600", 1, "Com lista:|R$ 1.300", 2), ("FIM DE SEMANA", "4 saídas:|R$ 800", 1, "2 saídas:|R$ 400", 2),
            ("CARTÃO", "R$ 2.000|por mês", 1, "R$ 1.700|por mês", 2), ("GASTAM NO MÊS", "R$ 7.000|ao todo", 1, "R$ 6.000|ao todo", 2),
            ("GUARDAM", "Se sobrar:|R$ 0", 1, "R$ 1.000 no dia|que recebem", 2), ("EM 1 ANO", "R$ 0|guardado", 1, "R$ 12.000|guardados", 2)]
    assert (1600 - 1300) + (800 - 400) + (2000 - 1700) == 1000 == 7000 - 6000 and 1000 * 12 == 12000 and 4 * 200 == 800 and 2 * 200 == 400
    _split("out/2027-01-03-casal-parece-rico-x-rico-no-papel-7000.mp4", rows, [("bg/238823.mp4", 2.0, 1920, 0, 0.5, 520), ("bg/368623.mp4", 0.3, 1920, 0, 0.55, 420)], T2, "w3_casal", "EM 1 ANO",
           pergunta=[("Manda pra quem divide", 0), ("as contas com você.", 0)])
if __name__ == '__main__':
    for a in sys.argv[1:]: globals()[a]()
