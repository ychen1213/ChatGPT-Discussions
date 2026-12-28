"""Optional PDF build. Windows fonts, ReportLab and Pillow. Source of truth is 教程.md."""
import re,sys,os,math
from pathlib import Path
from PIL import Image
from reportlab.pdfgen.canvas import Canvas
from reportlab.pdfbase import pdfmetrics as pm
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.lib.colors import HexColor
from reportlab.lib.pagesizes import A4
D=Path(__file__).resolve().parents[1]
for name,fn in (('R','msyh.ttc'),('B','msyhbd.ttc'),('M','consola.ttf')):
    pm.registerFont(TTFont(name,str(Path('C:/Windows/Fonts')/fn)))
W,H=A4;L=39;X=W-L*2
navy='#13344c';ink='#213b50';teal='#007b73';muted='#506b7e';pale='#e8f5f3';line='#d7e5e9';orange='#cc6720'
def width(t,f,s):return pm.stringWidth(t,f,s)
def wrap(t,w,f,s):
    text=''
    result=[]
    for z in re.findall(r'[a-zA-Z0-9_.%+\-/=]+|.',t):
        if width(z,f,s)>w:chunks=list(z)
        else:chunks=[z]
        for b in chunks:
            if width(text+b,f,s)>w and b not in '，。！？）、”．】；%':
                result.append(text.rstrip());text=''
            text+=b
    if text.strip():result.append(text)
    return result
def box(x,y,w,h,c,r=0):
    C.setFillColor(HexColor(c));C.roundRect(x,H-y-h,w,h,r,fill=1,stroke=0)
def draw(x,y,t,f='R',s=11,c=navy,align='l'):
    C.setFont(f,s);C.setFillColor(HexColor(c))
    (C.drawString if align=='l' else C.drawRightString if align=='r' else C.drawCentredString)(x,H-y-s*.95,t)
def header(i,n):
    t='原理与现场约束' if i<3 else '仿真与主测清洗' if i<10 else '机制筛选与留出验证' if i<25 else '揭盲与现场决策' if i<29 else '复现与数据说明'
    if not i:
        box(0,0,W,64,navy);box(L,25,5,16,'#ebb66e')
        draw(L+15,25,'MARK   /   WQ       01     物理机制诊断', 'B',11,'#ffffff')
        draw(W-L,26,'PH   /   WORKED CASE', 'M',11,'#9eddd9','r')
    else:
        box(L,23,10,10,teal);draw(L+17,21.5,'MARK  /  PH     +     WQ 物理机制诊断', 'B',9,teal)
        draw(W-L,21.5,t,'B',9,muted,'r');box(L,42,X,.7,line)
    box(L,H-46,X,.8,line)
    draw(L,H-36,'三维 RCWA 实算     /     合成 inline 教学数据     /     无公司量测', 'R',8.3,muted)
    draw(W-L,H-36,'%02d   /   %02d'%(i+1,n),'B',9,teal,'r')
def parse(p):
    lines=p.strip().splitlines();blocks=[];j=0
    while j<len(lines):
        z=lines[j].rstrip();j+=1
        if not z:continue
        if z.startswith('|'):
            rows=[z]
            while j<len(lines) and lines[j].startswith('|'):rows.append(lines[j]);j+=1
            blocks.append(('table',[[s.strip() for s in a[1:-1].split('|')] for a in rows if not a.startswith('|---')]))
        elif z.startswith('~~~'):
            arr=[]
            while not lines[j].startswith('~~~'):arr.append(lines[j]);j+=1
            j+=1;blocks.append(('code',arr))
        elif z.startswith('!['):blocks.append(('fig',re.match(r'!\[(.*)\]\((.*)\)',z).groups()))
        elif z.startswith('# '):blocks.append(('title',z[2:]))
        elif z.startswith('## '):blocks.append(('sub',z[3:]))
        elif z.startswith('> '):blocks.append(('call',z[2:]))
        elif z.startswith('表 '):blocks.append(('tabhead',z))
        else:blocks.append(('txt',z))
    return blocks
widths=[[.26,.36,.38],[.19,.415,.395],[.12,.17,.33,.19,.19],[.14,.215,.215,.215,.215],[.35,.15,.5],[.13,.2175,.2175,.2175,.2175],[.26,.17,.17,.40],[.14,.1,.14,.14,.14,.15,.19],[.29,.25,.23,.23],[.19,.20,.20,.21,.20],[.27,.18,.2,.35],[.195,.405,.40],[.16,.185,.325,.33],[.30,.70]]
def content(q,i,render=False,gap=1):
    y=81 if i==0 else 56
    def say(x,dy,label,font,size,col):
        if render:draw(x,dy,label,font,size,col)
    def fill(*args):
        if render:box(*args)
    tid=0
    for kind,t in pages[i]:
        sp=9
        if kind=='title':
            s=min(27 if i==0 else 20.5,(X-1)*100/width(t,'B',100));say(L,y,t,'B',s,navy);y+=1.22*s
            sp=11
        elif kind in ['txt','sub','call','tabhead']:
            url=re.findall(r'\[([^\]]+)\]\((https?://[^)]+)\)',t)
            t=re.sub(r'\[([^\]]+)\]\((https?://[^)]+)\)',r'\1',t)
            t=t.replace('**','')
            s,f,c,lh,margin={'txt':(11.4,'R',ink,1.61,0),'sub':(13.4,'B',teal,1.33,0),'tabhead':(10.1,'B',teal,1.38,0),'call':(10.95,'B',navy,1.52,11)}[kind]
            s*=q
            if url:s*=.88;c=teal
            arr=wrap(t,X-2*margin-4,f,s);y0=y
            if kind=='call':
                fill(L,y,X,len(arr)*lh*s+13,pale,4);fill(L,y,3,len(arr)*lh*s+13,teal);y+=7
            for l in arr:say(L+margin,y,l,f,s,c);y+=s*lh
            if kind=='call':y+=6
            if url and render:C.linkURL(url[0][1],(L,H-y,W-L,H-y0),relative=0,thickness=0)
            sp={'txt':8.1,'sub':6.6,'call':9.4,'tabhead':4}[kind]
        elif kind=='fig':
            cap,path=t;path=D/path;w,h=Image.open(path).size
            iw=min(X-6,(268*q)*w/h,X*(.55+.45*q));ih=iw*h/w
            if render:C.drawImage(str(path),(W-iw)/2,H-y-ih,width=iw,height=ih)
            y+=ih+4
            for l in wrap(cap,X-6,'R',9.25*q):say(L+2,y,l,'R',9.25*q,muted);y+=13.65*q
            sp=9
        elif kind=='table':
            cols=[X*u for u in widths[tableIndex[i]+tid]];tid+=1
            assert len(t[0])==len(cols),(i,t[0])
            for j,row in enumerate(t):
                s=9.85*q;f='B' if not j else 'R'
                while s>8.9*q and any(width(r,f,s)>c-11 for c,r in zip(cols,row)):s-=.1
                chunks=[wrap(r,c-12,f,s) for c,r in zip(cols,row)]
                height=(max(map(len,chunks))*s*1.4+8*q)
                fill(L,y,X,height,navy if not j else ('#ecf3f5' if j%2 else '#f8fafb'))
                x=L
                for size,a in zip(cols,chunks):
                    k=y+(height-len(a)*s*1.4)/2+.35
                    for l in a:say(x+6,k,l,f,s,'#ffffff' if not j else ink);k+=s*1.4
                    x+=size
                y+=height
        elif kind=='code':
            s=9.5*q
            a=[]
            for r in t:
                n=math.floor((X-24)/width('a','M',s))
                while len(r)>n:
                    v=r.rfind(' ',0,n)
                    if v<n*.50:v=n
                    a.append(r[:v]);r='    '+r[v:].lstrip()
                a.append(r)
            fill(L,y,X,len(a)*s*1.39+15,'#153b52',4);y+=7
            for l in a:say(L+10,y,l,'M',s,'#f2faf9');y+=s*1.39
            y+=8
        y+=sp*gap*q
    return y
pages=[parse(p) for p in (D/'教程.md').read_text(encoding='utf8').split('<!--PAGE-->')]
tableIndex=[];cnt=0
for a in pages:
    tableIndex.append(cnt);cnt+=sum(k=='table' for k,_ in a)
C=Canvas(str(D/'PH-WQ-Guide.pdf'),pagesize=A4,pageCompression=1)
C.setTitle('三种 Mark 的 WQ 偏差从哪里来 | PH 逐点四色诊断实训')
C.setAuthor('Mark WQ · 教学案例')
for i,a in enumerate(pages):
    b='p%d'%i;C.bookmarkPage(b);C.addOutlineEntry(a[0][1],b)
    header(i,len(pages))
    q=1.03
    while content(q,i)>H-53 and q>.73:q-=.01
    gain=(H-53-content(q,i))/max(.01,content(q,i,False,2)-content(q,i))
    g=1+min(1.1,gain)
    end=content(q,i,True,g)
    print(i+1,round(q,2),round(end),end='')
    if i%5==4:print()
    else:print(' | ',end='')
    assert end<=H-49 and q>.73
    C.showPage()
C.save()
