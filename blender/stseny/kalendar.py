# Рисует календарь для сцены сна (Г-7, #60): пустой и с зачёркнутыми днями, пиксель в пиксель.
# Запуск: python kalendar.py, картинки ложатся рядом
import os
from PIL import Image, ImageDraw
import random
W,H=112,144; random.seed(4)
F={'0':["111","101","101","101","111"],'1':["010","110","010","010","111"],'2':["111","001","111","100","111"],'3':["111","001","111","001","111"],'4':["101","101","111","001","001"],'5':["111","100","111","001","111"],'6':["111","100","111","101","111"],'7':["111","001","010","010","010"],'8':["111","101","111","101","111"],'9':["111","101","111","001","111"]}
CX,CY,CW,CH=6,58,17,16                 # 6 columns x 5 rows = 30 days
def cell(n): i=n-1; return CX+(i%6)*CW, CY+(i//6)*CH
def base():
    im=Image.new("RGB",(W,H),"#efe9da"); d=ImageDraw.Draw(im); R=lambda *a:d.rectangle(a[:4],fill=a[4])
    R(0,0,W,4,"#6b4a35"); [R(x,1,x+2,6,"#b9b4a8") for x in range(8,W,16)]
    # picture: ship in a cold sea
    for i,c in enumerate(["#8fb0bf","#a6c0c8","#c3d0cd","#dcd9c6"]): R(5,9+i*6,W-6,15+i*6,c)
    R(80,15,87,22,"#f0d9a0"); R(5,33,W-6,49,"#3f6578"); R(5,40,W-6,49,"#34566a")
    for x,y in((12,37),(26,44),(40,47),(74,46),(90,38),(98,45),(18,47)): R(x,y,x+5,y,"#7fa0ad")
    R(32,30,76,36,"#a94f45"); R(35,37,73,39,"#7f3a35"); R(30,29,78,30,"#d8d3c6"); R(38,21,54,28,"#ece7da"); R(41,23,43,25,"#4a6b7a"); R(46,23,48,25,"#4a6b7a"); R(51,23,53,25,"#4a6b7a"); R(44,14,49,20,"#c9784a"); R(66,17,67,28,"#6f6a60")
    for x in range(5): R(51+x*3,12-x%2,53+x*3,13-x%2,"#9aa6a8")
    for n in range(1,31):
        x,y=cell(n); R(x,y,x+CW-2,y+CH-2,"#f8f4e9"); d.rectangle((x,y,x+CW-2,y+CH-2),outline="#cfc6b2")
        px=x+(6 if n<10 else 4)
        for ch in str(n):
            for r,row in enumerate(F[ch]):
                for c,b in enumerate(row):
                    if b=='1': d.point((px+c,y+5+r),fill="#4b4740")
            px+=4
    x,y=cell(30); d.ellipse((x-1,y-1,x+CW-1,y+CH-1),outline="#5b7fb0"); d.arc((x,y-1,x+CW,y+CH-1),200,80,fill="#5b7fb0")
    return im
def cross(im,n):
    d=ImageDraw.Draw(im); x,y=cell(n); j=lambda: random.randint(-1,1)
    for a,b in(((x+3+j(),y+3),(x+12+j(),y+11)),((x+12+j(),y+3),(x+3+j(),y+11))): d.line((a,b),fill="#b23a33",width=2)
d=os.path.dirname(os.path.abspath(__file__)); b=base(); b.save(os.path.join(d,"kalendar.png"))
for n in range(1,31): cross(b,n)
b.save(os.path.join(d,"kalendar_zacherknut.png"))
