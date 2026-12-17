from pathlib import Path
import hashlib,json,shutil
R=Path(__file__).resolve().parents[1];source=R/'site';out=R/'_site'
names=['index.html','style.css','app.mjs','math.mjs']+['data/'+p.name for p in sorted((source/'data').glob('*.json'))]
if out.exists():shutil.rmtree(out)
out.mkdir()
for name in names:
 target=out/name;target.parent.mkdir(parents=True,exist_ok=True);shutil.copy2(source/name,target)
(out/'publication-manifest.json').write_text(json.dumps({'files':{n:hashlib.sha256((out/n).read_bytes()).hexdigest() for n in names},'scope':'Explicit runtime allowlist; no private correspondence, contacts, QA, native binary or article PDFs.'},indent=2)+'\n')
print(len(names)+1,'runtime files')
