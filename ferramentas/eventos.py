"""Uma página para cada evento (evento/ID/), para o Google e quem recebe o link. Chamado por paginas.py; não rode sozinho.
Mostra o mesmo que a janela do evento no site, e o visual vem do próprio index.html (os estilos viram evento/estilo.css).
Quem tem página: todo evento que aparece na agenda. Depois que passa, a página fica, com aviso, e sai dos buscadores.
Evento "confirmar" não aparece no site, então também não tem página."""
import datetime as D, hashlib, html, json, pathlib, re
SITE = 'https://ilhaemcartaz.com.br/'
MES = 'janeiro fevereiro março abril maio junho julho agosto setembro outubro novembro dezembro'.split()
SEM = 'Segunda Terça Quarta Quinta Sexta Sábado Domingo'.split()
TIPO = {'Show': ('show', 'shows', 'Shows', 'MusicEvent'), 'Teatro': ('teatro', 'teatro', 'Teatro', 'TheaterEvent'), 'Exposição': ('expo', 'exposicoes', 'Exposições', 'ExhibitionEvent')}
FORA = {'São José': 'São José', 'Biguaçu': 'Biguaçu', 'Palhoça': 'Palhoça'}
E = lambda s: html.escape(str(s), quote=True)
nb = lambda s: E(s).replace('R$ ', 'R$\u00a0')
cap = lambda s: s[:1].upper() + s[1:]
d = D.date.fromisoformat
ic = lambda n: f'<svg class="ic" aria-hidden="true"><use href="#i-{n}"/></svg>'
ANTES = '<div id="out" class="grid" tabindex="-1">'

CSS = """
/* página do evento: a janela do site, aberta numa página */
main.w.evp{outline:none;padding-top:20px;padding-bottom:96px}main.evp::before{display:none}
.evp .trilha{max-width:720px;margin:0 auto 14px;display:flex;flex-wrap:wrap;gap:4px 8px;font-size:14px;font-weight:600;color:var(--mute)}.evp .trilha a{color:var(--act);text-decoration:none;min-height:32px;display:inline-flex;align-items:center}.evp .trilha a:hover{text-decoration:underline;text-underline-offset:4px}.evp .trilha i{font-style:normal;display:inline-flex;align-items:center}
.evc{max-width:720px;margin:0 auto;border-radius:24px;overflow:clip;background:var(--sheet);position:relative}.evc::after{content:'';position:absolute;inset:0;z-index:6;border-radius:inherit;box-shadow:inset 0 0 0 1px var(--hair);pointer-events:none}
.evc .dbd>p{margin:0}
@media(min-width:761px){footer .evb{grid-template-columns:1fr auto}}footer .evf{grid-template-columns:repeat(2,minmax(0,1fr))}footer .evf>:last-child{grid-column:auto}footer .evf>:last-child ul{display:block}
.evc .dbd h1{margin:10px 0 0;font:800 clamp(25px,4.4vw,36px)/1.1 var(--head);letter-spacing:-.04em;text-wrap:balance}
.evc .dph{border-radius:24px 24px 0 0}.evc .foot{display:flex;gap:10px;flex-wrap:wrap;border-radius:0 0 24px 24px}.evc .foot a.btn,.evv{text-decoration:none}
.evpas{margin:0;padding:12px 16px;border-radius:12px;background:var(--actbg);font-weight:600}.evpas[hidden]{display:none}.evpas a{color:var(--act)}
.evr{max-width:720px;margin:48px auto 0}.evr h2{margin:0 0 6px;font:800 clamp(22px,3vw,28px)/1.15 var(--head);letter-spacing:-.03em}.evr ul{list-style:none;margin:0 0 24px;padding:0}
.evr li a{display:block;padding:14px 0;border-bottom:1px solid var(--hair);color:inherit;text-decoration:none}.evr li b{display:block;font:700 16px/1.3 var(--head)}.evr li a:hover b{text-decoration:underline;text-decoration-thickness:1px;text-underline-offset:4px}.evr li span{display:block;margin-top:3px;color:var(--soft);font-size:14px}
.cab .evv{white-space:nowrap}
@media(min-width:700px){.evc .foot{position:static}}@media(max-width:699px){main.w.evp{padding-top:12px}.evr{margin-top:36px}}@media(max-width:640px){.cab .bar:has(.evv) .logo{height:42px}}
"""

def _hash(s):
    h = 2166136261
    for c in s: h = ((h ^ ord(c)) * 16777619) & 0xffffffff
    return h
ONDAS = ['M0 214C90 186 170 190 250 208S360 214 400 196V300H0Z|M0 246C80 226 180 232 260 248S360 250 400 236V300H0Z', 'M0 196C80 214 150 224 230 206S350 182 400 200V300H0Z|M0 240C100 252 170 254 250 240S350 224 400 236V300H0Z', 'M0 208C60 190 120 188 200 204S320 226 400 206V300H0Z|M0 250C90 232 150 230 230 244S340 256 400 240V300H0Z']
def _capa(e):
    # igual ao typeCover() do site
    h = _hash(e['venue']); x = [74, 82, 66, 88][h % 4] * 4; y = [58, 64, 54, 70][(h >> 3) % 4] * 3; w = ONDAS[(h >> 6) % 3].split('|')
    return (f'<div class="tcv" aria-hidden="true"><svg viewBox="0 0 400 300" preserveAspectRatio="xMidYMax slice" focusable="false"><g class="sn"><circle cx="{x}" cy="{y}" r="86"/><circle cx="{x}" cy="{y}" r="66"/><circle cx="{x}" cy="{y}" r="46"/></g>'
            f'<path class="w1" d="{w[0]}"/><path class="w2" d="{w[1]}"/></svg><span class="tv">{E(e["venue"])}</span></div>')

def data_txt(e, curta=False):
    dia = lambda s: f'{d(s).day} de {MES[d(s).month - 1]}'
    a, b = e.get('start'), e.get('end')
    if a and a == b: return (dia(a) if curta else f'{SEM[d(a).weekday()]}, {dia(a)}') + f' de {a[:4]}'
    if a and b: return dia(a) + (f' de {a[:4]}' if a[:4] != b[:4] else '') + f' a {dia(b)} de {b[:4]}'
    if b: return f'Em cartaz até {dia(b)} de {b[:4]}'
    return f'Em cartaz desde {dia(a)} de {a[:4]}' if a else 'Em cartaz'
def preco_txt(e): return 'Entrada gratuita' if e.get('free') else (cap(e['inteira']) if str(e['inteira']).lower().startswith('a partir') else 'Inteira ' + e['inteira']) if e.get('inteira') else 'Preço não encontrado'

def nota(e):
    # igual ao notaP() do site: não repete "Entrada gratuita" embaixo de "Entrada gratuita"
    n = e.get('pnote') or ''
    if e.get('free'): n = re.sub(r'^Entrada gratuita(?:[.,]\s*|$)', '', n)
    return n[:1].upper() + n[1:]

def _data_curta(e):
    c = lambda s, ano=True: f'{d(s).day}/{d(s).month}' + (f'/{s[:4]}' if ano else '')
    a, b = e.get('start'), e.get('end')
    if a and a == b: return c(a)
    if a and b and (d(b) - d(a)).days <= 7: return f'{c(a, a[:4] != b[:4])} a {c(b)}'
    return f'até {c(b)}' if b else 'em cartaz'

def _corta(s, n):
    # corta em palavra inteira, com reticências
    if len(s) <= n: return s
    s = s[:n].rsplit(' ', 1)[0]
    while re.search(r'(^|\s)(\w{1,3}|[^\w\s]+)$', s): s = re.sub(r'\s*(\w{1,3}|[^\w\s]+)$', '', s)
    return s.rstrip(' ,.;:') + '…'

def titulos(lista):
    """título de cada página para o Google: nome, cidade e data em até 60 letras, sem repetir. Com espaço, leva a marca no fim"""
    sai = {}
    for e in lista:
        n = e['name']; cid = FORA.get(e['area'], 'Florianópolis')
        em = '' if re.search('florian[óo]polis|floripa|' + cid, n, re.I) else f' em {cid}'
        longa = data_txt(e, True); longa = longa[0].lower() + longa[1:]; dt = _data_curta(e); base = re.split(r', |: | \(', n)[0]
        op = [f'{n}{em}, {longa} | Ilha em Cartaz', f'{n}{em}, {dt} | Ilha em Cartaz', f'{n}{em}, {longa}', f'{n}{em}, {dt}', f'{n}, {dt}']
        if len(base) >= 8: op += [f'{base}{em}, {dt} | Ilha em Cartaz', f'{base}{em}, {dt}']
        op += [_corta(n, 60 - len(dt) - 2) + f', {dt}']
        op += [_corta(n, 58 - len(dt) - len(e['venue'])) + f', {e["venue"]}, {dt}', f'{n}, {e["venue"]}, {dt}']
        sai[e['id']] = next((t for t in op if len(t) <= 60 and t not in sai.values()), None) or next(t for t in op if t not in sai.values())
    return sai

# frases de conferência ou de aviso ficam na página, mas não no resumo do Google
AVISO = re.compile(r'segundo (o De Olho|a venda|a página)|[Dd]ata corrigida|data antiga|[Oo] texto d|[Aa] descrição|[Aa] página|título anuncia|[Aa] fonte|cadastro de venda|ainda não foram|listagem', re.I)
def descricao(e):
    """até 155 letras: quando, onde, preço e o começo do que é o evento"""
    hora = (e.get('time') or '').rstrip('.'); hora = f', {hora[0].lower() + hora[1:]}' if hora and hora.lower() != 'a confirmar' and len(hora) <= 34 else ''
    s = f'{data_txt(e)}{hora}. {e["venue"]}, {e["area"]}.' + ('' if preco_txt(e) == 'Preço não encontrado' else f' {preco_txt(e)}.')
    for f in re.split(r'(?<!\bDr\.)(?<!\bDra\.)(?<!\bSr\.)(?<!\bSt\.)(?<=[.!?])\s+', e['why'].strip()):
        if AVISO.search(f): continue
        if len(s) + 1 + len(f) > 155:
            if 155 - len(s) >= 35: s += ' ' + _corta(f, 153 - len(s))
            break
        s += ' ' + f
    if len(s) > 155: s = s.replace(', Vários bairros.', '.')
    if len(s) < 100: s += ' Veja horário, local e fonte no Ilha em Cartaz.'
    return s

def _ld(e, url, lug, img=''):
    tipo = TIPO[e['cat']]
    trilha = {'@type': 'BreadcrumbList', 'itemListElement': [{'@type': 'ListItem', 'position': i + 1, 'name': n, 'item': u} for i, (n, u) in enumerate([('Agenda', SITE), (tipo[2], f'{SITE}{tipo[1]}/'), (e['name'], url)])]}
    g = [trilha]
    if e.get('start'):  # sem data de início o Google não aceita os dados do evento
        end = {'@type': 'PostalAddress', 'addressLocality': FORA.get(e['area'], 'Florianópolis'), 'addressRegion': 'SC', 'addressCountry': 'BR'}
        lo = {'@type': 'Place', 'name': e['venue'], 'address': end}
        if e['venue'] in lug: lo['geo'] = {'@type': 'GeoCoordinates', 'latitude': lug[e['venue']][0], 'longitude': lug[e['venue']][1]}
        x = {'@type': tipo[3], 'name': e['name'], 'startDate': e['start'], 'eventStatus': 'https://schema.org/EventScheduled', 'eventAttendanceMode': 'https://schema.org/OfflineEventAttendanceMode', 'location': lo, 'description': e['why'], 'url': url}
        if img: x['image'] = [SITE + img.lstrip('/')]
        # com um horário só, claro, a hora vai junto; o fim no mesmo dia sai, para não ficar antes do começo
        h = re.match(r'(\d{1,2})h(\d\d)?(?= às |[.,]|$)', e.get('time') or '')
        if h and e.get('end') == e['start'] and int(h[1]) < 24: x['startDate'] += f'T{int(h[1]):02}:{h[2] or "00"}:00-03:00'
        elif e.get('end'): x['endDate'] = e['end']
        v = re.search(r'R\$ ([\d.]+,\d\d)', str(e.get('inteira') or ''))
        if e.get('free'): x['isAccessibleForFree'] = True
        if e.get('free') or v: x['offers'] = {'@type': 'Offer', 'price': 0 if e.get('free') else float(v[1].replace('.', '').replace(',', '.')), 'priceCurrency': 'BRL', 'url': e['url'], 'availability': 'https://schema.org/' + ('SoldOut' if e.get('esgotado') else 'InStock')}
        g.append(x)
    return json.dumps({'@context': 'https://schema.org', '@graph': g}, ensure_ascii=False, separators=(',', ':')).replace('</', '<\\/')

def gera(base, eventos, status, lug, existentes):
    """devolve {caminho: conteúdo}. existentes: ids que já têm página (os que passaram ficam)."""
    um = lambda p, t=base: re.search(p, t, re.S)
    dev = 'rel="canonical"' not in base; hoje = status['conferido']
    css = '\n'.join(re.findall(r'<style[^>]*>(.*?)</style>', base.split('<div class="sheet">')[0], re.S)) + CSS
    assert not re.search(r'url\((?!["\']?(data:|#|/))', css), 'estilo com caminho relativo'
    css = css.replace('\n', '\n'); v = hashlib.sha256(css.encode()).hexdigest()[:10]
    temas, locais = (json.loads(re.sub(r"'", '"', um(r'const %s=(\{.*?\});' % n)[1])) for n in ('TEMAS', 'LOCAIS'))
    bilh = re.compile(um(r'const BILH=/(.*?)/;\n')[1].replace('\\/', '/'))
    simb = ''.join(um(r'<symbol id="i-%s".*?</symbol>' % n)[0] for n in ('cal', 'pin', 'tag', 'ext', 'bm', 'arrow', 'insta', 'chev', 'music', 'frame', 'masks', 'sun', 'calw', 'calm'))
    icones = '\n'.join(re.findall(r'<meta name="theme-color"[^>]*>|<link rel="(?:icon|apple-touch-icon|preconnect|preload)"[^>]*>|<noscript><link rel="stylesheet".*?</noscript>', base.split('<style>')[0])).replace('href="img/', 'href="/img/')
    marca = um(r'<a class="brand".*?</a>')[0]; onda = um(r'<div class="fmar".*?</div>')[0]; logo = um(r'<a class="fbrand".*?</a>')[0].replace('href="#"', 'href="/"').replace('voltar ao topo', 'página inicial')
    insta = um(r'<a class="fk fig".*?</a>')[0]
    barra = um(r'<div class="dvb".*?</style>\n'); barra = barra[0].replace('if(window.saiPerfil){event.preventDefault();saiPerfil(this)}', '') if barra else ''
    # a mesma contagem de visitas do site, só no endereço oficial (na versão de dev ela não existe)
    mede = um(r"\n(if\(location\.hostname==='ilhaemcartaz\.com\.br'\)addEventListener\('load'.*?\n\}\);)\n"); api = um(r"const API='([^']+)'") or um(r'const API=[^\n]*?(https://[\w.-]+workers\.dev)')
    if mede: assert api, 'endereço do serviço não encontrado'
    vis = [e for e in eventos if e['ver'] != 'confirmar']; passou = lambda e: (e.get('end') or '9999') < hoje
    vivos = [e for e in vis if not passou(e)]; marcado = lambda e: bool(e.get('start') and e.get('end')) and (d(e['end']) - d(e['start'])).days <= 7
    chave = lambda e: (max(e.get('start') or hoje, hoje), e['name'])
    liga = lambda e, aqui=None: f'<li><a href="/evento/{E(e["id"])}/"><b>{E(e["name"])}</b><span>{E(data_txt(e))}. {"" if e["venue"] == aqui else E(e["venue"]) + ". "}{nb(preco_txt(e))}.</span></a></li>'
    pe = ''.join(f'<div><h2>{h}</h2><ul>' + ''.join(f'<li><a href="{u}" class="fk">{ic(i)}<span>{t}</span></a></li>' for t, u, i in l) + '</ul></div>' for h, l in (('O que ver', (('Shows', '/shows/', 'music'), ('Exposições', '/exposicoes/', 'frame'), ('Teatro', '/teatro/', 'masks'), ('Gratuitos', '/gratis/', 'tag'))), ('Quando', (('Hoje', '/hoje/', 'sun'), ('Fim de semana', '/fim-de-semana/', 'calw'), ('Agenda inteira', '/', 'calm')))))
    sai = {'evento/estilo.css': css}; TIT = titulos(sorted(vis, key=lambda e: e['id']))
    for e in vis:
        past = passou(e)
        if past and e['id'] not in existentes: continue
        url = f'{SITE}evento/{e["id"]}/'; cls, slug, plural, _ = TIPO[e['cat']]
        te, il = temas.get(e['id']), locais.get(e['venue']) or e.get('ilu'); src = f'/img/e/{te}.svg' if te else f'/img/l/{il}.svg' if il else ''
        cred = 'Ilustração do Ilha em Cartaz, inspirada no tema. Não mostra as obras.' if te else 'Ilustração do Ilha em Cartaz, inspirada no local.' if il else 'Ilustração do Ilha em Cartaz.'
        dia = data_txt(e); hora = e['time'] if e.get('time') and e['time'].lower() != 'a confirmar' else 'Horário a confirmar'
        tit = E(TIT[e['id']]); desc = E(descricao(e))
        fato = lambda i, r, b, s, c='': f'<div{c}><dt>{ic(i)}<span class="sr">{r}</span></dt><dd><b>{b}</b>' + (f'<span>{s}</span>' if s else '') + '</dd></div>'
        rot = 'Ver página' if bilh.match(e['url']) and (e.get('esgotado') or past) else 'Ver ingressos' if bilh.match(e['url']) else 'Site oficial' if e['ver'] == 'oficial' else 'Ver fonte'
        mais = [('Mais em ' + e['venue'], [x for x in vivos if x['venue'] == e['venue'] and x['id'] != e['id']])]
        ja = {x['id'] for x in sorted(mais[0][1], key=chave)[:5]} | {e['id']}
        if marcado(e) and not past: mais.append(('No mesmo dia', [x for x in vivos if marcado(x) and x['start'] <= e['start'] <= x['end'] and x['id'] not in ja]))
        else: mais.append(('Também em cartaz' if e['cat'] == 'Exposição' else 'Próximos eventos', [x for x in vivos if x['cat'] == e['cat'] and x['id'] not in ja]))
        rel = ''.join(f'<h2>{E(h)}</h2><ul>{"".join(liga(x, e["venue"] if h.startswith("Mais em") else None) for x in sorted(l, key=chave)[:5])}</ul>' for h, l in mais if l)
        cabeca = f'<meta name="robots" content="noindex{",nofollow" if dev else ""}">\n' if dev or past else ''
        if not dev:
            cabeca += (f'<link rel="canonical" href="{url}">\n<meta property="og:type" content="website">\n<meta property="og:site_name" content="Ilha em Cartaz">\n<meta property="og:locale" content="pt_BR">\n<meta property="og:url" content="{url}">\n<meta property="og:title" content="{E(e["name"])}">\n<meta property="og:description" content="{desc}">\n'
                       f'<meta property="og:image" content="{SITE}img/compartilhar.png">\n<meta property="og:image:width" content="1200">\n<meta property="og:image:height" content="630">\n<meta name="twitter:card" content="summary_large_image">\n<script type="application/ld+json">{_ld(e, url, lug, src)}</script>\n')
        conta = ''
        if mede:
            conta = (f"(()=>{{let o=false;try{{o=!!JSON.parse(localStorage.getItem('radar-perfil')||'null')?.dono}}catch{{}}\nif(o||location.hostname!=='ilhaemcartaz.com.br'||navigator.webdriver||/Headless|bot|crawl|spider/i.test(navigator.userAgent))return;const feito={{}},c=a=>{{if(!feito[a]){{feito[a]=1;try{{navigator.sendBeacon('{api[1]}/clique',JSON.stringify({{acao:a,evento:{json.dumps(e['id'])}}}))}}catch{{}}}}}};c('abriu');\n"
                     "for(const t of ['click','auxclick'])document.addEventListener(t,v=>{if(v.button<2&&v.target.closest('[data-fonte]'))c('fonte')});\n"
                     # botões com os mesmos nomes da lista BOTOES do site
                     "const usou={},b=n=>{if(!usou[n]){usou[n]=1;try{navigator.sendBeacon('" + api[1] + "/clique',JSON.stringify({acao:matchMedia('(pointer:coarse)').matches?'celular':'computador',evento:n}))}catch{}}};\n"
                     "document.addEventListener('click',v=>{for(const [s,n] of [['.foot [href*=salvar]','salvar'],['footer a[href*=\"instagram.com\"]','instagram'],['.fcols a','atalhos-do-rodape'],['.fl a','privacidade']])if(v.isTrusted&&v.target.closest(s))b(n)})})();\n" + mede[1] + '\n')
        sai[f'evento/{e["id"]}/index.html'] = f'''<!DOCTYPE html>
<html lang="pt-BR">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>{tit + ": dev" if dev else tit}</title>
<meta name="description" content="{desc}">
{cabeca}{icones}
<link rel="stylesheet" href="/evento/estilo.css?v={v}">
</head>
<body>
<a class="skip" href="#evento">Pular para o evento</a>
<svg width="0" height="0" style="position:absolute" aria-hidden="true">{simb}</svg>
{barra}<div class="sheet">
<header class="cab"><div class="w"><div class="bar">{marca}<a class="btn pri evv" href="/">Veja a agenda</a></div></div></header>
<main class="w evp" id="evento" tabindex="-1">
<nav class="trilha" aria-label="Você está em"><a href="/">Agenda</a><i aria-hidden="true">/</i><a href="/{slug}/">{plural}</a></nav>
<article class="evc evd-p">
<div class="dph k-{cls}">{_capa(e)}{f'<img src="{src}" alt="">' if src else ''}</div>
<div class="dbd">
<div class="dtop"><p class="tags"><span class="tg t-{cls}">{E(e["cat"])}</span>{'<span class="tg fl-esg">Esgotado</span>' if e.get('esgotado') and not past else ''}</p><h1>{E(e["name"])}</h1></div>
<p class="evpas" data-fim="{e.get('end') or ''}"{'>Este evento já passou. <a href="/">Veja o que vem por aí</a>' if past else ' hidden>'}</p>
<dl class="dinfo">{fato('cal', 'Quando', E(dia), E(hora))}{fato('pin', 'Onde', E(e['venue']), E(e['area']))}{fato('tag', 'Entrada' if e.get('free') else 'Ingresso', nb(preco_txt(e)), nb(nota(e)), ' class="wide"')}</dl>
<p class="why">{E(e["why"])}</p>
<p class="credit">Fonte: {E(e["src"])}. {'Fonte oficial' if e['ver'] == 'oficial' else 'Imprensa ou venda de ingressos'}.<br>{cred}</p>
</div>
<div class="foot dfixo"><a class="btn pri" data-fonte href="{E(e["url"])}" target="_blank" rel="noopener">{rot}{ic('ext')}</a><a class="btn" href="/#salvar={E(e["id"])}" rel="nofollow">{ic('bm')}Salvar</a></div>
</article>
<section class="evr" aria-label="Outros eventos">{rel}</section>
</main>
<footer>{onda}<div class="w fr"><div class="fb">{logo}<p>Teatro, shows e exposições em Florianópolis e região.</p>{insta}</div><nav class="fcols evf" aria-label="Atalhos da agenda">{pe}</nav></div>
<div class="w fbase evb"><div class="fx"><p>Agenda atualizada diariamente.</p></div><div class="fl"><a href="/#privacidade" rel="nofollow">Privacidade</a></div></div></footer>
</div>
<script>
{{const p=document.querySelector('.evpas'),h=new Date(),t=[h.getFullYear(),h.getMonth()+1,h.getDate()].map(x=>String(x).padStart(2,'0')).join('-');if(p.hidden&&p.dataset.fim&&p.dataset.fim<t){{p.innerHTML='Este evento já '+'passou. <a href="/">Veja o que vem por aí</a>';p.hidden=false}}}}
{conta}</script>
</body>
</html>
'''
    return sai

def aplica(raiz, base, eventos, status, lug, conferir=False):
    """grava o que mudou e tira a página de quem saiu da agenda; devolve a lista do que estava velho"""
    P = pathlib.Path(raiz); tem = {x.parent.name for x in P.glob('evento/*/index.html')}
    certo = gera(base, eventos, status, lug, tem); velhas = []
    for k, x in certo.items():
        a = P / k
        if not a.exists() or a.read_text('utf-8') != x:
            velhas.append(k)
            if not conferir: a.parent.mkdir(parents=True, exist_ok=True); a.write_text(x, 'utf-8')
    for i in sorted(tem):
        if f'evento/{i}/index.html' not in certo:
            velhas.append(f'evento/{i}/ (sobra)')
            if not conferir: (P / 'evento' / i / 'index.html').unlink(); (P / 'evento' / i).rmdir()
    return velhas
