# ellas — etiquetas, sacolas e caixas

Arte de cada peça em **SVG** e **PDF**, no tamanho real e com **3 mm de sangria** em toda a volta (a página do PDF já é a peça mais a sangria). Tudo em vetor, sem fonte para instalar. O logo é o oficial, sem alteração.

## Etiquetas (`etiquetas/`)

| Arquivo | O que é |
|---|---|
| `ellas-etiqueta-frente` | Frente, igual para todos os tamanhos |
| `ellas-etiqueta-verso-p` · `-m` · `-g` | Verso com a letra do tamanho da peça |

- Medida final: **50 × 90 mm**. Furo de **4 mm**, centrado, com o centro a **9 mm** do topo. O furo não está desenhado na arte: é feito no corte.
- Frente: fundo Vinho Profundo, nome em Rosé Seda com 34 mm de largura.
- Verso: fundo Rosé Seda, letra em Vinho Profundo dentro de um círculo de 22 mm, monograma em Vinho Elegante no pé. A faixa livre no meio (cerca de 40 × 25 mm) é para o adesivo de preço e código de barras.
- Sugestão de material: cartão fosco de 300 g, cordão vinho.

## Sacolas (`sacolas/`)

| Tamanho | Largura × altura × lateral | Logo na frente | Arquivo |
|---|---|---|---|
| P | 18 × 24 × 8 cm | 126 mm | `ellas-sacola-p-frente` |
| M | 26 × 32 × 10 cm | 160 mm | `ellas-sacola-m-frente` |
| G | 32 × 42 × 12 cm | 186 mm | `ellas-sacola-g-frente` |

- A mesma arte vale para a frente e para o verso. Laterais e fundo: Vinho Profundo liso, sem arte.
- Papel Vinho Profundo por fora, logo em Rosé Seda. Alça em cordão ou gorgorão Blush.
- A arte é só a face da sacola. A gráfica encaixa no molde (faca) dela, que inclui dobras, abas de cola e fundo.

## Caixas (`caixas/`)

| Tamanho | Largura × profundidade × altura | Logo na tampa | Arquivo |
|---|---|---|---|
| P | 16 × 12 × 5 cm | 100 mm | `ellas-caixa-p-tampa` |
| M | 24 × 18 × 6 cm | 136 mm | `ellas-caixa-m-tampa` |
| G | 32 × 24 × 8 cm | 172 mm | `ellas-caixa-g-tampa` |

- Caixa de tampa e fundo. A arte é o topo da tampa: fundo Vinho Profundo, logo principal em Rosé Seda.
- Abas da tampa: Vinho Profundo liso. Fundo da caixa: Vinho Elegante liso. Papel de seda por dentro: Rosé Seda.
- Como nas sacolas, a gráfica aplica a arte no molde dela.

## Cores

| Cor | HEX | CMYK aproximado |
|---|---|---|
| Vinho Profundo | #3A0A14 | 0 · 83 · 66 · 77 |
| Vinho Elegante | #6B0F22 | 0 · 86 · 68 · 58 |
| Blush | #E6BBBB | 0 · 19 · 19 · 10 |
| Rosé Seda | #EFDAD4 | 0 · 9 · 11 · 6 |

Os arquivos estão em RGB. O CMYK acima é uma conversão simples, sem perfil de cor: peça à gráfica que converta e mande uma prova antes da tiragem. O Vinho Profundo é muito escuro e pode fechar em preto: para ele sair igual em todas as peças, vale pedir uma cor especial (Pantone) escolhida pela prova. O logo em Rosé Seda sobre o vinho também pode ser feito em hot stamping rosé, se a gráfica oferecer.

## Antes de mandar imprimir

- **Medidas:** as de sacola e caixa são uma sugestão. Cada gráfica trabalha com medidas padrão; se a sua for diferente, mude os números no começo de `embalagens.py` e rode `python3 embalagens.py` para gerar tudo de novo.
- **Assinatura fina:** os traços mais finos de "soie & soi" ficam com cerca de 0,25 mm na sacola P e 0,2 mm na caixa P, e ali são claros sobre fundo escuro, o caso em que a tinta mais tende a fechar o traço. Peça prova dessas duas. Se a assinatura falhar, a saída é usar nelas a versão só com o nome.
- **Letras de tamanho:** P, M e G foram desenhadas para este kit. PP e GG saem das mesmas letras, se precisar.
