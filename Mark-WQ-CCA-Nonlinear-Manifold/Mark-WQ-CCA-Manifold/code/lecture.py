"""Rebuild the optional offline document for the supplied demo with markdown-it-py and latex2mathml."""
import json,base64,re
from inline import *
from markdown_it import MarkdownIt
from latex2mathml.converter import convert
T=Path(__file__).resolve().parent
D=T.parent
R=D/'results'
tr,te=readsets(D/'data')
score=load(R/'cca/scores.csv')
rows={}
for pair in ['SP','SD','PD']:
    a=[r for r in score if r['pair']==pair and r['part']=='test']
    assert [(r['wafer'],r['site']) for r in a]==te.ids
    ids=te.idx([m+c for m in pair for c in tr.c])
    left=np.hstack([te.z[:,ids[:3]]*100,arr(a,['U1','U2','U3'])])
    right=np.hstack([te.z[:,ids[3:]]*100,arr(a,['V1','V2','V3'])])
    rows[pair]=[[i,j,*n] for (i,j),n in zip(te.ids,np.column_stack([left,right]).round(7).tolist())]
results=load(R/'blind/selection.csv')
pred=load(R/'blind/predictions.csv')
for r in results:
    r['p']=[[float(q[k]) for k in ['prediction','observed','err_pct']] for q in pred if r['held']==q['held'] and r['selection']==q['selection']]
    assert len(r['p'])==3
docs=(D/'研究与实施.md').read_text(encoding='utf8')
formula=[]
def eq(m):
    z=convert(m[1].strip(),display='block')
    formula.append(z)
    return 'PHMATH%dEND'%len(formula)
md=re.sub(r'\$\$(.*?)\$\$',eq,docs,flags=re.S)
s=MarkdownIt('commonmark',{'html':False}).enable('table').render(md)
for i,f in enumerate(formula,1):s=s.replace('<p>PHMATH%dEND</p>'%i,'<div class="scroll">'+f+'</div>')
assert 'PHMATH' not in s
s=re.sub(r'<h2>([0-9])',r'<h2 id="c\1">\1',s)
s=s.replace('<table>','<div class="scroll"><table>').replace('</table>','</table></div>')
for p in (D/'fig').glob('*.png'):
    s=s.replace('src="fig/'+p.name+'"','src="data:image/png;base64,'+base64.b64encode(p.read_bytes()).decode()+'"')
a,b,c=(T/'labs.html').read_text(encoding='utf8').split('<!--LAB-->')
i=s.index('<h3>手工复算')
s=s[:i]+a+s[i:]
i=s.index('<p>以 P、D 预测 S 的第三色')
s=s[:i]+b+s[i:]
s+=c.replace('___SCORES___',json.dumps(rows,separators=(',',':'))).replace('___PRED___',json.dumps(results,separators=(',',':')))
html=(T/'layout.html').read_text(encoding='utf8').replace('___BODY___',s)
assert '___' not in html and 'src="fig/' not in html
(D/'离线讲义.html').write_text(html,encoding='utf8')
print('equations, bytes',len(formula),len(html.encode()))
