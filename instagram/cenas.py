"""Ilustrações originais do Mundo Anime (SVG), uma por tema de notícia.

São cenas genéricas, feitas aqui, sem personagens, logotipos ou elementos marcantes de obras reais:
servem de clima para a notícia (ex.: "mar" para uma aventura no oceano, "espadas" para ação com samurais).
Use no JSON do post:  "cena": "mar"  em cada item.
"""
import random

W, H = 936, 470
CENAS = ["ceu", "mar", "espadas", "magia", "espaco", "cidade", "escola", "esporte",
         "romance", "terror", "fantasia", "manga", "filme", "misterio"]


def _grad(id_, *cores, vert=True):
    pts = "".join(f'<stop offset="{i/(len(cores)-1):.2f}" stop-color="{c}"/>' for i, c in enumerate(cores))
    xy = 'x1="0" y1="0" x2="0" y2="1"' if vert else 'x1="0" y1="0" x2="1" y2="0"'
    return f'<linearGradient id="{id_}" {xy}>{pts}</linearGradient>'


def _estrelas(r, n, y1=H, cor="#fff"):
    return "".join(f'<circle cx="{r.uniform(0,W):.0f}" cy="{r.uniform(0,y1):.0f}" r="{r.uniform(.8,2.6):.1f}" fill="{cor}" opacity="{r.uniform(.3,.95):.2f}"/>' for _ in range(n))


def _petalas(r, n, cor="#f4a9c0"):
    return "".join(f'<path d="M0 0c6-11 20-11 20 0s-14 14-20 0z" fill="{cor}" opacity="{r.uniform(.45,.9):.2f}" transform="translate({r.uniform(0,W):.0f} {r.uniform(0,H):.0f}) rotate({r.uniform(0,360):.0f}) scale({r.uniform(.8,1.6):.2f})"/>' for _ in range(n))


def _chuva(r, n, cor="#cfd8ff", op=.35):
    s = ""
    for _ in range(n):
        x, y, L = r.uniform(-40, W), r.uniform(-40, H), r.uniform(18, 46)
        s += f'<line x1="{x:.0f}" y1="{y:.0f}" x2="{x-L*.3:.0f}" y2="{y+L:.0f}" stroke="{cor}" stroke-width="2" opacity="{op}"/>'
    return s


def _predios(r, base, hmin, hmax, cor, janela=None, densidade=.35):
    s, x = "", -10
    while x < W:
        w, h = r.uniform(50, 110), r.uniform(hmin, hmax)
        s += f'<rect x="{x:.0f}" y="{base-h:.0f}" width="{w:.0f}" height="{h+5:.0f}" fill="{cor}"/>'
        if janela:
            for wy in range(int(base - h + 14), int(base - 10), 22):
                for wx in range(int(x + 10), int(x + w - 12), 18):
                    if r.random() < densidade:
                        s += f'<rect x="{wx}" y="{wy}" width="8" height="11" fill="{janela}" opacity="{r.uniform(.5,1):.2f}"/>'
        x += w + r.uniform(2, 10)
    return s


def cena(nome, seed=1):
    r = random.Random(f"{nome}-{seed}")
    d, c = "", ""
    if nome == "ceu":  # céu de fim de tarde, nuvens enormes e um cometa
        d = _grad("g", "#2a1b5e", "#8a3b78", "#ff8a5c", "#ffd29a")
        c = '<rect width="100%" height="100%" fill="url(#g)"/>' + _estrelas(r, 50, 180)
        c += '<path d="M120 60 L620 210" stroke="#fff" stroke-width="5" stroke-linecap="round" opacity=".9"/><path d="M60 40 L600 205" stroke="#ffe6c4" stroke-width="18" stroke-linecap="round" opacity=".18"/><circle cx="625" cy="212" r="9" fill="#fff"/>'
        for x, y, k in [(150, 330, 1.3), (520, 300, 1.7), (840, 350, 1.2)]:
            c += f'<g fill="#fff3ea" opacity=".85" transform="translate({x} {y}) scale({k})"><ellipse cx="0" cy="0" rx="110" ry="42"/><ellipse cx="-50" cy="-28" rx="60" ry="46"/><ellipse cx="40" cy="-40" rx="70" ry="58"/></g>'
        c += _predios(r, H, 30, 120, "#2a1830")
    elif nome == "mar":  # pôr do sol no oceano com um veleiro
        d = _grad("g", "#3b1236", "#c23a3a", "#ff9a5a") + _grad("m", "#5a1f3a", "#1b0f22")
        c = '<rect width="100%" height="100%" fill="url(#g)"/><circle cx="640" cy="270" r="110" fill="#ffd08a"/><rect y="270" width="100%" height="200" fill="url(#m)"/>'
        for i in range(9):
            y = 290 + i * 20
            c += f'<path d="M0 {y} ' + " ".join(f"q 30 -8 60 0" for _ in range(17)) + f'" stroke="#ff9a7a" stroke-width="2.5" fill="none" opacity="{.6 - i*.05:.2f}"/>'
        c += '<g transform="translate(250 205)" fill="#1b0f22"><path d="M0 80 L130 80 L110 104 L22 104 Z"/><rect x="62" y="-40" width="6" height="122"/><path d="M70 -36 L70 74 L128 74 Z"/><path d="M60 -20 L60 74 L12 74 Z" opacity=".85"/></g>'
        for x, y in [(120, 90), (170, 70), (760, 120)]:
            c += f'<path d="M{x} {y} q12 -12 24 0 q12 -12 24 0" stroke="#1b0f22" stroke-width="4" fill="none"/>'
    elif nome == "espadas":  # duas espadas cruzadas diante da lua
        d = _grad("g", "#14081a", "#3a0f1c", "#16101a")
        c = '<rect width="100%" height="100%" fill="url(#g)"/>' + _estrelas(r, 40) + '<circle cx="468" cy="210" r="150" fill="#ff4a36" opacity=".25"/><circle cx="468" cy="210" r="120" fill="#ffb59a"/>'
        for rot in (-38, 38):
            c += f'<g transform="translate(468 250) rotate({rot})"><rect x="-6" y="-230" width="12" height="300" rx="3" fill="#e8e6f0"/><path d="M-6 -230 L0 -258 L6 -230 Z" fill="#e8e6f0"/><ellipse cx="0" cy="74" rx="32" ry="10" fill="#1b0f22" stroke="#ff4a36" stroke-width="4"/><rect x="-8" y="80" width="16" height="90" rx="4" fill="#ff4a36"/></g>'
        c += _petalas(r, 18)
    elif nome == "magia":  # círculo mágico brilhando
        d = '<radialGradient id="g" cx=".5" cy=".5" r=".7"><stop offset="0" stop-color="#4a1f6e"/><stop offset="1" stop-color="#0f0a18"/></radialGradient>'
        c = '<rect width="100%" height="100%" fill="url(#g)"/>' + _estrelas(r, 70, cor="#d8c2ff")
        for rr, dash, op in [(190, "4 10", .9), (160, "", .8), (120, "18 8", .7), (80, "", .9)]:
            c += f'<circle cx="468" cy="235" r="{rr}" fill="none" stroke="#c9a2ff" stroke-width="3" stroke-dasharray="{dash}" opacity="{op}"/>'
        c += '<polygon points="468,105 545,340 345,195 591,195 391,340" fill="none" stroke="#ff8ad8" stroke-width="3"/><circle cx="468" cy="235" r="26" fill="#fff" opacity=".9"/><circle cx="468" cy="235" r="60" fill="#ff8ad8" opacity=".25"/>'
    elif nome == "espaco":  # planeta com anéis e foguete
        d = _grad("g", "#070611", "#1b1036") + '<radialGradient id="p" cx=".35" cy=".35" r=".8"><stop offset="0" stop-color="#ff9a7a"/><stop offset="1" stop-color="#7a1f3a"/></radialGradient>'
        c = '<rect width="100%" height="100%" fill="url(#g)"/>' + _estrelas(r, 140)
        c += '<circle cx="640" cy="250" r="120" fill="url(#p)"/><ellipse cx="640" cy="250" rx="210" ry="40" fill="none" stroke="#ffd2a8" stroke-width="8" opacity=".8" transform="rotate(-14 640 250)"/>'
        c += '<g transform="translate(230 270) rotate(40)"><path d="M0 -70 C26 -40 26 20 18 50 L-18 50 C-26 20 -26 -40 0 -70Z" fill="#f3ece4"/><circle cx="0" cy="-14" r="10" fill="#4a7aff"/><path d="M-18 30 L-40 60 L-18 50Z M18 30 L40 60 L18 50Z" fill="#ff4a36"/><path d="M-12 52 L0 100 L12 52Z" fill="#ffb347"/></g>'
    elif nome == "cidade":  # cidade à noite com neon e chuva
        d = _grad("g", "#120a20", "#3a1240", "#5a1630")
        c = '<rect width="100%" height="100%" fill="url(#g)"/>' + _predios(r, H, 150, 330, "#1b1024", "#ffd28a", .3) + _predios(r, H, 60, 180, "#0f0a16", "#ff6ac1", .25)
        c += '<rect x="610" y="120" width="150" height="56" rx="10" fill="none" stroke="#ff4ad1" stroke-width="5"/><rect x="630" y="140" width="110" height="16" rx="4" fill="#ff4ad1" opacity=".6"/>' + _chuva(r, 90)
    elif nome == "escola":  # escola com relógio e cerejeira
        d = _grad("g", "#9ad0ff", "#ffe3ef")
        c = '<rect width="100%" height="100%" fill="url(#g)"/><rect y="400" width="100%" height="70" fill="#a8c98a"/>'
        c += '<rect x="300" y="190" width="520" height="215" fill="#f3ece4"/><rect x="500" y="130" width="120" height="80" fill="#f3ece4"/><circle cx="560" cy="165" r="26" fill="#fff" stroke="#5a1630" stroke-width="4"/><path d="M560 165 L560 148 M560 165 L572 170" stroke="#5a1630" stroke-width="4"/>'
        for row in (215, 290):
            for x in range(320, 800, 62):
                c += f'<rect x="{x}" y="{row}" width="40" height="48" fill="#8ab4e8"/>'
        c += '<rect x="530" y="345" width="60" height="60" fill="#7a4a3a"/>'
        c += '<rect x="150" y="270" width="20" height="140" fill="#6a3a2a"/>' + "".join(f'<circle cx="{160+r.uniform(-110,110):.0f}" cy="{230+r.uniform(-70,60):.0f}" r="{r.uniform(30,55):.0f}" fill="#ffb7cf" opacity=".9"/>' for _ in range(12)) + _petalas(r, 16, "#ff9cc0")
    elif nome == "esporte":  # quadra, bola em movimento
        d = _grad("g", "#2a0f1c", "#ff4a36")
        c = '<rect width="100%" height="100%" fill="url(#g)"/>'
        for i in range(-6, 7):
            c += f'<line x1="{468+i*40}" y1="200" x2="{468+i*190}" y2="470" stroke="#ffd2a8" stroke-width="3" opacity=".35"/>'
        c += '<rect x="0" y="200" width="100%" height="6" fill="#ffd2a8" opacity=".5"/>'
        for i in range(5):
            c += f'<line x1="{160+i*30}" y1="{150+i*22}" x2="{480}" y2="{150+i*22}" stroke="#fff" stroke-width="{8-i}" stroke-linecap="round" opacity="{.15+i*.12:.2f}"/>'
        c += '<g transform="translate(580 200)"><circle r="78" fill="#fff6e8"/><path d="M-78 0 C-30 -30 30 -30 78 0 M-40 -66 C-10 -20 -10 30 -40 66 M40 -66 C10 -20 10 30 40 66" stroke="#ff4a36" stroke-width="6" fill="none"/></g>'
    elif nome == "romance":  # guarda-chuva na chuva, corações
        d = _grad("g", "#3a1a4a", "#ff8ab0")
        c = '<rect width="100%" height="100%" fill="url(#g)"/>' + _chuva(r, 110, "#fff", .4)
        c += '<g transform="translate(468 140)"><path d="M-170 90 C-170 -10 170 -10 170 90 Q 142 70 113 90 Q 85 70 57 90 Q 28 70 0 90 Q -28 70 -57 90 Q -85 70 -113 90 Q -142 70 -170 90Z" fill="#ff4a36"/><rect x="-4" y="88" width="8" height="190" fill="#f3ece4"/><path d="M4 278 q0 26 -26 26" stroke="#f3ece4" stroke-width="8" fill="none"/></g>'
        for x, y, k in [(170, 120, 1.4), (780, 160, 1.1), (720, 360, 1.6), (200, 360, .9)]:
            c += f'<path d="M0 0 C-20 -26 -54 -4 0 36 C54 -4 20 -26 0 0Z" fill="#ffd0e0" opacity=".85" transform="translate({x} {y}) scale({k})"/>'
    elif nome == "terror":  # portal na névoa sob lua vermelha
        d = _grad("g", "#0a0608", "#2a0a10", "#100608")
        c = '<rect width="100%" height="100%" fill="url(#g)"/><circle cx="468" cy="150" r="96" fill="#d62a2a"/><circle cx="468" cy="150" r="140" fill="#d62a2a" opacity=".18"/>'
        c += '<g fill="#140608"><rect x="330" y="200" width="22" height="270"/><rect x="584" y="200" width="22" height="270"/><rect x="300" y="186" width="336" height="22"/><path d="M280 170 L656 170 L636 186 L300 186Z"/><rect x="340" y="240" width="256" height="14"/></g>'
        for x in (90, 830):
            c += f'<path d="M{x} 470 L{x} 280 M{x} 330 L{x-40} 280 M{x} 300 L{x+36} 250" stroke="#140608" stroke-width="10" fill="none" stroke-linecap="round"/>'
        c += "".join(f'<ellipse cx="{r.uniform(0,W):.0f}" cy="{r.uniform(380,470):.0f}" rx="{r.uniform(120,240):.0f}" ry="{r.uniform(18,34):.0f}" fill="#bfb0b8" opacity=".12"/>' for _ in range(10))
    elif nome == "fantasia":  # montanhas, castelo e ilhas flutuantes
        d = _grad("g", "#1f3a6e", "#7a5aa8", "#ffb08a")
        c = '<rect width="100%" height="100%" fill="url(#g)"/>' + _estrelas(r, 30, 160)
        c += '<path d="M0 470 L0 330 L140 210 L260 320 L400 180 L560 330 L700 220 L936 360 L936 470Z" fill="#3a2a5a"/><path d="M0 470 L0 390 L180 320 L340 400 L520 330 L760 410 L936 360 L936 470Z" fill="#241838"/>'
        c += '<g fill="#140e22"><rect x="430" y="210" width="90" height="120"/><rect x="410" y="170" width="30" height="160"/><rect x="510" y="170" width="30" height="160"/><path d="M405 170 L425 125 L445 170Z M505 170 L525 125 L545 170Z M455 210 L475 150 L495 210Z"/></g>'
        for x, y, w in [(140, 110, 120), (760, 90, 150)]:
            c += f'<g transform="translate({x} {y})"><ellipse cx="0" cy="0" rx="{w/2}" ry="14" fill="#6aa86a"/><path d="M{-w/2} 0 L0 {w*.5} L{w/2} 0Z" fill="#5a3a2a"/></g>'
    elif nome == "manga":  # pilha de volumes, balão de fala e retícula
        d = '<pattern id="dots" width="16" height="16" patternUnits="userSpaceOnUse"><circle cx="8" cy="8" r="3" fill="#ff4a36" opacity=".35"/></pattern>'
        c = '<rect width="100%" height="100%" fill="#f3ece4"/><rect width="100%" height="100%" fill="url(#dots)"/>'
        for i in range(14):
            a = i / 14 * 6.283
            c += f'<line x1="468" y1="235" x2="{468+700*__import__("math").cos(a):.0f}" y2="{235+700*__import__("math").sin(a):.0f}" stroke="#16121a" stroke-width="3" opacity=".25"/>'
        cores = ["#ff4a36", "#16121a", "#f4a9c0", "#5a1630", "#ffb347"]
        for i in range(6):
            c += f'<rect x="{240 + r.uniform(-14,14):.0f}" y="{400 - i*44}" width="260" height="40" rx="5" fill="{cores[i%5]}" stroke="#16121a" stroke-width="3"/>'
        c += '<g transform="translate(560 70)"><path d="M0 50 C0 0 300 0 300 60 C300 120 120 130 80 120 L30 170 L50 112 C10 100 0 80 0 50Z" fill="#fff" stroke="#16121a" stroke-width="5"/><circle cx="100" cy="64" r="10" fill="#16121a"/><circle cx="150" cy="64" r="10" fill="#16121a"/><circle cx="200" cy="64" r="10" fill="#16121a"/></g>'
    elif nome == "filme":  # tela de cinema e plateia
        d = '<radialGradient id="g" cx=".5" cy=".35" r=".8"><stop offset="0" stop-color="#5a1630"/><stop offset="1" stop-color="#0f0a10"/></radialGradient>' + _grad("t", "#ffd8b0", "#ff8a66")
        c = '<rect width="100%" height="100%" fill="url(#g)"/><path d="M468 470 L180 40 L756 40Z" fill="#ffd8b0" opacity=".08"/><rect x="200" y="40" width="536" height="250" rx="10" fill="url(#t)"/>'
        c += '<path d="M120 20 Q 160 200 120 330 L60 330 L60 20Z M816 20 Q 776 200 816 330 L876 330 L876 20Z" fill="#a8142a"/>'
        for row, y in enumerate((360, 410)):
            for x in range(40 + row * 30, W, 62):
                c += f'<circle cx="{x}" cy="{y}" r="22" fill="#08060a"/><rect x="{x-26}" y="{y+16}" width="52" height="60" rx="10" fill="#08060a"/>'
        c += '<g fill="none" stroke="#16121a" stroke-width="10"><path d="M420 120 L520 165 L420 210Z" fill="#16121a" opacity=".7"/></g>'
    elif nome == "misterio":  # lupa, holofote e pegadas
        d = _grad("g", "#0f0a16", "#2a1630")
        c = '<rect width="100%" height="100%" fill="url(#g)"/><path d="M700 0 L520 470 L880 470 L940 0Z" fill="#ffd8a8" opacity=".1"/>' + _predios(r, H, 60, 160, "#0a0710", "#ffd28a", .15)
        for i in range(6):
            x, y = 140 + i * 70, 430 - i * 32
            c += f'<ellipse cx="{x + (14 if i%2 else -14)}" cy="{y}" rx="12" ry="20" fill="#ff4a36" opacity=".55" transform="rotate(30 {x} {y})"/>'
        c += '<g transform="translate(600 190)"><circle r="96" fill="#9ad0ff" opacity=".18" stroke="#f3ece4" stroke-width="16"/><rect x="62" y="62" width="30" height="130" rx="12" fill="#ff4a36" transform="rotate(-45 62 62)"/><path d="M-50 -40 Q -30 -70 10 -72" stroke="#fff" stroke-width="8" fill="none" opacity=".6" stroke-linecap="round"/></g>'
    else:
        raise ValueError(f"cena desconhecida: {nome}. Opções: {', '.join(CENAS)}")
    pre = f"{nome}{seed}-"
    d, c = d.replace('id="', f'id="{pre}'), c.replace('url(#', f'url(#{pre}')
    d = d.replace('url(#', f'url(#{pre}')
    return f'<svg viewBox="0 0 {W} {H}" width="{W}" height="{H}" xmlns="http://www.w3.org/2000/svg"><defs>{d}</defs>{c}</svg>'
