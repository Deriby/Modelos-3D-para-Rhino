# Modelos 3D para Rhino 5

## Peça 02 · Revisão D · Ø90 externo · Ø52 interno · altura de 23 mm

**[Baixar o pacote completo (.zip)](https://github.com/Deriby/Modelos-3D-para-Rhino/raw/refs/heads/main/Peca_02/Peca_02_Rhino5.zip)** · [Baixar só o modelo (.3dm)](https://github.com/Deriby/Modelos-3D-para-Rhino/raw/refs/heads/main/Peca_02/Peca_02_Rhino5.3dm)

A revisão D remove a ponta que aparecia ao lado da trava 2. O patamar inferior vai se estreitando até acompanhar o anel. A curva foi estimada pelo vídeo e pelo scan. A borda externa mantém **10 mm** de espessura.

![Comparação das revisões C e D com a base da trava 2 ampliada](Peca_02/Vistas_Peca_02.jpg)

Abra a vista nomeada **06 Canal junto a trava 2** para conferir essa região no Rhino. Para ver o contorno em vermelho na orientação do scan, abra **05 Contorno do scan** e ative a camada **08 Contorno do scan**.

| Arquivo | Conteúdo |
| --- | --- |
| [Modelo 3D](Peca_02/Peca_02_Rhino5.3dm) | Um sólido NURBS fechado em milímetros, seis vistas nomeadas e oito camadas de curvas auxiliares |
| [Guia em PDF](Peca_02/Guia_Peca_02.pdf) | Comparação das revisões, vistas das duas faces, corte pela trava e medidas estimadas |
| [Script de ajuste](Peca_02/Ajustar_Peca_02.py) | 23 parâmetros para gerar uma cópia editável no Rhino 5 |
| [Vista inferior corrigida](Peca_02/Contorno_Peca_02.png) | Peça na orientação da vista 06, sem linhas auxiliares |
| [Antes e depois](Peca_02/Vistas_Peca_02.jpg) | Comparação das revisões C e D com a trava 2 ampliada |

Para ajustar as medidas, extraia o ZIP, abra o modelo e selecione o sólido. Execute `_RunPythonScript`, escolha `Ajustar_Peca_02.py`, altere os valores e clique em um ponto livre. O script cria uma cópia em novas camadas a partir dos parâmetros salvos. Edições manuais posteriores ficam no original.

| Campo | Ajuste | Valor inicial |
| --- | --- | --- |
| 17 | Posição do degrau no início do patamar | 56,5° |
| 18 | Arco do degrau até o fim da transição para o canal | 120,5° |
| 22 | Arco do degrau até o início do estreitamento | 45° |
| 23 | Recuo do degrau em relação à borda | 1,55 mm |

Ao ler a revisão C, o script descarta os dois campos que criavam o ressalto. Para trabalhar à mão, ative as camadas 01 a 06. As curvas são independentes do sólido. A camada 07 contém traços aproximados das inscrições, sem gravação.

**Antes de fabricar**, confira a altura e a posição das travas, os rebaixos e o canal na peça física. As cotas informadas são Ø90, Ø52, altura de 23 mm e borda de 10 mm. Os intervalos de 150°, 105° e 105° entre travas são estimativas a partir do scan. O modelo usa círculos concêntricos e inclui as travas na altura total.

O arquivo 3DM foi reaberto e validado como sólido fechado. Os 23 parâmetros foram testados individualmente na geração da geometria. O script ainda não foi executado no Rhino 5.

## Peça 01 · 116 × 104 × 33 mm

**[Baixar o pacote completo (.zip)](https://github.com/Deriby/Modelos-3D-para-Rhino/raw/refs/heads/main/Peca_01/Peca_01_Rhino5.zip)**

| Arquivo | Conteúdo |
| --- | --- |
| [Modelo 3D](Peca_01/Peca_01_Rhino5.3dm) | Sólido NURBS fechado em milímetros e curvas auxiliares em camadas separadas |
| [Guia em PDF](Peca_01/Guia_Peca_01.pdf) | Vistas da peça, comparação com a referência e medidas estimadas |
| [Script de ajuste](Peca_01/Ajustar_Peca_01.py) | 16 parâmetros para gerar uma cópia da peça no Rhino 5 |

Para alterar as medidas, extraia o ZIP, abra o modelo e selecione o sólido. Execute `_RunPythonScript`, escolha `Ajustar_Peca_01.py` e indique os novos valores. Escolha um ponto livre para inserir a cópia. O script preserva o original e usa os parâmetros salvos, sem reproduzir edições manuais posteriores.

As três dimensões externas foram informadas. Confira as demais medidas na peça física antes de fabricar. O arquivo 3DM foi validado com leitores do formato. O script ainda não foi executado no Rhino 5.
