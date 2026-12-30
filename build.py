#!/usr/bin/env python3
"""Gera o site Mundo Anime a partir de data.json e index.template.html.
Uso: python3 build.py <pasta_saida>
Cria index.html, uma página por notícia (/noticias/), uma por mangá essencial (/mangas/),
páginas Sobre/Contato/Privacidade, sitemap.xml, robots.txt e o arquivo de verificação do Google."""
import json, re, sys, os, unicodedata, html, shutil

BASE = "https://mundoanime-br.netlify.app"
AMZ_TAG = "mundoanime08-20"
GOAT = '<script data-goatcounter="https://mundoanime.goatcounter.com/count" async src="https://gc.zgo.at/count.js"></script>'
HERE = os.path.dirname(os.path.abspath(__file__))
OUT = sys.argv[1] if len(sys.argv) > 1 else os.path.join(HERE, "dist")
MESES = {"jan":"janeiro","fev":"fevereiro","mar":"março","abr":"abril","mai":"maio","jun":"junho","jul":"julho","ago":"agosto","set":"setembro","out":"outubro","nov":"novembro","dez":"dezembro"}
MES_N = {k:i+1 for i,k in enumerate(MESES)}

d = json.load(open(os.path.join(HERE, "data.json"), encoding="utf8"))
tpl = open(os.path.join(HERE, "index.template.html"), encoding="utf8").read()
e = html.escape

def slug(t):
    t = unicodedata.normalize("NFKD", t).encode("ascii", "ignore").decode().lower()
    t = re.sub(r"[^a-z0-9]+", "-", t).strip("-")
    return t[:70].rstrip("-")

def amz(q):
    from urllib.parse import quote
    return f"https://www.amazon.com.br/s?k={quote(q)}&tag={AMZ_TAG}"

def ano(item):  # notícias de jan-nov sem ano explícito ficam em 2027 se o mês for menor que o atual do arquivo
    y = int(d["lastmod"][:4]); m = MES_N.get(item[1], 12)
    return y if m <= int(d["lastmod"][5:7]) else y - 1

def iso(item):
    return f"{ano(item)}-{MES_N.get(item[1],12):02d}-{int(item[0]):02d}"

# ---------- slugs (únicos) ----------
usados = set()
def uslug(t):
    s = slug(t) or "item"; b = s; i = 2
    while s in usados: s = f"{b}-{i}"; i += 1
    usados.add(s); return s

def chave(r): return (ano(r), MES_N.get(r[1], 12), int(r[0]))
# A ordem de N e MN em data.json é editorial: o 1º item de N vira a manchete da home.
anime = [r + [uslug(r[3])] for r in d["N"]]
manga = [r + [uslug(r[3])] for r in d["MN"]]
arq_anime = [r + [uslug(r[3])] for r in d.get("ARQ", [])]
arq_manga = [r + [uslug(r[3])] for r in d.get("ARQ_MN", [])]
todas = [(r, "Anime") for r in anime + arq_anime] + [(r, "Mangá") for r in manga + arq_manga]
todas.sort(key=lambda x: chave(x[0]), reverse=True)

mg_src = re.search(r"const MG=(\[\n.*?\]\]);", tpl, re.S).group(1)
MG = json.loads(mg_src)
MG = [m[:5] + ["manga-" + slug(m[0])] for m in MG]

# ---------- página inicial ----------
def js(v): return json.dumps(v, ensure_ascii=False)
def put(pat, new):
    global tpl
    m = re.search(pat, tpl, re.S); assert m, pat
    tpl = tpl[:m.start()] + new + tpl[m.end():]
put(r"const N=\[\n.*?\]\];", "const N=[\n" + ",\n".join(js([*r[:7], r[8]]) for r in anime) + "];")
put(r"const MN=\[\n.*?\]\];", "const MN=[\n" + ",\n".join(js([*r[:7], r[8]]) for r in manga) + "];")
put(r"const BR=\[\n.*?\]\];", "const BR=[\n" + ",\n".join(js(r) for r in d["BR"]) + "];")
put(r"const C=\[.*?\]\];", "const C=" + js(d["C"]) + ";")
put(r"const MG=\[\n.*?\]\];", "const MG=[\n" + ",\n".join(js(m) for m in MG) + "];")
tpl = re.sub(r"Atualizado em \d+ de \w+ de \d{4}", "Atualizado em " + d["atualizado"], tpl)

IG = d.get("INSTAGRAM", "").strip().lstrip("@")
IG_LINK = f'<a href="https://www.instagram.com/{e(IG)}/" target="_blank" rel="noopener">Instagram @{e(IG)}</a>' if IG else ""

# ---------- caixa de apoio por Pix ----------
PIX = d.get("PIX", "").strip()
PIX_BOX = "" if not PIX else f"""<section class="pix" aria-label="Apoie o Mundo Anime"><style>.pix{{max-width:1000px;margin:0 auto 28px;padding:20px;border:1px solid #332c38;border-radius:14px;background:linear-gradient(150deg,#2a0f14,#1e1a22 70%);display:flex;flex-wrap:wrap;gap:14px 24px;align-items:center;justify-content:space-between}}.pix h2{{font-family:"Dela Gothic One",sans-serif;font-weight:400;font-size:22px;margin:0 0 4px;color:#f3ece4}}.pix p{{margin:0;color:#b3a9b6;font-size:15px;max-width:52ch}}.pix .k{{display:flex;flex-wrap:wrap;gap:8px;align-items:center}}.pix code{{font-size:14px;background:#0f0d10;color:#f3ece4;border:1px solid #332c38;border-radius:8px;padding:10px 12px;overflow-wrap:anywhere}}.pix button{{min-height:44px;padding:0 18px;border:0;border-radius:10px;background:#32bcad;color:#06201d;font:inherit;font-weight:700;cursor:pointer}}</style>
<div><h2>Apoie o Mundo Anime</h2><p>Curte o site? Qualquer valor por Pix ajuda a manter as notícias saindo. Chave aleatória:</p></div>
<div class="k"><code id="pixk">{PIX}</code><button type="button" onclick="(navigator.clipboard?navigator.clipboard.writeText('{PIX}'):Promise.reject()).then(()=>{{this.textContent='Chave copiada!'}},()=>{{const r=document.createRange();r.selectNodeContents(document.getElementById('pixk'));const s=getSelection();s.removeAllRanges();s.addRange(r);this.textContent='Selecionada: copie'}})">Copiar chave Pix</button></div></section>"""
tpl = tpl.replace("<!--PIX-->", PIX_BOX)
tpl = tpl.replace("<!--IG-->", (" · " + IG_LINK) if IG else "")

shutil.rmtree(OUT, ignore_errors=True)
os.makedirs(OUT + "/noticias"); os.makedirs(OUT + "/mangas")
open(OUT + "/index.html", "w", encoding="utf8").write(tpl)

# ---------- modelo das páginas internas ----------
CSS = """:root{color-scheme:dark;--bg:#0f0d10;--bg2:#17141a;--panel:#1e1a22;--line:#332c38;--ink:#f3ece4;--mute:#b3a9b6;--red:#ff4a36;--pink:#f4a9c0}
*{box-sizing:border-box;min-width:0}body{margin:0;background:var(--bg);color:var(--ink);font:17px/1.65 "Zen Kaku Gothic New",system-ui,sans-serif}
a{color:var(--pink)}h1,h2,h3{font-family:"Dela Gothic One","Zen Kaku Gothic New",sans-serif;font-weight:400;line-height:1.1;margin:0}
h1{font-size:clamp(30px,5vw,46px);text-wrap:balance}h2{font-size:24px;margin-top:36px}
.nav{border-bottom:1px solid var(--line);background:var(--bg)}.nav div{max-width:1000px;margin:0 auto;padding:12px 16px;display:flex;gap:18px;align-items:center;flex-wrap:wrap}
.logo{display:flex;align-items:center;gap:10px;text-decoration:none;color:var(--ink);font-family:"Dela Gothic One",sans-serif;font-size:20px}
.hanko{width:32px;height:32px;border-radius:7px;background:var(--red);color:#fff;display:grid;place-items:center;font-size:14px;transform:rotate(-6deg)}
.nav nav{display:flex;gap:4px;flex-wrap:wrap;margin-left:auto}.nav nav a{color:var(--mute);text-decoration:none;padding:8px 10px;border-radius:8px;font-size:15px}.nav nav a:hover{background:var(--panel);color:var(--ink)}
main{max-width:760px;margin:0 auto;padding:40px 16px 60px}.tag{display:inline-block;font-size:13px;font-weight:700;padding:3px 10px;border-radius:999px;background:var(--red);color:#fff;margin-bottom:14px}
.meta{color:var(--mute);font-size:15px;margin:12px 0 24px}.lead{font-size:20px;color:#e2d6dc}
.box{background:var(--panel);border:1px solid var(--line);border-radius:14px;padding:18px 20px;margin:28px 0}
.buy{display:inline-flex;align-items:center;min-height:44px;padding:0 16px;border-radius:10px;background:#ff9900;color:#16121a;font-weight:700;text-decoration:none}
.list{list-style:none;padding:0;margin:0;border-top:1px solid var(--line)}.list li{padding:14px 0;border-bottom:1px solid var(--line)}.list a{color:var(--ink);text-decoration:none;font-weight:700}.list a:hover{color:var(--pink)}.list small{display:block;color:var(--mute);font-size:14px;font-weight:400}
.st{display:inline-block;font-size:13px;font-weight:700;padding:2px 10px;border-radius:999px;background:#173d2a;color:#7fe0a0}
dl{display:grid;grid-template-columns:auto 1fr;gap:6px 18px}dt{color:var(--mute)}dd{margin:0}
label{display:block;font-weight:700;margin:16px 0 6px}input,textarea{width:100%;font:inherit;font-size:16px;color:var(--ink);background:var(--panel);border:1px solid var(--line);border-radius:10px;padding:12px 14px}
textarea{min-height:160px}button{margin-top:18px;min-height:46px;padding:0 22px;border:0;border-radius:10px;background:var(--red);color:#fff;font:inherit;font-weight:700;cursor:pointer}
:focus-visible{outline:3px solid var(--pink);outline-offset:3px}
.capa{float:right;margin:0 0 16px 24px;max-width:180px}.capa img{display:block;max-width:100%;height:auto;border-radius:8px;box-shadow:0 10px 30px rgba(0,0,0,.5)}.capa iframe{max-width:100%;border-radius:8px}@media(max-width:560px){.capa{float:none;margin:0 auto 18px;text-align:center}}
.share{display:flex;flex-wrap:wrap;align-items:center;gap:10px;margin:22px 0}.share a,.share button{display:inline-flex;align-items:center;min-height:44px;padding:0 16px;border-radius:10px;font:inherit;font-size:15px;font-weight:700;text-decoration:none;cursor:pointer;border:0}.share .wa{background:#25d366;color:#06281a}.share .cp{background:var(--panel);color:var(--ink);border:1px solid var(--line)}
footer{border-top:1px solid var(--line);color:var(--mute);font-size:14px}footer div{max-width:1000px;margin:0 auto;padding:28px 16px;display:flex;flex-wrap:wrap;gap:8px 18px}footer a{color:var(--mute)}"""

def compartilhar(path, titulo):
    from urllib.parse import quote
    u = BASE + path
    return (f'<div class="share"><a class="wa" href="https://wa.me/?text={quote(titulo + " " + u)}" target="_blank" rel="noopener">'
            f'Compartilhar no WhatsApp</a><button type="button" class="cp" data-u="{e(u)}">Copiar link</button></div>')

def page(path, title, desc, body, extra_head="", og_type="website"):
    url = BASE + path
    doc = f"""<!DOCTYPE html>
<html lang="pt-BR"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">
<title>{e(title)} | Mundo Anime</title>
<meta name="description" content="{e(desc)}">
<link rel="canonical" href="{url}">
<meta name="robots" content="index, follow">
<meta property="og:type" content="{og_type}"><meta property="og:locale" content="pt_BR"><meta property="og:site_name" content="Mundo Anime">
<meta property="og:title" content="{e(title)}"><meta property="og:description" content="{e(desc)}"><meta property="og:url" content="{url}">
<meta property="og:image" content="{BASE}/og.jpg"><meta property="og:image:width" content="1200"><meta property="og:image:height" content="630">
<meta name="twitter:card" content="summary_large_image"><meta name="twitter:image" content="{BASE}/og.jpg">
<meta name="theme-color" content="#0f0d10">
<link rel="icon" href="data:image/svg+xml,%3Csvg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 64 64'%3E%3Crect width='64' height='64' rx='14' fill='%23ff4a36'/%3E%3Ctext x='32' y='45' font-size='36' text-anchor='middle' fill='white'%3E%E3%82%A2%3C/text%3E%3C/svg%3E">
<link rel="preconnect" href="https://fonts.googleapis.com"><link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link href="https://fonts.googleapis.com/css2?family=Dela+Gothic+One&family=Zen+Kaku+Gothic+New:wght@400;700&display=swap" rel="stylesheet">
<style>{CSS}</style>{extra_head}
{GOAT}
</head><body>
<header class="nav"><div><a class="logo" href="/"><span class="hanko">ア</span>Mundo Anime</a>
<nav><a href="/#noticias">Notícias</a><a href="/noticias/">Arquivo</a><a href="/mangas/">Mangás</a><a href="/presentes.html">Presentes</a><a href="/#catalogo">Catálogo</a><a href="/#comecar">Por onde começar</a></nav></div></header>
<main>
{body}
</main>
<footer>{PIX_BOX}<div><span>Mundo Anime · um guia de fã para fã</span><a href="/presentes.html">Presentes</a><a href="/sobre.html">Sobre</a><a href="/contato.html">Contato</a><a href="/privacidade.html">Política de Privacidade</a>
{IG_LINK}<span>Como Associado da Amazon, o Mundo Anime ganha com compras qualificadas.</span></div></footer>
<script>document.querySelectorAll(".cp").forEach(b=>b.addEventListener("click",()=>{{(navigator.clipboard?navigator.clipboard.writeText(b.dataset.u):Promise.reject()).then(()=>{{b.textContent="Link copiado!"}},()=>{{prompt("Copie o link:",b.dataset.u)}})}}))</script>
</body></html>"""
    p = OUT + path + ("index.html" if path.endswith("/") else "")
    os.makedirs(os.path.dirname(p), exist_ok=True)
    open(p, "w", encoding="utf8").write(doc)
    return path

urls = [("/", d["lastmod"])]

# ---------- páginas de notícia ----------
def outras(atual, n=5):
    li = [r for r, _ in todas if r[-1] != atual[-1]][:n]
    return "".join(f'<li><a href="/noticias/{r[-1]}.html">{e(r[3])}</a><small>{e(r[0])} de {MESES.get(r[1], r[1])}</small></li>' for r in li)

for r, area in todas:
    dia, mes, tag, tit, res, fonte, link, texto, sl = r
    data_ext = f"{int(dia)} de {MESES.get(mes, mes)} de {ano(r)}"
    corpo = f"<p>{e(texto)}</p>" if texto else ""
    ld = {"@context":"https://schema.org","@type":"NewsArticle","headline":tit,"datePublished":iso(r),"inLanguage":"pt-BR",
          "image":[BASE+"/og.jpg"],"author":{"@type":"Organization","name":"Mundo Anime"},"publisher":{"@type":"Organization","name":"Mundo Anime"},
          "mainEntityOfPage":f"{BASE}/noticias/{sl}.html","isBasedOn":link}
    body = f"""<article><span class="tag">{e(area)} · {e(tag)}</span>
<h1>{e(tit)}</h1>
<p class="meta">Publicado em {data_ext} · Fonte: <a href="{e(link)}" rel="noopener">{e(fonte)}</a></p>
<p class="lead">{e(res)}</p>
{corpo}
{compartilhar(f"/noticias/{sl}.html", tit)}
<div class="box"><p style="margin:0 0 12px">Quer ler a matéria original, com todos os detalhes?</p><a href="{e(link)}" rel="noopener">Ler em {e(fonte)} →</a></div>
<h2>Outras notícias</h2><ul class="list">{outras(r)}</ul>
<p style="margin-top:24px"><a href="/noticias/">Ver todas as notícias</a></p></article>"""
    page(f"/noticias/{sl}.html", tit, res[:155], body, f'<script type="application/ld+json">{json.dumps(ld, ensure_ascii=False)}</script>', "article")
    urls.append((f"/noticias/{sl}.html", iso(r)))

lista = "".join(f'<li><a href="/noticias/{r[-1]}.html">{e(r[3])}</a><small>{e(a)} · {int(r[0])} de {MESES.get(r[1], r[1])} · {e(r[5])}</small></li>' for r, a in todas)
page("/noticias/", "Todas as notícias de anime e mangá", "Arquivo de notícias de anime e mangá do Mundo Anime, em português.",
     f'<h1>Todas as notícias</h1><p class="meta">Atualizado em {e(d["atualizado"])}</p><ul class="list">{lista}</ul>')
urls.append(("/noticias/", d["lastmod"]))

# ---------- capas oficiais da Amazon (código do SiteStripe colado em data.json, chave "CAPAS") ----------
OK_HOSTS = ("amazon.com.br", "amzn.to", "media-amazon.com", "amazon-adsystem.com", "ssl-images-amazon.com")
def capa(nome):
    c = (d.get("CAPAS") or {}).get(nome, "")
    if not c: return ""
    hosts = re.findall(r'(?:src|href)\s*=\s*["\']https?://([^/"\']+)', c)
    if not hosts or any(not h.endswith(OK_HOSTS) for h in hosts) or re.search(r"<script|on\w+\s*=", c, re.I):
        print("AVISO: capa ignorada (código fora da Amazon):", nome); return ""
    return f'<figure class="capa">{c}</figure>'

# ---------- páginas de mangá ----------
STL = {"on": "Em publicação", "end": "Finalizado", "hia": "Em hiato"}
for m in MG:
    nome, autor, per, rev, st, sl = m
    sin = d["SIN"].get(nome, "")
    desc = f"{nome}, mangá de {autor} ({per}), publicado na {rev}. Sinopse, situação e onde comprar no Brasil."
    body = f"""<article><span class="tag">Mangá essencial</span>
<h1>{e(nome)}</h1>
<p class="meta">de {e(autor)}</p>
<p class="lead">{e(sin)}</p>
{compartilhar(f"/mangas/{sl}.html", f"{nome}: sinopse e onde comprar o mangá")}
{capa(nome)}<div class="box"><dl><dt>Autor</dt><dd>{e(autor)}</dd><dt>Período</dt><dd>{e(per)}</dd><dt>Revista</dt><dd>{e(rev)}</dd><dt>Situação</dt><dd><span class="st">{STL[st]}</span></dd></dl></div>
<div class="box"><p style="margin:0 0 12px">Os volumes de {e(nome)} saem no Brasil em edições nacionais. Veja preços e volumes disponíveis:</p>
<a class="buy" href="{amz(nome + ' mangá')}" target="_blank" rel="sponsored nofollow noopener">Ver {e(nome)} na Amazon</a>
<p style="font-size:13px;color:var(--mute);margin:10px 0 0">Link de afiliado: o Mundo Anime ganha uma pequena comissão, e o preço para você não muda.</p></div>
<h2>Outros mangás essenciais</h2><ul class="list">{"".join([f'<li><a href="/mangas/{x[5]}.html">{e(x[0])}</a><small>{e(x[1])}</small></li>' for x in MG if x[5] != sl][:6])}</ul>
<p style="margin-top:24px"><a href="/mangas/">Ver o guia completo de mangás</a></p></article>"""
    page(f"/mangas/{sl}.html", f"{nome}: sinopse, autor e onde comprar o mangá", desc, body)
    urls.append((f"/mangas/{sl}.html", d["lastmod"]))

ml = "".join(f'<li><a href="/mangas/{m[5]}.html">{e(m[0])}</a><small>{e(m[1])} · {e(m[2])} · {STL[m[4]]}</small></li>' for m in MG)
page("/mangas/", "Guia de mangás essenciais", "Os mangás que todo leitor acaba encontrando: sinopse, autor, situação e onde comprar no Brasil.",
     f'<h1>Guia de mangás essenciais</h1><p class="lead">Do clássico ao atual: as obras que todo leitor acaba encontrando.</p><ul class="list">{ml}</ul>')
urls.append(("/mangas/", d["lastmod"]))

# ---------- página de presentes ----------
def amzf(q, ate=None, de=None):
    from urllib.parse import quote
    u = f"https://www.amazon.com.br/s?k={quote(q)}&tag={AMZ_TAG}"
    if ate or de: u += "&rh=" + quote(f"p_36:{(de or 0)*100 if de else ''}-{ate*100 if ate else ''}")
    return u
PRES = d.get("PRESENTES", [])
def card(it):
    t, txt, q, de, ate = it
    return f'''<li><a href="{e(amzf(q, ate, de))}" target="_blank" rel="sponsored nofollow noopener">{e(t)}</a><small>{e(txt)}</small></li>'''
secs = "".join(f'<h2>{e(sec["titulo"])}</h2><p>{e(sec["texto"])}</p><ul class="list">{"".join(card(i) for i in sec["itens"])}</ul>' for sec in PRES)
if PRES:
    page("/presentes.html", "Presentes para quem ama anime: ideias de mangás, artbooks e colecionáveis",
         "Ideias de presente para fãs de anime e mangá, por faixa de preço: volumes 1 de séries famosas, edições de luxo, artbooks, guias e colecionáveis.",
         f'''<h1>Presentes para quem ama anime</h1>
<p class="lead">Ideias para acertar no presente de um fã de anime e mangá, separadas por faixa de preço. Os links abrem a busca na Amazon já filtrada.</p>
<p class="meta">Os preços mudam o tempo todo na Amazon: as faixas servem de guia. Os links são de afiliado, e o preço para você não muda.</p>
{secs}
{compartilhar("/presentes.html", "Ideias de presente para quem ama anime")}
<div class="box"><p style="margin:0">Não sabe o que a pessoa já leu? Veja o <a href="/mangas/">guia de mangás essenciais</a> ou a seção <a href="/#comecar">Por onde começar</a>.</p></div>''')
    urls.append(("/presentes.html", d["lastmod"]))

# ---------- páginas institucionais ----------
page("/sobre.html", "Sobre o Mundo Anime", "Quem faz o Mundo Anime, um guia de animes e mangás em português feito de fã para fã.", """<h1>Sobre o Mundo Anime</h1>
<p class="lead">O Mundo Anime é um guia de animes e mangás em português, feito de fã para fã.</p>
<p>Aqui você encontra as notícias da semana, a agenda da temporada, os lançamentos de mangá no Brasil, um guia de mangás essenciais, a história da animação japonesa, os gêneros, os grandes estúdios, um glossário e sugestões de por onde começar.</p>
<h2>Como as notícias são feitas</h2>
<p>As notícias são atualizadas a cada três dias, a partir de fontes especializadas como Anime Corner, Anime News Network, Crunchyroll News, Critical Hits e os anúncios das próprias editoras. Os textos são escritos com nossas próprias palavras, e toda notícia leva o link da fonte original.</p>
<h2>Como o site se mantém</h2>
<p>Alguns botões levam a produtos na Amazon. Como Associado da Amazon, o Mundo Anime ganha com compras qualificadas, e o preço para você continua o mesmo. Nomes de obras, personagens e estúdios pertencem aos seus donos.</p>
<p>Encontrou um erro ou quer sugerir uma pauta? <a href="/contato.html">Fale com a gente</a>.</p>""")
page("/contato.html", "Contato", "Fale com o Mundo Anime: correções, sugestões de pauta e parcerias.", """<h1>Contato</h1>
<p class="lead">Viu um erro, quer sugerir uma notícia ou propor uma parceria? Mande sua mensagem.</p>
<form name="contato" method="POST" action="/obrigado.html" data-netlify="true" netlify-honeypot="campo-bot">
<input type="hidden" name="form-name" value="contato">
<p hidden><label>Não preencha: <input name="campo-bot"></label></p>
<label for="nome">Nome</label><input id="nome" name="nome" required autocomplete="name">
<label for="email">E-mail</label><input id="email" name="email" type="email" required autocomplete="email">
<label for="assunto">Assunto</label><input id="assunto" name="assunto">
<label for="msg">Mensagem</label><textarea id="msg" name="mensagem" required></textarea>
<button type="submit">Enviar mensagem</button>
</form>
<p class="meta" style="margin-top:20px">Usamos seu e-mail só para responder a esta mensagem. Veja a <a href="/privacidade.html">Política de Privacidade</a>.</p>""")
page("/obrigado.html", "Mensagem enviada", "Sua mensagem foi enviada ao Mundo Anime.", """<h1>Mensagem enviada!</h1>
<p class="lead">Obrigado por escrever. Vamos ler sua mensagem e, se precisar, respondemos pelo e-mail que você informou.</p>
<p><a href="/">Voltar para o início</a></p>""")
page("/privacidade.html", "Política de Privacidade", "Como o Mundo Anime trata dados de visitantes: contador de visitas sem cookies, formulário de contato e links de afiliado.", f"""<h1>Política de Privacidade</h1>
<p class="meta">Última atualização: {e(d["atualizado"])}</p>
<p class="lead">O Mundo Anime coleta o mínimo de informação possível. Esta página explica o que acontece com os seus dados, conforme a Lei Geral de Proteção de Dados (LGPD).</p>
<h2>Contador de visitas</h2>
<p>Usamos o GoatCounter para contar visitas. Ele não usa cookies, não cria perfis e não identifica você: registra só dados gerais, como a página visitada, o site de origem, o tipo de navegador e o país aproximado.</p>
<h2>Formulário de contato</h2>
<p>Se você nos escrever pela página de <a href="/contato.html">Contato</a>, recebemos o nome, o e-mail e a mensagem que você enviar. Usamos esses dados só para responder e não os repassamos a ninguém. O formulário é processado pela Netlify, empresa que hospeda o site.</p>
<h2>Links da Amazon</h2>
<p>Alguns botões levam à Amazon.com.br com o nosso código de associado. Como Associado da Amazon, ganhamos com compras qualificadas. Ao clicar, você passa a seguir a política de privacidade e os cookies da própria Amazon.</p>
<h2>Hospedagem e fontes</h2>
<p>O site é hospedado pela Netlify, e as fontes vêm do Google Fonts. Como em qualquer site, esses serviços recebem dados técnicos da conexão, como o endereço IP.</p>
<h2>Seus direitos</h2>
<p>Você pode pedir para ver, corrigir ou apagar qualquer dado que tenha nos enviado. Basta escrever pela página de <a href="/contato.html">Contato</a>.</p>""")
urls += [("/sobre.html", d["lastmod"]), ("/contato.html", d["lastmod"]), ("/privacidade.html", d["lastmod"])]

# ---------- arquivos de apoio ----------
open(OUT + "/sitemap.xml", "w", encoding="utf8").write('<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n' +
    "".join(f"  <url><loc>{BASE}{u}</loc><lastmod>{lm}</lastmod></url>\n" for u, lm in urls) + "</urlset>\n")
open(OUT + "/robots.txt", "w").write(f"User-agent: *\nAllow: /\n\nSitemap: {BASE}/sitemap.xml\n")
open(OUT + "/googleeb5c7ef29eda908f.html", "w").write("google-site-verification: googleeb5c7ef29eda908f.html")
import base64
if os.path.exists(os.path.join(HERE, "og.jpg")): shutil.copy(os.path.join(HERE, "og.jpg"), OUT + "/og.jpg")
elif os.path.exists(os.path.join(HERE, "og.b64.txt")): open(OUT + "/og.jpg", "wb").write(base64.b64decode(open(os.path.join(HERE, "og.b64.txt")).read()))
else: print("AVISO: og.jpg ausente")
print(f"{len(urls)} páginas no sitemap -> {OUT}")
