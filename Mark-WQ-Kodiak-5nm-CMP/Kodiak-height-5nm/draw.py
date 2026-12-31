from pathlib import Path
import csv
import numpy as np
q=Path(__file__).parent
from PySide6.QtWidgets import QApplication
from PySide6.QtCore import Qt,QPointF,QRectF
from PySide6.QtGui import QPainter,QColor,QPen,QFont,QPainterPath,QImage
appq=QApplication.instance() or QApplication([])
a=Qt.AlignmentFlag
im=QImage(1550,1000,QImage.Format.Format_RGB32);im.fill(QColor("#ffffff"))
g=QPainter(im);g.setRenderHint(QPainter.RenderHint.Antialiasing)
ink='#142e48';blue='#2861b3';teal='#007e75';light='#6c7f93'
def txt(x,y,t,sz=21,color=ink,wt=False,align=a.AlignLeft,w=1920):
 f=QFont('Microsoft YaHei UI');f.setPixelSize(sz);f.setBold(wt)
 g.setFont(f);g.setPen(QColor(color));g.drawText(QRectF(x,y-22,w,44),align|a.AlignVCenter,t)
def stroke(x,y,b,c,col,width=1,dash=False):
 pen=QPen(QColor(col),width)
 if dash:pen.setStyle(Qt.PenStyle.DashLine)
 g.setPen(pen);g.drawLine(QPointF(x,y),QPointF(b,c))
def rect(x,y,w,h,col):g.fillRect(QRectF(x,y,w,h),QColor(col))
def center(x,y,t,size=19,col=light):txt(x-87,y,t,size,col,False,a.AlignHCenter,174)

def poly(xs,ys,c,fill=None,width=3):
 path=QPainterPath();path.moveTo(float(xs[0]),float(ys[0]))
 for x,y in zip(xs[1:],ys[1:]):path.lineTo(float(x),float(y))
 if fill:
  path.closeSubpath();g.fillPath(path,QColor(fill));return
 g.setPen(QPen(QColor(c),width));g.drawPath(path)
def save(name):
 g.end();assert im.save(str(q/(name+'.png')))
 im.scaledToWidth(990,Qt.TransformationMode.SmoothTransformation).save(str(q/(name+'-small.png')))
def sheet():
 global im,g
 im=QImage(1550,1000,QImage.Format.Format_RGB32);im.fill(QColor('#ffffff'))
 g=QPainter(im);g.setRenderHint(QPainter.RenderHint.Antialiasing)
def diagram():
 rows=np.genfromtxt(q/'S_sections.csv',delimiter=',',names=True)
 txt(58,56,'Kodiak 顶面高差同为 5 nm，下面的结构可以不同',36,ink,True)
 txt(60,112,'BF Segment   /   U–Z 中央截面   /   青色为 SiO₂，深蓝为 Kodiak 代理层，浅橙为 PR。界面起伏已放大。',22,light)
 sets=[('control','A   只改 Kodiak 上界面','上次的对照。氧化层顶面与 PR 外表面均平坦。'),
       ('both5_PR0','B   上下界面一起起伏','Kodiak 沿 Z 等厚 100 nm，PR 将外表面整平。'),
       ('both5_PR5','C   PR 也继承起伏','Kodiak 与 PR 都沿 Z 等厚，三处界面同相。'),
       ('CMP_dual','D   CMP 产生缓变凹陷','主沟与细沟均设 5 nm，半宽分别为 250 和 12 nm。')]
 for j,(key,title,hint) in enumerate(sets):
  l=60+(j%2)*755;t=155+(j//2)*388
  txt(l,t+16,title,25,ink,True)
  txt(l,t+56,hint,19,light)
  x=l+np.arange(len(rows))*616/(len(rows)-1)
  lo=np.full(len(rows),t+333.)
  sz=7.9
  y=[t+126+i*82-(rows[key+'_'+s]-z)*sz for i,(s,z) in enumerate((('pr',180),('k',110),('ox',10)))]
  rect(l,t+86,616,247,'#f4f8fb')
  for cur,below,color in zip(y,y[1:]+[lo],['#ffdfb4','#285479','#93d4d0']):
   poly(np.r_[x,x[::-1]],np.r_[cur,below[::-1]],color,color)
  for i,cur in enumerate(y):
   color=['#b26828','#163a57','#127768'][i]
   poly(x,cur,color,width=1.65)
   delta=round(float(cur.max()-cur.min())/sz)
   txt(l+631,t+126+82*i,str(delta)+' nm',20,color,True)
  center(l+307,t+353,'U 方向 · 一个周期',17,light)
 stroke(60,932,1490,932,'#cedce7')
 txt(60,963,'右侧依次标出 PR / 空气、Kodiak / PR、SiO₂ / Kodiak 界面的峰谷差。四组均保持平均膜厚相同。',20,ink)
diagram()
save('interfaces')

def figure():
 txt(64,53,'5 nm 的起伏，四个波长如何响应？',36,ink,True)
 txt(64,109,'SiO₂ 顶面与 Kodiak 顶面同步起伏，PR 外表面平坦。保持面积平均膜厚不变。',21,light)
 for i,(c,name) in enumerate([(teal,'BF Segment'),('#ad531b','BF Polar')]):
  x=1038+i*231;stroke(x,80,x+44,80,c,4)
  g.setBrush(QColor(c));g.drawEllipse(QPointF(x+22,80),5,5);g.setBrush(Qt.NoBrush)
  txt(x+54,80,name,21,c,True)
 ranges=[(.0,.36,.09,2),(.0,.16,.04,2),(.0,.32,.08,2),(.0,3.2,.8,1)]
 for i,wl in enumerate([532,635,780,850]):
  left=121+(i%2)*748;top=224+378*(i//2)
  txt(left,top-45,str(wl)+' nm  ·  '+('Y' if i%2==0 else 'X'),25,ink,True)
  txt(left+381,top-45,'WQ（%）',19,light,False,a.AlignRight,136)
  lo,hi,step,n=ranges[i]
  width=503;ht=232
  def at(t):return left+width*t/5
  def ly(y):return top+ht*(1-(y-lo)/(hi-lo))
  rect(left,top,width,ht,'#fafcfe')
  for j in range(5):
   val=lo+step*j
   stroke(left,ly(val),left+width,ly(val),'#d0dbe5')
   txt(left-106,ly(val),f'{val:.{n}f}',18,light,False,a.AlignRight,90)
  for j in range(6):
   stroke(at(j),top,at(j),top+ht,'#e0e8ef')
   center(at(j),top+ht+28,str(j),19,light)
  for m,col in [('S',teal),('P','#ad531b')]:
   vals=[]
   for j in range(6):
    case='flat' if j==0 else f'both{j}_PR0'
    rows=list(csv.DictReader((q/'runs'/(m+'_28_6')/case/'done.csv').read_text().splitlines()))
    vals.append(float(rows[i]['WQ_pct']))
   poly([at(j) for j in range(6)],[ly(v) for v in vals],col,width=4)
   for j,v in enumerate(vals):
    g.setPen(QPen(QColor(col),3));g.setBrush(QColor('white'));g.drawEllipse(QPointF(at(j),ly(v)),5.5,5.5);g.setBrush(Qt.NoBrush)
   txt(at(5)+16,max(ly(vals[-1]),top+3),f'{vals[-1]:.4f}',20,col,True)
 stroke(64,896,1480,896,'#d6e1e7')
 txt(64,932,'横轴为 Kodiak 高低区的峰谷差（nm）。纵轴为 WQ 百分数，各图刻度不同。圆点为 RCWA 实算，直线仅用于连接样点。',20,ink)
 txt(64,971,'假设吸收层 Trial100 厚 100 nm，PR 平均厚 70 nm。Normal，M = 28、N = 6。两种 Mark 的细周期、占空比和 Si 深度不同。',18,light)
sheet()
figure()
save('WQ_height')
