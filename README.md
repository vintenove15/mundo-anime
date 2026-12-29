# Mundo Anime

Site de notícias, mangás e guias de anime em português: https://mundoanime-br.netlify.app

## Como funciona
- `data.json` guarda todo o conteúdo: notícias (`N`, `MN`), arquivo de notícias antigas (`ARQ`, `ARQ_MN`), lançamentos no Brasil (`BR`), calendário da temporada (`C`), sinopses dos mangás (`SIN`), página de presentes (`PRESENTES`), capas da Amazon (`CAPAS`) e a chave Pix (`PIX`).
- `build.py` gera o site inteiro na pasta `dist/` a partir de `data.json` e `index.template.html`.
- O Netlify roda `python3 build.py dist` a cada commit na branch `main` e publica o resultado.

## Atualizar as notícias
Edite só o `data.json`, rode `python3 build.py dist` para conferir e faça commit na `main`.
Notícias que saem da home vão para o fim de `ARQ`/`ARQ_MN` e nunca são apagadas, porque cada uma tem página própria indexada no Google.

Publicação: o Netlify (site mundoanime-br) está ligado a este repositório desde 29/12/2026.
