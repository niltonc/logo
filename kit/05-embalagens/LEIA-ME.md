# ellas — etiquetas, sacolas e caixas

Arte de cada peça em **SVG** e **PDF**, no tamanho real e com **3 mm de sangria** em toda a volta (a página do PDF já é a peça mais a sangria). Tudo em vetor, sem fonte para instalar. O logo é o oficial, sem alteração.

## Etiquetas (`etiquetas/`)

| Arquivo | O que é |
|---|---|
| `ellas-etiqueta-frente` | Frente, igual para todos os tamanhos |
| `ellas-etiqueta-verso-p` · `-m` · `-g` | Verso com a letra do tamanho da peça |

- Medida final: **50 × 90 mm**. Furo de **4 mm**, centrado, com o centro a **9 mm** do topo. O furo não está desenhado na arte: é feito no corte.
- Frente: fundo rosa ellas, nome em branco com 34 mm de largura.
- Verso: fundo seda, letra em vinho rosé dentro de um círculo de 22 mm, monograma em rosa no pé. A faixa livre no meio (cerca de 40 × 25 mm) é para o adesivo de preço e código de barras.
- Sugestão de material: cartão fosco de 300 g, cordão vinho rosé.

## Sacolas (`sacolas/`)

| Tamanho | Largura × altura × lateral | Logo na frente | Arquivo |
|---|---|---|---|
| P | 18 × 24 × 8 cm | 126 mm | `ellas-sacola-p-frente` |
| M | 26 × 32 × 10 cm | 160 mm | `ellas-sacola-m-frente` |
| G | 32 × 42 × 12 cm | 186 mm | `ellas-sacola-g-frente` |

- A mesma arte vale para a frente e para o verso. Laterais e fundo: rosa ellas liso, sem arte.
- Papel rosa ellas por fora, logo em branco. Alça em cordão ou gorgorão vinho rosé.
- A arte é só a face da sacola. A gráfica encaixa no molde (faca) dela, que inclui dobras, abas de cola e fundo.

## Caixas (`caixas/`)

| Tamanho | Largura × profundidade × altura | Logo na tampa | Arquivo |
|---|---|---|---|
| P | 16 × 12 × 5 cm | 100 mm | `ellas-caixa-p-tampa` |
| M | 24 × 18 × 6 cm | 136 mm | `ellas-caixa-m-tampa` |
| G | 32 × 24 × 8 cm | 172 mm | `ellas-caixa-g-tampa` |

- Caixa de tampa e fundo. A arte é o topo da tampa: fundo seda, logo principal em rosa.
- Abas da tampa: seda lisa. Fundo da caixa: rosa ellas liso.
- Como nas sacolas, a gráfica aplica a arte no molde dela.

## Cores

| Cor | HEX | CMYK aproximado |
|---|---|---|
| Rosa ellas | #E6A9B5 | 0 · 27 · 21 · 10 |
| Vinho rosé | #9C4458 | 0 · 56 · 44 · 39 |
| Seda | #FBF4F1 | 0 · 3 · 4 · 2 |

Os arquivos estão em RGB. O CMYK acima é uma conversão simples, sem perfil de cor: peça à gráfica que converta e mande uma prova antes da tiragem. Para o rosa sair igual em todas as peças, vale pedir uma cor especial (Pantone) escolhida pela prova.

## Antes de mandar imprimir

- **Medidas:** as de sacola e caixa são uma sugestão. Cada gráfica trabalha com medidas padrão; se a sua for diferente, mude os números no começo de `embalagens.py` e rode `python3 embalagens.py` para gerar tudo de novo.
- **Assinatura fina:** os traços mais finos de "soie & soi" ficam com cerca de 0,25 mm na sacola P e 0,2 mm na caixa P. Peça prova dessas duas. Se a assinatura falhar, a saída é usar nelas a versão só com o nome.
- **Letras de tamanho:** P, M e G foram desenhadas para este kit. PP e GG saem das mesmas letras, se precisar.
