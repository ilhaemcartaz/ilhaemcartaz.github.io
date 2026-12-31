"""Páginas por assunto (gratis/, hoje/, fim-de-semana/), geradas a partir do index.html.
São a mesma página, com título, endereço e filtro próprios; os eventos vêm sempre do mesmo events.json.
Todas levam a agenda escrita no código, inclusive o index.html (só o trecho entre <div class="lt"> e <!--/lista-->): quem não roda a página,
como as ferramentas de IA, lê os eventos ali. Para as pessoas nada muda: a agenda de verdade entra no lugar assim que a página abre.
Gera ainda uma página para cada evento (evento/ID/, em eventos.py), agenda-completa/ (igual à home, com os eventos escritos no código) e o sitemap.xml.
Rode depois de mudar o index.html, o events.json ou o status.json: python3 ferramentas/paginas.py   (com --conferir, só avisa se estão desatualizadas)"""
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
    'shows': dict(titulo='Shows em Florianópolis', h1='Shows <br>em Florianópolis', sub='Música ao vivo na ilha e região', f={'cat': ['Show']},
                  desc='Shows em Florianópolis e região, com data, horário, local e preço. Agenda de música ao vivo atualizada todos os dias.'),
    'teatro': dict(titulo='Teatro em Florianópolis', h1='Teatro <br>em Florianópolis', sub='Peças em cartaz na ilha e região', f={'cat': ['Teatro']},
                   desc='Peças de teatro em Florianópolis e região, com data, horário, local e preço. Agenda atualizada todos os dias.'),
    'exposicoes': dict(titulo='Exposições em Florianópolis', h1='Exposições <br>em Florianópolis', sub='Arte para ver na ilha e região', f={'cat': ['Exposição']},
                       desc='Exposições em cartaz em Florianópolis e região, com datas, horário de visita, local e preço. Agenda atualizada todos os dias.'),
}
# igual à home para quem abre (mesmo título, topo e agenda; o canonical aponta para a home), mas com os eventos já escritos no código,
# para as ferramentas de IA e os buscadores que não rodam a agenda. Fica fora do sitemap; a lista curta da home aponta para ela.
LISTA = 'agenda-completa'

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
    return raiz(poe(t, curta(*dados(), slug)))

# o trecho com os eventos escritos: entre a abertura de #out e a marca <!--/lista-->
TRECHO = re.compile(r'(?<=<div id="out" class="grid" tabindex="-1">).*?(?=</div><!--/lista-->)', re.S)
def poe(t, txt):
    t, n = TRECHO.subn(lambda m: txt, t); assert n == 1, n
    return t
sem_lista = lambda t: poe(t, '')
def dados():
    ler = lambda n: json.loads((R / n).read_text('utf-8')); return ler('events.json'), ler('status.json')
def home(t): return poe(t, curta(*dados()))

def raiz(t):
    # a página fica numa pasta: os caminhos passam a partir da raiz
    t = re.sub(r'''(?<=["'`])img/''', '/img/', t)
    t = re.sub(r"fetch\('(events|status|anuncios|locais)\.json'", r"fetch('/\1.json'", t)
    return t

def completa(t): return raiz(poe(t, lista(*dados())))

MES = 'janeiro fevereiro março abril maio junho julho agosto setembro outubro novembro dezembro'.split()
SEM = 'segunda terça quarta quinta sexta sábado domingo'.split()

# a lista em texto: a agenda de verdade entra no lugar dela assim que a página abre
# slug: só os eventos daquela página, com as mesmas regras de datas do site; curto: uma linha por evento, para a página abrir leve
def curta(eventos, status, slug=None):
    import datetime as D
    F = PAGINAS[slug]['f'] if slug else {}
    hoje = D.date.fromisoformat(status['conferido']); a, b = '0000', '9999'
    if slug == 'hoje': a = b = str(hoje)
    if slug == 'fim-de-semana':
        w = hoje.weekday(); sex = hoje + D.timedelta(4 - w); a, b = str(max(hoje, sex)), str(sex + D.timedelta(2))
    ev = [e for e in eventos if (e.get('end') or '9999') >= a and (e.get('start') or '0000') <= b and (slug != 'gratis' or e.get('free')) and ('cat' not in F or e['cat'] in F['cat'])]
    return lista(ev, status, True, a if slug == 'fim-de-semana' else None)

def lista(eventos, status, curto_=False, desde=None):
    import datetime as D
    E = lambda s: html.escape(str(s), quote=True); hoje = status['conferido']
    d = lambda s: D.date.fromisoformat(s)
    curto = lambda s: f'{d(s).day} de {MES[d(s).month - 1]}' + (f' de {s[:4]}' if s[:4] != hoje[:4] else '')
    # a mesma regra da agenda: sem o principal confirmado, não aparece; o que passou também não
    ev = [e for e in eventos if e['ver'] != 'confirmar' and (e.get('end') or '9999') >= hoje]
    # como na agenda: tem dia marcado o que começa e termina em até 7 dias; o resto fica em cartaz
    marcado = lambda e: bool(e.get('start') and e.get('end')) and (d(e['end']) - d(e['start'])).days <= 7
    cartaz = sorted((e for e in ev if not marcado(e)), key=lambda e: (e.get('end') or '9999', e['name']))
    datas = sorted((e for e in ev if marcado(e)), key=lambda e: (e['start'], e['name']))
    def quando(e):
        if not marcado(e):
            ini = f"A partir de {curto(e['start'])}. " if e.get('start') and e['start'] > hoje else ''
            return ini + (f"Até {curto(e['end'])}" if e.get('end') else 'Sem data de término')
        return curto(e['start']) + (f" a {curto(e['end'])}" if e.get('end') and e['end'] != e['start'] else '')
    def preco(e):
        p = 'Gratuito' if e.get('free') else e.get('inteira') or 'Valor não encontrado'
        return p[0].upper() + p[1:] + ('. Esgotado' if e.get('esgotado') else '')
    def item(e):
        return (f'<li><h4><a href="/evento/{E(e["id"])}/">{E(e["name"])}</a></h4><p class="d">{E(quando(e))}. {E(e["time"])}</p>'
                f'<p>{E(e["cat"])}. {E(e["venue"])}, {E(e["area"])}. {E(preco(e))}.</p><p>{E(e["why"])}</p><p class="f">Fonte: <a href="{E(e["url"])}" rel="noopener">{E(e["src"])}</a></p></li>')
    if curto_:
        def item(e):
            q = '' if marcado(e) and e['start'] == e.get('end') else quando(e) + '. '
            return f'<li><a href="/evento/{E(e["id"])}/">{E(e["name"])}</a>. {E(q)}{E(e["time"])}. {E(e["cat"])}. {E(e["venue"])}, {E(e["area"])}. {E(preco(e))}.</li>'
    corpo = ''; mes = dia = None
    datas.sort(key=lambda e: (max(e['start'], desde or hoje), e['name']))
    for e in datas:
        s = max(e['start'], desde or hoje)
        if s[:7] != mes: corpo += ('</ul>' if dia else '') + f'<h2>{MES[int(s[5:7]) - 1].capitalize()} de {s[:4]}</h2>'; mes = s[:7]; dia = None
        if s != dia: corpo += ('</ul>' if dia else '') + f'<h3>{SEM[d(s).weekday()].capitalize()}, {curto(s)}</h3><ul>'; dia = s
        corpo += item(e)
    corpo += '</ul>' if dia else ''
    abre = f'Atualizado em {curto(hoje)} de {hoje[:4]}. '
    abre += 'Veja os detalhes e a fonte de cada evento na <a href="/agenda-completa/">lista completa de eventos</a>. Veja também: <a href="/hoje/">o que fazer hoje</a>, <a href="/fim-de-semana/">fim de semana</a>, <a href="/gratis/">eventos gratuitos</a>, <a href="/shows/">shows</a>, <a href="/teatro/">teatro</a> e <a href="/exposicoes/">exposições</a>.' if curto_ else f'{len(ev)} eventos de teatro, shows e exposições em Florianópolis e região.'
    return f'<div class="lt"><p>{abre}</p>{corpo}' + (f'<h2>Em cartaz</h2><ul>{"".join(map(item, cartaz))}</ul>' if cartaz else '') + '</div>'

def lugares(): return json.loads((R / 'locais.json').read_text('utf-8'))['casas']

def mapa(status):
    # os eventos no ar; a data de cada um é a da última mudança nele
    ev = [e for e in dados()[0] if e['ver'] != 'confirmar' and (e.get('end') or '9999') >= status['conferido']]
    fim = ''.join(f' <url><loc>{SITE}evento/{e["id"]}/</loc><lastmod>{(e.get("updated") or e["added"])[:10]}</lastmod></url>\n' for e in ev)
    return '<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n' + ''.join(f' <url><loc>{SITE}{s}</loc><lastmod>{status["atualizado"]}:00-03:00</lastmod></url>\n' for s in ['', *(f'{k}/' for k in PAGINAS)]) + fim + '</urlset>\n'

if __name__ == '__main__':
    base = home((R / 'index.html').read_text('utf-8')); velhas = []
    st = json.loads((R / 'status.json').read_text('utf-8'))
    for arq, novo in [(R / 'index.html', base)] + [(R / s / 'index.html', gera(base, s)) for s in PAGINAS] + [(R / LISTA / 'index.html', completa(base)), (R / 'sitemap.xml', mapa(st))]:
        if not arq.exists() or arq.read_text('utf-8') != novo:
            velhas.append(str(arq.relative_to(R)))
            if '--conferir' not in sys.argv: arq.parent.mkdir(exist_ok=True); arq.write_text(novo, 'utf-8')
    import eventos
    ve = eventos.aplica(R, base, dados()[0], st, lugares(), '--conferir' in sys.argv)
    if ve: velhas.append(f'evento/ ({len(ve)} arquivos)')
    if '--conferir' in sys.argv and velhas: sys.exit(f'desatualizado: {velhas}. Rode python3 ferramentas/paginas.py')
    print('páginas em dia' if not velhas else f'gravado: {velhas}')
