# -*- coding: utf-8 -*-
"""Peça 02. Execute com _RunPythonScript no Rhino 5, em mm.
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
    (u'Diâmetro externo',90.), (u'Diâmetro da passagem',52.),
    (u'Altura total, incluindo as travas',23.),
    (u'Altura das travas até a base plana',8.3),
    (u'Diâmetro do anel sob o canal',64.5),
    (u'Espessura da borda externa',10.),
    (u'Profundidade do canal a partir da borda',2.9),
    (u'Saliência radial do gancho da trava',1.65),
    (u'Recuo da trava em relação ao furo',.35),
    (u'Profundidade na parede do rebaixo',2.7),
    (u'Margem do furo até os rebaixos',3.2),
    (u'Margem externa dos rebaixos',3.4),
    (u'Arco da base de cada trava (°)',30.),
    (u'Centro da trava 1 (°)',12.),
    (u'Centro da trava 2 (°)',162.),
    (u'Centro da trava 3 (°)',267.),
    (u'Ângulo do batente do canal (°)',56.5),
    (u'Arco do batente até o canal pleno (°)',110.5),
    (u'Centro do primeiro rebaixo (°)',81.25),
    (u'Passo entre rebaixos (°)',27.5),
    (u'Abertura de cada rebaixo (°)',17.5),
    (u'Arco inicial do patamar largo (°)',45.),
    (u'Arco de retorno junto à trava 2 (°)',20.),
    (u'Avanço do patamar além do anel na trava 2',4.9),
    (u'Recuo do degrau em relação à borda',1.55)]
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

def construir(medidas):
    # Z0 passa pelas pontas das travas. Todos os ângulos usam a vista de topo.
    D,d,H,h,dc,esp,prof,gancho,recuo,fundo,margem_i,margem_e=medidas[:12]
    arco_t,t1,t2,t3,bat,rampa,primeiro,passo,abertura,plataforma,retorno=map(radians,medidas[12:23])
    avanco,recuo_degrau=medidas[23:25]
    R,r,rc=D/2,d/2,dc/2
    base=H-esp
    des=base-h
    teto=base+prof
    ri,ro=r+recuo,rc-.35
    larg=ro-ri
    ra,rb=r+margem_i,R-margem_e
    ts=[t1,t2,t3]
    if not all(0<v<1000 for v in medidas[:12]) or not all(abs(v)<=3600 for v in medidas[12:]):
        raise ValueError(u'Confira as medidas em mm e os ângulos.')
    if not (r>=12 and r+3.5<rc<R-7 and 1.5<des and prof>=.8 and h>=4.5):
        raise ValueError(u'Confira os diâmetros e as alturas. A borda e as travas precisam deixar mais de 1,5 mm para o desnível.')
    if not (r+1.9<ra<rc-.4 and ra+7<rb<R-1.45 and H-max(fundo,3.7)>teto+.8 and H>h+10):
        raise ValueError(u'Confira as margens dos rebaixos e a espessura entre os rebaixos e o canal.')
    if not (.8<=fundo<=5 and .35<=gancho<=3.5 and 3.4<=larg and .05<=recuo and gancho<.9*larg):
        raise ValueError(u'Confira o recuo e o gancho das travas, a passagem e a profundidade dos rebaixos.')
    if not (radians(8)<=arco_t<=radians(60) and radians(4)<=plataforma<=radians(90) and radians(4)<=retorno<=radians(70) and plataforma+retorno+radians(8)<=rampa<=pi):
        raise ValueError(u'Trava de 8° a 60°, patamar de 4° a 90° e retorno de 4° a 70°. Reserve ao menos 8° para a curva entre eles. O arco total vai até 180°.')
    if not (radians(8)<=abertura<passo-radians(1.) and 6*passo+abertura<radians(355)):
        raise ValueError(u'Confira a abertura e o passo dos sete rebaixos.')
    if any((t-s)%(2*pi)<arco_t+.02 for i,t in enumerate(ts) for j,s in enumerate(ts) if i!=j):
        raise ValueError(u'Duas travas se sobrepõem. Confira os ângulos.')
    patches,planos,guias=[],[],[]
    def guia(cam,nome,cs):
        guias.extend((cam,nome,c) for c in cs)
    def faixa(filas,grau=1,ordem=2):
        # Linhas de controle em U, de baixo para cima em V na parede externa.
        patches.append((ordem,grau,[list(f) for f in zip(*filas)]))
    def anel(a,b,rad,z):
        return arco(0,0,z,rad,rad,a,b)[1]
    def extremos(filas,grau,i):
        return grau,[fila[i] for fila in filas]
    def mover(fila,z):
        return [(x,y,z,w) for x,y,_,w in fila]
    def horizontal(fila):
        return 2,fila
    def girar(angulos,pr,grau):
        # Os intervalos são arcos racionais exatos.
        folhas=[]
        for raio,z,peso in pr:
            pts=[]
            for a,b in zip(angulos,angulos[1:]):
                setor=anel(a,b,raio,z)
                if pts:
                    setor=setor[1:]
                pts.extend((x,y,Z,w*peso) for x,y,Z,w in setor)
            folhas.append(pts)
        faixa(folhas,grau)
        return folhas
    def cubica(pares):
        return [(x,z,1.) for x,z in pares]
    def dividir(a,b):
        # Inclui os quadrantes para facilitar a cotagem das vistas ortogonais.
        chaves=[a]+[k*pi/2 for k in range(int(math.floor(a*2/pi))+1,int(math.ceil(b*2/pi)))
                    if a+.004<k*pi/2<b-.004]+[b]
        lista=[a]
        for m,n in zip(chaves,chaves[1:]):
            qtd=max(1,int(math.ceil((n-m)/radians(32))))
            lista.extend(m+(n-m)*i/qtd for i in range(1,qtd+1))
        return lista

    # Parede, concordância do furo e sete rebaixos cegos.
    borda=R-.65
    labio=R-.24
    boca=H-3.5
    cil=H-8.
    curva_boca=cubica([(ra,boca),(ra-.48*(ra-r),boca-1.35),(r,cil+1.45),(r,cil)])
    canto=min(1.55,.09*(rb-ra)+.4)
    rm=rb-canto
    meio=ra+(rm-ra)*.6
    topo=cubica([(rm,H),(rm-1.3,H),(meio+1.35,H),(meio,H),
                 (meio-3.6*(meio-ra)/6.4,H),(ra+.48*(ra-r),boca+1.35),(ra,boca)])
    # Inclinação do piso em relação à parede externa do rebaixo.
    altura_piso=H-fundo
    a0=primeiro-abertura/2
    interno=[]
    externo=[]
    for k in range(7):
        a=a0+k*passo
        b=a+abertura
        fim=a+passo if k<6 else a0+2*pi
        delta=min(.24*abertura,canto/rb)
        for cava,angulos in [(True,[a,a+delta,b-delta,b]),(False,dividir(b,fim))]:
            # As duas faces se ligam por superfícies planas junto à borda e ao furo.
            ext=girar(angulos,segmento((R,base),(R,H-.65)),1)
            externo.append(horizontal(ext[0]))
            giro=girar(angulos,perfil(borda,H-.65,.65,0,pi/2),2)
            interno.append(horizontal(girar(angulos,segmento((r,cil),(r,h)),1)[-1]))
            jun=girar(angulos,curva_boca,3)
            if not cava:
                girar(angulos,segmento((borda,H),(rm,H)),1)
                girar(angulos,topo,3)
                continue
            # Três trechos quadráticos formam a borda arredondada em planta.
            curva_ext=anel(a+delta,b-delta,rb,H)
            for t,sinal in [(a,1),(b,-1)]:
                p=(rm*cos(t),rm*sin(t),H,1.)
                tc=t+sinal*.012*delta
                q=(rb*cos(tc),rb*sin(tc),H,.76)
                if sinal==1:
                    curva_ext=[p,q]+curva_ext
                else:
                    curva_ext.extend([q,p])
            pe=mover(curva_ext,altura_piso)
            faixa([giro[-1],curva_ext])
            faixa([curva_ext,pe])
            apoio=[]
            for t,u in zip(angulos,angulos[1:]):
                pts=anel(t,u,ra+.3*(rm-ra),boca+.42*(altura_piso-boca)+.72)
                apoio.extend(pts[1:] if apoio else pts)
            costela=[(x*.91,y*.91,z+.22,w) for x,y,z,w in pe]
            piso=[pe,costela,apoio,jun[0]]
            faixa(piso,3)
            nome=u'Rebaixo %d'%(k+1)
            guia('02',nome,[horizontal(curva_ext),horizontal(pe),horizontal(jun[0])])
            for i,t in [(0,a),(-1,b)]:
                pared=linha(pe[i][:3],curva_ext[i][:3])
                acima=(3,[(u*cos(t),u*sin(t),v,w) for u,v,w in topo])
                abaixo=extremos(piso,3,i)
                # Contorno anti-horário em (raio, Z). No início a normal é +theta.
                planos.append((0.,[[inverter(abaixo),pared,acima]],i==0,t))
                guia('02',nome,[acima,abaixo,pared])
    guia('01',u'Ø externo',[circulo(0,0,H-.65,R)])
    guia('01',u'Passagem',[circulo(0,0,h,r)])
    guia('01',u'Anel inferior',[circulo(0,0,h,rc)])
    guia('01',u'Limites dos rebaixos',[circulo(0,0,boca,ra),circulo(0,0,H,rb)])
    guia('03',u'Perfil superior no plano XZ',[(3,[(u,0.,v,w) for u,v,w in topo]),
            secao(curva_boca),linha((r,0,cil),(r,0,h)),linha((r,0,h),(rc,0,h)),
            linha((rm,0,H),(borda,0,H)),secao(perfil(borda,H-.65,.65,0,pi/2)),
            linha((R,0,H-.65),(R,0,base)),linha((R,0,base),(labio,0,base))])

    # Seções do canal em coordenadas (raio, altura). A face inferior plana
    # usa a mesma curva de borda que o canal, inclusive no degrau esquerdo.
    def fracao(k):
        return rc+(labio-rc)*k
    cheio=[(rc,h),(rc,h+.38*des),(rc,base-.25*des),
           (fracao(.08),base+.1*prof),(fracao(.16),base+.58*prof),
           (fracao(.29),teto),(fracao(.51),teto),(fracao(.73),teto),
           (fracao(.84),base),(labio,base)]
    limite=labio-.24
    lateral=[(limite,h+f*des) for f in (0.,.18,.32,.48,.64,.75,.85,.95)]
    lateral.extend([(labio-.12,base),(labio,base)])
    def radial(pr,ang):
        return 3,[(u*cos(ang),u*sin(ang),v,1.) for u,v in pr]
    def secao_canal(raio):
        q=(raio-rc)/(limite-rc)
        return [(u+(x-u)*q,v+(z-v)*q) for (u,v),(x,z) in zip(cheio,lateral)]
    def trecho(net,a,b,raios):
        perfis=[secao_canal(valor) for valor in raios]
        for fila,pr in zip(net,zip(*perfis)):
            for j,(rad,z) in enumerate(pr):
                if j>0 or not fila:
                    fila.append(anel(a,b,rad,z)[j])

    # Três estações da vista inferior. A quebra da curva é visível perto
    # do meio do patamar. O contorno anotado termina junto à segunda trava.
    quebra=bat+plataforma
    final=bat+rampa
    direita=final-retorno
    raio_esquerdo=rc+.45
    raio_degrau=R-recuo_degrau
    raio_direito=rc+avanco
    maximo=R-.62
    if not (raio_esquerdo+.5<raio_degrau<limite and rc+.5<raio_direito<maximo-.8):
        raise ValueError(u'Confira o recuo do degrau e o avanço do patamar ao lado da trava 2.')

    # As proporções foram obtidas do traçado no scan. Os controles ficam
    # ligados aos raios da peça quando se alteram os diâmetros.
    def topo_largo(q):
        return raio_degrau+(maximo-raio_degrau)*q
    def lado_direito(q):
        return maximo+(raio_direito-maximo)*q
    largura=min(radians(2.5),plataforma*.15,(direita-quebra)*.12)
    angulos=[bat]
    controles=[]
    def grupo(fim,meios):
        primeiro=angulos[-1]
        angulos.extend(primeiro+(fim-primeiro)*j/len(meios) for j in range(1,len(meios)+1))
        controles.extend(meios)
    grupo(quebra-largura,[topo_largo(q) for q in (.08,.30,.86,.997,1.)])
    grupo(quebra+largura,[maximo-.045])
    grupo(direita,[lado_direito(q) for q in (.149,.326,.501,.650,.766,.868,.951,1.)])

    # O valor no nó comum pondera as tangentes dos dois arcos racionais.
    # Assim a mudança de direção não cria uma quina artificial no canal.
    senos=[sin((b-a)/2) for a,b in zip(angulos,angulos[1:])]
    nos_radiais=[raio_degrau]
    for j in range(1,len(controles)):
        u,v=senos[j-1],senos[j]
        nos_radiais.append((v*controles[j-1]+u*controles[j])/(u+v))
    nos_radiais.append(raio_direito)
    malha=[[] for par in cheio]
    for j,controle in enumerate(controles):
        trecho(malha,angulos[j],angulos[j+1],[nos_radiais[j],controle,nos_radiais[j+1]])
    contorno_scan=horizontal(malha[0][:])
    # A parte encoberta pela trava retorna suavemente ao canal completo.
    meio_retorno=(direita+final)/2
    metade=(raio_direito+rc)/2
    trecho(malha,direita,meio_retorno,[raio_direito,raio_direito,metade])
    trecho(malha,meio_retorno,final,[metade,rc,rc])
    faixa(malha,3)

    # Concordância curta do anel com o canto interno do batente.
    normal=[[] for par in cheio]
    aproxima=bat+2*pi-radians(10.)
    setores=dividir(final,aproxima)
    for a,b in zip(setores,setores[1:]):
        trecho(normal,a,b,[rc,rc,rc])
    trecho(normal,aproxima,bat+2*pi,[rc,rc,raio_esquerdo])
    faixa(normal,3)
    corte=linha(normal[0][-1][:3],malha[0][0][:3])
    colar=[corte,horizontal(malha[0]),horizontal(normal[0])]
    aba=[horizontal(malha[-1]),horizontal(normal[-1])]
    degrau=[corte,extremos(malha,3,0),inverter(extremos(normal,3,-1))]
    planos.append((0.,[degrau],False,bat))
    planos.append((base,[externo,ao_contrario(aba)],True,None))
    guia('03',u'Perfil do canal em XZ',[radial(cheio,0)])
    guia('04',u'Batente',degrau)
    guia('04',u'Fim da transição',[radial(cheio,final)])
    guia('04',u'União do patamar com o anel',[colar[1]])
    guia('04',u'Fundo do canal',[arco(0,0,teto,fracao(.51),fracao(.51),final,aproxima)])
    # Travas. O lado interno arredondado e o ressalto externo se unem pelas
    # extremidades inclinadas. A largura angular diminui em direção à ponta.
    furos=[]
    for k,t in enumerate(ts):
        nome=u'Trava %d'%(k+1)
        def trecho(rad,z):
            ang=arco_t*(.40+.10*z/h)
            return anel(t-ang,t+ang,rad,z)
        def perfil_trava(pts):
            return [trecho(rad,z*h) for rad,z in pts]
        def ponto(p):
            return (p[0]*cos(t),p[0]*sin(t),p[1]*h,1.)
        fora=[[(ro-.35*larg,0.),(ro-.18*larg,0.),(ro+.56*gancho,.24),(ro+gancho,.405)],
              [(ro+gancho,.405),(ro,.725)],[(ro,.725),(ro,1.)]]
        dentro=[[(ri+.44*larg,0.),(ri+.17*larg,0.),(ri,.21),(ri,.405)],
                [(ri,.405),(ri,.725)],[(ri,.725),(ri,1.)]]
        for i,(fe,fi) in enumerate(zip(fora,dentro)):
            ce,ci=perfil_trava(fe),perfil_trava(fi)
            g=len(fe)-1
            faixa(ce,g)
            faixa(ci[::-1],g)
            if i==0:
                faixa([ci[0],ce[0]])
                guia('05',nome,[horizontal(ci[0]),horizontal(ce[0]),
                                linha(ponto(fi[0])[:3],ponto(fe[0])[:3])])
            # Na extremidade de menor ângulo o sentido radial aponta para fora.
            patches.append((1,g,[extremos(ci,g,0)[1],extremos(ce,g,0)[1]]))
            patches.append((1,g,[extremos(ce,g,-1)[1],extremos(ci,g,-1)[1]]))
            guia('05',nome,[(g,[ponto(p) for p in fi]),(g,[ponto(p) for p in fe])])
            if i==1:
                guia('05',nome,[horizontal(ce[0])])
        furo=[horizontal(ci[-1]),linha(ci[-1][-1][:3],ce[-1][-1][:3]),
              inverter(horizontal(ce[-1])),linha(ce[-1][0][:3],ci[-1][0][:3])]
        furos.append(furo)
        guia('05',nome,furo)
        guia('06',u'Eixo da trava %d'%(k+1),[linha((0.,0.,h),(R*cos(t),R*sin(t),h))])
    planos.append((h,[colar,ao_contrario(interno)]+furos,True,None))
    guia('06',u'Eixos XYZ',[linha((-R-3,0,0),(R+3,0,0)),linha((0,-R-3,0),(0,R+3,0)),
                            linha((0,0,0),(0,0,H))])
    # As curvas vermelhas são cópias das arestas do modelo. A vista de
    # conferência do scan fica girada 8° em relação à vista inferior padrão.
    a_esq=bat-radians(29.)
    guia('08',u'Entrada do degrau',[arco(0,0,h,rc,rc,a_esq,bat-radians(10.)),
                                   horizontal(normal[0][-3:]),corte])
    guia('08',u'Patamar até a trava 2',[contorno_scan])
    guia('08',u'Abertura do anel',[arco(0,0,h,r,r,a_esq+arco_t*.1,direita+arco_t*.9)])
    return patches,planos,guias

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

NOMES = ['00 Corpo','01 Diametros','02 Rebaixos','03 Perfil radial','04 Canal e rampa',
         '05 Travas','06 Eixos','07 Marcas aproximadas','08 Contorno do scan']
CORES = [(50,63,76),(26,130,157),(52,131,90),(173,74,49),(206,129,16),
         (143,58,116),(100,103,163),(132,100,70),(228,34,38)]
CHAVE = 'Peca02_C_mm_graus'

def parametros_salvos(atual,anterior):
    if atual:
        v=[float(x) for x in atual.split('|')]
        if len(v)==len(PADRAO):
            return v
    if anterior:
        # Migra as duas primeiras edições para o patamar redesenhado.
        # O campo 6 na primeira edição descrevia o desnível do anel.
        v=[float(x) for x in anterior.split('|')]
        if len(v)==21:
            v[5]=PADRAO[5]
            for i,antigo in [(13,19.),(15,266.)]:
                if abs(v[i]-antigo)<1.e-7:
                    v[i]=PADRAO[i]
        if len(v) in (21,22):
            v[16:18]=PADRAO[16:18]
            return v[:21]+PADRAO[21:]
    return PADRAO[:]


def marcas(m):
    # Curvas de referência no plano superior. A leitura do código é aproximada.
    z=m[2]
    raio=m[0]/2-5.45
    escala=min(1.,raio/39.55)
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
        ')':[(.8,5),(2,3.5),(2,1.5),(.8,0)],
        'A':[(0,0),(1.5,5),(3,0)],'-':[(0,2.5),(3,2.5)],
        'N':[(0,0),(0,5),(3,0),(3,5)],'>':[(0,4),(3,2.5),(0,1)],
        'R':[(0,0),(0,5),(2.2,5),(3,4),(3,3.4),(2,2.6),(0,2.6)],
        '<':[(3,4),(0,2.5),(3,1)]}
    def add(nome,c):
        curvas.append(('07',nome,c))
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
    rot=radians(m[18]-81.25)
    for texto,inicio,passo in [('5A-2911111(P02Z)',-32.,3.16),('>NR<',-87.5,3.28),('11',4.8,3.)]:
        for i,ch in enumerate(texto):
            a=radians(inicio-i*passo)+rot
            r=raio+(1.3*escala if inicio<0 else 0.)
            letra(ch,r*cos(a),r*sin(a),a,.66)
    for i in range(3):
        a=radians(51.-15.7*i)+rot
        x,y=raio*cos(a),raio*sin(a)
        for r in (2.32,3.98):
            add(u'Calendário',circulo(x,y,z,r*escala))
        for k in range(12):
            t=pi*k/6+a
            dx,dy=cos(t)*escala,sin(t)*escala
            add(u'Calendário',linha((x+2.32*dx,y+2.32*dy,z),(x+3.98*dx,y+3.98*dy,z)))
        for j,ch in enumerate(str(21+i)):
            dist=(j-.5)*1.68*escala
            letra(ch,x+dist*sin(a),y-dist*cos(a),a,.48)
    a=radians(-19.)+rot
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
        anterior=rs.GetUserText(obj,'Peca02_B_mm_graus') or rs.GetUserText(obj,'Peca02_mm_graus')
        if dado or anterior:
            valores=parametros_salvos(dado,anterior)
            break
    while True:
        campos=rs.PropertyListBox([k for k,v in CAMPOS],['%g'%v for v in valores],
                      u'Altere as medidas em mm e os ângulos em graus.',u'Peça 02 | Nova versão')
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
    while any(rs.IsLayer('P02_%02d - '%i+n) for n in NOMES):
        i+=1
    camadas=['P02_%02d - '%i+n for n in NOMES]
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
