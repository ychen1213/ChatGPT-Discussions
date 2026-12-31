"""Rebuild the optional offline reading copy using markdown-it-py and latex2mathml."""
from pathlib import Path
import json,base64,csv,re
from markdown_it import MarkdownIt
from latex2mathml.converter import convert
D=Path(__file__).resolve().parents[1]
def tab(name):
    with (D/'results'/(name+'.csv')).open(encoding='utf8') as f:return list(csv.DictReader(f))
md=(D/'理论修订与现场验证.md').read_text(encoding='utf8')
form=[]
def eq(m):
    q=convert(m[1].strip(),display='block')
    form.append(q)
    return 'EQREF%dEND'%len(form)
s=MarkdownIt('commonmark',{'html':False}).enable('table').render(re.sub(r'\$\$(.*?)\$\$',eq,md,flags=re.S))
for i,x in enumerate(form,1):s=s.replace('<p>EQREF%dEND</p>'%i,'<div class="scroll">'+x+'</div>')
for i in (D/'fig').glob('*.png'):
    s=s.replace('src="fig/'+i.name+'"','src="data:image/png;base64,'+base64.b64encode(i.read_bytes()).decode()+'"')
s=re.sub(r'<h2>([1-8])',r'<h2 id="c\1">\1',s)
s=s.replace('<table>','<div class="scroll"><table>').replace('</table>','</table></div>')
a,b=(D/'code/lesson_template.html').read_text(encoding='utf8').split('<!--SPLIT-->')
ix=s.index('<h3>3.4')
lab=b.replace('___DATA___',json.dumps([tab(x) for x in ['edge_local','edge_noise','anchor_check']],separators=(',',':')))
out=a+s[:ix]+lab+s[ix:]+'</article></body></html>'
assert 'EQREF' not in out and '___' not in out
(D/'离线讲义.html').write_text(out,encoding='utf8')
print(len(form),len(out))
