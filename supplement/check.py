#!/usr/bin/env python3
"""Read-only replay of the six-part certificate via actual diagram moves."""
from pathlib import Path
from itertools import product
from functools import lru_cache
import tempfile, tarfile, subprocess, sys, hashlib, json, re
if not __debug__:
    raise SystemExit("Run without -O")
here = Path(__file__).resolve().parent
arc = here / 'Run012-CRIM-archival-v1.0.0.tar.gz'
digest = lambda p: hashlib.sha256(p.read_bytes()).hexdigest()
assert digest(arc) == '27e49adbc88d72e7b7ffe401cca12e044bedc37db23b6579cfb25f0f18de64fb'

def tau(p):
    gaps = [p[i]-b for i,b in enumerate(p[1:]+(0,))] if p else []
    return ''.join(str(x if x<=1 else 2+x%2) for x in gaps)

def moves(p):
    for i in range(len(p)):
        yield p[:i]+p[i+1:]
    for height in range(1, len(p)+1):
        if height == len(p) or p[height-1] > p[height]:
            yield tuple(y for i,x in enumerate(p) if (y:=x-(i<height)))

def formula(p):
    if len(p)==2: return p[0]%2 == 0
    if len(p)==3:
        a,b,c = p
        return a%2 == b%2 == 1 and (c>1 or (a>=2 and b==c==1))
    a,b,c,d = p
    return a%2==0 and {
      (0,0,0):True,(0,1,0):True,(1,0,0):True,(1,0,1):True,(1,1,0):False,
      (0,0,1):d>=3 or (c==d+1 and (b>c or a==b)),
      (0,1,1):c==d or d>=3,(1,1,1):d==1 and (c>=3 or b==c==1)
    }[(b%2,c%2,d%2)]

@lru_cache(None)
def grundy(p):
    seen={grundy(q) for q in moves(p)}
    return next(i for i in range(len(seen)+1) if i not in seen)

with tempfile.TemporaryDirectory() as tmp:
    with tarfile.open(arc) as f:
        for m in f:
            assert not m.name.startswith('/') and '..' not in Path(m.name).parts
            assert m.isfile() or m.isdir()
            if m.isfile():
                dest=Path(tmp)/m.name
                dest.parent.mkdir(parents=True,exist_ok=True)
                dest.write_bytes(f.extractfile(m).read())
    root,=Path(tmp).iterdir()
    manifest=(root/'MANIFEST.sha256').read_text().splitlines()
    assert len(manifest)==42
    for row in manifest:
        h,name=row.split(None,1)
        assert digest(root/name)==h
    cert=root/'certificate'
    path=cert/'certified_tables_r1_r6.json'
    assert digest(path)=='43a0681f4272e82d86921996d9403a618e7dbe433622dae381771d32264b8e12'
    tables=json.loads(path.read_text())
    lean=(root/'formalization/RequestProject/Crim/Certificate.lean').read_text()
    masks=dict(re.findall(r'^\s*\| ([1-6]) => (\d+)$',lean,re.M))
    targets={''}
    for r,count in enumerate((0,6,9,69,204,969),1):
        t=tables[str(r)]
        assert set(t)=={''.join(x) for x in product('0123',repeat=r) if x[-1]!='0'}
        assert set(t.values())<={'P','N'}
        good={x for x,y in t.items() if y=='P'}
        assert len(good)==count
        assert all(sum(map(int,x))%2==r%2 for x in good)
        assert int(masks[str(r)]) == sum(1<<int(x[::-1],4) for x in good)
        targets.update(good)
    src=(here.parent/'source/paper.tex').read_text()
    appendix=src.split(r'\label{app:tables}')[1].split(r'\label{app:repro}')[0]
    printed=re.findall(r'\\texttt\{([0-3]{2,4})\}',appendix)
    assert len(printed)==len(set(printed))==84
    assert set(printed)=={x for x in targets if 2<=len(x)<=4}
    totals=[0]*6
    pairs=set()
    for r in range(1,7):
        for m in product(range(5), repeat=r):
            if not m[-1]: continue
            p=tuple(sum(m[i:]) for i in range(r))
            t=tau(p)
            succ=[tau(q) for q in moves(p)]
            assert (t in targets)==all(s not in targets for s in succ)
            if 2<=r<=4: assert formula(p)==(t in targets)
            if r==4:
                a,b,c,d=p
                alternative=a%2==0 and (
                    (d>=2 and not (b%2==c%2==1)) or
                    (d==1 and c==1 and (b%2==0 or b==1)) or
                    (d==1 and c>=2 and b%2==1) or
                    (d==1 and c==2 and (b>=3 or a==2)))
                assert alternative==formula(p)
            row=[1,len(succ),len(set(succ))]
            totals=[a+b for a,b in zip(totals,row+(row if t in targets else [0,0,0]))]
            pairs.update((t,s) for s in succ)
    print("representatives, actions, per-representative distinct successors (all then P)",totals)
    print("distinct type pairs globally",len(pairs))
    print("P-types, Lean masks and printed table",len(targets)-1,len(masks),len(printed))
    assert totals==[15624,164844,137244,5071,53322,43707] and len(pairs)==41466
    assert (grundy((2,2,2)),grundy((4,4,4)),grundy((1,1,1)))==(2,1,1)
    out=subprocess.check_output([sys.executable,'-B','c403_independent_checker.py',path.name],cwd=cert,text=True)
    assert 'closure_failures=0' in out and 'certificate_valid=YES' in out
    print('Run012 archival verification PASS')
