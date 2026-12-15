# -*- coding: utf-8 -*-
"""Abra Peca_02_Ajustada_Rhino5.3dm e execute _RunPythonScript no Rhino 5.
Mostra a vista e as guias. Preserva a geometria e a seleção.
"""
from __future__ import division
import math

VISTA = '08 Detalhe entre travas'
GUIAS = '09 Curvas das setas'
CORPO = '00 Corpo'
AMOSTRAS = 501


def distancia_caixa(p, caixa):
    a, b = caixa.Min, caixa.Max
    x = max(a.X - p.X, p.X - b.X, 0.0)
    y = max(a.Y - p.Y, p.Y - b.Y, 0.0)
    z = max(a.Z - p.Z, p.Z - b.Z, 0.0)
    return math.sqrt(x*x + y*y + z*z)


def maior_distancia(guia, arestas):
    """Maior distância amostrada da guia até a aresta mais próxima."""
    maior = 0.0
    for i in range(AMOSTRAS):
        d = guia.Domain
        p = guia.PointAt(d.T0 + (d.T1 - d.T0) * i / (AMOSTRAS - 1))
        candidatos = [(distancia_caixa(p, cx), k)
                      for k, (cx, crv) in enumerate(arestas)]
        menor = float('inf')
        for limite, k in sorted(candidatos):
            if limite >= menor:
                break
            curva = arestas[k][1]
            ok, t = curva.ClosestPoint(p)
            if ok:
                menor = min(menor, p.DistanceTo(curva.PointAt(t)))
        if menor == float('inf'):
            raise ValueError(u'Não foi possível medir a distância às arestas.')
        maior = max(maior, menor)
    return maior


def conferir():
    import Rhino
    import rhinoscriptsyntax as rs
    import scriptcontext as sc
    doc = sc.doc
    indice = doc.NamedViews.FindByName(VISTA)
    if indice < 0 or not rs.IsLayer(GUIAS) or not rs.IsLayer(CORPO):
        raise ValueError(u'Abra o arquivo Peca_02_Ajustada_Rhino5.3dm.')
    if doc.ModelUnitSystem != Rhino.UnitSystem.Millimeters:
        raise ValueError(u'Use o modelo em milímetros.')
    corpos = [rs.coercebrep(o) for o in (rs.ObjectsByLayer(CORPO) or [])
              if rs.IsPolysurface(o)]
    if len(corpos) != 1:
        raise ValueError(u'A camada 00 deve conter uma única polissuperfície.')
    corpo = corpos[0]
    if not corpo.IsValid or not corpo.IsSolid:
        raise ValueError(u'O corpo não é um sólido fechado válido.')
    rs.LayerVisible(CORPO, True)
    rs.LayerVisible(GUIAS, True)
    objetos = [o for o in (rs.ObjectsByLayer(GUIAS) or []) if rs.IsCurve(o)]
    if len(objetos) != 2:
        raise ValueError(u'Mantenha as duas guias na camada 09.')
    doc.NamedViews.Restore(indice, doc.Views.ActiveView, False)
    doc.Views.Redraw()
    arestas = [(e.GetBoundingBox(True), e) for e in corpo.Edges]
    tol = doc.ModelAbsoluteTolerance
    linhas = [u'Distância máxima em %d amostras por guia' % AMOSTRAS,
              u'Tolerância do documento de %.6f mm' % tol, u'']
    for o in objetos:
        delta = maior_distancia(rs.coercecurve(o), arestas)
        resultado = u'dentro da tolerância' if delta <= tol else u'acima da tolerância'
        linhas.append(u'%s  |  %.6f mm  |  %s' %
                      (rs.ObjectName(o) or u'Guia', delta, resultado))
    return u'\n'.join(linhas).replace('.', ',')


if __name__ == '__main__':
    import rhinoscriptsyntax as rs
    try:
        rs.MessageBox(conferir(), 64, u'Peça 02 | Conferência das duas curvas')
    except ValueError as erro:
        rs.MessageBox(u'%s' % erro, 48, u'Peça 02 | Conferência')
