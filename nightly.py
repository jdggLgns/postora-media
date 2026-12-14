"""Retos nocturnos de Postora. Se ejecuta localmente y desde Actions sin credenciales."""
import sys,math,random,subprocess as sp, shutil, tempfile, os, zipfile, hashlib, json
from pathlib import Path
from datetime import date, datetime, timedelta
from zoneinfo import ZoneInfo
from functools import lru_cache
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter
ROOT=Path(__file__).resolve().parent
A=ROOT/'assets'
if not A.exists():
    with zipfile.ZipFile(ROOT/'recursos.zip') as ar:
        for name in ar.namelist():
            if Path(name).name!=name: raise ValueError('Archivo de recursos incorrecto')
            A.mkdir(exist_ok=True)
            (A/name).write_bytes(ar.read(name))
FF=shutil.which('ffmpeg')
if not FF:
    import imageio_ffmpeg
    FF=imageio_ffmpeg.get_ffmpeg_exe()
W,H,FPS,SR=1080,1920,30,48000
FIRST=date(2026,12,14)
WHITE='#FCFAFF'; MUTED='#C2CEE8';INK='#0B1020'; GOLD='#FFDA54'
BRANDS={
 'clavalo':('CLÁVALO','REFLEJOS','#42EAF7','#FF5ECB',(30,21,76)),
 'ojo':('TU OJO MIENTE','PERCEPCIÓN','#C2A0FF','#62EDFF',(69,26,103)),
 'quiz':('¿TE LA SABES YA?','HISTORIA','#FFD76B','#FF845B',(96,42,16)),
 'ciencia':('CIENCIA INQUIETA','FÍSICA','#66F8B2','#68DBFF',(5,66,67)),
}
def rgb(h):return tuple(bytes.fromhex(h[1:])) if isinstance(h,str) else h
def blend(a,b,t):
    return tuple(round(x+(y-x)*t) for x,y in zip(rgb(a),rgb(b)))
def fit(v):return max(0,min(1,v))
@lru_cache(None)
def ft(s,kind=0):
    return ImageFont.truetype(str(A/(['Montserrat','BarlowCondensed','SpaceGrotesk'][kind]+'_700Bold.ttf')),s)
def text(d,x,y,txt,size,color=WHITE,k=0,limit=940,anchor='mm',stroke=0):
    txt=str(txt)
    f=ft(size,k)
    if f.getlength(txt)>limit:f=ft(int(size*limit/f.getlength(txt)),k)
    l,t,r,b=d.textbbox((0,0),txt,font=f)
    if anchor=='mm':x-=(r+l)/2
    if anchor=='rm':x-=r
    d.text((round(x),round(y-(b+t)/2)),txt,font=f,fill=color,stroke_width=stroke,stroke_fill=color)
def box(d,bg,rect,rad=24,outline=None,w=2):
    d.rounded_rectangle(tuple(map(int,rect)),rad,fill=bg,outline=outline,width=w)
def circ(d,x,y,r,c,out=None,w=2):
    d.ellipse((int(x-r),int(y-r),int(x+r),int(y+r)),fill=c,outline=out,width=w)
def pt(x,y,r,theta):
    return (round(x+r*math.sin(theta)),round(y-r*math.cos(theta)))
def diamond(d,x,y,r,col):
    d.polygon([(x,y-r),(x+r*.33,y-r*.27),(x+r,y),(x+r*.33,y+r*.27),(x,y+r),(x-r*.33,y+r*.27),(x-r,y),(x-r*.33,y-r*.27)],col)
def scaleWeight(d,x,y,id,s=1):
    if id==0:
        box(d,'#FFECA4',(x-12*s,y-27*s,x+12*s,y-8*s),round(s*6))
        d.polygon([(x-20*s,y-13*s),(x+20*s,y-13*s),(x+27*s,y+21*s),(x-27*s,y+21*s)],'#FBAE16')
        d.polygon([(x-20*s,y-13*s),(x+3*s,y-13*s),(x-3*s,y+21*s),(x-27*s,y+21*s)],'#FFE370')
        box(d,'#DB7927',(x-27*s,y+18*s,x+27*s,y+23*s),2)
    if id==1:
        circ(d,x,y,26*s,'#128966')
        circ(d,x-1*s,y-3*s,23*s,'#33DFA1')
        circ(d,x-6*s,y-8*s,15*s,'#66F8B2')
        circ(d,x-10*s,y-12*s,5*s,'#E6FFF7')
    if id==2:
        pts=[(x+a*s,y+b*s) for a,b in [(-30,-6),(-16,-23),(16,-23),(30,-6),(0,26)]]
        d.polygon(pts,'#4076EF')
        d.polygon([pts[0],pts[1],pts[2],pts[3]],'#A4F5FF')
        d.polygon([pts[0],(x+10*s,y-6*s),pts[4]],'#50CDFB')
        d.polygon([pts[1],(x+10*s,y-6*s),pts[2]],'#F1FDFF')
def bg(key,day,title,sub,category=None):
    brand,tag,ac,p,glow=BRANDS[key]
    y,x=np.ogrid[0:H,0:W]
    g=.71*np.exp(-((x-210)**2+(y-280)**2)/440000)+.65*np.exp(-((x-925)**2+(y-1310)**2)/460000)
    sky=np.array([9,13,28])+np.expand_dims(g,-1)*np.array(glow)
    sky+=np.random.default_rng(42).normal(0,1.35,(H,W,1))
    im=Image.fromarray(np.uint8(sky));d=ImageDraw.Draw(im)
    for i in range(-4,16):
        for j in [1,2,3,4,5,6,7,8,9,10,11,12,13,14,15,16,17]:
            circ(d,45+i*90,80+j*98,1,blend(INK,ac,.25))
    for x,y,r in [(58,370,9),(978,450,12),(917,1465,8),(117,1500,6),(90,175,9),(993,210,6)]:
        diamond(d,x,y,r,ac)
    mask=Image.new('L',(110,110));ImageDraw.Draw(mask).ellipse((0,0,109,109),fill=255)
    im.paste(Image.open(A/(key+'.png')).resize((110,110),Image.Resampling.LANCZOS),(76,135),mask)
    circ(d,131,190,57,None,ac,3)
    text(d,208,169,brand,37,WHITE,0,484,'lm')
    text(d,208,219,(category or tag)+'   /   '+str((day-FIRST).days+1).zfill(3),28,ac,2,470,'lm')
    box(d,blend(INK,ac,.13),(745,156,973,220),30,ac,2)
    for j in range(3): box(d,ac,(766+13*j,198-j*8,774+j*13,204),3)
    text(d,880,188,'DIFÍCIL',32,ac,0,129)
    text(d,525,333,title,106,WHITE,1,880,stroke=1)
    text(d,525,445,sub,43,ac,0,900)
    return im

def sound(file):
    return np.frombuffer(sp.check_output([FF,'-v','error','-i',str(A/(file+'.ogg')),'-ac','1','-ar',str(SR),'-f','f32le','-']),dtype='<f4').copy()
def cut(file,start=0,end=None):
    x=sound(file)[int(start*SR):int(end*SR) if end else None]
    n=int(.014*SR);x[:n]*=np.linspace(0,1,n);x[-n:]*=np.linspace(1,0,n)
    return x
def splice(*parts):
    return np.concatenate([np.concatenate([a,np.zeros(int(SR*.18))]) for a in parts])
def speech(key,mode):
    if key=='clavalo':return splice(cut('carrera',0,1.55),cut('fichas',3.84,5.43)),cut('fin4')
    if key=='ojo':return cut(mode),cut('fin3')
    if key=='quiz':return splice(cut('fichas',3.84,5.43),cut('astro',8.32)),cut('fin2')
    return cut(mode),cut('fin4')
def audio(intro,outro,start,stop,end,idx,events):
    a=np.zeros(round(SR*end))
    def add(t,v):
        b=round(t*SR);n=min(len(a)-b,len(v))
        if n>0:a[b:b+n]+=v[:n]
    def note(s,hz,dur,gain,slide=0,dec=3):
        t=np.arange(round(SR*dur))/SR
        add(s,np.sin(math.tau*(hz*t+slide*t*t/2))*np.minimum(t/.006,1)*np.minimum((dur-t)/.032,1)*np.exp(-dec*t/dur)*gain)
    notes=[220,329.63,440,523.25,493.88,392,293.66,261.63]
    for i,t in enumerate(np.arange(.03,end,.375)):
        v=1 if start<t<stop else .43
        if not i%2:note(t,notes[(i//2+idx*2)%8]*.5,.7,.047*v)
        if i%4==0:note(t,notes[(i//4*3+idx)%8]/4,1.34,.066*v)
        if i%4 in [1,3]:note(t,notes[(i*3+idx)%8]*2,.22,.014*v)
    for k in range(round(stop-start)):
        pos=stop-k-1
        note(pos,1250 if k>=3 else 1760,.088,.087 if k>=3 else .155,-2700,5)
        note(pos,540,.062,.105,-2200,3)
        if k<3:note(pos+.49,1420,.074,.095,-2000,5)
    for e in events: note(e,670,.135,.11,420,4)
    for i,f in enumerate([659.25,830.61,987.77,1318.51]):note(stop+i*.125,f,.65,.085)
    note(.015,290,.39,.093,-595)
    for t,v in ((.09,intro),(stop+.38,outro)):
        add(t,v*(.79/max(.001,np.max(abs(v)))))
    a[-12000:]*=np.linspace(1,0,12000)
    return np.int16(32767*np.clip(a,-.994,.994))

def lock(day,rng,offset):
    ac,p=BRANDS['clavalo'][2:4]
    target=[0,math.pi/2,-math.pi/2,math.pi][offset%4]
    base=bg('clavalo',day,'TRIPLE ENCAJE','Pausa con las 3 flechas en el oro')
    x,y=525,932
    d=ImageDraw.Draw(base)
    for r in range(435,389,-3):circ(d,x,y,r,blend(INK,ac,.17*(1-(r-390)/46)**2))
    circ(d,x,y,390,INK,ac,2)
    for i in range(120):
        a=math.tau*i/120
        d.line((pt(x,y,368 if i%5 else 354,a),pt(x,y,382,a)),fill=MUTED if i%5==0 else '#495672',width=4 if i%5==0 else 2)
    radii=[308,228,148]
    cols=[ac,p,'#BCA5FF']
    for j,r in enumerate(radii):
        circ(d,x,y,r+30,blend(INK,cols[j],.11),blend(INK,cols[j],.42),2)
        circ(d,x,y,r-30,INK,blend(INK,cols[j],.29),2)
        for i in range(48):
            a=math.tau*i/48
            circ(d,*pt(x,y,r,a),3,blend(INK,cols[j],.5))
    span=.22
    def segment(r,b,ang):return [pt(x,y,r,ang-span+2*span*m/28) for m in range(29)]+[pt(x,y,b,ang+span-2*span*m/28) for m in range(29)]
    d.polygon(segment(389,110,target),'#5A4227',GOLD,width=4)
    for r in radii:
        d.arc((x-r-27,y-r-27,x+r+27,y+r+27),math.degrees(target-span)-90,math.degrees(target+span)-90,GOLD,54)
    circ(d,x,y,95,'#1D2341','#495775',3)
    ts=[rng.uniform(2.65,4.35) for _ in range(3)]
    speeds=[.388+rng.random()*.038,.493+rng.random()*.046,.582+rng.random()*.047]
    def animate(t,left,phase):
        im=base.copy();d=ImageDraw.Draw(im)
        idx=max(0,min(2,int(t/5)))
        dt=t-5*idx-ts[idx] if phase!='answer' else 0
        if t<0: dt=-ts[0]+t*.35
        for j,(r,c) in enumerate(zip(radii,cols)):
            angle=target+math.tau*speeds[j]*[1,-1,1][j]*dt
            for z in range(22,0,-1):
                a=angle-([1,-1,1][j])*z*.046
                if math.cos(a-target)>math.cos(span):continue
                circ(d,*pt(x,y,r,a),2+(22-z)*.37,blend(INK,c,.94-.036*z))
            col=INK if math.cos(angle-target)>math.cos(span) else c
            d.polygon([pt(x,y,r+25,angle),pt(x,y,r-20,angle+24/r),pt(x,y,r-11,angle),pt(x,y,r-20,angle-24/r)],col)
        text(d,x,y-16,'0'+str(idx+1) if phase!='answer' else '3/3',69,WHITE if phase!='answer' else GOLD,2)
        text(d,x,y+44,'RONDA' if phase!='answer' else 'EN ORO',22,MUTED)
        return im
    return base,animate,('¡ASÍ ENCAJAN!', '¿En qué ronda lo clavaste?'),15,[5,10]

COLS={'AZUL':'#47B4FF','ROJO':'#FF505F','VERDE':'#57F283','ROSA':'#FF79D4','ORO':'#FFD459','LILA':'#BE94FF'}
def stroop(day,rng):
    ac=BRANDS['ojo'][2]
    base=bg('ojo',day,'LA TRAMPA DE LA TINTA','Cuenta los aciertos de color')
    d=ImageDraw.Draw(base);names=list(COLS)
    win=sorted(rng.sample(range(30),rng.randint(5,10)))
    cells=[]
    for i in range(30):
        x,y=218+305*(i%3),551+(i//3)*83
        w=rng.choice(names);col=w if i in win else rng.choice([n for n in names if n!=w])
        box(d,'#10142A',(x-145,y-37,x+145,y+37),16,'#444365')
        text(d,x,y,w,52,COLS[col],0,257)
        cells.append((x,y))
    def animate(t,left,phase):
        im=base.copy();d=ImageDraw.Draw(im)
        if phase=='answer':
            for j,i in enumerate(win):
                if t<j*.135:break
                x,y=cells[i];box(d,None,(x-145,y-37,x+145,y+37),15,WHITE,4)
                circ(d,x+121,y-20,18,WHITE);text(d,x+121,y-20,j+1,19,INK)
        return im
    return base,animate,(str(len(win))+' COINCIDENCIAS','Leer interfiere con reconocer el color.'),14,[]
def windows(day,rng):
    base=bg('ojo',day,'UN CAMBIO INVISIBLE','Memoriza las ventanas iluminadas')
    shown=set(rng.sample(range(36),14));on=rng.choice(sorted(set(range(36))-shown))
    after=shown-{rng.choice(sorted(shown))}|{on}
    def grid(s):
        im=base.copy();d=ImageDraw.Draw(im)
        for i in range(36):
            x,y=196+132*(i%6),633+(i//6)*120
            if i<6:text(d,x,532,'ABCDEF'[i],37)
            if not i%6:text(d,96,y,1+i//6,39)
            box(d,GOLD if i in s else '#1D2342',(x-57,y-51,x+57,y+51),14,'#555C82',2)
            d.line((x,y-49,x,y+49),fill='#373454',width=6);d.line((x-55,y-7,x+55,y-7),fill='#373454',width=6)
        return im
    init,black,new=grid(shown),grid(set()),grid(after)
    def animate(t,left,phase):
        im=(init if t<0 else black if t<.7 else new).copy()
        if phase=='answer':
            x,y=196+132*(on%6),633+(on//6)*120
            circ(ImageDraw.Draw(im),x,y,78,None,'#73FFFF',7)
        return im
    return base,animate,('VENTANA '+'ABCDEF'[on%6]+str(1+on//6),'Solo esta se ha encendido por primera vez.'),12,[.7]

def levers(day,rng,idx):
    base=bg('ciencia',day,'EL BRAZO DE PALANCA','¿Cuántas pesas amarillas faltan?')
    ac=BRANDS['ciencia'][2]
    # Las distancias son longitudes respecto al pivote. Cada pesa amarilla vale 1.
    if idx==0: g,b,left,right,n=3,8,3,2,2
    else:
        opts=[(g,b,l,r,n) for g in range(2,7) for b in range(3,13) for l in range(2,6) for r in range(2,6) for n in [1,2,3]
              if (b+n)*l%r==0 and l!=r and g!=b and 5<=(b+n)*l//r<=25 and math.gcd(g*2,b)>1 and (g*2)//math.gcd(g*2,b)<=5 and b//math.gcd(g*2,b)<=5]
        g,b,left,right,n=rng.choice(opts)
    den=math.gcd(2*g,b)
    answer=(b+n)*left//right
    d=ImageDraw.Draw(base)
    def drawRow(y,a,l,z,r):
        box(d,'#0B202A',(66,y-117,983,y+118),34,'#31535B',3)
        x=523; ly=y+29
        scale=305/max(l,r)
        d.polygon([(x-26,ly+53),(x,ly+2),(x+26,ly+53)],'#80AAA9')
        box(d,'#C5E5E9',(x-340,ly-5,x+340,ly+5),4)
        circ(d,x,ly,12,INK,WHITE,3)
        for sign,w,dist in [(-1,a,l),(1,z,r)]:
            xc=round(x+sign*max(133,scale*dist))
            for i,k in enumerate(w):
                q=xc+(i-(len(w)-1)*.5)*min(60,186/max(1,len(w)-1))
                if k=='?':text(d,q,ly-51,'?',81,GOLD,0)
                else:scaleWeight(d,q,ly-49,k,1.05 if len(w)<=4 else .75)
            box(d,'#80A8BE',(xc-110,ly-21,xc+110,ly-12),4)
            d.line((xc,ly-12,xc,ly+5),WHITE,5)
            d.line((xc,ly+14,xc,ly+53),MUTED,2)
            text(d,(xc+x)//2+sign*9,ly+48,str(dist)+' m',36,ac,2)
    # Dibujo esquemático. Las cotas escritas son las que determinan cada momento.
    drawRow(628,[1,1],2,[0]*g,4)
    drawRow(885,[2],2*g//den,[1,1],b//den)
    drawRow(1142,[2]+[0]*n,left,['?'],right)
    no_key=base.copy()
    text(d,524,1319,'Distancia al eje en metros  ·  Esquema sin escala',28,MUTED)
    def animate(t,lefttime,phase):
        im=base.copy()
        if phase=='answer':
            im=no_key.copy()
            l=ImageDraw.Draw(im)
            for x,k,v in [(315,1,g),(708,2,b)]:
                box(l,'#0F2A38',(x-153,1273,x+153,1353),32,ac,2)
                scaleWeight(l,x-95,1313,k,.83)
                text(l,x-36,1313,'=  '+str(v),39,WHITE)
                scaleWeight(l,x+62,1313,0,.79)
        return im
    return base,animate,(str(answer)+' PESAS',f'({b} + {n}) × {left} ÷ {right} = {answer}'),22,[]
def probability(day,rng):
    n,m=rng.choice([(a,b) for a in range(3,10) for b in range(3,12) if a!=b])
    base=bg('ciencia',day,'EL DATO QUE LO CAMBIA','Dos extracciones sin reemplazo','PROBABILIDAD')
    d=ImageDraw.Draw(base)
    text(d,525,555,f'{n} doradas  +  {m} azules',48)
    colors=[GOLD]*n+['#64ABFF']*m;rng.shuffle(colors)
    for i,c in enumerate(colors):
        x=525+((i%7)-(min(7,len(colors)-i//7*7)-1)/2)*110;y=696+i//7*114
        circ(d,x,y,48,blend(INK,c,.63));circ(d,x-4,y-6,43,c);circ(d,x-17,y-18,11,WHITE)
    text(d,525,1055,'Sale al menos una dorada.',50)
    good=n*(n-1)//2;allp=good+n*m;g=math.gcd(good,allp)
    opts=[f'{good//g}/{allp//g}',f'{n-1}/{n+m-1}',f'{n}/{n+m}']
    key=opts[0];rng.shuffle(opts)
    for i,s in enumerate(opts):
        x=240+282*i;box(d,'#183447',(x-127,1148,x+127,1290),30,'#61EFC0');text(d,x,1220,'ABC'[i]+'  '+s,46)
    return base,lambda *args:base.copy(),('OPCIÓN '+'ABC'[opts.index(key)]+'   ·   '+key,f'{good} pares dorados de {allp} posibles.'),21,[]

EVENTS=[
 (1453,'Cae Constantinopla'),(1492,'Colón llega a América'),(1498,'Vasco da Gama|llega a la India'),(1517,'Las 95 tesis|de Lutero'),(1522,'Termina la primera|vuelta al mundo'),(1543,'Copérnico publica|su modelo heliocéntrico'),(1564,'Nace Shakespeare'),(1588,'La Armada Invencible|parte de Lisboa'),(1605,'Se publica|el primer Quijote'),(1607,'Se funda Jamestown'),(1610,'Galileo observa|las lunas de Júpiter'),(1616,'Muere Cervantes'),(1620,'El Mayflower|llega a América'),(1643,'Luis XIV sube|al trono de Francia'),(1666,'Gran incendio|de Londres'),(1687,'Newton publica|los Principia'),(1707,'Nace el Reino|de Gran Bretaña'),(1755,'Terremoto de Lisboa'),(1776,'Declaración de|Independencia de EE. UU.'),(1789,'Toma de la Bastilla'),(1793,'Luis XVI es ejecutado'),(1799,'Golpe de Estado|del 18 de brumario'),(1804,'Napoleón es coronado|emperador'),(1808,'Levantamiento|del Dos de Mayo'),(1812,'Constitución de Cádiz'),(1815,'Batalla de Waterloo'),(1818,'Se publica|Frankenstein'),(1824,'Se estrena la Novena|de Beethoven'),(1837,'Victoria sube|al trono británico'),(1848,'Se publica el|Manifiesto comunista'),(1851,'Gran Exposición|de Londres'),(1859,'Darwin publica|El origen de las especies'),(1861,'Empieza la guerra|de Secesión'),(1863,'Abre el metro|de Londres'),(1869,'Se inaugura|el canal de Suez'),(1876,'Bell patenta|su teléfono'),(1883,'Abre el puente|de Brooklyn'),(1886,'Se inaugura la Estatua|de la Libertad'),(1888,'Se funda Kodak'),(1895,'Röntgen descubre|los rayos X'),(1896,'Primeros Juegos|Olímpicos modernos'),(1898,'Se descubre el radio'),(1901,'Primeros premios|Nobel'),(1903,'Vuelo de los|hermanos Wright'),(1905,'Einstein publica la|relatividad especial'),(1907,'Nace Frida Kahlo'),(1911,'Amundsen llega|al Polo Sur'),(1912,'Se hunde el Titanic'),(1914,'Abre el canal|de Panamá'),(1917,'Revolución de Octubre'),(1919,'Tratado de Versalles'),(1922,'Se descubre la tumba|de Tutankamón'),(1928,'Fleming descubre|la penicilina'),(1929,'Crac de Wall Street'),(1930,'Primer Mundial|de fútbol'),(1936,'JJ. OO. de Berlín'),(1937,'Picasso pinta|el Guernica'),(1939,'Comienza la Segunda|Guerra Mundial'),(1945,'Se funda la ONU'),(1947,'Independencia|de la India'),(1948,'Declaración Universal|de Derechos Humanos'),(1949,'Se funda la OTAN'),(1953,'Primer ascenso|confirmado al Everest'),(1957,'Lanzamiento|del Sputnik 1'),(1961,'Gagarin viaja|al espacio'),(1963,'Discurso de King|I Have a Dream'),(1969,'El Apolo 11|llega a la Luna'),(1971,'Se funda Greenpeace'),(1973,'Abre la Ópera|de Sídney'),(1975,'Se funda Microsoft'),(1977,'Se lanza la Voyager 1'),(1981,'Primer vuelo del|transbordador espacial'),(1986,'Accidente de Chernóbil'),(1989,'Cae el Muro de Berlín'),(1990,'Sale de prisión|Nelson Mandela'),(1991,'Se disuelve la URSS'),(1992,'JJ. OO. de Barcelona'),(1994,'Se inaugura|el eurotúnel'),(1996,'Nace la oveja Dolly'),(1998,'Se funda Google'),(2001,'Nace Wikipedia'),(2002,'Circulan los primeros|billetes de euro'),(2004,'Se funda Facebook'),(2005,'Se funda YouTube'),(2006,'Plutón pasa a ser|un planeta enano'),(2007,'Se presenta|el primer iPhone'),(2008,'Juegos Olímpicos|de Pekín'),(2010,'Se lanza Instagram'),(2012,'Curiosity aterriza|en Marte'),(2015,'Acuerdo de París|sobre el clima')]
def emblem(d,x,y,kind,c):
    if kind=='hat':
        d.rounded_rectangle((x-42,y-43,x+42,y+13),32,c)
        box(d,c,(x-60,y+9,x+60,y+20),6)
        d.rectangle((x-42,y-8,x+42,y+1),INK)
        d.line((x-34,y+33,x+34,y+33),c,6)
    elif kind=='tower':
        for s in [-1,1]:
            pts=[(x+s*int(5+37*(i/25)**2),y-58+4*i) for i in range(26)]
            d.line(pts,c,10)
        for h,w in [(20,33),(-13,21)]:d.line((x-w,y+h,x+w,y+h),c,9)
        d.arc((x-28,y+19,x+28,y+76),180,360,c,6)
    elif kind=='mill':
        d.polygon([(x-26,y+43),(x-11,y-20),(x+11,y-20),(x+26,y+43)],c)
        for i in range(4):
            a=math.pi*(.25+i/2)
            d.line((pt(x,y-12,9,a),pt(x,y-12,62,a)),c,12)
        circ(d,x,y-12,10,c,INK,4)
        d.rectangle((x-7,y+24,x+7,y+43),INK)
    elif kind=='cards':
        box(d,c,(x-35,y-47,x+35,y+47),10)
        for i in [-1,1]:circ(d,x-22*i,y-31*i,6,INK)
        diamond(d,x,y,22,INK)
    else:
        text(d,x,y,kind,74,c,1)
def history(day,rng,idx):
    first=idx%3!=2
    if idx==0:
        q=[(9,'Se funda|Nintendo','SEP','cards'),(4,'Nace Charlie|Chaplin','ABR','hat'),(3,'Se inaugura|la Torre Eiffel','MAR','tower'),(10,'Abre el|Moulin Rouge','OCT','mill')]
    else:
        start=(idx*31)%(len(EVENTS)-6)
        q=[(year,name,str(year),'ABCD'[j]) for j,(year,name) in enumerate(rng.sample(EVENTS[start:start+7],4))]
    answer=(min if first else max)(q)[0]
    sub='Los cuatro hechos son de 1889' if not idx else 'Elige una letra antes de ver las fechas'
    base=bg('quiz',day,'¿QUÉ PASÓ PRIMERO?' if first else '¿QUÉ PASÓ AL FINAL?',sub)
    def grid(reveal):
        im=base.copy();d=ImageDraw.Draw(im)
        for i,(y,label,stamp,icon) in enumerate(q):
            x=301+(i%2)*452;yc=718+(i//2)*418;correct=reveal and y==answer
            col=GOLD if correct else ['#F8B96E','#CFB0FF','#63DCFF','#FF908A'][i]
            box(d,blend(INK,col,.22 if correct else .075),(x-214,yc-192,x+214,yc+192),33,col if correct else blend(INK,col,.48),6 if correct else 3)
            if idx==0:
                circ(d,x-161,yc-141,31,col);text(d,x-161,yc-141,'ABCD'[i],37,INK)
            emblem(d,x,yc-95,icon,col)
            lines=label.split('|')
            for j,line in enumerate(lines):text(d,x,yc+10+j*49+24*(2-len(lines)),line,43,WHITE,1,382)
            if reveal:box(d,col,(x-90,yc+104,x+90,yc+163),28)
            text(d,x,yc+133,stamp if reveal else '•  •  •',35,INK if reveal else col,2)
        return im
    init,sol=grid(False),grid(True);right=next(i for i,row in enumerate(q) if row[0]==answer)
    return base,lambda t,l,p:(sol if p=='answer' else init).copy(),('OPCIÓN '+'ABCD'[right]+'   ·   '+('MARZO DE 1889' if not idx else str(answer)),q[right][1].replace('|',' ')+'.'),13,[]
def setup(day,key):
    n=(day-FIRST).days;rng=random.Random(day.isoformat()+key+'-A2.2')
    if key=='clavalo':mode='lock';result=lock(day,rng,n)
    if key=='ojo':
        mode='tinta' if not n%2 else 'ventana';result=(stroop if mode=='tinta' else windows)(day,rng)
    if key=='quiz':mode='historia';result=history(day,rng,n)
    if key=='ciencia':
        mode='balanza' if not n%2 else 'urna';result=levers(day,rng,n) if mode=='balanza' else probability(day,rng)
    return mode,result
def show(day,key,path,stills=False):
    mode,(base,animate,answer,duration,events)=setup(day,key)
    ac=BRANDS[key][2];intro,outro=speech(key,mode)
    start=math.ceil(len(intro)/SR+.32);stop=start+duration
    end=stop+max(7,math.ceil(len(outro)/SR+1.15))
    labels={'lock':['Tres anillos. Un solo instante.','El del medio gira al revés.','Tienes tres intentos.'],
            'historia':['Hay una trampa…','¿Con qué letra te quedas?'],
            'balanza':['Mismo dibujo, mismo peso.','Las dos primeras están en equilibrio.','Equilibra la última.'],
            'tinta':['Ignora lo que lees.','¿Coinciden palabra y tinta?','¿Cuántas hay?'],
            'ventana':['Memoriza la cuadrícula.','Una luz cambiará de sitio.','¿Qué ventana se encenderá?'],
            'urna':['Te doy una pista.','Al menos una es dorada.','¿Y si las dos son de oro?']}[mode]
    def frame(t):
        phase='intro' if t<start else 'game' if t<stop else 'answer'
        elapsed=t-start;left=stop-t
        im=animate(t-stop if phase=='answer' else elapsed,left,phase);d=ImageDraw.Draw(im)
        y=1425
        if phase=='intro':
            p=fit(t/start)
            text(d,524,y,labels[min(len(labels)-1,int(p*len(labels)))],43,WHITE,0,877)
            for i in range(34):
                h=5+16*(.5+.5*math.sin(1.7*i+t*11))*(.5+.5*math.sin(t*7+.7*i))
                box(d,ac,(229+i*18,1522-h,238+i*18,1522+h),4)
            text(d,524,1622,'PREPÁRATE',29,MUTED)
        if phase=='game':
            if mode=='lock':phrase='¡Pausa cuando coincidan!'
            elif mode=='balanza':phrase='Fíjate en la distancia al eje.'
            elif mode=='tinta':phrase='Cuenta solo las coincidencias.'
            elif mode=='ventana':phrase='¿Qué ventana es nueva?'
            elif mode=='urna':phrase='¿Qué probabilidad hay de que ambas sean doradas?'
            else:phrase='¿A, B, C o D?'
            text(d,525,1420,phrase,43,WHITE,0,865)
            tc=ac if left>3 else '#FF786E'
            box(d,'#333B55',(96,1530,807,1555),12)
            box(d,tc,(96,1530,96+max(17,711*left/duration),1555),11)
            text(d,890,1541,str(math.ceil(left)).zfill(2),77,tc,2)
            text(d,525,1642,'QUEDAN   '+str(math.ceil(left))+'   SEGUNDOS' if left>1 else 'ÚLTIMO SEGUNDO',29,MUTED,2)
        if phase=='answer':
            a=t-stop
            box(d,ac,(91,1375,958,1477),28)
            text(d,525,1424,answer[0],52,INK,0,825)
            text(d,525,1524,answer[1],40,WHITE,0,866)
            text(d,525,1616,'¿Lo lograste?' if a<1.78 else 'Déjalo en los comentarios' if a<4.2 else 'Sígueme para más vídeos',48,ac,0,868)
        return im
    if stills:
        for i,t in enumerate([.85,start+1.62,stop+3.1]):frame(t).resize((324,576),Image.Resampling.LANCZOS).save('/tmp/'+key+str(i)+'.jpg',quality=94)
        return
    print(day,key,mode,start,stop,end,answer,flush=True)
    with tempfile.TemporaryDirectory() as tmp:
        snd=Path(tmp)/'track.raw'
        audio(intro,outro,start,stop,end,list(BRANDS).index(key),[start+e for e in events]).tofile(snd)
        cmd=[FF,'-v','error','-y','-f','rawvideo','-pix_fmt','rgb24','-s','1080x1920','-r',str(FPS),'-i','-','-f','s16le','-ar',str(SR),'-ac','1','-i',str(snd),'-c:v','libx264','-threads','3','-preset','veryfast','-crf','19','-pix_fmt','yuv420p','-g','60','-movflags','+faststart','-c:a','aac','-b:a','160k','-af','loudnorm=I=-16:LRA=9:TP=-1.5,aresample=48000',str(path)]
        with sp.Popen(cmd,stdin=sp.PIPE) as p:
            for n in range(round(end*FPS)):
                p.stdin.write(frame(n/FPS).tobytes())
            p.stdin.close()
            if p.wait():raise RuntimeError('No se pudo codificar '+str(path))
    print(path, path.stat().st_size,flush=True)

if __name__=='__main__':
    day=date.fromisoformat(sys.argv[1]) if len(sys.argv)>1 else datetime.now(ZoneInfo('Europe/Madrid')).date()
    selected=sys.argv[2:] or list(BRANDS)
    for k in selected:show(day,k,Path(k+'.mp4'),bool(os.getenv('STILLS')))
