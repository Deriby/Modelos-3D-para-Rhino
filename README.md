# Modelos 3D para Rhino 5

## Peça 01 · 116 × 104 × 33 mm

**[Baixar o pacote completo (.zip)](https://github.com/Deriby/Modelos-3D-para-Rhino/raw/refs/heads/main/Peca_01/Peca_01_Rhino5.zip)**

| Arquivo | Conteúdo |
| --- | --- |
| [Modelo 3D](Peca_01/Peca_01_Rhino5.3dm) | Sólido NURBS fechado em milímetros e curvas auxiliares em camadas separadas |
| [Guia em PDF](Peca_01/Guia_Peca_01.pdf) | Vistas da peça, comparação com a referência e medidas estimadas |
| [Script de ajuste](Peca_01/Ajustar_Peca_01.py) | 16 parâmetros para gerar uma cópia da peça no Rhino 5 |

Para alterar as medidas, extraia o ZIP, abra o modelo e selecione o sólido. Execute `_RunPythonScript`, escolha `Ajustar_Peca_01.py` e indique os novos valores. Escolha um ponto livre para inserir a cópia. O script preserva o original e usa os parâmetros salvos, sem reproduzir edições manuais posteriores.

As três dimensões externas foram informadas. Confira as demais medidas na peça física antes de fabricar. O arquivo 3DM foi validado com leitores do formato. O script ainda não foi executado no Rhino 5.
