from PIL import Image,ImageDraw,ImageFont
from pathlib import Path
from pypdf import PdfReader
import aggdraw,math,zipfile
P=Path('放学后来接妹妹');S=4;FP='.cache/mashan/package/files/ma-shan-zheng-chinese-simplified-400-normal.woff2'
class Letter:
 def __init__(self,n):
  self.base=Image.open(P/'无字底图'/f'{n:02}.png').convert('RGBA');self.layer=Image.new('RGBA',(848*S,1264*S));self.d=ImageDraw.Draw(self.layer)
 def text(self,b,lines,size=30,limit=.8):
  x0,y0,x1,y1=[v*S for v in b]
  for sz in range(size*S,18*S,-1):
   f=ImageFont.truetype(FP,sz)
   if max(self.d.textlength(t,font=f) for t in lines)<(x1-x0)*limit and len(lines)*sz*1.18<(y1-y0)*.76:break
  dy=sz*1.18;top=y0+(y1-y0-len(lines)*dy)/2-1
  for i,t in enumerate(lines):self.d.text((x0+(x1-x0-self.d.textlength(t,font=f))/2,top+i*dy),t,font=f,fill='#191419')
 def bubble(self,b,lines,target,size=30):
  x0,y0,x1,y1=b;tx,ty=target;cx=(x0+x1)/2;cy=(y0+y1)/2;rx=(x1-x0)/2;ry=(y1-y0)/2
  theta=math.atan2((ty-cy)/ry,(tx-cx)/rx);speed=math.hypot(rx*math.sin(theta),ry*math.cos(theta));delta=max(.07,min(.25,12/max(speed,1)));ex,ey=cx+rx*math.cos(theta),cy+ry*math.sin(theta);gap=math.hypot(tx-ex,ty-ey);length=min(26,gap*.45);ux,uy=((tx-ex)/gap,(ty-ey)/gap) if gap else (0,0)
  a0=theta+delta;p=aggdraw.Path();p.moveto((cx+rx*math.cos(a0))*S,(cy+ry*math.sin(a0))*S)
  for i in range(1,181):
   t=a0+(2*math.pi-2*delta)*i/180;p.lineto((cx+rx*math.cos(t))*S,(cy+ry*math.sin(t))*S)
  p.lineto((ex+ux*length)*S,(ey+uy*length)*S);p.close();c=aggdraw.Draw(self.layer);c.path(p,aggdraw.Brush('white'),aggdraw.Pen('#28212a',2*S));c.flush();self.text(b,lines,size)
 def narration(self,b,lines,size=27):
  self.d.rectangle(tuple(v*S for v in b),fill='white',outline='#3b343b',width=2*S);self.text(b,lines,size,.9)
 def save(self,n):Image.alpha_composite(self.base,self.layer.resize(self.base.size,Image.Resampling.LANCZOS)).convert('RGB').save(P/f'{n:02}.png',optimize=True)
for n in range(1,13):
 l=Letter(n)
 if n==1:
  l.narration((15,15,430,112),['放学后，我去接妹妹。'],28)
  l.bubble((20,125,360,250),['哥？你怎么来了？'],(425,610),31)
 if n==2:
  l.bubble((485,22,830,145),['来接你，','不行吗？'],(950,82),31)
  l.bubble((15,625,350,765),['……也不是','不行。'],(430,470),31)
 if n==3:
  l.bubble((15,20,350,150),['你在看什么？'],(474,425),31)
  l.bubble((495,520,835,655),['看某人的照片。'],(950,590),30)
  l.bubble((492,925,835,1055),['等、等等！'],(474,425),32)
 if n==4:
  l.bubble((12,20,340,145),['不许看了！'],(475,462),32)
  l.bubble((492,150,835,290),['照片不是','你自己发的吗？'],(950,220),29)
  l.bubble((10,985,360,1235),['那也不许你','现在看！'],(475,462),30)
 if n==5:
  l.bubble((10,20,370,175),['照片里不是','挺会摆姿势的吗？'],(-100,85),29)
  l.bubble((480,800,835,945),['……你还记着','昨天那件事？'],(440,440),29)
 if n==6:
  l.bubble((12,440,355,590),['哥哥说的，','是这样站吧？'],(250,325),30)
  l.bubble((505,755,835,900),['我只是让你','站直一点。'],(950,820),31)
 if n==7:
  l.bubble((15,20,370,160),['至少这样','没人敢来搭讪。'],(425,610),30)
  l.bubble((486,200,835,355),['确实，大概也','没人敢靠近。'],(950,270),29)
  l.bubble((12,985,355,1125),['哼，那就是有用。'],(425,610),30)
 if n==8:
  l.narration((20,20,360,105),['回家后。'],28)
  l.bubble((495,145,835,290),['你在这里','等我一下。'],(425,390),30)
  l.bubble((10,595,340,750),['又要换衣服？'],(-100,670),30)
  l.bubble((475,1010,835,1170),['不然呢？今天可是','特别的日子。'],(425,390),28)
 if n==9:
  l.bubble((12,22,330,145),['怎么样？'],(425,430),32)
  l.bubble((510,185,835,330),['和刚才放学时','很不一样。'],(950,250),29)
  l.bubble((15,820,365,975),['……我问的','又不是这个！'],(425,430),30)
 if n==10:
  l.bubble((488,20,835,155),['照片里的姿势呢？'],(950,80),29)
  l.bubble((12,575,340,720),['你还想看那个？'],(380,420),29)
  l.bubble((470,700,835,845),['不方便的话','就算了。'],(950,770),30)
  l.bubble((10,1010,360,1150),['谁说不方便了！'],(380,420),30)
 if n==11:
  l.bubble((10,20,345,165),['看好了，','只给你看一次哦。'],(250,410),29)
  l.bubble((500,500,835,645),['Ciallo～'],(250,410),32)
  l.bubble((490,820,835,965),['刚才是不是','偷偷练习过？'],(950,890),29)
  l.bubble((10,1050,350,1190),['才没有！'],(250,410),32)
 if n==12:
  l.bubble((12,20,390,150),['好了，走吧。'],(380,430),32)
  l.bubble((510,190,835,325),['去哪儿？'],(950,250),32)
  l.bubble((490,610,835,765),['今天我生日，','当然要你好好陪我。'],(380,430),28)
 l.save(n)
pages=[]
for n in range(1,13):
 with Image.open(P/f'{n:02}.png') as im:pages.append(im.convert('RGB'))
pages[0].save(P/'放学后来接妹妹-初稿.pdf',save_all=True,append_images=pages[1:],resolution=120,quality=95)
with zipfile.ZipFile(P/'放学后来接妹妹-初稿分图.zip','w',zipfile.ZIP_DEFLATED) as z:
 for n in range(1,13):z.write(P/f'{n:02}.png',f'{n:02}.png')
assert len(PdfReader(P/'放学后来接妹妹-初稿.pdf').pages)==12
with zipfile.ZipFile(P/'放学后来接妹妹-初稿分图.zip') as z:assert z.testzip() is None and len(z.namelist())==12
print('Draft PDF and image ZIP: 12 pages')
