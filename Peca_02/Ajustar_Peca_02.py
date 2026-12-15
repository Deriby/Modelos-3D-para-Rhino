# -*- coding: utf-8 -*-
"""Peça 02 | construção por contornos, em milímetros.
No Rhino 5 use _RunPythonScript. A vista inferior usa X à direita e Y para baixo.
"""
from __future__ import division
import math
from math import pi, sin, cos, radians, atan2, hypot, sqrt
try:
    import Rhino.Geometry as G
    import rhinoscriptsyntax as rs
    import scriptcontext as sc
    RHINO=True
except ImportError:
    import rhino3dm as G
    RHINO=False

CAMPOS=[
 (u'Diâmetro externo (mm)',90.),(u'Passagem circular (mm)',52.),
 (u'Altura total (mm)',23.),(u'Espessura da borda (mm)',10.),
 (u'Altura das travas (mm)',8.15),(u'Profundidade máxima do canal (mm)',2.45),
 (u'Centro do furo em X (mm)',-.20),(u'Centro do furo em Y (mm)',.80),
 (u'Comprimento do degrau (mm)',10.75),(u'Ajuste da curva externa direita (mm)',0.),
 (u'Ajuste da boca à direita (mm)',0.),(u'Projeção dos ganchos (mm)',1.65),
 (u'Esquerda | centro (°)',183.5),(u'Esquerda | abertura (°)',31.),
 (u'Direita | centro (°)',-25.),(u'Direita | abertura (°)',30.),
 (u'Inferior | centro (°)',78.5),(u'Inferior | abertura (°)',29.),
 (u'Esquerda | recuo externo (mm)',.38),(u'Direita | recuo externo (mm)',.42),
 (u'Inferior | recuo externo (mm)',.37),
 (u'Profundidade dos rebaixos (mm)',3.1),(u'Margem externa dos rebaixos (mm)',3.45),
 (u'Primeiro rebaixo (°)',-1.5),(u'Passo dos sete rebaixos (°)',27.5),
 (u'Abertura dos rebaixos (°)',17.4),(u'Altura da boca até a passagem (mm)',2.85)]
PADRAO=[v for n,v in CAMPOS]
CHAVE='P02_Perfis_2026_01'
NOMES=['00 Corpo','01 Contorno inferior','02 Boca e passagem','03 Travas',
       '04 Secoes do canal','05 Rebaixos','06 Perfil superior','07 Eixos e centros',
       '08 Marcas aproximadas']
CORES=[(66,75,83),(216,53,40),(28,115,165),(25,147,125),(168,87,48),
       (70,109,51),(113,60,137),(95,119,139),(128,93,72)]
# Pontos de controle Bezier no referencial da primeira anotação, com a
# etiqueta para cima. A continuação foi registrada pela quina do degrau.
# Cada grupo contém dois controles e o ponto de chegada.
EXTERNO=[
 (98.,95.), (139.6,55.8),(197.,29.9),(255.,37.),
 (303.4,52.5),(343.2,90.7),(375.,129.),
 (386.0,142.25),(394.8,153.5),(399.,166.),
 (405.5,185.35),(406.,212.9),(406.,238.),
 (406.,268.55),(403.9,294.2),(390.,322.),
 (379.,344.),(358.55,361.35),(339.,376.),
 (310.,397.75),(284.,411.),(243.,411.),
 (200.,411.),(161.,394.),(130.,364.),
 (99.,334.),(82.,297.),(82.,254.),
 (82.,234.),(86.,220.),(93.,202.),
 (103.,176.3),(119.35,154.9),(135.,133.)]
INTERNO=[
 (121.,206.), (137.7,159.9),(183.25,126.5),(233.,125.),
 (291.45,123.24),(348.8,162.25),(367.,218.),
 (370.4,228.4),(373.5,228.8),(373.,242.),
 (371.38,284.83),(354.9,325.6),(327.,358.),
 (305.4,383.09),(269.,385.5),(241.,385.5),
 (169.,385.5),(111.,325.),(111.,255.),
 (111.,236.),(115.3,221.73),(121.,206.)]

def ler_tracado(m):
    D,d,H,esp,h,prof,dx,dy,passo,afora,adentro=m[:11]
    # As escalas da boca e da pista são independentes.
    ext=[((x-241.4)*D/442.8,(y-251.1)*D/442.8) for x,y in EXTERNO]
    boca=[((x-240.42)*d/255.84+dx,(y-255.)*d/255.84+dy) for x,y in INTERNO]
    for pts,i,g in [(ext,9,afora),(boca,9,adentro)]:
        for k in range(i-5,i+6):
            w=.5+.5*cos(pi*(k-i)/6.)
            x,y=pts[k]
            pts[k]=(x+g*w,y)
    x,y=ext[0]
    s=1.-passo/hypot(x,y)
    fim=(x*s,y*s)
    for i,q in [(-2,.72),(-3,.24)]:
        ext[i]=tuple(v+(p-b)*q for v,p,b in zip(ext[i],fim,ext[-1]))
    ext[-1]=fim
    return ext,boca

def pedacos(p):
    return [p[i:i+4] for i in range(0,len(p)-1,3)]

def separar(p,t):
    a,b=[p[0]],[p[-1]]
    while len(p)>1:
        p=[tuple(x+t*(y-x) for x,y in zip(v,w)) for v,w in zip(p,p[1:])]
        a.append(p[0])
        b.append(p[-1])
    return a,b[::-1]

def polar(p):
    return atan2(p[1],p[0])

def localizar(p,t):
    # Interseção com uma semirreta pelo eixo da peça.
    u,v=cos(t),sin(t)
    for i,c in enumerate(pedacos(p)):
        if (t-polar(c[0]))%(2*pi)<=(polar(c[-1])-polar(c[0]))%(2*pi)+1.e-9:
            f=[u*y-v*x for x,y in c]
            a,b=0.,1.
            for j in range(41):
                k=(a+b)*.5
                w=1.-k
                if w*w*w*f[0]+3*w*w*k*f[1]+3*w*k*k*f[2]+k*k*k*f[3]<0.:
                    a=k
                else:
                    b=k
            return i,(a+b)*.5
    raise ValueError(u'Confira o ângulo da trava e o degrau.')

def raio_em(p,t):
    i,x=localizar(p,t)
    return hypot(*separar(pedacos(p)[i],x)[0][-1])

def linha(a,b):
    return 1,[tuple(a[:3])+(1.,),tuple(b[:3])+(1.,)]

def inverter(c):
    return c[0],c[1][::-1]

def contrario(lista):
    return [inverter(c) for c in lista[::-1]]

def transformar(c,func):
    return c[0],[tuple(func(x,y,z))+(w,) for x,y,z,w in c[1]]

def em_z(p,z):
    return 3,[(x,y,z,1.) for x,y in p]

def radial(r,a,z,w=1.):
    return r*cos(a),r*sin(a),z,w

def arco(a,b,r,z,x=0.,y=0.):
    # Arco circular racional elevado ao grau 3 para combinar com o traçado.
    m=(a+b)*.5
    c=cos((b-a)*.5)
    w=(1.+2*c)/3.
    def meio(k):
        return (x+r*(cos(k)+2.*cos(m))/(3.*w),
                y+r*(sin(k)+2.*sin(m))/(3.*w),z,w)
    def fim(k):
        return x+r*cos(k),y+r*sin(k),z,1.
    return [fim(a),meio(a),meio(b),fim(b)]

def juntar(lista):
    v=lista[0][:]
    for a in lista[1:]:
        v.extend(a[1:])
    return v

def amostrar(f):
    # Cúbica interpolante com pontos a 1/3 e 2/3 do trecho.
    a,b,c,d=[f(j/3.) for j in range(4)]
    def meio(u,v,x,y):
        return tuple((-5*i+18*j-9*k+2*l)/6. for i,j,k,l in zip(u,v,x,y))
    return [a,meio(a,b,c,d),meio(d,c,b,a),d]

def construir(m):
    D,d,H,esp,h,prof,dx,dy,degrau,extra,folga,gancho=m[:12]
    fundo,margem,inicio,passo,abert,boca=m[21:]
    R,r=D/2.,d/2.
    base=H-esp
    des=base-h
    encontro=H-8.35
    if not all(abs(x)<1000 for x in m):
        raise ValueError(u'Confira os valores numéricos.')
    if not (R>r+13. and r>13. and 4.<h and des>1.8 and .5<prof and
            .8<boca and h+boca<encontro-.4 and .5<fundo and
            max(4.3,fundo)+prof+1.<esp and .3<gancho<3.5):
        raise ValueError(u'Confira o espaço entre o canal, a boca, as travas e os rebaixos.')
    if not (7.<abert<passo-2. and passo*6.+abert<340. and 2.<margem<6. and
            4.<degrau<R-r-1. and -1.8<extra<1.8 and -1.5<folga<1.5 and hypot(dx,dy)<1.6):
        raise ValueError(u'Confira os perfis do anel, o centro da passagem ou os ângulos dos rebaixos.')
    ext,ab=ler_tracado(m)
    malhas,planos,guias=[],[],[]
    def ref(k,n,*curvas):
        guias.extend(('%02d'%k,n,c) for c in curvas)
    def pele(filas,v=3,u=3):
        malhas.append((u,v,[list(t) for t in zip(*filas)]))
    def tampa(z,voltas,invertida=False,ang=None):
        planos.append((z,voltas,invertida,ang))
    def curva_r(raios,t):
        return 3,[radial(q,t,z) for q,z in raios]
    def pol(t):
        return (t+pi)%(2.*pi)-pi
    # A largura deve ser suficiente ao longo de todo o anel.
    for t in range(-180,180,3):
        if raio_em(ext,radians(t))-raio_em(ab,radians(t))<1.3:
            raise ValueError(u'O contorno da boca está muito perto da borda do anel.')
    # Face da etiqueta. Uma única linha fecha o degrau entre as duas
    # extremidades do desenho. A borda chega diretamente à parede nessa faixa.
    borda=R-.38
    e0=polar(ext[0])
    deg=linha(ext[-1]+(h,),ext[0]+(h,))
    ref(1,u'Degrau',deg)
    ref(1,u'Patamar da etiqueta',em_z(ext[:7],h))
    ref(1,u'Curva pela trava direita',em_z(ext[6:19],h))
    ref(1,u'Contorno inferior e esquerdo',em_z(ext[18:],h))
    ref(2,u'Boca traçada na face das travas',em_z(ab,h))
    # Perfil da pista em dez controles. A profundidade e a largura mudam
    # da saída do patamar ao batente. A borda externa mantém a cota base.
    baixo=[]
    alto=[]
    linha_ext=[]
    secoes=[]
    # Índices nas estações do desenho. Mais profundidade perto do batente.
    niveis=[0.,0.,.16,.37,.58,.71,.82,.9,.94,.965,.99,1.]
    def secao(p,q,k):
        # p é o contorno traçado, q é a borda torneada.
        A=[(0.,0.),(.11,.14),(.23,.27),(.35,.4),(.46,.51),
           (.57,.62),(.68,.73),(.79,.84),(.90,.93),(1.,1.)]
        B=[(0.,0.),(.003,.39),(.02,.76),(.12,1.+prof/des*.35),
           (.20,1.+prof/des*.75),(.35,1.+prof/des),(.54,1.+prof/des),
           (.75,1.+prof/des),(.925,1.),(1.,1.)]
        mult=min(1.,k*1.9)
        out=[]
        for i,((s0,z0),(s1,z1)) in enumerate(zip(A,B)):
            s=s0+(s1-s0)*mult
            v=z0+(min(z1,1.)-z0)*mult+max(0.,z1-1.)*k
            if i==9:
                out.append(q)
            else:
                out.append((p[0]+s*(q[0]-p[0]),p[1]+s*(q[1]-p[1]),h+des*v,1.+s*(q[3]-1.)))
        return out
    # Quebras nos quadrantes da parede externa para a cotagem ortogonal.
    estacoes=[]
    for i,c in enumerate(pedacos(ext)):
        a=polar(c[0])
        b=a+(polar(c[-1])-a)%(2.*pi)
        q=(1+math.floor(2.*a/pi))*pi/2.
        p0,p1=niveis[i:i+2]
        if a+1.e-7<q<b-1.e-7:
            _,t=localizar(c,q)
            esquerda,direita=separar(c,t)
            meio=p0+(p1-p0)*t
            estacoes.extend([(esquerda,p0,meio,i),(direita,meio,p1,-1)])
        else:
            estacoes.append((c,p0,p1,i))
    for c,p0,p1,i in estacoes:
        a=polar(c[0])
        b=a+(polar(c[-1])-a)%(2.*pi)
        parede=arco(a,b,borda,base)
        sup=arco(a,b,R-.58,H)
        corpo=[parede,arco(a,b,borda,H-.7),arco(a,b,R,H-.62),
               arco(a,b,R,H-.46),arco(a,b,R,H-.2),arco(a,b,R-.22,H),sup]
        # Trecho cilíndrico independente e pequeno lábio arredondado.
        cilindro=arco(a,b,borda,H-.92)
        pele([parede,cilindro],1)
        pele([cilindro]+corpo[1:])
        alto.append((3,sup))
        p=em_z(c,h)
        baixo.append(p)
        cols=[secao(t,q,p0+(p1-p0)*j/3.) for j,(t,q) in enumerate(zip(c,parede))]
        malhas.append((3,3,cols))
        linha_ext.append(parede)
        secoes.append((3,cols[0]))
        if i in (0,1,2,3,4,6,8,10):
            ref(4,u'Seção %02d'%(i+1),(3,cols[0]))
    # A parede do batente inclui a seção inteira do canal.
    fim=(3,cols[-1])
    tampa(0.,[[deg,secoes[0],inverter(fim)]],False,e0)
    ref(4,u'Pista no batente',fim)
    ref(4,u'Encontro da pista com a parede',(3,juntar(linha_ext)))
    ref(7,u'Eixo do degrau',linha((0.,0.,h),ext[0]+(h,)))
    ref(1,u'Borda externa',(3,juntar([arco(i*pi/2.,(i+1)*pi/2.,R,H-.46) for i in range(4)])))
    for i in range(4):
        ref(2,u'Passagem circular',(3,arco(i*pi/2.,(i+1)*pi/2.,r,h+boca,dx,dy)))

    # Abertura inferior recortada pelas direções das nervuras. Cada corte
    # é feito na cúbica original pelo algoritmo de De Casteljau.
    ab_c=pedacos(ab)
    def cortar(a,b):
        i,t=localizar(ab,a)
        j,u=localizar(ab,b)
        partes=[]
        if i==j and t<u:
            partes.append(separar(separar(ab_c[i],u)[0],t/u)[1])
        else:
            if t<1.-1.e-7:
                partes.append(separar(ab_c[i],t)[1])
            k=(i+1)%len(ab_c)
            while k!=j:
                partes.append(ab_c[k])
                k=(k+1)%len(ab_c)
            if u>1.e-7:
                partes.append(separar(ab_c[j],u)[0])
        return partes
    aberturas=[]
    recortes=[]
    def avancar(a,b):
        return a+(b-a)%(2.*pi)
    rt=R-9.45
    ri=r+3.2
    rb=R-margem
    za=H-3.55
    if not (rt>ri+2.5 and rb-rt>2.1):
        raise ValueError(u'Confira as margens junto aos rebaixos.')
    # Entrada da face superior, com perfil arredondado em direção ao furo.
    lombo=[(rt,H),(rt-2.65,H),(ri+1.25,H-2.02),(ri,za)]
    ang=radians(abert)
    ini=radians(inicio)-ang/2.
    for k in range(7):
        x=ini+k*radians(passo)
        y=x+ang
        prox=ini+(k+1)*radians(passo) if k<6 else ini+2*pi
        canto=min(1.65/rb,ang*.18)
        for cheio,quebras in [(False,[x,x+canto,y-canto,y]),(True,[y,prox])]:
            partes=[]
            for a,b in zip(quebras,quebras[1:]):
                n=int(math.ceil((b-a)/radians(48)))
                for j in range(n):
                    partes.extend(cortar(a+(b-a)*j/n,a+(b-a)*(j+1)/n))
            setores=[(polar(c[0]),avancar(polar(c[0]),polar(c[-1]))) for c in partes]
            def anel(q,z,ex=0.,ey=0.):
                return juntar([arco(a,b,q,z,ex,ey) for a,b in setores])
            entrada=em_z(juntar(partes),h)
            aberturas.append(entrada)
            ab0=entrada[1]
            f0=anel(r,h+boca,dx,dy)
            f1=anel(r,encontro,dx,dy)
            def altura(cur,z):
                return [(a,b,z,w) for a,b,_,w in cur]
            pele([f0,altura(f0,h+.58*boca),altura(ab0,h+.32*boca),ab0])
            pele([f1,f0],1)
            pe=anel(ri,za)
            joelho=[pe,anel(ri-1.30,za-1.59,.35*dx,.35*dy),
                    anel(r,encontro+1.95,dx,dy),f1]
            pele(joelho)
            if cheio:
                guia=[anel(v,z) for v,z in lombo]
                pele(guia)
                recortes.append((3,guia[0]))
                if k==6:
                    ref(6,u'Curva de entrada superior',(3,[s[0] for s in guia]),
                        (3,[s[0] for s in joelho]),linha(f1[0],f0[0]),
                        (3,[f0[0],altura(f0,h+.58*boca)[0],altura(ab0,h+.32*boca)[0],ab0[0]]))
                continue
            nome=u'Rebaixo %d'%(k+1)
            cav=[]
            # O rebaixo tem dois cantos externos arredondados e uma
            # parede curta, levemente inclinada em direção ao piso.
            for a,b in setores:
                c=arco(a,b,rb,H)
                if abs(pol(a-x))<1.e-6:
                    c=[radial(rb-1.65,x,H),radial(rb-.70,x,H),
                       radial(rb,x+canto*.45,H),c[-1]]
                if abs(pol(b-y))<1.e-6:
                    c=[c[0],radial(rb,y-canto*.45,H),radial(rb-.70,y,H),
                       radial(rb-1.65,y,H)]
                cav.append(c)
            crista=juntar(cav)
            def reduzir(cur,q,z):
                return [(a*q,b*q,z,w) for a,b,_,w in cur]
            piso=reduzir(crista,1.-.42/rb,H-fundo)
            pele([crista,piso],1)
            fundo_c=[piso,reduzir(piso,.915,H-fundo+.1),
                     anel(ri+.32*(rb-ri),H-fundo+.48),pe]
            pele(fundo_c)
            limites=[]
            for i,ang0 in [(0,x),(-1,y)]:
                teto=curva_r(lombo,ang0)
                lateral=linha(teto[1][0],crista[i])
                parede=linha(crista[i],piso[i])
                solo=(3,[s[i] for s in fundo_c])
                tampa(0.,[[inverter(solo),inverter(parede),inverter(lateral),teto]],i==0,ang0)
                limites.append(lateral)
                ref(5,nome,teto,solo,parede,lateral)
            recortes.extend([limites[0],(3,crista),inverter(limites[-1])])
            ref(5,nome,(3,crista),(3,pe),(3,piso))
    tampa(H,[alto,contrario(recortes)])
    # As três bases acompanham o traçado local da pista. O lado direito
    # inclina-se para dentro conforme o anel se estreita. A largura de cada
    # base resulta da distância até a boca e do recuo escolhido.
    vazios=[]
    eixos=[]
    for k,nome in enumerate([u'Trava esquerda',u'Trava direita',u'Trava inferior']):
        a,larg=map(radians,m[12+2*k:14+2*k])
        recuo=m[18+k]
        if not (radians(14)<larg<radians(45) and .12<recuo<1.6):
            raise ValueError(u'Confira a abertura e o recuo das travas.')
        if any(abs(pol(a-t))<.5*(larg+v)+.05 for t,v in eixos) or abs(pol(a-e0))<larg*.5+.03:
            raise ValueError(u'Confira as posições das travas e do degrau.')
        eixos.append((a,larg))
        def pares(t):
            externo=raio_em(ext,t)-recuo
            interno=max(raio_em(ab,t)+.36,externo-6.15)
            if externo-interno<2.35:
                raise ValueError(u'Falta espaço para a base da trava. Confira o furo e o contorno.')
            return interno,externo
        cache={}
        def linha_de(z,frac,mais,faixa):
            def ponto(t):
                ang=a+larg*faixa*(t-.5)
                if ang not in cache:
                    cache[ang]=pares(ang)
                u,v=cache[ang]
                return radial(u+(v-u)*frac+mais,ang,z*h)
            return amostrar(ponto)
        # (altura relativa, largura relativa, avanço radial, abertura relativa)
        interior=[[(0.,.39,0.,.78),(0.,.14,0.,.82),(.16,0.,0.,.86),(.39,0.,0.,.91)],
                  [(.39,0.,0.,.91),(.735,0.,0.,.968)],[(.735,0.,0.,.968),(1.,0.,0.,1.)]]
        exterior=[[(0.,.68,0.,.78),(0.,.88,.12*gancho,.82),(.22,1.,.64*gancho,.86),(.39,1.,gancho,.91)],
                  [(.39,1.,gancho,.91),(.735,1.,0.,.968)],[(.735,1.,0.,.968),(1.,1.,0.,1.)]]
        for j,(mu,nu) in enumerate(zip(interior,exterior)):
            A=[linha_de(*p) for p in mu]
            B=[linha_de(*p) for p in nu]
            # Confere o afastamento da raiz entre os pontos interpolados.
            if j==2:
                for k0 in range(13):
                    i0=separar(A[-1],k0/12.)[0][-1]
                    e1=separar(B[-1],k0/12.)[0][-1]
                    if (hypot(*i0[:2])<raio_em(ab,polar(i0))+.03 or
                            hypot(*e1[:2])>raio_em(ext,polar(e1))-.03):
                        raise ValueError(u'A base da trava ultrapassa o contorno. Confira seus ângulos e o recuo.')
            v=len(A)-1
            pele(A[::-1],v)
            pele(B,v)
            for idx in [0,-1]:
                pars=[[s[idx] for s in L] for L in (A,B)]
                malhas.append((1,v,pars if idx==0 else pars[::-1]))
                ref(3,nome,(v,pars[0]),(v,pars[1]))
            if j==0:
                pele([A[0],B[0]],1)
                ref(3,nome,(3,A[0]),(3,B[0]),(3,B[-1]))
        raiz=[(3,B[-1]),linha(B[-1][-1],A[-1][-1]),(3,A[-1][::-1]),linha(A[-1][0],B[-1][0])]
        vazios.append(contrario(raiz))
        ref(3,nome,*raiz)
        ref(7,nome,linha((0.,0.,h),radial(R,a,h)))
    tampa(h,[baixo+[deg],contrario(aberturas)]+vazios,True)
    ref(7,u'Centro do furo',linha((dx,dy,0.),(dx,dy,H)))
    ref(7,u'Eixos da peça',linha((-R-2,0.,0.),(R+2,0.,0.)),linha((0.,-R-2,0.),(0.,R+2,0.)))
    ref(7,u'Eixo da borda',linha((0.,0.,0.),(0.,0.,H)))
    return malhas,planos,guias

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

def marcas(m):
    # Curvas de referência no plano superior. A leitura do código é aproximada.
    z=m[2]
    raio=m[0]/2-5.55
    escala=min(1.,raio/39.55)
    curvas=[]
    def circulo(x,y,z,r):
        return 3,juntar([arco(j*pi/2.,(j+1)*pi/2.,r,z,x,y) for j in range(4)])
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
        ')':[(.8,5),(2,3.5),(2,1.5),(.8,0)],
        'A':[(0,0),(1.5,5),(3,0)],'-':[(0,2.5),(3,2.5)],
        'N':[(0,0),(0,5),(3,0),(3,5)],'>':[(0,4),(3,2.5),(0,1)],
        'R':[(0,0),(0,5),(2.2,5),(3,4),(3,3.4),(2,2.6),(0,2.6)],
        '<':[(3,4),(0,2.5),(3,1)]}
    def add(nome,c):
        curvas.append(('08',nome,c))
    def letra(ch,x,y,a,tam):
        tracos=[formas[ch]]
        if ch=='A':
            tracos.append([(.5,1.7),(2.5,1.7)])
        if ch=='R':
            tracos.append([(1.3,2.6),(3.,0.)])
        for traco in tracos:
            pts=[]
            for u,v in traco:
                U,V=(u-1.5)*tam*escala,(v-2.5)*tam*escala
                pts.append((x+U*sin(a)+V*cos(a),y-U*cos(a)+V*sin(a),z,1.))
            add(u'Inscrição estimada',(1,pts))
    rot=radians(m[23]-81.25)
    for texto,inicio,passo in [('5A-2911111(P02Z)',-31.7,3.20),('>NR<',-87.5,3.28),('11',4.8,3.)]:
        for i,ch in enumerate(texto):
            a=radians(inicio-i*passo)+rot
            r=raio+(1.3*escala if inicio<0 else 0.)
            letra(ch,r*cos(a),r*sin(a),a,.66)
    for i in range(3):
        a=radians(50.85-15.55*i)+rot
        x,y=raio*cos(a),raio*sin(a)
        for r in (2.33,4.10):
            add(u'Calendário',circulo(x,y,z,r*escala))
        for k in range(12):
            t=pi*k/6+a
            dx,dy=cos(t)*escala,sin(t)*escala
            add(u'Calendário',linha((x+2.32*dx,y+2.32*dy,z),(x+4.10*dx,y+4.10*dy,z)))
        for j,ch in enumerate(str(21+i)):
            dist=(j-.5)*1.68*escala
            letra(ch,x+dist*sin(a),y-dist*cos(a),a,.48)
    a=radians(-19.1)+rot
    for r in (1.85,1.45):
        add(u'Símbolo',circulo(raio*cos(a),raio*sin(a),z,r*escala))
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
        rs.MessageBox(u'Abra um arquivo em milímetros e execute de novo.',0,'Peca 02')
        return
    valores=PADRAO[:]
    for obj in rs.SelectedObjects() or []:
        dado=rs.GetUserText(obj,CHAVE)
        if dado:
            salvos=[float(v) for v in dado.split('|')]
            if len(salvos)==len(CAMPOS):
                valores=salvos
                break
    while True:
        campos=rs.PropertyListBox([k for k,v in CAMPOS],['%g'%v for v in valores],
                      u'Altere as medidas em mm e os ângulos em graus.',u'Peça 02 | Contornos')
        if not campos:
            return
        try:
            valores=[float(v.strip().replace(',','.')) for v in campos]
            corpo,guias=gerar_no_rhino(valores)
            break
        except ValueError as erro:
            rs.MessageBox(u'%s'%erro,0,'Peca 02')
    ponto=rs.GetPoint(u'Centro da nova peça no plano das pontas das travas')
    if ponto is None:
        return
    i=1
    while any(rs.IsLayer('P02C_%02d - '%i+n) for n in NOMES):
        i+=1
    camadas=['P02C_%02d - '%i+n for n in NOMES]
    trans=G.Transform.Translation(ponto.X,ponto.Y,ponto.Z)
    rs.EnableRedraw(False)
    try:
        for n,cor in zip(camadas,CORES):
            rs.AddLayer(n,cor)
        corpo.Transform(trans)
        obj=sc.doc.Objects.AddBrep(corpo)
        rs.ObjectLayer(obj,camadas[0])
        rs.ObjectName(obj,'Peca 02 - D%g d%g H%g mm'%tuple(valores[:3]))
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
    print('Peca 02 criada em novas camadas. Use Zoom Selected para enquadrar.')

if __name__=='__main__' and RHINO:
    executar()
