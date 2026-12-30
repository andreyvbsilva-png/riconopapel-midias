# fim.py: gera as versoes do Instagram com tela final de 1,5 s (seta para o botao de seguir). Uso: . ./env.sh; python3 fim.py chance dura planob s2000 s5000 casal virada praia dia5
import sys, subprocess, json
import semana2; semana2.FIM = 1.5
import mega, semana3
from rnp import *
from PIL import Image, ImageDraw
def seta_png(dest):
    """Camada do Rounds: cobre a faixa da legenda com papel e poe o aviso e a seta ali."""
    im = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(im); d.rectangle([0, 1385, W, 1720], fill=PAPER)
    boxlines(d, [("O botão de seguir fica aqui embaixo", 0)], 40, 1450, fill=GREEN, pad=28, maxw=900)
    X = 640; pts = [(X - 24, 1520), (X + 24, 1520), (X + 24, 1600), (X + 84, 1600), (X, 1700), (X - 84, 1600), (X - 24, 1600)]
    d.polygon([(x + 7, y + 7) for x, y in pts], fill=INK); d.polygon(pts, fill=RED, outline=INK, width=5); im.save(dest)
def round_fim(nome, rot, SC, wd, trilha):
    """Rounds narrado: 1,5 s a mais na tela do 'segue' e a seta por cima nesse trecho."""
    tmp = f"out/_tmp_{nome}.mp4"; semana3.montar(tmp, rot, SC, wd, [trilha], tail=2.5)
    T = float(subprocess.check_output(['ffprobe', '-v', 'error', '-show_entries', 'format=duration', '-of', 'csv=p=0', tmp]).decode()); seta_png(f"{wd}/seta.png")
    out = f"out/{nome}-ig.mp4"
    subprocess.run(['ffmpeg', '-y', '-loglevel', 'error', '-i', tmp, '-loop', '1', '-t', f"{T:.3f}", '-i', f"{wd}/seta.png", '-filter_complex',
                    f"[0:v][1:v]overlay=0:0:enable='gte(t,{T - 1.5:.3f})',format=yuv420p[v]", '-map', '[v]', '-map', '0:a', '-c:v', 'libx264', '-preset', 'medium', '-crf', '20',
                    '-profile:v', 'high', '-c:a', 'copy', '-t', f"{T:.3f}", '-movflags', '+faststart', out], check=True); print(out, T)
J = dict(chance=mega.chance, dura=mega.dura, planob=mega.planob, s2000=semana3.s2000, s5000=semana3.s5000, casal=semana3.casal,
         virada=lambda: round_fim("2026-12-30-rounds-virada", "rot3/virada.txt", semana3.SC_VIRADA, "w3_virada", semana3.T1),
         praia=lambda: round_fim("2027-01-02-rounds-praia", "rot3/praia.txt", semana3.SC_PRAIA, "w3_praia", semana3.T2),
         dia5=lambda: round_fim("2027-01-03-rounds-dia-5", "rot3/dia5.txt", semana3.SC_DIA5, "w3_dia5", semana3.T1))
for a in sys.argv[1:]: J[a]()
