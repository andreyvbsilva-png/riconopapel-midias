import json, sys, subprocess
from PIL import Image
wd, vid, out = sys.argv[1:4]
info = json.load(open(f"{wd}/info.json")); sc = info['scenes']; T = info['total']
ts = [0.05] + [round(sc[i+1][1]-0.12, 2) for i in range(len(sc)-1)] + [round(T-0.2, 2)]
ims = []
for i, t in enumerate(ts):
    f = f"/tmp/fl_{i}.jpg"; subprocess.run(['ffmpeg','-v','error','-y','-ss',str(t),'-i',vid,'-frames:v','1','-vf','scale=360:-1',f], check=True); ims.append(Image.open(f))
cols = 4; rows = (len(ims)+cols-1)//cols; sheet = Image.new('RGB', (cols*360, rows*640), 'white')
for i, im in enumerate(ims): sheet.paste(im, ((i%cols)*360, (i//cols)*640))
sheet.save(out, quality=80); print(ts, [s[0] for s in sc])
