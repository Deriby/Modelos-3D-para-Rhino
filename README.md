# Modelos 3D para Rhino 5

## Peça 02 · Revisão C · Ø90 externo · Ø52 interno · altura de 23 mm

**[Baixar o pacote completo (.zip)](https://github.com/Deriby/Modelos-3D-para-Rhino/raw/refs/heads/main/Peca_02/Peca_02_Rhino5.zip)** · [Baixar só o modelo (.3dm)](https://github.com/Deriby/Modelos-3D-para-Rhino/raw/refs/heads/main/Peca_02/Peca_02_Rhino5.3dm)

O patamar inferior acompanha a borda externa por um arco maior antes de se estreitar em direção à trava direita. O degrau esquerdo mede 10,75 mm no modelo. A espessura da borda permanece em **10 mm**.

![Vista inferior da revisão C com o degrau esquerdo e a curva até a trava direita em vermelho](Peca_02/Contorno_Peca_02.png)

Para comparar o modelo com o scan, abra a vista nomeada **05 Contorno do scan** e ative a camada **08 Contorno do scan**. O traçado em vermelho acompanha o sólido e pode ser ocultado.

| Arquivo | Conteúdo |
| --- | --- |
| [Modelo 3D](Peca_02/Peca_02_Rhino5.3dm) | Um sólido NURBS fechado em milímetros, cinco vistas nomeadas e oito camadas de curvas auxiliares |
| [Guia em PDF](Peca_02/Guia_Peca_02.pdf) | Conferência da revisão, vistas das duas faces, corte pela trava e medidas estimadas |
| [Script de ajuste](Peca_02/Ajustar_Peca_02.py) | 25 parâmetros para gerar uma cópia editável no Rhino 5 |
| [Contorno inferior](Peca_02/Contorno_Peca_02.png) | Projeção do modelo no tamanho e na orientação da imagem anotada |
| [Vistas da peça](Peca_02/Vistas_Peca_02.jpg) | Contorno da união e cotas da vista lateral |

Para ajustar as medidas, extraia o ZIP, abra o modelo e selecione o sólido. Execute `_RunPythonScript`, escolha `Ajustar_Peca_02.py`, altere os valores e clique em um ponto livre. O script cria uma cópia em novas camadas a partir dos parâmetros salvos. Edições manuais posteriores ficam no original.

Os campos 22 a 25 controlam o arco largo do patamar, o retorno ao canal atrás da trava direita, o avanço na região da trava e o recuo do degrau esquerdo. Ao selecionar um modelo anterior, o script usa o novo contorno como ponto de partida.

Para trabalhar à mão, ative as camadas 01 a 06. As curvas são independentes do sólido. A camada 07 contém traços aproximados das inscrições, sem gravação.

**Antes de fabricar**, confira a altura e a posição das travas, os rebaixos e o canal na peça física. As cotas informadas são Ø90, Ø52, altura de 23 mm e borda de 10 mm. Os intervalos de 150°, 105° e 105° entre travas são estimativas a partir do scan. O modelo usa círculos concêntricos e inclui as travas na altura total.

O arquivo 3DM foi reaberto e validado como sólido fechado. Os 25 parâmetros foram testados individualmente na geração da geometria. O script ainda não foi executado no Rhino 5.

## Peça 01 · 116 × 104 × 33 mm

**[Baixar o pacote completo (.zip)](https://github.com/Deriby/Modelos-3D-para-Rhino/raw/refs/heads/main/Peca_01/Peca_01_Rhino5.zip)**

| Arquivo | Conteúdo |
| --- | --- |
| [Modelo 3D](Peca_01/Peca_01_Rhino5.3dm) | Sólido NURBS fechado em milímetros e curvas auxiliares em camadas separadas |
| [Guia em PDF](Peca_01/Guia_Peca_01.pdf) | Vistas da peça, comparação com a referência e medidas estimadas |
| [Script de ajuste](Peca_01/Ajustar_Peca_01.py) | 16 parâmetros para gerar uma cópia da peça no Rhino 5 |

Para alterar as medidas, extraia o ZIP, abra o modelo e selecione o sólido. Execute `_RunPythonScript`, escolha `Ajustar_Peca_01.py` e indique os novos valores. Escolha um ponto livre para inserir a cópia. O script preserva o original e usa os parâmetros salvos, sem reproduzir edições manuais posteriores.

As três dimensões externas foram informadas. Confira as demais medidas na peça física antes de fabricar. O arquivo 3DM foi validado com leitores do formato. O script ainda não foi executado no Rhino 5.
