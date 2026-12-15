# Modelos 3D para Rhino 5

## Peça 02 · Ø90 externo · Ø52 interno · altura de 23 mm

**[Baixar o pacote completo (.zip)](https://github.com/Deriby/Modelos-3D-para-Rhino/raw/refs/heads/main/Peca_02/Peca_02_Rhino5.zip)** · [Baixar só o modelo (.3dm)](https://github.com/Deriby/Modelos-3D-para-Rhino/raw/refs/heads/main/Peca_02/Peca_02_Rhino5.3dm)

![Face superior com sete rebaixos e face inferior com três travas, canal e batente](Peca_02/Vistas_Peca_02.jpg)

| Arquivo | Conteúdo |
| --- | --- |
| [Modelo 3D](Peca_02/Peca_02_Rhino5.3dm) | Um sólido NURBS fechado em milímetros, quatro vistas nomeadas e sete camadas de curvas auxiliares |
| [Guia em PDF](Peca_02/Guia_Peca_02.pdf) | Comparação com a referência, corte pela trava, posição dos encaixes e medidas estimadas |
| [Script de ajuste](Peca_02/Ajustar_Peca_02.py) | 21 parâmetros para gerar uma cópia no Rhino 5, incluindo a posição individual das três travas |
| [Vistas da peça](Peca_02/Vistas_Peca_02.jpg) | Imagens das duas faces geradas a partir do sólido |

Para ajustar as medidas, extraia o ZIP, abra o modelo e selecione o sólido. Execute `_RunPythonScript`, escolha `Ajustar_Peca_02.py`, altere os valores e clique em um ponto livre. O script cria uma cópia em novas camadas a partir dos parâmetros salvos. Edições manuais posteriores ficam no original.

Para trabalhar à mão, ative as camadas 01 a 06. As curvas são independentes do sólido. A camada 07 contém traços aproximados das inscrições, sem gravação.

**Antes de fabricar**, confira a altura e a posição das travas, os rebaixos e o canal na peça física. Apenas Ø90, Ø52 e a altura de 23 mm vieram cotados. O modelo usa círculos concêntricos e inclui as travas na altura total. O arquivo 3DM foi reaberto e validado. Os 21 parâmetros foram testados individualmente na geração da geometria. O script ainda não foi executado no Rhino 5.

## Peça 01 · 116 × 104 × 33 mm

**[Baixar o pacote completo (.zip)](https://github.com/Deriby/Modelos-3D-para-Rhino/raw/refs/heads/main/Peca_01/Peca_01_Rhino5.zip)**

| Arquivo | Conteúdo |
| --- | --- |
| [Modelo 3D](Peca_01/Peca_01_Rhino5.3dm) | Sólido NURBS fechado em milímetros e curvas auxiliares em camadas separadas |
| [Guia em PDF](Peca_01/Guia_Peca_01.pdf) | Vistas da peça, comparação com a referência e medidas estimadas |
| [Script de ajuste](Peca_01/Ajustar_Peca_01.py) | 16 parâmetros para gerar uma cópia da peça no Rhino 5 |

Para alterar as medidas, extraia o ZIP, abra o modelo e selecione o sólido. Execute `_RunPythonScript`, escolha `Ajustar_Peca_01.py` e indique os novos valores. Escolha um ponto livre para inserir a cópia. O script preserva o original e usa os parâmetros salvos, sem reproduzir edições manuais posteriores.

As três dimensões externas foram informadas. Confira as demais medidas na peça física antes de fabricar. O arquivo 3DM foi validado com leitores do formato. O script ainda não foi executado no Rhino 5.
