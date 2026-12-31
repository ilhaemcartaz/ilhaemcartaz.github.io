"""Confere events.json e status.json contra a versão no ar (origin/main). Sai com erro se algo não puder ser enviado."""
import json, re, subprocess, sys, datetime as D, pathlib
R = pathlib.Path(__file__).resolve().parent.parent
git = lambda *a: subprocess.run(['git', '-C', str(R), *a], capture_output=True, text=True, check=True).stdout
err = []
try:
    ev = json.loads((R / 'events.json').read_text('utf-8')); st = json.loads((R / 'status.json').read_text('utf-8'))
except Exception as e:
    sys.exit(f'JSON inválido: {e}')
old = {e['id']: e for e in json.loads(git('show', 'origin/main:events.json'))}
def data(v):
    try: return isinstance(v, str) and len(v) == 10 and bool(D.date.fromisoformat(v))
    except ValueError: return False
OB = 'id name cat start end time venue area why url src ver base tags added updated free inteira pnote'.split()
OP = 'photo imgSrc imgUrl photoKind photoPos checado esgotado compra ilu'.split()
ids, chave = set(), {}
for e in ev:
    i = e.get('id', '?'); novo = i not in old
    x = lambda m: err.append(f'{i}: {m}')
    if not re.fullmatch(r'[a-z0-9][a-z0-9-]{2,110}', str(i)): x('id inválido')
    if i in ids: x('id repetido')
    ids.add(i)
    if novo or e != old[i]:
        falta = [k for k in OB if k not in e and k not in ('updated', 'inteira', 'pnote')] if not novo else [k for k in OB if k not in e]
        if falta: x(f'faltam campos {falta}')
        if set(e) - set(OB) - set(OP): x(f'campos desconhecidos {sorted(set(e) - set(OB) - set(OP))}')
        for k in ('name', 'time', 'venue', 'area', 'why', 'src'):
            if not isinstance(e.get(k), str) or not e[k].strip(): x(f'{k} vazio')
        if e.get('cat') not in ('Teatro', 'Show', 'Exposição'): x('cat inválida')
        if e.get('ver') not in ('oficial', 'imprensa', 'confirmar'): x('ver inválido')
        if e.get('base') not in (1, 2, 3, 4, 5): x('base inválida')
        if not isinstance(e.get('free'), bool): x('free deve ser true ou false')
        if 'esgotado' in e and e['esgotado'] is not True: x('esgotado só pode ser true; se voltou a ter ingresso, tire o campo')
        if not isinstance(e.get('tags'), list) or not all(isinstance(t, str) and t for t in e['tags']): x('tags inválidas')
        for k in ('start', 'end'):
            if e.get(k) is not None and not data(e[k]): x(f'{k} inválido')
        if e.get('cat') != 'Exposição' and not e.get('start'): x('show ou peça sem data')
        if e.get('start') and e.get('end') and e['end'] < e['start']: x('termina antes de começar')
        if not re.match(r'https?://[^\s]+$', str(e.get('url'))) or 'utm_' in str(e.get('url')): x('link inválido ou com utm_')
        if set(e) & {'photo', 'imgSrc', 'imgUrl', 'photoKind', 'photoPos'}: x('a agenda não usa fotos: tire photo, imgSrc, imgUrl, photoKind e photoPos')
        if re.search('[\u2014\u2015]', json.dumps(e, ensure_ascii=False)): x('tem travessão longo')
        agora = (D.datetime.now(D.timezone.utc) - D.timedelta(hours=3)).strftime('%Y-%m-%dT%H:%M')
        if novo:
            for k in ('added', 'updated'):
                if not re.fullmatch(r'\d{4}-\d\d-\d\dT\d\d:\d\d', str(e.get(k))): x(f'{k} fora do formato')
                elif not agora[:8] + '00' <= e[k] <= agora[:11] + '23:59': x(f'{k} não é uma data atual')
            if (e.get('end') or '9999') < agora[:10]: x('evento novo que já passou')
        elif e.get('added') != old[i].get('added'): x('added não pode mudar')
    k = (re.sub(r'\W+', '', str(e.get('name')).lower()), e.get('start'))
    if k in chave: err.append(f'{i}: parece repetir {chave[k]}')
    chave[k] = i
sumiu = set(old) - ids
if sumiu: err.append(f'eventos apagados: {sorted(sumiu)}')
if not data(st.get('conferido')): err.append('status.json: conferido inválido')
hoje = (D.datetime.now(D.timezone.utc) - D.timedelta(hours=3)).strftime('%Y-%m-%dT%H:%M')
at = st.get('atualizado')
if not re.fullmatch(r'\d{4}-\d\d-\d\dT([01]\d|2[0-3]):[0-5]\d', str(at)) or not data(at[:10]): err.append('status.json: atualizado fora do formato AAAA-MM-DDTHH:MM')
elif at > hoje: err.append('status.json: atualizado está no futuro (use a hora de São Paulo)')
elif data(st.get('conferido')) and at[:10] < st['conferido']: err.append('status.json: atualizado é anterior a conferido')
# regra: mudou a agenda, muda o horário do rodapé, mesmo em ajuste pequeno ou em manutenção
ats = json.loads(git('show', 'origin/main:status.json')).get('atualizado') or ''
if ev != list(old.values()) and str(at) <= ats: err.append(f'status.json: events.json mudou, mas o horário do rodapé continua {ats}; ponha em atualizado a hora de agora')
# conferência dupla: todo evento que ainda não passou tem prazo para ser lido de novo
if data(st.get('conferido')):
    c0 = st['conferido']; mais = lambda k: (D.date.fromisoformat(c0) + D.timedelta(k)).isoformat()
    for e in ev:
        if (e.get('end') or '9999') < c0: continue
        # o principal (nome, data, local, horário) precisa estar confirmado para o evento aparecer
        if e.get('ver') != 'confirmar':
            y = lambda m: err.append(f"{e.get('id')}: {m}; use ver \"confirmar\" (o evento sai da vista até ser confirmado)")
            festival = e.get('ver') == 'oficial' and (e.get('start') or '') < (e.get('end') or '')
            if 'a confirmar' in str(e.get('time')).lower() and not festival: y('horário não confirmado')
            if 'a confirmar' in f"{e.get('venue')} {e.get('area')}".lower(): y('local não confirmado')
            if re.search(r'saiu do ar|sem aviso de cancelamento', str(e.get('why')), re.I): y('o texto diz que a fonte saiu do ar')
        c = e.get('checado'); conf = e.get('ver') == 'confirmar' or 'a confirmar' in str(e.get('time')).lower()
        if not data(c) or c > hoje[:10]: err.append(f"{e.get('id')}: checado ausente ou inválido"); continue
        if conf and c < c0: err.append(f"{e.get('id')}: está a confirmar e não foi conferido nesta rodada")
        elif c0 <= (e.get('start') or '') <= mais(2) and c < c0: err.append(f"{e.get('id')}: acontece até {mais(2)} e não foi conferido nesta rodada")
        elif c < mais(-7): err.append(f"{e.get('id')}: última conferência em {c}, há mais de 7 dias")
        # regra: ninguém fica sem valor antes de a página de compra ser aberta
        if not e.get('free') and not (e.get('inteira') or '').strip() and e.get('ver') != 'confirmar':
            b = e.get('compra')
            if not data(b) or b > hoje[:10] or b < mais(-7): err.append(f"{e.get('id')}: sem valor; siga o botão de compra até a página dos ingressos e grave a data em compra")
            if not (e.get('pnote') or '').strip(): err.append(f"{e.get('id')}: sem valor; diga em pnote o que a página de compra mostrou")
if not isinstance(st.get('curadoria'), str) or not 20 < len(st['curadoria']) < 400 or '\u2014' in st['curadoria']: err.append('status.json: curadoria inválida')
# regra de Heber (31/12/2026): nenhum evento aparece sem ilustração
pg = (R / 'index.html').read_text('utf-8')
TEM, LOC = (json.loads(re.search(r'const %s=(\{.*?\});' % n_, pg, re.S)[1].replace("'", '"')) for n_ in ('TEMAS', 'LOCAIS'))
for e in ev:
    if (e.get('end') or '9999') < hoje[:10]: continue
    il = f"img/e/{TEM[e['id']]}.svg" if e['id'] in TEM else f"img/l/{LOC.get(e['venue']) or e.get('ilu')}.svg"
    if not (R / il).exists(): err.append(f"{e['id']}: sem ilustração ({e['venue']}); ponha em ilu o nome de um desenho de img/l, como manda a seção Ilustração de ATUALIZACAO.md")
# perto de mim: bairro novo precisa de um ponto em locais.json (aviso, não impede a publicação)
lug = json.loads((R / 'locais.json').read_text('utf-8')) if (R / 'locais.json').exists() else None
if lug:
    fb = sorted({e['area'] for e in ev if (e.get('end') or '9999') >= hoje[:10] and e.get('ver') != 'confirmar' and e['venue'] not in lug['casas'] and e['area'] not in lug['bairros'] and e['area'] not in ('Florianópolis', 'Vários bairros')})
    if fb: print('AVISO locais.json: bairro sem ponto no mapa, os eventos dele ficam fora do Perto de mim:', fb)
mud = [l[3:] for l in git('status', '--porcelain', '-uall').splitlines()] + git('diff', '--name-only', 'origin/main', 'HEAD').split()
# nas páginas, só o trecho gerado com os eventos escritos pode mudar numa atualização da agenda
sys.path.insert(0, str(R / 'ferramentas')); import paginas
PAGS = ['index.html', *(f'{s}/index.html' for s in paginas.PAGINAS)]
if '--manutencao' not in sys.argv:
    for p_ in PAGS:
        try: igual = paginas.sem_lista((R / p_).read_text('utf-8')) == paginas.sem_lista(git('show', f'origin/main:{p_}'))
        except Exception: igual = False
        if not igual: err.append(f'{p_}: mudou fora da lista de eventos, e isso não pode mudar numa atualização')
fora = sorted({m for m in mud if m not in ('events.json', 'status.json', 'fontes.json', 'sitemap.xml', 'locais.json', 'agenda-completa/index.html', *PAGS) and not m.startswith(('img/', 'evento/'))})
if fora and '--manutencao' not in sys.argv: err.append(f'arquivos que não podem mudar: {fora}')
try:
    fo = json.loads((R / 'fontes.json').read_text('utf-8')); vu = set()
    try: fv = {f['url'] for f in json.loads(git('show', 'origin/main:fontes.json'))}
    except subprocess.CalledProcessError: fv = set()
    for f in fo:
        n = f.get('nome', '?'); y = lambda m: err.append(f'fonte {n}: {m}')
        if set(f) != {'nome', 'url', 'tipo', 'situacao', 'desde', 'visita', 'nota'}: y('campos errados')
        if not re.match(r'https?://[^\s]+$', str(f.get('url'))) or 'utm_' in str(f.get('url')): y('link inválido')
        if f.get('url') in vu: y('link repetido')
        vu.add(f.get('url'))
        if f.get('tipo') not in ('oficial', 'venda', 'imprensa', 'agregador'): y('tipo inválido')
        if f.get('situacao') not in ('ativa', 'pausada'): y('situacao inválida')
        if not data(f.get('desde')) or not (f.get('visita') is None or data(f['visita'])): y('data inválida')
        if f.get('url') not in fv and fv and not f.get('visita'): y('fonte nova sem visita')
        if re.search('[\u2014\u2015]', json.dumps(f, ensure_ascii=False)): y('tem travessão longo')
    if len(fo) < len(fv): err.append('fontes apagadas')
except Exception as e:
    err.append(f'fontes.json inválido: {e}')
# a lista em texto (lida por buscadores e ferramentas de IA) tem de mostrar a mesma agenda
try:
    base = (R / 'index.html').read_text('utf-8'); certo = {'index.html': paginas.home(base), 'agenda-completa/index.html': paginas.completa(base), 'sitemap.xml': paginas.mapa(st), **{f'{s}/index.html': paginas.gera(base, s) for s in paginas.PAGINAS}}
    velha = [k for k, x in certo.items() if (R / k).read_text('utf-8') != x]
    import eventos
    ve = eventos.aplica(R, certo['index.html'], paginas.dados()[0], st, paginas.lugares(), True)
    if ve: velha.append(f'evento/ ({len(ve)} arquivos)')
    if velha: err.append(f'desatualizado: {velha}. Rode python3 ferramentas/paginas.py e envie todos')
except Exception as e: err.append(f'agenda-completa/: {e!r}')
if err: print('REPROVADO'); print('\n'.join('- ' + m for m in err)); sys.exit(1)
nov = [i for i in ids if i not in old]; alt = [e['id'] for e in ev if e['id'] in old and e != old[e['id']]]
print(f'APROVADO: {len(ev)} eventos, {len(nov)} novos, {len(alt)} alterados')
esc = [e['id'] for e in ev if e.get('ver') == 'confirmar' and (e.get('end') or '9999') >= hoje[:10]]
print(f'Fora da vista, à espera de confirmação: {len(esc)}', *esc)
for i in nov: print('  novo:', i)
for i in alt: print('  alterado:', i)
