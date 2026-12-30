import zipfile,csv,json,subprocess
from PIL import Image
from pathlib import Path
subprocess.run(['node','offline.js'],check=True)
ref={(int(x['row']),int(x['seat']),float(x['ratio'])):[float(x[k])*(100 if k=='level_fraction' else 1) for k in ['H','V','level_fraction','center_up','center_yaw']] for x in csv.DictReader((Path(__file__).resolve().parents[2]/'data/audit.csv').read_text().splitlines()) if x['scenario']=='0'}
data=json.loads(Path('metrics.json').read_text())
assert len(data)==len(ref)==1035
dif=[max(abs(a[i+3]-ref[tuple(a[:3])][i]) for a in data) for i in range(5)]
print(dif)
assert max(dif)<.0001
for p in Path().glob('*.rgba'):
 n,w,h=p.stem.split('_')
 im=Image.frombytes('RGBA',(int(w),int(h)),p.read_bytes());im.thumbnail((620,420));im.save(n+'.png')
