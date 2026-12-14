# -*- coding: utf-8 -*-
"""Peça 01. Execute com _RunPythonScript no Rhino 5, em mm.
O gerador também pode ser importado por Python 3 com rhino3dm.
Cada curva é definida pelo grau e por pontos (x,y,z,peso).
"""
from __future__ import division
import math
from math import pi, sin, cos, sqrt, atan2, radians
try:
    import Rhino.Geometry as G
    import rhinoscriptsyntax as rs
    import scriptcontext as sc
    RHINO = True
except ImportError:
    import rhino3dm as G
    RHINO = False

CAMPOS = [
    (u'Comprimento total em X',116.), (u'Largura total em Y',104.),
    (u'Altura total em Z',33.), (u'Espessura da flange',7.),
    (u'Altura do anel sob a flange',10.), (u'Diâmetro da passagem',52.),
    (u'Diâmetro externo do anel',65.), (u'Diâmetro da boca superior',79.5),
    (u'Posição X dos pinos',51.5), (u'Distância entre eixos dos pinos',37.5),
    (u'Diâmetro da base do pino',15.), (u'Diâmetro do furo do pino',6.),
    (u'Profundidade do furo cego',14.), (u'Altura do batente da rampa',5.8),
    (u'Ângulo do batente a partir de +X (graus)',110.),
    (u'Arco da rampa (graus)',65.)]
PADRAO = [v for k,v in CAMPOS]

def linha(a,b):
    return 1,[tuple(a)+(1.,),tuple(b)+(1.,)]

def inverter(c):
    return c[0],list(reversed(c[1]))

def ao_contrario(cs):
    return [inverter(c) for c in reversed(cs)]

def transformar(c,func):
    return c[0],[tuple(func(x,y,z))+(w,) for x,y,z,w in c[1]]

def arco(x,y,z,rx,ry,a,b):
    n = max(1,int(math.ceil(abs(b-a)/(pi/2)-1e-8)))
    ang = (b-a)/(2*n)
    pts=[]
    for i in range(2*n+1):
        t=a+ang*i
        w=cos(ang) if i%2 else 1.
        pts.append((x+rx*cos(t)/w,y+ry*sin(t)/w,z,w))
    if abs(b-a-2*pi)<1.e-10:
        pts[-1]=pts[0]
    return 2,pts

def circulo(x,y,z,r):
    return arco(x,y,z,r,r,0,2*pi)

def perfil(raio,z,r,a,b):
    return [(u,v,w) for u,v,_,w in arco(raio,z,0,r,r,a,b)[1]]

def segmento(a,b):
    return [a+(1.,),b+(1.,)]

def secao(pr,x=0.,y=0.,ang=0.):
    return len(pr)-1,[(x+r*cos(ang),y+r*sin(ang),z,w) for r,z,w in pr]

def contorno(L,W,z):
    # Elipse medida até a tangência com o arredondamento côncavo.
    A=W/2+1.25
    B=W/2
    ponta=L-A
    ry=27.35
    rc=7.5
    re=8.8
    rt=70.
    lo,hi=0.,pi/2
    for i in range(55):
        a=(lo+hi)/2
        n=atan2(A*sin(a),B*cos(a))
        if B*sin(a)+rc*sin(n)<ry+rc:
            lo=a
        else:
            hi=a
    cx=A*cos(a)+rc*cos(n)
    cy=ry-re
    ex=ponta-rt+sqrt((rt-re)**2-cy**2)
    if ex<=cx:
        raise ValueError(u'Comprimento insuficiente para a largura escolhida.')
    t=atan2(cy,ex-ponta+rt)
    metade=[arco(ponta-rt,0,z,rt,rt,0,t),
            arco(ex,cy,z,re,re,t,pi/2),
            linha((ex,ry,z),(cx,ry,z)),
            arco(cx,ry+rc,z,rc,rc,-pi/2,n-pi),
            arco(0,0,z,A,B,a,pi/2),
            arco(0,0,z,A,B,pi/2,pi)]
    return metade+ao_contrario([transformar(c,lambda x,y,z:(x,-y,z)) for c in metade])

def construir(medidas):
    L,W,H,esp,B,di,de,db,X,passo,dp,df,prof,subida,ang,arco_r=medidas
    Z=B+esp
    ri,re,rb=di/2,de/2,db/2
    rp,rf=dp/2,df/2
    a,b=radians(ang),radians(ang+arco_r)
    R=W/2-1.5
    F=re+5.
    zf=min(4.,re-ri-1.3)
    h=B-subida
    if not all(0<v<1000 for v in medidas[:14]) or not (5<=arco_r<=90 and 40<ang and ang+arco_r<315):
        raise ValueError(u'Conferir valores positivos e posição da rampa (arco de 5 a 90 graus).')
    if not (zf>=2. and re+7<rb+2 and rb<W/2-1. and F+3<R):
        raise ValueError(u'Conferir diâmetros do anel, da passagem e da boca.')
    if not (h>zf-1. and B>6 and Z>13. and H-Z>8 and H-prof>B+0.5):
        raise ValueError(u'Conferir alturas da flange, do anel, do batente e profundidade dos furos.')
    if not (rp>rf+2.6 and passo>dp and math.hypot(X,passo/2)>rb+rp):
        raise ValueError(u'Os pinos invadem a boca ou a parede do furo ficou fina demais.')
    exterior=contorno(L,W,Z)
    inferior=contorno(L,W,B)
    # O arredondamento convexo da aba delimita os pinos.
    ex=exterior[2][1][0][0]
    if math.hypot(X-ex,passo/2-(27.35-8.8))+rp>=8.8:
        # Verificação mais geral quando o pino sai do centro do arco da aba.
        for i in range(120):
            xx=X+rp*cos(2*pi*i/120)
            yy=passo/2+rp*sin(2*pi*i/120)
            if yy>27.33 or (xx>ex and yy>18.55 and math.hypot(xx-ex,yy-18.55)>8.78) or math.hypot(xx-(L-W/2-1.25-70),yy)>69.98:
                raise ValueError(u'Os pinos ultrapassam a aba. Reduza X, o diâmetro ou a distância entre eixos.')
    retalhos=[]
    planos=[]
    guias=[]
    def guia(camada,nome,cs):
        guias.extend((camada,nome,c) for c in cs)
    def plano(z,loops,baixo=False):
        planos.append((z,loops,baixo,None))
    def revolver(pr,x=0.,y=0.,inicio=0.,fim=2*pi):
        circ=arco(0,0,0,1,1,inicio,fim)[1]
        retalhos.append((2,len(pr)-1,[[(x+r*u,y+r*v,z,w*p) for r,z,p in pr] for u,v,_,w in circ]))
    for ca,cb in zip(inferior,exterior):
        retalhos.append((ca[0],1,[list(par) for par in zip(ca[1],cb[1])]))
    guia('01',u'Perímetro superior',exterior)
    guia('01',u'Perímetro inferior',inferior)
    furos=[[inverter(circulo(0,0,Z,rb))]]
    # Seção contínua da boca, do canal interno e do pequeno ressalto inferior.
    garganta=re-2.65
    r1=rb-garganta
    r2=min(garganta-ri-.9,3.25)
    alt=min(r1,Z-3.1-r2-.6)
    if r2<.6 or alt<3.0 or r1<4. or garganta<ri+1.:
        raise ValueError(u'Verifique as folgas dos arredondamentos internos.')
    boca=[(x,Z+(z-r1)*alt/r1,p) for x,z,p in perfil(rb,0,r1,pi/2,pi)]
    perfil_copo=[boca,
                 segmento((garganta,Z-alt),(garganta,3.1+r2)),
                 perfil(garganta-r2,3.1+r2,r2,0,-pi/2),
                 segmento((garganta-r2,3.1),(ri,3.1)),
                 segmento((ri,3.1),(ri,.85)),
                 segmento((ri,.85),(ri+.55,.85)),
                 segmento((ri+.55,.85),(ri+.55,0.))]
    for pr in perfil_copo:
        revolver(pr)
    guia('02',u'Boca e passagem • perfil XZ',[secao(pr) for pr in perfil_copo])
    guia('01',u'Boca e passagem',[circulo(0,0,Z,rb),circulo(0,0,3.1,ri)])
    # O pequeno raio do lábio termina no início do assento variável.
    labio=perfil(re-zf,zf,zf,-pi/2,0)
    rodape=[arco(0,0,0,re-zf,re-zf,u,v) for u,v in [(a,b),(b,a+2*pi)]]
    plano(0.,[rodape,[inverter(circulo(0,0,0,ri+.55))]],True)
    for ini,fim in [(a,b),(b,a+2*pi)]:
        revolver(labio,0,0,ini,fim)
    guia('02',u'Lábio inferior',[
         linha((ri+.55,0,0),(re-zf,0,0)),secao(labio)])
    base=[(re,zf,1.),(re,zf+.8*(B-zf),1.),(re+.1*(F-re),B,1.),(F,B,1.)]
    revolver(base,0,0,b,a+2*pi)
    guia('02',u'Concordância do anel',[secao(base)])
    dif=min(1.2,subida*.35)
    alto=[(re,zf,1.),(re,(zf+h+dif)/2.,1.),(F-2.,h+dif+2.*dif/(R-F),1.),(F,h+dif,1.)]
    if alto[1][1]<=zf:
        raise ValueError(u'Reduza a altura da rampa ou aumente a altura do anel.')
    rampa=segmento((F,h+dif),(R,h))
    piso=segmento((F,B),(R,B))
    borda=segmento((R,h),(R,B))
    nulo=segmento((R,B),(R,B))
    # Loft racional. As seções inicial e final são exatas, com queda angular.
    anel=arco(0,0,0,1,1,a,b)[1]
    for pr1,pr2 in [(alto,base),(rampa,piso),(borda,nulo)]:
        rede=[]
        for i,(u,v,_,w) in enumerate(anel):
            s=i/2.
            rede.append([(u*((1-s)*r+s*q[0]),v*((1-s)*r+s*q[0]),(1-s)*z+s*q[1],w) for (r,z,_),q in zip(pr1,pr2)])
        retalhos.append((2,len(pr1)-1,rede))
    def radial(r1,r2,t):
        return secao(segmento((r1,B),(r2,B)),ang=t)
    recorte=[radial(F,R,a),arco(0,0,B,R,R,a,b),radial(R,F,b),arco(0,0,B,F,F,b,a+2*pi)]
    plano(B,[inferior,ao_contrario(recorte)],True)
    limite=[secao(pr,ang=a) for pr in [alto,rampa,borda]]+[radial(R,F,a),inverter(secao(base,ang=a))]
    planos.append((0.,[limite],False,a))
    guia('03',u'Batente',limite)
    guia('03',u'Fim da rampa',[secao(pr,ang=b) for pr in [base,piso]])
    guia('03',u'Projeção da rampa',[recorte[1],arco(0,0,B,F,F,a,b)])
    # Pinos com pé cilíndrico, conicidade, arredondamento e furo cego.
    for y in [-passo/2,passo/2]:
        furos.append([inverter(circulo(X,y,Z,rp))])
        rc=min(2.,rp-rf-1.9)
        cr=rp-1.5-rc
        rz=H-rc
        dz=Z+3.3
        dist=math.hypot(rp-cr,rz-dz)
        theta=math.acos(rc/dist)-atan2(rz-dz,rp-cr)
        topo=perfil(cr,rz,rc,theta,pi/2)
        filete=.35
        pino=[segmento((rp,Z),(rp,dz)),
              segmento((rp,dz),topo[0][:2]),topo,
              segmento((cr,H),(rf+filete,H)),
              perfil(rf+filete,H-filete,filete,pi/2,pi),
              segmento((rf,H-filete),(rf,H-prof))]
        for pr in pino:
            revolver(pr,X,y)
        plano(H-prof,[[circulo(X,y,H-prof,rf)]])
        guia('04',u'Pino e furo cego',[secao(pr,X,y) for pr in pino])
        guia('04',u'Base e furo',[circulo(X,y,Z,rp),circulo(X,y,H-prof,rf)])
        guia('05',u'Eixo do pino',[linha((X,y,B),(X,y,H))])
    plano(Z,[exterior]+furos)
    guia('05',u'Eixos de referência',[linha((0,0,0),(0,0,H)),
         linha((-W/2-1.25,0,B),(L-W/2-1.25,0,B)),linha((0,-W/2,B),(0,W/2,B))])
    return retalhos,planos,guias

def nos(knots,grau,n):
    for i in range(n+grau-1):
        knots[i]=float(i//grau)

def curva(c,dim=3):
    grau,pts=c
    rat=any(abs(p[3]-1.)>1.e-12 for p in pts)
    crv=G.NurbsCurve(dim,rat,grau+1,len(pts))
    nos(crv.Knots,grau,len(pts))
    for i,(x,y,z,w) in enumerate(pts):
        if RHINO:
            crv.Points[i]=G.ControlPoint(x,y,z,w)
        elif rat:
            crv.Points.SetPoint(i,G.Point3d(x,y,z),w)
        else:
            crv.Points.SetPoint(i,G.Point3d(x,y,z))
    return crv

def superficie(ret):
    u,v,rede=ret
    m,n=len(rede),len(rede[0])
    rat=any(abs(p[3]-1.)>1.e-12 for fila in rede for p in fila)
    s=G.NurbsSurface.Create(3,rat,u+1,v+1,m,n)
    nos(s.KnotsU,u,m)
    nos(s.KnotsV,v,n)
    for i,fila in enumerate(rede):
        for j,(x,y,z,w) in enumerate(fila):
            if RHINO:
                s.Points.SetControlPoint(i,j,G.ControlPoint(x,y,z,w))
            elif rat:
                s.Points.SetPoint(i,j,G.Point3d(x,y,z),w)
            else:
                s.Points.SetPoint(i,j,G.Point3d(x,y,z))
    return s

NOMES = ['00 Corpo','01 Contornos','02 Perfil do anel','03 Rampa',
         '04 Pinos e furos','05 Eixos','06 Marcas aproximadas']
CORES = [(50,63,76),(26,130,157),(173,74,49),(206,129,16),
         (52,131,90),(100,103,163),(132,100,70)]
CHAVE = 'Peca01_mm_graus'

def marcas(m):
    # Traços aproximados em camada opcional, sem remoção de material.
    z=m[3]+m[4]
    raio=(m[1]/2+m[7]/2)*.5
    curvas=[]
    formas={
        '0':[(0,1),(0,4),(1,5),(2,5),(3,4),(3,1),(2,0),(1,0),(0,1)],
        '1':[(0,4),(1.5,5),(1.5,0)],
        '2':[(0,4),(1,5),(2,5),(3,4),(3,3.5),(0,0),(3,0)],
        '3':[(0,5),(3,5),(1.3,2.9),(2.3,2.9),(3,2),(3,1),(2,0),(0,0)],
        '4':[(2.3,0),(2.3,5),(0,1.5),(3,1.5)],
        '5':[(3,5),(0,5),(0,2.9),(2.2,2.9),(3,2),(3,1),(2,0),(0,0)],
        '9':[(.6,0),(3,2.4),(3,4),(2,5),(1,5),(0,4),(0,3),(1,2.3),(3,2.4)],
        'P':[(0,0),(0,5),(2.2,5),(3,4.2),(3,3.2),(2.2,2.5),(0,2.5)],
        'Z':[(0,5),(3,5),(0,0),(3,0)],
        '(':[(2.2,5),(1,3.5),(1,1.5),(2.2,0)],
        ')':[(.8,5),(2,3.5),(2,1.5),(.8,0)]}
    def add(nome,c):
        curvas.append(('06',nome,c))
    def letra(ch,x,y,a,escala):
        pts=[]
        for u,v in formas[ch]:
            U,V=(u-1.5)*escala,(v-2.5)*escala
            pts.append((x+U*sin(a)+V*cos(a),y-U*cos(a)+V*sin(a),z,1.))
        add(u'Inscrição estimada',(1,pts))
    for texto,inicio in [('2911112(P02Z)',radians(107)),('32',radians(193))]:
        for i,ch in enumerate(texto):
            t=inicio-i*3.6/raio
            letra(ch,raio*cos(t),raio*sin(t),t,.93)
    for i in range(4):
        a=radians(259+14.5*i)
        x,y=raio*cos(a),raio*sin(a)
        for r in (2.35,4.3):
            add('Calendario',circulo(x,y,z,r))
        for k in range(12):
            t=pi*k/6
            add('Calendario',linha((x+2.35*cos(t),y+2.35*sin(t),z),(x+4.3*cos(t),y+4.3*sin(t),z)))
        for j,ch in enumerate(str(25-i)):
            letra(ch,x+.88-1.76*j,y,-pi/2,.46)
    return curvas

def gerar_no_rhino(m):
    # Rhino 5 executa este trecho em IronPython 2.7.
    from System import Array
    patches,planos,guias=construir(m)
    partes=[G.Brep.CreateFromSurface(superficie(p)) for p in patches]
    for z,loops,baixo,angulo in planos:
        bordas=[]
        for loop in loops:
            partes_curva=Array[G.Curve]([curva(c) for c in loop])
            blocos=G.Curve.JoinCurves(partes_curva,.001)
            if len(blocos)!=1 or not blocos[0].IsClosed:
                raise ValueError(u'Contorno aberto. Confira as medidas.')
            bordas.append(blocos[0])
        faces=G.Brep.CreatePlanarBreps(Array[G.Curve](bordas))
        if not faces or len(faces)!=1:
            raise ValueError(u'Falha no recorte plano. Confira as medidas.')
        partes.append(faces[0])
    unidos=G.Brep.JoinBreps(Array[G.Brep](partes),.001)
    if not unidos or len(unidos)!=1 or not unidos[0].IsSolid or not unidos[0].IsValid:
        raise ValueError(u'O Rhino não fechou as superfícies. Nenhum objeto adicionado.')
    corpo=unidos[0]
    if corpo.SolidOrientation==G.BrepSolidOrientation.Inward:
        corpo.Flip()
    return corpo,guias+marcas(m)

def executar():
    if rs.UnitSystem()!=2:
        rs.MessageBox(u'Abra um arquivo em milímetros e execute de novo.',0,'Peca 01')
        return
    valores=PADRAO[:]
    for obj in rs.SelectedObjects() or []:
        dado=rs.GetUserText(obj,CHAVE)
        if dado:
            valores=[float(x) for x in dado.split('|')]
            break
    while True:
        campos=rs.PropertyListBox([k for k,v in CAMPOS],['%g'%v for v in valores],
                      u'Altere as medidas em mm e os dois ângulos em graus.',u'Peça 01 | Nova versão')
        if not campos:
            return
        try:
            valores=[float(v.strip().replace(',','.')) for v in campos]
            corpo,guias=gerar_no_rhino(valores)
            break
        except ValueError as erro:
            rs.MessageBox(u'%s'%erro,0,'Peca 01')
    ponto=rs.GetPoint(u'Centro do anel na face inferior da nova peça')
    if ponto is None:
        return
    i=1
    while any(rs.IsLayer('P01_%02d - '%i+n) for n in NOMES):
        i+=1
    camadas=['P01_%02d - '%i+n for n in NOMES]
    trans=G.Transform.Translation(ponto.X,ponto.Y,ponto.Z)
    rs.EnableRedraw(False)
    try:
        for n,cor in zip(camadas,CORES):
            rs.AddLayer(n,cor)
        corpo.Transform(trans)
        obj=sc.doc.Objects.AddBrep(corpo)
        rs.ObjectLayer(obj,camadas[0])
        rs.ObjectName(obj,'Peca 01 - %g x %g x %g mm'%tuple(valores[:3]))
        rs.SetUserText(obj,CHAVE,'|'.join(str(v) for v in valores))
        for k,n,c in guias:
            crv=curva(c)
            crv.Transform(trans)
            guia=sc.doc.Objects.AddCurve(crv)
            rs.ObjectLayer(guia,camadas[int(k)])
            rs.ObjectName(guia,n)
        for n in camadas[1:]:
            rs.LayerVisible(n,False)
        rs.UnselectAllObjects()
        rs.SelectObject(obj)
    finally:
        rs.EnableRedraw(True)
    print('Peca 01 criada em novas camadas. Use Zoom Selected para enquadrar.')

if __name__=='__main__' and RHINO:
    executar()
