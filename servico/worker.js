// Ilha em Cartaz: guarda as marcações e notas de cada perfil em um banco D1 (binding "DB").
// Cada pessoa tem um perfil próprio. Criar perfil é aberto, com verificação contra robôs (Turnstile, segredo em TURNSTILE_SECRET) e limite por dia.
// O código de acesso nunca chega aqui: o navegador envia só uma chave derivada dele,
// e o banco guarda apenas o resumo (SHA-256) dessa chave.
// os endereços antigos continuam aceitos: quem está com a página velha aberta não perde marcações
// o dev é fechado (só a conta de Heber abre) e serve para entrar com o perfil verdadeiro; perfil novo de lá é só de teste
const ORIGENS = ['https://ilhaemcartaz.com.br', 'https://dev.ilhaemcartaz.com.br', 'https://ilhaemcartaz.github.io', 'https://radarculturalfloripa.github.io', 'https://heberalvares.github.io'];
const MAX_ERROS = 10, JANELA = 15 * 60 * 1000, MAX_ITENS = 500, MAX_BYTES = 300000;
const DIA = 864e5, MAX_CADASTROS_IP = 10, MAX_CADASTROS = 300; // perfis novos em 24 horas: por conexão e no total
const DECISOES = ['', 'vou', 'talvez', 'nao', 'fui'];

const cab = { 'Vary': 'Origin', 'Cache-Control': 'no-store', 'X-Content-Type-Options': 'nosniff' };
const json = (d, status = 200) => new Response(JSON.stringify(d), { status, headers: { ...cab, 'Content-Type': 'application/json; charset=utf-8' } });
const resumo = async t => [...new Uint8Array(await crypto.subtle.digest('SHA-256', new TextEncoder().encode(t)))].map(b => b.toString(16).padStart(2, '0')).join('');
const iso = s => typeof s === 'string' && s.length <= 30 && !isNaN(Date.parse(s));

function limpa(x) {
  if (!x || typeof x !== 'object' || !iso(x.updatedAt)) return null;
  const o = { updatedAt: new Date(Math.min(Date.parse(x.updatedAt), Date.now())).toISOString() };
  if (typeof x.follow === 'boolean') o.follow = x.follow;
  if (DECISOES.includes(x.decision)) o.decision = x.decision;
  for (const [k, n] of [['wentAt', 30], ['noteAt', 30], ['note', 5000]]) if (typeof x[k] === 'string') o[k] = x[k].slice(0, n);
  return o;
}

/* igual ao nomeId() da página: "José  Silva" e "jose silva" são o mesmo nome */
const nomeId = s => s.normalize('NFD').replace(/[\u0300-\u036f]/g, '').toLowerCase().trim().replace(/\s+/g, ' ');
const publico = p => ({ id: p.id, nome: p.nome, dono: !!p.dono, ...('reserva' in p && { reserva: !!p.reserva }) });

/* uma conexão IPv6 tem endereços quase infinitos: vale o começo, que é o mesmo para a casa toda */
function conexao(ip) {
  if (!ip.includes(':')) return ip;
  const [a, b] = ip.toLowerCase().split('::'), e = a ? a.split(':') : [], d = b ? b.split(':') : [];
  if (b !== undefined) while (e.length + d.length < 8) e.push('0');
  return [...e, ...d].slice(0, 4).map(x => x.replace(/^0+(?=.)/, '')).join(':');
}

/* true: é uma pessoa; false: recusado; null: a verificação não respondeu. Sem o segredo configurado, ninguém cria perfil */
async function pessoa(env, token, ip, origem) {
  if (!env.TURNSTILE_SECRET) return null;
  if (typeof token !== 'string' || !token || token.length > 2048) return false;
  try {
    const r = await fetch('https://challenges.cloudflare.com/turnstile/v0/siteverify', { method: 'POST', body: new URLSearchParams({ secret: env.TURNSTILE_SECRET, response: token, remoteip: ip }), signal: AbortSignal.timeout(10000) });
    if (!r.ok) return null;
    const d = await r.json();
    return d.success === true && d.action === 'criar-perfil' && d.hostname === new URL(origem).hostname;
  } catch (e) {
    console.error(e);
    return null;
  }
}

async function criar(env, h, c, { ip, ipTxt, origem }) {
  const nome = typeof c.nome === 'string' ? c.nome.normalize('NFC').trim().replace(/\s+/g, ' ') : '', nid = nomeId(nome);
  if (nome.length > 30 || !/^[a-z0-9][a-z0-9 ._-]{1,29}$/.test(nid)) return json({ erro: 'nome_invalido' }, 400);
  /* repetir o mesmo pedido (internet caiu na volta) não dá erro */
  const ja = await env.DB.prepare('SELECT id, nome, dono FROM perfis WHERE acesso = ?1 AND nome_id = ?2').bind(h, nid).first();
  if (ja) return json({ perfil: publico(ja), ja: true });
  const agora = Date.now(), desde = agora - DIA;
  const n = await env.DB.prepare('SELECT COUNT(*) AS todos, COALESCE(SUM(ip = ?1), 0) AS daqui FROM cadastros WHERE em > ?2').bind(ip, desde).first();
  if (n.daqui >= MAX_CADASTROS_IP || n.todos >= MAX_CADASTROS) return json({ erro: 'limite' }, 429);
  const ok = await pessoa(env, c.prova, ipTxt, origem);
  if (ok === null) return json({ erro: 'verificacao' }, 503);
  if (!ok) return null;
  if (await env.DB.prepare('SELECT 1 AS ok FROM perfis WHERE nome_id = ?').bind(nid).first()) return json({ erro: 'nome' }, 409);
  const id = crypto.randomUUID();
  try {
    /* o limite é conferido de novo ao gravar, para pedidos simultâneos não passarem dele */
    await env.DB.batch([
      env.DB.prepare('DELETE FROM cadastros WHERE em <= ?').bind(desde),
      env.DB.prepare('INSERT INTO perfis (id, nome, nome_id, acesso, dono, criado) SELECT ?1, ?2, ?3, ?4, 0, ?5 WHERE (SELECT COUNT(*) FROM cadastros) < ?6 AND (SELECT COUNT(*) FROM cadastros WHERE ip = ?7) < ?8').bind(id, nome, nid, h, new Date(agora).toISOString(), MAX_CADASTROS, ip, MAX_CADASTROS_IP),
      env.DB.prepare('INSERT INTO cadastros (ip, em) SELECT ?1, ?2 WHERE EXISTS (SELECT 1 FROM perfis WHERE id = ?3)').bind(ip, agora, id)
    ]);
  } catch (e) {
    if (/UNIQUE/i.test(String(e))) return json({ erro: 'nome' }, 409);
    throw e;
  }
  const p = await env.DB.prepare('SELECT id, nome, dono FROM perfis WHERE id = ?').bind(id).first();
  return p ? json({ perfil: publico(p) }) : json({ erro: 'limite' }, 429);
}

/* quem está conectado troca o próprio código; os outros aparelhos dele precisam entrar de novo */
async function trocar(env, p, c) {
  if (!/^[0-9a-f]{64}$/.test(c.nova || '')) return json({ erro: 'codigo_novo' }, 400);
  await env.DB.prepare('UPDATE perfis SET acesso = ?1 WHERE id = ?2').bind(await resumo(c.nova), p.id).run();
  return json({ perfil: publico(p) });
}

/* 20 letras e números, sem os que se confundem (0/O, 1/I/L) */
async function reservar(env, p) {
  const abc = 'ABCDEFGHJKMNPQRSTUVWXYZ23456789';
  let r = '';
  while (r.length < 20) for (const b of crypto.getRandomValues(new Uint8Array(32))) if (b < 248 && r.length < 20) r += abc[b % 31];
  await env.DB.prepare('INSERT INTO reservas (perfil, resumo, criado) SELECT ?1, ?2, ?3 WHERE EXISTS (SELECT 1 FROM perfis WHERE id = ?1) ON CONFLICT(perfil) DO UPDATE SET resumo = ?2, criado = ?3').bind(p.id, await resumo('reserva:' + r), new Date().toISOString()).run();
  return json({ reserva: r.match(/.{5}/g).join('-') });
}

async function usarReserva(env, h, nid, texto) {
  const rs = await resumo('reserva:' + texto.toUpperCase().replace(/[^A-Z0-9]/g, ''));
  const p = await env.DB.prepare('SELECT p.id, p.nome, p.dono FROM reservas r JOIN perfis p ON p.id = r.perfil WHERE r.resumo = ?1 AND p.nome_id = ?2').bind(rs, nid).first();
  if (!p) return null;
  await env.DB.batch([
    env.DB.prepare('UPDATE perfis SET acesso = ?1 WHERE id = ?2 AND EXISTS (SELECT 1 FROM reservas WHERE perfil = ?2 AND resumo = ?3)').bind(h, p.id, rs),
    env.DB.prepare('DELETE FROM reservas WHERE perfil = ?1 AND resumo = ?2').bind(p.id, rs)
  ]);
  const ok = await env.DB.prepare('SELECT 1 AS ok FROM perfis WHERE id = ?1 AND acesso = ?2').bind(p.id, h).first();
  return ok ? json({ perfil: publico({ ...p, reserva: 0 }) }) : null;
}

/* só a própria pessoa recupera o acesso, com a chave reserva; o nome entra na conta da chave */
async function redefinir(env, h, c) {
  const nid = nomeId(typeof c.nome === 'string' ? c.nome : '');
  const ja = await env.DB.prepare('SELECT id, nome, dono FROM perfis WHERE acesso = ?1 AND nome_id = ?2').bind(h, nid).first();
  if (ja) return json({ perfil: publico(ja) });
  return typeof c.reserva === 'string' ? usarReserva(env, h, nid, c.reserva) : null;
}

/* a própria pessoa apaga tudo o que é dela; o nome confirma o pedido. O perfil do dono, que administra o site, fica fora */
async function excluir(env, p, c) {
  if (p.dono) return json({ erro: 'dono' }, 403);
  if (nomeId(typeof c.nome === 'string' ? c.nome : '') !== nomeId(p.nome)) return json({ erro: 'nome' }, 400);
  await env.DB.batch(['DELETE FROM marcas_perfil WHERE perfil = ?', 'DELETE FROM reservas WHERE perfil = ?', 'DELETE FROM perfis WHERE id = ?'].map(q => env.DB.prepare(q).bind(p.id)));
  return json({ excluido: true });
}

async function sincronizar(env, p, c) {
  const lote = [];
  const grava = env.DB.prepare('INSERT INTO marcas_perfil (perfil, id, dados, em) SELECT ?1, ?2, ?3, ?4 WHERE EXISTS (SELECT 1 FROM perfis WHERE id = ?1) ON CONFLICT(perfil, id) DO UPDATE SET dados = ?3, em = ?4 WHERE ?4 > em');
  for (const [id, x] of Object.entries(c.items || {}).slice(0, MAX_ITENS)) {
    const o = /^[a-z0-9][\w-]{0,119}$/i.test(id) && limpa(x);
    if (o) lote.push(grava.bind(p.id, id, JSON.stringify(o), o.updatedAt));
  }
  const m = c.meta;
  if (m && typeof m.lastReview === 'string' && m.lastReview.length <= 30) {
    const v = { lastReview: m.lastReview, prevReview: typeof m.prevReview === 'string' ? m.prevReview.slice(0, 30) : null };
    lote.push(env.DB.prepare("UPDATE perfis SET meta = ?1 WHERE id = ?2 AND (meta IS NULL OR json_extract(?1, '$.lastReview') > json_extract(meta, '$.lastReview'))").bind(JSON.stringify(v), p.id));
  }
  if (lote.length) await env.DB.batch(lote);
  const r = await env.DB.prepare('SELECT id, dados FROM marcas_perfil WHERE perfil = ?').bind(p.id).all();
  const g = await env.DB.prepare('SELECT meta FROM perfis WHERE id = ?').bind(p.id).first();
  return json({ perfil: publico(p), items: Object.fromEntries(r.results.map(x => [x.id, JSON.parse(x.dados)])), meta: g?.meta ? JSON.parse(g.meta) : null });
}

/* contagem por evento: aberturas e cliques na fonte. Só evento, dia, ação e total; nada sobre quem clicou.
   Os tetos impedem que alguém encha o banco com pedidos falsos */
/* botões principais do site: a mesma lista de BOTOES e CAMPOS do index.html */
const BOTOES = ['atalhos-do-rodape', 'busca', 'calendario', 'categoria', 'confirmar-perfil', 'convidar', 'criar-perfil', 'data', 'e-mail', 'entrar', 'enviar-evento', 'estilo', 'filtros', 'fim-de-semana', 'gratuitos', 'hoje', 'instagram', 'limpar-filtros', 'local', 'meus-eventos', 'novidades', 'ordem', 'perto-de-mim', 'preco', 'privacidade', 'regiao', 'salvar', 'situacao', 'ver-em-agenda', 'ver-em-grade', 'ver-mais', 'voce-foi', 'voltar-ao-topo', 'vou-talvez-fui'];
/* contagens com lista ou formato fixo: opção escolhida nos filtros, link marcado, nada encontrado e agenda que não carregou */
const FORMATOS = {
  escolheu: /^(tipo|estilo|regiao|preco):[\p{L}\d][\p{L}\d &'.-]{0,39}$/u,
  origem: /^((story|destaque|reel|post)(-[a-z0-9-]{1,40})?|amigo|convite)$/,
  vazio: /^(busca|filtros)$/,
  falha: /^agenda$/
};
const MAX_EVENTOS_DIA = 1000, MAX_TOTAL_DIA = 5000;
async function contar(env, req) {
  const txt = (await req.text()).slice(0, 400);
  let c; try { c = JSON.parse(txt) || {}; } catch { return json({ erro: 'pedido' }, 400); }
  /* visita: só "primeira" ou "voltou", e só do Brasil, porque de fora quase tudo é robô */
  if (c.acao === 'visita') {
    if (!['primeira', 'voltou'].includes(c.evento)) return json({ erro: 'pedido' }, 400);
    if (req.cf?.country !== 'BR') return new Response(null, { status: 204, headers: cab });
  } else if (['celular', 'computador'].includes(c.acao)) {
    /* quantas visitas usaram cada botão; o nome tem de estar na lista */
    if (!BOTOES.includes(c.evento)) return json({ erro: 'pedido' }, 400);
    if (req.cf?.country !== 'BR') return new Response(null, { status: 204, headers: cab });
  } else if (typeof c.acao === 'string' && Object.hasOwn(FORMATOS, c.acao)) {
    if (typeof c.evento !== 'string' || !FORMATOS[c.acao].test(c.evento)) return json({ erro: 'pedido' }, 400);
    if (req.cf?.country !== 'BR') return new Response(null, { status: 204, headers: cab });
  } else if (!['abriu', 'fonte'].includes(c.acao) || typeof c.evento !== 'string' || !/^[a-z0-9][\w-]{0,119}$/i.test(c.evento)) return json({ erro: 'pedido' }, 400);
  const dia = new Date(Date.now() - 3 * 36e5).toISOString().slice(0, 10); // horário de Brasília
  await env.DB.prepare('INSERT INTO cliques (dia, evento, acao, total) SELECT ?1, ?2, ?3, 1 WHERE EXISTS (SELECT 1 FROM cliques WHERE dia = ?1 AND evento = ?2 AND acao = ?3) OR (SELECT COUNT(*) FROM cliques WHERE dia = ?1) < ?4 ON CONFLICT(dia, evento, acao) DO UPDATE SET total = total + 1 WHERE total < ?5').bind(dia, c.evento, c.acao, MAX_EVENTOS_DIA, MAX_TOTAL_DIA).run();
  return new Response(null, { status: 204, headers: cab });
}

export default {
  async fetch(req, env) {
    const origem = req.headers.get('Origin');
    if (!ORIGENS.includes(origem)) return json({ erro: 'origem' }, 403);
    const r = await this.responder(req, env, origem);
    r.headers.set('Access-Control-Allow-Origin', origem);
    return r;
  },
  async responder(req, env, origem) {
    if (req.method === 'OPTIONS') return new Response(null, { status: 204, headers: { ...cab, 'Access-Control-Allow-Methods': 'POST', 'Access-Control-Allow-Headers': 'Authorization, Content-Type', 'Access-Control-Max-Age': '86400' } });
    const rota = new URL(req.url).pathname;
    if (req.method !== 'POST' || !['/criar', '/sync', '/trocar', '/redefinir', '/reserva', '/excluir', '/clique'].includes(rota)) return json({ erro: 'rota' }, 404);
    try {
      if (rota === '/clique') return await contar(env, req);
      const chave = /^Bearer ([0-9a-f]{64})$/.exec(req.headers.get('Authorization') || '')?.[1];
      if (!chave) return json({ erro: 'codigo' }, 401);
      if (+(req.headers.get('Content-Length') || 0) > MAX_BYTES) return json({ erro: 'tamanho' }, 413);

      const ipTxt = req.headers.get('CF-Connecting-IP') || '', ip = await resumo('radar:' + conexao(ipTxt)), agora = Date.now();
      const t = await env.DB.prepare('SELECT erros, desde FROM tentativas WHERE ip = ?').bind(ip).first();
      if (t && t.erros >= MAX_ERROS && agora - t.desde < JANELA) return json({ erro: 'espera' }, 429);
      const falhou = async erro => {
        await env.DB.prepare('INSERT INTO tentativas (ip, erros, desde) VALUES (?1, 1, ?2) ON CONFLICT(ip) DO UPDATE SET erros = CASE WHEN ?2 - desde < ?3 THEN erros + 1 ELSE 1 END, desde = CASE WHEN ?2 - desde < ?3 THEN desde ELSE ?2 END').bind(ip, agora, JANELA).run();
        return json({ erro }, erro === 'codigo' ? 401 : 403);
      };

      const h = await resumo(chave), txt = await req.text();
      if (txt.length > MAX_BYTES) return json({ erro: 'tamanho' }, 413);
      const c = JSON.parse(txt || '{}') || {};
      if (rota === '/criar') return await criar(env, h, c, { ip, ipTxt, origem }) || await falhou('robo');
      if (rota === '/redefinir') return await redefinir(env, h, c) || await falhou('reserva');

      const p = await env.DB.prepare('SELECT id, nome, dono, EXISTS (SELECT 1 FROM reservas r WHERE r.perfil = perfis.id) AS reserva FROM perfis WHERE acesso = ?').bind(h).first();
      if (!p) return await falhou('codigo');
      if (t) await env.DB.prepare('DELETE FROM tentativas WHERE ip = ?').bind(ip).run();
      /* registros de erros e de cadastros não ficam guardados: somem depois de um dia */
      await env.DB.batch([env.DB.prepare('DELETE FROM tentativas WHERE desde < ?').bind(agora - DIA), env.DB.prepare('DELETE FROM cadastros WHERE em <= ?').bind(agora - DIA)]);
      if (rota === '/excluir') return await excluir(env, p, c);
      if (rota === '/trocar') return await trocar(env, p, c);
      if (rota === '/reserva') return await reservar(env, p);
      return await sincronizar(env, p, c);
    } catch (e) {
      console.error(e);
      return json({ erro: 'servidor' }, 500);
    }
  }
};
