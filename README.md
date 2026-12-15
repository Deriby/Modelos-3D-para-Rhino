# Modelos 3D para Rhino 5

## Peça 02 · Ajuste no modelo editado

**[Baixar o 3DM corrigido para Rhino 5](https://github.com/Deriby/Modelos-3D-para-Rhino/raw/refs/heads/main/Peca_02/Ajuste/Peca_02_Ajustada_Rhino5.3dm)** · **[Baixar o pacote completo (.zip)](https://github.com/Deriby/Modelos-3D-para-Rhino/raw/refs/heads/main/Peca_02/Ajuste/Peca_02_Ajustada_Rhino5.zip)** · [Guia em PDF](Peca_02/Ajuste/Guia_Ajuste.pdf)

As duas curvas vermelhas do arquivo editado definem as arestas da boca do furo e do canal entre as travas direita e inferior. O corpo é um único sólido NURBS fechado. A parede externa mede aproximadamente Ø89,24 mm, a passagem Ø52 mm, a altura total 23 mm e a borda 10 mm.

[![Face inferior e vista ampliada com as duas guias sobre as arestas corrigidas](Peca_02/Ajuste/Conferencia_Ajuste.png)](Peca_02/Ajuste/Conferencia_Ajuste.png)

Para conferir, abra a vista nomeada **08 Detalhe entre travas** e ligue a camada **09 Curvas das setas**. A comparação das arestas com as guias ficou dentro de 0,001 mm nas 3.939 amostras verificadas no arquivo. A curva curta sob a trava inferior ficou na camada **10 Curvas de trabalho** como referência. Sua ponta fica a 0,8 mm da guia externa. Uma transição tangente liga essa guia à borda existente.

O [script opcional de conferência](Peca_02/Ajuste/Conferir_Curvas.py) abre a vista 08, exibe as guias e mede a distância até as arestas em 501 pontos por curva. Para usá-lo, extraia o ZIP e execute `_RunPythonScript` no Rhino 5. A rotina de cálculo foi testada fora do Rhino. A integração com o Rhino 5 ainda não foi executada.

Para editar os contornos, use as curvas das camadas **01** e **02** com F10. As curvas são independentes do sólido. O gerador da versão anterior abaixo recria a peça de base e não reproduz as edições manuais desta versão.

## Peça 02 · Reconstrução por contornos (versão anterior)

**[Baixar o modelo para Rhino 5 (.3dm)](https://github.com/Deriby/Modelos-3D-para-Rhino/raw/refs/heads/main/Peca_02/Peca_02_Rhino5.3dm)** · **[Baixar tudo (.zip)](https://github.com/Deriby/Modelos-3D-para-Rhino/raw/refs/heads/main/Peca_02/Peca_02_Rhino5.zip)**

A vista **01 Inferior - contorno** mostra a peça na orientação dos dois desenhos, com o degrau à esquerda e a região da etiqueta para cima. A face inferior foi construída a partir de duas curvas independentes. A externa define o patamar até a trava direita e a continuação até a parte de baixo do anel. A interna define a entrada do furo, que passa a uma seção circular de Ø52 mm.

![Modelo e comparação dos contornos da face inferior com os pontos das marcações](Peca_02/Contorno_Peca_02.png)

Os pontos vermelhos foram lidos manualmente das duas marcações. As linhas verdes seguem as arestas do sólido, inclusive atrás das travas. A comparação com a imagem serve para conferir a forma. A precisão em milímetros depende da medição da peça física.

| Arquivo | Conteúdo |
| --- | --- |
| [Modelo 3D](Peca_02/Peca_02_Rhino5.3dm) | Um sólido NURBS fechado, sete vistas nomeadas e oito camadas de curvas auxiliares |
| [Guia em PDF](Peca_02/Guia_Peca_02.pdf) | Contornos, cotas, vistas e instruções para ajustar o modelo |
| [Script de ajuste](Peca_02/Ajustar_Peca_02.py) | Gerador com 27 parâmetros que cria uma nova cópia no Rhino 5 |
| [Conferência dos contornos](Peca_02/Contorno_Peca_02.png) | Face inferior e pontos dos dois traçados |
| [Vistas da peça](Peca_02/Vistas_Peca_02.jpg) | Face superior, face inferior, perspectivas e lateral cotada |

### Medidas e ajustes

As medidas informadas são **Ø90 mm externo, Ø52 mm de passagem, altura total de 23 mm com as travas e borda de 10 mm**. A origem fica no eixo da borda, com Z0 nas pontas das travas. O deslocamento do furo em X e Y foi estimado em −0,20 e +0,80 mm. Confira também os ganchos, as seções do canal e os rebaixos antes de fabricar. As inscrições são aproximadas e ficam em curvas ocultas, sem gravação.

Extraia o ZIP, abra o novo 3DM, selecione o sólido e execute `_RunPythonScript`. Escolha `Ajustar_Peca_02.py`, edite as medidas e clique em um ponto livre. O script usa os parâmetros salvos nesta reconstrução. Edições manuais posteriores ficam no sólido original. As versões anteriores usam outro conjunto de parâmetros.

| Campos | Ajuste |
| --- | --- |
| 01 a 08 | Diâmetros, alturas, espessura, canal e posição do furo |
| 09 a 11 | Comprimento do degrau e posição das duas curvas à direita |
| 12 a 21 | Ganchos, posição, abertura e recuo individual das três travas |
| 22 a 26 | Profundidade, margem, ângulos e passo dos sete rebaixos |
| 27 | Transição entre a entrada do furo e a passagem circular |

Para trabalhar à mão, ative a camada **01 Contorno inferior** ou **02 Boca e passagem**, selecione uma curva e pressione F10. As curvas auxiliares são independentes do corpo.

O arquivo foi reaberto em dois leitores do formato e validado como um único sólido fechado em milímetros. Os 27 parâmetros foram testados individualmente no gerador. O script ainda não foi executado dentro do Rhino 5.

## Peça 01 · 116 × 104 × 33 mm

**[Baixar o pacote completo (.zip)](https://github.com/Deriby/Modelos-3D-para-Rhino/raw/refs/heads/main/Peca_01/Peca_01_Rhino5.zip)**

| Arquivo | Conteúdo |
| --- | --- |
| [Modelo 3D](Peca_01/Peca_01_Rhino5.3dm) | Sólido NURBS fechado em milímetros e curvas auxiliares em camadas separadas |
| [Guia em PDF](Peca_01/Guia_Peca_01.pdf) | Vistas da peça, comparação com a referência e medidas estimadas |
| [Script de ajuste](Peca_01/Ajustar_Peca_01.py) | 16 parâmetros para gerar uma cópia da peça no Rhino 5 |

Para alterar as medidas, extraia o ZIP, abra o modelo e selecione o sólido. Execute `_RunPythonScript`, escolha `Ajustar_Peca_01.py` e indique os novos valores. Escolha um ponto livre para inserir a cópia. O script preserva o original e usa os parâmetros salvos, sem reproduzir edições manuais posteriores.

As três dimensões externas foram informadas. Confira as demais medidas na peça física antes de fabricar. O arquivo 3DM foi validado com leitores do formato. O script ainda não foi executado no Rhino 5.
