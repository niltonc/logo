# ellas — apresentação da identidade

Página única com a apresentação da identidade visual da ellas — soie & soi.

- `index.html` é a apresentação inteira, com imagens embutidas. Não há etapa de build.
- A página pede aos buscadores que não a indexem (`robots.txt` e a meta `robots`). Para aparecer no Google, apague o `robots.txt` e a linha `noindex` em `publicar.py`.

## Atualizar

Esta pasta é gerada. Não edite o `index.html` à mão: na pasta do projeto, rode

```bash
python3 apresentacao.py
python3 publicar.py
```

e depois envie a alteração:

```bash
git add -A
git commit -m "Atualiza a apresentação"
git push
```

O Vercel publica sozinho a cada `git push`.

## Vercel

O repositório é a pasta do projeto inteira, mas o Vercel publica só esta pasta `site/`: quem manda nisso é o `vercel.json` da raiz (`outputDirectory`). Não há etapa de build.
