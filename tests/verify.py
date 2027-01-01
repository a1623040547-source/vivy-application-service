import json,os,sys,tempfile,time,subprocess
from pathlib import Path
root=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(root))
from feed import build,normalize

start=time.monotonic()
host=Path(sys.argv[1]).resolve()
jar=Path(sys.argv[2]).resolve()
fixtures={p.stem:p.read_bytes() for p in (root/'tests/fixtures').glob('*.xml')}
first=build('1.0.0',fixtures)
assert first=={str(p.relative_to(root)):p.read_text() for p in (root/'application').rglob('*.json')}
second=build('1.1.0',dict(fixtures,science=b'<bad>',arts=fixtures['arts'].replace(b'New print studio opens',b'Design archive reopens')))
breaking=build('2.0.0',fixtures)
for invalid in (b'<!DOCTYPE rss><rss/>',b'<feed/>',b'\0',b'x'*1048577):
    try:normalize('arts',invalid)
    except ValueError:continue
    raise AssertionError()
assert not normalize('science',fixtures['science'].replace(b'https://',b'http://'))['items']
with tempfile.TemporaryDirectory() as tmp:
    d=Path(tmp)
    (d/'input.json').write_text(json.dumps(dict(first=first,second=second,breaking=breaking)))
    sources='compiler/SkillAssembly kernel/SourceTree kernel/SkillScope kernel/CoreCatalog environment/SourceReference skills/RuntimePackages skills/SkillImport skills/SkillRepository skills/SkillDocument skills/icons/SkillPng recovery/InstalledModules'.split()
    subprocess.run(['javac','-cp',jar,'-d',d,*[host/'android'/(p+'.java') for p in sources],root/'tests/Shelf.java'],check=True)
    subprocess.run(['java','-cp',str(d)+os.pathsep+str(jar),'app.vivy.android.Shelf'],cwd=d,check=True)
    subprocess.run(['node',root/'tests/pair.cjs',host,*(sys.argv[3:])],cwd=d,check=True)
print('seconds',round(time.monotonic()-start,3))
