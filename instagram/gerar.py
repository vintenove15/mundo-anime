#!/usr/bin/env python3
"""Gera posts do Instagram do Mundo Anime (carrossel 1080x1350 em PNG) a partir de um arquivo JSON.

Uso:
    python3 instagram/gerar.py instagram/posts/2026-12-29.json  [pasta_saida]

Formato do JSON:
{
  "tipo": "noticias" | "lista",
  "data": "29 de dezembro de 2026",
  "selo": "Notícias do dia",                 # texto da etiqueta da capa
  "capa": "Título grande da capa",
  "subtitulo": "Uma linha abaixo do título",  # opcional
  "itens": [ {"tag": "Jump Festa", "titulo": "...", "texto": "...", "fonte": "Anime Corner", "cena": "mar"} , ... ],
                                             # "cena" (opcional): arte original no topo do slide. Opções em cenas.py:
                                             # ceu mar espadas magia espaco cidade escola esporte romance terror fantasia manga filme misterio
  "musica": "Sugestão de música para adicionar no app (título e artista)",  # opcional -> musica.txt
  "fim": {"titulo": "...", "texto": "..."},  # opcional: slide final
  "legenda": "Texto da legenda do post",
  "hashtags": ["anime", "manga", ...]
}
Saída: 01.png, 02.png, ... e legenda.txt (legenda + hashtags), na pasta de saída
(padrão: instagram/saida/<nome do json>/).
Também gera os itens fixos da marca com:  python3 instagram/gerar.py --marca [pasta_saida]
E os stories dos Destaques com:          python3 instagram/gerar.py --stories [pasta_saida]
"""
import json, os, sys, html
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
from cenas import cena as desenhar_cena, CENAS

AQUI = Path(__file__).resolve().parent
FONTES = (AQUI / "fontes").as_uri()
SITE = "mundoanime-br.netlify.app"
INSTAGRAM = ""  # ex.: "@omundoanime" — aparece nos slides quando preenchido
cfg = AQUI / "config.json"
if cfg.exists():
    c = json.loads(cfg.read_text(encoding="utf8"))
    SITE = c.get("site", SITE); INSTAGRAM = c.get("instagram", INSTAGRAM)
def e(t):
    t = html.escape(str(t))
    return t.replace("ª", '<span class="ord">ª</span>').replace("º", '<span class="ord">º</span>')

FONT_CSS = f"""
@font-face{{font-family:Dela;src:url({FONTES}/dela-gothic-one-latin-400-normal.woff2)}}
@font-face{{font-family:Dela;src:url({FONTES}/dela-gothic-one-latin-ext-400-normal.woff2);unicode-range:U+0100-024F,U+1E00-1EFF}}
""" + "".join(f"@font-face{{font-family:Dela;src:url({FONTES}/dela-jp-{i}.woff2);unicode-range:U+3000-9FFF}}\n" for i in range(7)) + f"""
@font-face{{font-family:Zen;font-weight:400;src:url({FONTES}/zen-kaku-gothic-new-latin-400-normal.woff2)}}
@font-face{{font-family:Zen;font-weight:700;src:url({FONTES}/zen-kaku-gothic-new-latin-700-normal.woff2)}}
@font-face{{font-family:Zen;font-weight:400;src:url({FONTES}/zen-kaku-gothic-new-latin-ext-400-normal.woff2);unicode-range:U+0100-024F,U+1E00-1EFF}}
@font-face{{font-family:Zen;font-weight:700;src:url({FONTES}/zen-kaku-gothic-new-latin-ext-700-normal.woff2);unicode-range:U+0100-024F,U+1E00-1EFF}}
"""

BASE_CSS = """
*{box-sizing:border-box;margin:0}
html,body{width:1080px;height:1350px;overflow:hidden;background:#0f0d10}
body{font-family:Zen,sans-serif;color:#f3ece4}
.s{position:relative;width:1080px;height:1350px;overflow:hidden;background:radial-gradient(ellipse at 86% 6%,#5a1620 0%,#1a0e14 46%,#0f0d10 76%)}
svg.bg{position:absolute;inset:0}
.top{position:absolute;left:72px;right:72px;top:64px;display:flex;align-items:center;gap:18px;z-index:2}
.hk{width:64px;height:64px;border-radius:14px;background:#ff4a36;color:#fff;display:grid;place-items:center;font:40px Dela;transform:rotate(-6deg)}
.marca{font:30px Dela;letter-spacing:-.5px}
.pg{margin-left:auto;font-size:28px;font-weight:700;color:#e7cfd4;background:rgba(15,13,16,.65);padding:8px 18px;border-radius:999px}
.tag{display:inline-block;background:#ff4a36;color:#fff;font-weight:700;font-size:32px;padding:8px 24px;border-radius:999px}
.rodape{position:absolute;left:0;right:0;bottom:0;height:96px;background:#ff4a36;display:flex;align-items:center;justify-content:space-between;padding:0 72px;font-weight:700;font-size:30px;color:#fff;z-index:2}
.rodape b{font:26px Dela;background:#0f0d10;padding:6px 16px;border-radius:8px}
.fit{overflow:hidden}
.ord{font-family:Zen;font-weight:700;font-size:.62em;vertical-align:.62em;line-height:0}
"""

DECOR = """<svg class="bg" viewBox="0 0 1080 1350">
<defs><radialGradient id="m" cx=".42" cy=".38" r=".7"><stop offset="0" stop-color="#ff8a66"/><stop offset="1" stop-color="#e2321f"/></radialGradient></defs>
<g stroke="#ff4a36" stroke-width="2" opacity="{ro}" id="rays"></g>
<circle cx="{mx}" cy="{my}" r="{mr2}" fill="#ff4a36" opacity=".2"/>
<circle cx="{mx}" cy="{my}" r="{mr}" fill="url(#m)" opacity="{mo}"/>
<g fill="#f4a9c0" id="pet"></g>
</svg>
<script>
(()=>{{const NS="http://www.w3.org/2000/svg",r=document.getElementById("rays"),p=document.getElementById("pet");let s={seed};const R=()=>(s=s*16807%2147483647)/2147483647;
for(let i=0;i<40;i++){{const a=i/40*Math.PI*2,L=420+R()*500,l=document.createElementNS(NS,"line");l.setAttribute("x1",{mx}+Math.cos(a)*({mr}+30));l.setAttribute("y1",{my}+Math.sin(a)*({mr}+30));l.setAttribute("x2",{mx}+Math.cos(a)*L);l.setAttribute("y2",{my}+Math.sin(a)*L);r.appendChild(l)}}
for(let i=0;i<{np};i++){{const e=document.createElementNS(NS,"path");e.setAttribute("d","M0 0c6-11 20-11 20 0s-14 14-20 0z");e.setAttribute("transform",`translate(${{60+R()*960}} ${{{py0}+R()*{py1}}}) rotate(${{R()*360}}) scale(${{.9+R()*1.1}})`);e.setAttribute("opacity",(.35+R()*.5).toFixed(2));p.appendChild(e)}}}})();
</script>"""

FIT_JS = """<script>
document.fonts.ready.then(()=>{for(const el of document.querySelectorAll('[data-fit]')){
 const box=el.closest('.fitbox')||el.parentElement; let size=parseFloat(getComputedStyle(el).fontSize); const min=+el.dataset.fit;
 while(box.scrollHeight>box.clientHeight+1 && size>min){size-=2;el.style.fontSize=size+'px'}}
 document.body.dataset.ok='1'});
</script>"""

def doc(inner, decor=None):
    d = decor or {}
    dec = DECOR.format(mx=d.get("mx", 900), my=d.get("my", 170), mr=d.get("mr", 230), mr2=d.get("mr", 230) + 40,
                       mo=d.get("mo", 1), ro=d.get("ro", .2), np=d.get("np", 16), seed=d.get("seed", 7), py0=d.get("py0", 120), py1=d.get("py1", 1100))
    return f"""<!DOCTYPE html><html lang="pt-BR"><head><meta charset="utf-8"><style>{FONT_CSS}{BASE_CSS}</style></head>
<body><div class="s">{dec}{inner}</div>{FIT_JS}</body></html>"""

def topo(pg=None):
    return f'<div class="top"><span class="hk">ア</span><span class="marca">Mundo Anime</span>{f"<span class=pg>{pg}</span>" if pg else ""}</div>'

def rodape(direita="Link na bio"):
    esq = INSTAGRAM or SITE
    return f'<div class="rodape"><span>{e(esq)}</span><span>{e(direita)}</span></div>'

# ---------- modelos ----------
def capa(p, total):
    sub = f'<p style="font-size:40px;font-weight:700;color:#e7cfd4;margin-top:34px;max-width:860px;line-height:1.3">{e(p["subtitulo"])}</p>' if p.get("subtitulo") else ""
    inner = f"""{topo(f"1/{total}")}
<div class="fitbox" style="position:absolute;left:72px;right:72px;top:470px;bottom:250px;display:flex;flex-direction:column;justify-content:flex-end">
 <div><span class="tag">{e(p.get("selo","Notícias do dia"))}</span> <span style="font-size:32px;font-weight:700;color:#e7cfd4;margin-left:14px">{e(p.get("data",""))}</span></div>
 <h1 data-fit="64" style="font:400 118px/1.02 Dela;letter-spacing:-2px;margin-top:30px">{e(p["capa"])}</h1>
 {sub}
</div>
<div style="position:absolute;left:72px;bottom:140px;font-size:34px;font-weight:700;color:#f4a9c0;z-index:2">Arraste para ver tudo →</div>
{rodape()}"""
    return doc(inner, {"mx": 860, "my": 260, "mr": 300, "np": 18, "seed": 11, "py0": 110, "py1": 420})

def item(it, i, total, numerar=True):
    if it.get("cena"):
        return item_cena(it, i, total, numerar)
    num = f'<div style="position:absolute;left:60px;top:170px;font:400 340px/1 Dela;color:rgba(255,74,54,.18);z-index:1">{i:02d}</div>' if numerar else ""
    fonte = f'<p style="font-size:30px;font-weight:700;color:#f4a9c0;margin-top:28px">Fonte: {e(it["fonte"])}</p>' if it.get("fonte") else ""
    inner = f"""{topo(f"{i+1}/{total}")}{num}
<div class="fitbox" style="position:absolute;left:72px;right:72px;top:300px;bottom:190px;display:flex;flex-direction:column;justify-content:flex-end;z-index:2">
 <div><span class="tag">{e(it.get("tag",""))}</span></div>
 <h2 data-fit="48" style="font:400 88px/1.06 Dela;letter-spacing:-1.5px;margin-top:30px">{e(it["titulo"])}</h2>
 <p data-fit="28" style="font-size:44px;line-height:1.42;color:#e2d6dc;margin-top:34px">{e(it.get("texto",""))}</p>
 {fonte}
</div>
{rodape()}"""
    return doc(inner, {"mx": 1010, "my": 120, "mr": 150, "mo": .55, "ro": .12, "np": 6, "seed": 3 + i, "py0": 140, "py1": 120})

def item_cena(it, i, total, numerar=True):
    """Slide de notícia com ilustração original no topo (campo "cena" do item)."""
    num = f'<span style="position:absolute;left:22px;top:18px;font:400 64px/1 Dela;color:#fff;background:rgba(15,13,16,.7);padding:10px 18px;border-radius:16px">{i:02d}</span>' if numerar else ""
    fonte = f'<p style="font-size:28px;font-weight:700;color:#f4a9c0;margin-top:22px">Fonte: {e(it["fonte"])}</p>' if it.get("fonte") else ""
    arte = desenhar_cena(it["cena"], seed=i)
    inner = f"""{topo(f"{i+1}/{total}")}
<div style="position:absolute;left:72px;top:156px;width:936px;height:470px;border-radius:32px;overflow:hidden;box-shadow:0 24px 60px rgba(0,0,0,.45);z-index:2">{arte}{num}
 <span style="position:absolute;right:18px;bottom:14px;font-size:20px;font-weight:700;color:#fff;opacity:.75;background:rgba(15,13,16,.5);padding:4px 12px;border-radius:999px">Arte: Mundo Anime</span></div>
<div class="fitbox" style="position:absolute;left:72px;right:72px;top:660px;bottom:150px;display:flex;flex-direction:column;justify-content:flex-start;z-index:2">
 <div><span class="tag">{e(it.get("tag",""))}</span></div>
 <h2 data-fit="44" style="font:400 70px/1.06 Dela;letter-spacing:-1.2px;margin-top:24px">{e(it["titulo"])}</h2>
 <p data-fit="26" style="font-size:38px;line-height:1.38;color:#e2d6dc;margin-top:22px">{e(it.get("texto",""))}</p>
 {fonte}
</div>
{rodape()}"""
    return doc(inner, {"mx": 1010, "my": 120, "mr": 120, "mo": .35, "ro": .08, "np": 4, "seed": 3 + i, "py0": 1180, "py1": 40})

def fim(p, total):
    f = p.get("fim") or {}
    tit = f.get("titulo", "Quer a notícia completa?")
    txt = f.get("texto", "Tudo detalhado no site, com o guia de mangás, a agenda da temporada e ideias de presente para fãs.")
    siga = f'<p style="font-size:38px;font-weight:700;margin-top:40px">Siga {e(INSTAGRAM)} para notícias de anime todo dia.</p>' if INSTAGRAM else '<p style="font-size:38px;font-weight:700;margin-top:40px">Siga a página para notícias de anime todo dia.</p>'
    inner = f"""{topo(f"{total}/{total}")}
<div class="fitbox" style="position:absolute;left:72px;right:72px;top:300px;bottom:180px;display:flex;flex-direction:column;justify-content:center;z-index:2">
 <h2 data-fit="56" style="font:400 96px/1.04 Dela;letter-spacing:-1.5px">{e(tit)}</h2>
 <p data-fit="30" style="font-size:42px;line-height:1.4;color:#e2d6dc;margin-top:34px">{e(txt)}</p>
 <div style="margin-top:46px;display:inline-flex;align-items:center;gap:18px;background:#f3ece4;color:#16121a;border-radius:20px;padding:22px 30px;width:max-content;font-size:40px;font-weight:700">🔗 Link na bio · {e(SITE)}</div>
 {siga}
</div>
{rodape("Salve e compartilhe")}"""
    return doc(inner, {"mx": 960, "my": 150, "mr": 210, "np": 8, "seed": 21, "py0": 140, "py1": 140})

# ---------- marca (foto de perfil e capas de destaques) ----------
def perfil():
    return f"""<!DOCTYPE html><html><head><meta charset="utf-8"><style>{FONT_CSS}
*{{margin:0;box-sizing:border-box}}html,body{{width:1080px;height:1080px;overflow:hidden;background:#0f0d10}}
.s{{position:relative;width:1080px;height:1080px;background:radial-gradient(circle at 50% 46%,#5a1620 0%,#1a0e14 55%,#0f0d10 80%)}}
svg{{position:absolute;inset:0}}
.hk{{position:absolute;left:50%;top:50%;width:520px;height:520px;margin:-260px 0 0 -260px;border-radius:110px;background:#ff4a36;color:#fff;display:grid;place-items:center;font:330px/1 Dela;transform:rotate(-6deg);box-shadow:0 30px 80px rgba(0,0,0,.45),inset 0 -14px 0 rgba(0,0,0,.12)}}
.hk span{{transform:translateY(-6px)}}
</style></head><body><div class="s">
<svg viewBox="0 0 1080 1080"><g stroke="#ff4a36" stroke-width="3" opacity=".28" id="r"></g><g fill="#f4a9c0" id="p"></g></svg>
<div class="hk"><span>ア</span></div></div>
<script>(()=>{{const NS="http://www.w3.org/2000/svg",r=document.getElementById("r"),p=document.getElementById("p");let s=5;const R=()=>(s=s*16807%2147483647)/2147483647;
for(let i=0;i<48;i++){{const a=i/48*Math.PI*2,l=document.createElementNS(NS,"line");l.setAttribute("x1",540+Math.cos(a)*400);l.setAttribute("y1",540+Math.sin(a)*400);l.setAttribute("x2",540+Math.cos(a)*(560+R()*200));l.setAttribute("y2",540+Math.sin(a)*(560+R()*200));r.appendChild(l)}}
for(const [x,y,k,rot] of [[205,250,1.9,30],[860,310,1.5,200],[880,780,2.1,120],[230,830,1.6,300],[540,150,1.2,80],[150,560,1.1,250],[940,560,1.3,10]]){{const e=document.createElementNS(NS,"path");e.setAttribute("d","M0 0c7-13 24-13 24 0s-17 17-24 0z");e.setAttribute("transform",`translate(${{x}} ${{y}}) rotate(${{rot}}) scale(${{k}})`);e.setAttribute("opacity",".85");p.appendChild(e)}}}})();
document.fonts.ready.then(()=>document.body.dataset.ok='1')</script></body></html>"""

def destaque(kanji, palavra, cor):
    return f"""<!DOCTYPE html><html><head><meta charset="utf-8"><style>{FONT_CSS}
*{{margin:0;box-sizing:border-box}}html,body{{width:1080px;height:1080px;overflow:hidden;background:#0f0d10}}
.s{{width:1080px;height:1080px;display:grid;place-items:center;background:radial-gradient(circle at 50% 50%,{cor} 0%,#1a0e14 62%,#0f0d10 85%)}}
.c{{text-align:center}}.k{{font:340px/1 Dela;color:#fff;text-shadow:0 12px 40px rgba(0,0,0,.4)}}
.w{{font:700 74px Zen;color:#f3ece4;margin-top:26px}}
</style></head><body><div class="s"><div class="c"><div class="k">{kanji}</div><div class="w">{e(palavra)}</div></div></div>
<script>document.fonts.ready.then(()=>document.body.dataset.ok='1')</script></body></html>"""

def story(kanji, palavra, cor, titulo, texto, cena_nome):
    """Story 1080x1920 para abrir cada Destaque."""
    arte = desenhar_cena(cena_nome, seed=9)
    return f"""<!DOCTYPE html><html><head><meta charset="utf-8"><style>{FONT_CSS}{BASE_CSS}
html,body{{width:1080px;height:1920px}}
.st{{position:relative;width:1080px;height:1920px;overflow:hidden;background:radial-gradient(ellipse at 50% 30%,{cor} 0%,#1a0e14 55%,#0f0d10 85%)}}
</style></head><body><div class="st">{topo()}
<div style="position:absolute;left:72px;top:230px;width:936px;height:470px;border-radius:36px;overflow:hidden;box-shadow:0 24px 60px rgba(0,0,0,.45)">{arte}</div>
<div style="position:absolute;left:72px;right:72px;top:780px;text-align:center">
 <div style="font:300px/1 Dela;color:#fff">{kanji}</div>
 <div class="tag" style="margin-top:30px;font-size:40px">{e(palavra)}</div>
 <h1 style="font:400 84px/1.05 Dela;margin-top:46px;letter-spacing:-1.5px">{e(titulo)}</h1>
 <p style="font-size:44px;line-height:1.4;color:#e2d6dc;margin-top:30px">{e(texto)}</p>
</div>
<div style="position:absolute;left:72px;right:72px;bottom:150px;background:#f3ece4;color:#16121a;border-radius:24px;padding:28px;text-align:center;font-size:42px;font-weight:700">🔗 {e(SITE)}</div>
</div><script>document.fonts.ready.then(()=>document.body.dataset.ok='1')</script></body></html>"""

STORIES = [
    ("story-noticias", "新", "Notícias", "#5a1620", "Notícias de anime todo dia", "Temporadas, filmes e anúncios explicados em português, direto ao ponto.", "cidade"),
    ("story-mangas", "漫", "Mangás", "#3a1a4a", "Guia de mangás", "Lançamentos no Brasil e o que ler primeiro, com sinopse sem spoiler.", "manga"),
    ("story-presentes", "贈", "Presentes", "#1f4a3a", "Presentes para fãs", "Ideias por faixa de preço para acertar no presente de quem ama anime.", "fantasia"),
    ("story-temporada", "季", "Temporada", "#4a3a14", "Agenda da temporada", "O que estreia, quando e onde assistir, atualizado no site.", "ceu"),
]

def gerar_stories(saida=None):
    saida = Path(saida) if saida else AQUI / "saida" / "stories"
    return renderizar([(n, story(*a)) for n, *a in STORIES], saida, (1080, 1920))

def renderizar(pags, saida, tam=(1080, 1350)):
    from playwright.sync_api import sync_playwright
    saida.mkdir(parents=True, exist_ok=True)
    arquivos = []
    with sync_playwright() as pw:
        b = pw.chromium.launch(args=["--allow-file-access-from-files"])
        pg = b.new_page(viewport={"width": tam[0], "height": tam[1]})
        for nome, htmldoc in pags:
            tmp = saida / f".{nome}.html"
            tmp.write_text(htmldoc, encoding="utf8")
            pg.goto(tmp.as_uri())
            pg.wait_for_function("document.body.dataset.ok==='1'", timeout=15000)
            pg.wait_for_timeout(150)
            out = saida / f"{nome}.png"
            pg.screenshot(path=str(out))
            tmp.unlink()
            arquivos.append(out)
        b.close()
    return arquivos

def gerar_post(arq_json, saida=None):
    p = json.loads(Path(arq_json).read_text(encoding="utf8"))
    saida = Path(saida) if saida else AQUI / "saida" / Path(arq_json).stem
    itens = p["itens"]
    total = len(itens) + 2
    pags = [("01", capa(p, total))]
    for i, it in enumerate(itens, start=1):
        pags.append((f"{i+1:02d}", item(it, i, total, numerar=p.get("tipo") == "lista")))
    pags.append((f"{total:02d}", fim(p, total)))
    arqs = renderizar(pags, saida)
    tags = " ".join("#" + h.lstrip("#") for h in p.get("hashtags", []))
    (saida / "legenda.txt").write_text(p.get("legenda", "").strip() + ("\n\n" + tags if tags else "") + "\n", encoding="utf8")
    if p.get("musica"):
        (saida / "musica.txt").write_text(p["musica"].strip() + "\n", encoding="utf8")
    return arqs

def gerar_marca(saida=None):
    saida = Path(saida) if saida else AQUI / "saida" / "marca"
    pags = [("perfil", perfil()), ("destaque-noticias", destaque("新", "Notícias", "#5a1620")),
            ("destaque-mangas", destaque("漫", "Mangás", "#3a1a4a")), ("destaque-presentes", destaque("贈", "Presentes", "#1f4a3a")),
            ("destaque-temporada", destaque("季", "Temporada", "#4a3a14"))]
    return renderizar(pags, saida, (1080, 1080))

if __name__ == "__main__":
    if len(sys.argv) < 2: print(__doc__); sys.exit(1)
    if sys.argv[1] == "--stories":
        print("\n".join(map(str, gerar_stories(sys.argv[2] if len(sys.argv) > 2 else None))))
    elif sys.argv[1] == "--marca":
        print("\n".join(map(str, gerar_marca(sys.argv[2] if len(sys.argv) > 2 else None))))
    else:
        print("\n".join(map(str, gerar_post(sys.argv[1], sys.argv[2] if len(sys.argv) > 2 else None))))
