"""Páginas por assunto (gratis/, hoje/, fim-de-semana/), geradas a partir do index.html.
São a mesma página, com título, endereço e filtro próprios; os eventos vêm sempre do mesmo events.json.
Rode depois de mudar o index.html: python3 ferramentas/paginas.py   (com --conferir, só avisa se estão desatualizadas)"""
import html, json, pathlib, re, sys
R = pathlib.Path(__file__).resolve().parent.parent
SITE = 'https://ilhaemcartaz.com.br/'
PAGINAS = {
    'gratis': dict(titulo='Eventos gratuitos em Florianópolis', h1='Eventos gratuitos <br>em Florianópolis', sub='Programação cultural com entrada gratuita', f={'price': 'free'},
                   desc='Programação cultural com entrada gratuita em Florianópolis, com data, horário e local. Agenda atualizada todos os dias.'),
    'hoje': dict(titulo='O que fazer hoje em Florianópolis', h1='O que fazer hoje <br>em Florianópolis', sub='Programação cultural do dia', f={'when': 'hoje'},
                 desc='Shows, teatro e exposições de hoje em Florianópolis, com horário, local e preço. Agenda gratuita, atualizada todos os dias.'),
    'fim-de-semana': dict(titulo='O que fazer no fim de semana em Florianópolis', h1='Fim de semana <br>em Florianópolis', sub='Programação cultural de sexta a domingo', f={'when': 'weekend'},
                          desc='Shows, teatro e exposições deste fim de semana em Florianópolis, de sexta a domingo, com horário, local e preço.'),
}

def gera(t, slug):
    p = PAGINAS[slug]; url = f'{SITE}{slug}/'; tit = html.escape(p['titulo'] + ' | Ilha em Cartaz'); desc = html.escape(p['desc'])
    def troca(padrao, novo, exato=None):
        nonlocal t
        t, n = re.subn(padrao, lambda m: novo, t, flags=re.S)
        assert n == exato if exato is not None else n <= 1, (padrao, n)
    # a versão de dev não tem og:, canonical nem dados estruturados; por isso essas trocas podem não achar nada
    troca(r'<title>.*?</title>', f'<title>{tit}</title>', 1)
    troca(r'<meta name="description" content="[^"]*">', f'<meta name="description" content="{desc}">', 1)
    troca(r'<link rel="canonical"[^>]*>', f'<link rel="canonical" href="{url}">')
    troca(r'<meta property="og:url"[^>]*>', f'<meta property="og:url" content="{url}">')
    troca(r'<meta property="og:title"[^>]*>', f'<meta property="og:title" content="{tit}">')
    troca(r'<meta property="og:description"[^>]*>', f'<meta property="og:description" content="{desc}">')
    ld = {'@context': 'https://schema.org', '@type': 'CollectionPage', 'name': p['titulo'], 'url': url, 'inLanguage': 'pt-BR', 'description': p['desc'], 'isPartOf': {'@type': 'WebSite', 'name': 'Ilha em Cartaz', 'url': SITE}}
    troca(r'<script type="application/ld\+json">.*?</script>', '<script type="application/ld+json">' + json.dumps(ld, ensure_ascii=False, separators=(',', ':')) + '</script>')
    troca(r'<h1 id="h1">.*?</h1>', f'<h1 id="h1">{p["h1"]}</h1>', 1)
    troca(r'const PG=null;', 'const PG=' + json.dumps({**{k: p[k] for k in ('h1', 'sub', 'f')}, 'url': f'/{slug}/'}, ensure_ascii=False, separators=(',', ':')) + ';', 1)
    # a página fica numa pasta: os caminhos passam a partir da raiz
    t = re.sub(r'''(?<=["'`])img/''', '/img/', t)
    t = re.sub(r"fetch\('(events|status|anuncios)\.json'", r"fetch('/\1.json'", t)
    return t

if __name__ == '__main__':
    base = (R / 'index.html').read_text('utf-8'); velhas = []
    mapa = '<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n' + ''.join(f' <url><loc>{SITE}{s}</loc></url>\n' for s in ['', *(f'{k}/' for k in PAGINAS)]) + '</urlset>\n'
    for arq, novo in [(R / s / 'index.html', gera(base, s)) for s in PAGINAS] + [(R / 'sitemap.xml', mapa)]:
        if not arq.exists() or arq.read_text('utf-8') != novo:
            velhas.append(str(arq.relative_to(R)))
            if '--conferir' not in sys.argv: arq.parent.mkdir(exist_ok=True); arq.write_text(novo, 'utf-8')
    if '--conferir' in sys.argv and velhas: sys.exit(f'desatualizado: {velhas}. Rode python3 ferramentas/paginas.py')
    print('páginas em dia' if not velhas else f'gravado: {velhas}')
