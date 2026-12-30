# Instagram do Mundo Anime

- `gerar.py` transforma um JSON de post (em `posts/`) num carrossel 1080x1350 em PNG, com a legenda em `legenda.txt`.
- `python3 instagram/gerar.py --marca` gera a foto de perfil e as capas dos destaques.
- `config.json` guarda o endereço do site e o @ do Instagram, que aparece nos slides.
- `fontes/` tem as fontes do site (Dela Gothic One e Zen Kaku Gothic New, licença SIL Open Font License).
- A pasta `saida/` é gerada e não vai para o repositório.

Mudanças só nesta pasta não publicam o site de novo no Netlify (ver `netlify.toml`).
