// O formulário de cadastro, em arquivo comum (PRD 10, seção 8). Uso: node _testes/testa-cadastro.js
// Carrega js/config.js, js/cadastro.js e js/medicao.js num contexto vm, com navegador falso (nada sai para a rede) e prova o contrato do envio:
// o que a lista, a consultoria e o Jovem 2050 mandam numa página sem simulador, o que muda para quem já deixou contato ou já simulou,
// a fila de reenvio e a identidade (id e chave) guardada no navegador.
const fs = require('fs'), path = require('path'), vm = require('vm');
const raiz = path.join(__dirname, '..');
const fonte = f => fs.readFileSync(path.join(raiz, f), 'utf8');

let feitos = 0, falhas = 0;
const t = (msg, fn) => {
  feitos++;
  let r, erro = '';
  try { r = fn(); } catch (e) { r = false; erro = ' (erro: ' + e.message + ')'; }
  if (!r) falhas++;
  console.log((r ? '  ✓ ' : '  ✗ FALHOU: ') + msg + erro);
};
const mesmas = (a, b) => JSON.stringify([...a].sort()) === JSON.stringify([...b].sort());

// ---------- o navegador falso ----------
const armazem = inicial => { const m = new Map(Object.entries(inicial || {}).map(([k, v]) => [k, JSON.stringify(v)])); return { m, getItem: k => m.has(k) ? m.get(k) : null, setItem: (k, v) => { m.set(k, String(v)); }, removeItem: k => m.delete(k) }; };
function elemento(id) {
  const ouvintes = {}, el = {
    id, value: '', checked: false, innerHTML: '', textContent: '', hidden: false, open: false, scrollTop: 0, tabIndex: 0, offsetWidth: 1, style: {}, ouvintes,
    attrs: {}, classes: new Set(), focado: false, isConnected: true,
    classList: { add: c => el.classes.add(c), remove: c => el.classes.delete(c), contains: c => el.classes.has(c) },
    setAttribute(k, v) { el.attrs[k] = String(v); }, removeAttribute(k) { delete el.attrs[k]; }, getAttribute: k => el.attrs[k] ?? null,
    addEventListener(tipo, f) { (ouvintes[tipo] = ouvintes[tipo] || []).push(f); },
    focus() { el.focado = true; }, scrollIntoView(o) { el.rolagens = (el.rolagens || []).concat([o]); }, showModal() { el.open = true; }, close() { el.open = false; }, closest: () => el,
    querySelector: () => null, querySelectorAll: () => []
  };
  return el;
}
function navegador({ local, sessao, url = 'https://www.projeto2050.com/assinatura/', fetch, ganchos, config = {}, mov = false, semDlg = false, script = 'ok', relogio = false, busca = '?utm_source=teste', hash = '#x', semHistory = false }) {
  const els = new Map(), forms = new Map(), chamadas = [], abertos = [];
  // o Turnstile falso: o script do Cloudflare nunca é carregado de verdade. script: 'ok' (carrega), 'falha' (bloqueado) ou 'nunca' (não responde). relogio: os timers só disparam quando o teste manda.
  const scripts = [], renders = [], removidos = [], timers = [];
  const turnstile = { render: (el, o) => { renders.push({ el, o }); return 'w' + renders.length; }, remove: id => removidos.push(id) };
  const cabeca = { appendChild: s => { scripts.push(s); if (script === 'ok') queueMicrotask(() => { sandbox.turnstile = turnstile; s.onload(); }); else if (script === 'falha') queueMicrotask(() => s.onerror()); } };
  // como no navegador: redesenhar o diálogo (innerHTML) joga fora a caixa antiga do l- e do k-, que fica desconectada
  const redesenha = el => { let h = ''; Object.defineProperty(el, 'innerHTML', { get: () => h, set: v => { h = v; for (const [i, x] of els) if (/^[lk]-captcha$/.test(i)) { x.isConnected = false; els.delete(i); } } }); };
  // o formulário do diálogo (l- e k-) fica dentro do <dialog> enquanto o HTML dele está desenhado; o do simulador (c-) não está em diálogo
  const novoForm = pre => { const f = elemento('form-' + pre); f.closest = sel => sel === 'dialog' ? (pegar('dlg-c').innerHTML.includes('id="' + pre + '-nome"') ? pegar('dlg') : null) : f; return f; };
  const pegar = id => { if (!els.has(id)) { const e = elemento(id); if (id === 'dlg-c') redesenha(e); els.set(id, e); } return els.get(id); };
  const doc = {
    referrer: '', readyState: 'complete', head: cabeca, documentElement: { classList: { contains: c => mov && c === 'mov' } },
    getElementById: id => {
      if (/^[lk]-captcha(-erro)?$/.test(id) && !pegar('dlg-c').innerHTML.includes('id="' + id + '"')) return null;   // como no navegador: sem a caixa desenhada, não há elemento
      const el = pegar(id);
      if (!el.closestPronto) { el.closestPronto = true; el.closest = sel => { if (sel !== 'form') return el; const pre = id.split('-')[0]; if (!forms.has(pre)) forms.set(pre, novoForm(pre)); return forms.get(pre); }; }
      return el;
    },
    querySelector: q => semDlg && q === '#dlg' ? null : q[0] === '#' ? doc.getElementById(q.slice(1)) : pegar(q), querySelectorAll: () => [], addEventListener() {},
    createElement: () => ({}), getElementsByTagName: () => [{ parentNode: { insertBefore() {} } }]   // o que o carregador do pixel usa
  };
  const sandbox = {
    document: doc, location: { href: url + busca + hash, search: busca }, URL, navigator: { userAgent: 'Mozilla/5.0 (X11; Linux) teste' },
    localStorage: armazem(local), sessionStorage: armazem(sessao), URLSearchParams, console: { warn() {}, log() {}, error() {} },
    setTimeout: (f, ms) => { if (relogio) { timers.push({ f, ms, vivo: true }); return timers.length - 1; } const h = setTimeout(f, ms); if (h.unref) h.unref(); return h; },
    clearTimeout: h => { if (relogio) { if (timers[h]) timers[h].vivo = false; } else clearTimeout(h); },
    fetch: (u, o) => { chamadas.push({ u, o, corpo: JSON.parse(o.body) }); return fetch ? fetch(u, o) : Promise.resolve({}); },
    open: (...a) => abertos.push(a)
  };
  const trocas = [];   // o que o código escreveu na barra de endereço
  if (!semHistory) sandbox.history = { state: null, replaceState: (s, titulo, u) => { trocas.push(String(u)); sandbox.location.href = String(u); } };
  sandbox.window = sandbox;
  vm.createContext(sandbox);
  vm.runInContext(fonte('js/config.js'), sandbox, { filename: 'js/config.js' });
  vm.runInContext('CONFIG.TURNSTILE_SITEKEY = ' + JSON.stringify(config.TURNSTILE_SITEKEY ?? ''), sandbox);   // o config real traz a chave; os testes partem sem ela, e quem quer a caixa passa a sua
  if (config.CONSULTORIA_URL !== undefined) vm.runInContext('CONFIG.CONSULTORIA_URL = ' + JSON.stringify(config.CONSULTORIA_URL), sandbox);
  vm.runInContext(fonte('js/cadastro.js'), sandbox, { filename: 'js/cadastro.js' });
  if (ganchos) Object.assign(sandbox.Cadastro.ganchos, ganchos);   // a home põe os ganchos depois do arquivo comum, pelo objeto exposto
  return { cfg: () => vm.runInContext('CONFIG', sandbox), w: sandbox, C: sandbox.Cadastro, trocas, els, pegar, forms, chamadas, abertos, scripts, renders, removidos, lojaLocal: sandbox.localStorage, lojaSessao: sandbox.sessionStorage,
    dispara: ms => timers.filter(x => x.vivo && x.ms === ms).forEach(x => { x.vivo = false; x.f(); }) };
}
const lerLoja = (loja, k) => JSON.parse(loja.getItem(k) || 'null');

const LEAD = { id: 'SANTIGO1', chave: 'kchavefixa0123456789abcdef012345', contato: { nome: 'Bia Antiga', email: 'bia@exemplo.com', whatsapp: '48988887777', aceites: ['x'] } };
const SIM = { uf: 'RJ', custo: 12000, chute: 1, pais: 'USA', st: 'FL', age: 40, ret: 62, investido: 300000, dolar: 5, aporte: 1000 };
const CHAVES_BASE = ['id', 'empresa', 'nome', 'email', 'whatsapp', 'utm_source', 'utm_medium', 'utm_campaign', 'utm_content', 'ref', 'indicado_por', 'referrer', 'pagina', 'dispositivo', 'instagram_app'];
const CHAVES_SIMULACAO = ['estado_brasil', 'custo_mensal_brl', 'chute_usd', 'acertou_chute', 'destino', 'destino_em', 'estado_eua', 'nivel_preco', 'usd_mes', 'idade', 'idade_renda', 'anos', 'investido_brl', 'pct_dolar', 'aporte_brl',
  'vida_global_usd', 'vida_global_brl', 'projecao_usd', 'ritmo_pct', 'aporte_extra_brl', 'vida_global_brasil_usd', 'cambio', 'retorno_real_pct', 'retirada_mes_pct', 'relatorio'];

console.log('\n=== config.js ===');
t('js/config.js tem o bloco CONFIG com o endereço do receptor e o PAISES não está lá', () => {
  const c = fonte('js/config.js');
  return /^const CONFIG = \{[\s\S]*?\n\};/m.test(c) && /ENDPOINT: "https:\/\/script\.google\.com\//.test(c) && !/PAISES/.test(c);
});

t('com META_PIXEL_ID preenchido o pixel inicia com esse número e marca a visita', () => {
  const n = navegador({}), fila = n.w.fbq.queue.map(a => [...a]);
  return !!n.cfg().META_PIXEL_ID && JSON.stringify(fila.slice(0, 2)) === JSON.stringify([['init', n.cfg().META_PIXEL_ID], ['track', 'PageView']]);
});
t('numa página sem o <dialog id="dlg"> o arquivo carrega e window.Cadastro existe', () => {
  const { C } = navegador({ semDlg: true });
  return !!C && typeof C.montarLista === 'function' && typeof C.abrirLista === 'function';
});

console.log('\n=== numa página sem simulador (o payload de cada janela) ===');
t('(a) a lista leva as chaves da home sem simulação e "modo" lista de espera', () => {
  const { C } = navegador({});
  const p = C.montarLista(false);
  return mesmas(Object.keys(p), [...CHAVES_BASE, 'modo']) && p.modo === 'lista de espera' && p.id === null && p.pagina === 'https://www.projeto2050.com/assinatura/' && p.utm_source === 'teste';
});
t('(a) o Jovem 2050 leva as mesmas chaves, mais interesse_jovem', () => {
  const { C } = navegador({});
  const p = C.montarLista(true);
  return mesmas(Object.keys(p), [...CHAVES_BASE, 'modo', 'interesse_jovem']) && p.interesse_jovem === 'sim' && p.modo === 'lista de espera';
});
t('(a) a consultoria leva as mesmas chaves, mais interesse_consultoria, patrimonio_faixa e consultoria_mensagem; sem contato antes, modo "consultoria global"', () => {
  const { C } = navegador({});
  const p = C.montarConsultoria(true, 'De R$ 1 a 5 milhões', 'Quero organizar tudo');
  return mesmas(Object.keys(p), [...CHAVES_BASE, 'modo', 'interesse_consultoria', 'patrimonio_faixa', 'consultoria_mensagem']) &&
    p.modo === 'consultoria global' && p.interesse_consultoria === 'sim' && p.patrimonio_faixa === 'De R$ 1 a 5 milhões' && p.consultoria_mensagem === 'Quero organizar tudo';
});
t('(a) o contato guardado e o aceite vão no envio: consentimento "sim" e o texto marcado', () => {
  const { C } = navegador({ local: { p2050_lead: { ...LEAD, contato: { ...LEAD.contato, aceites: ['texto A', 'texto B'] } } } });
  const p = C.montarLista(false);
  return p.nome === 'Bia Antiga' && p.email === 'bia@exemplo.com' && p.whatsapp === '48988887777' && p.consentimento === 'sim' && p.consentimento_texto === 'texto A | texto B';
});
t('(a) contato guardado sem aceite nenhum não afirma consentimento', () => {
  const { C } = navegador({ local: { p2050_lead: { ...LEAD, contato: { nome: 'Bia', email: 'bia@exemplo.com', aceite: true } } } });
  const p = C.montarLista(false);
  return !('consentimento' in p) && !('consentimento_texto' in p);
});

console.log('\n=== quem já deixou contato ===');
t('(b) com p2050_lead gravado, a lista vai sem "modo"', () => {
  const { C } = navegador({ local: { p2050_lead: LEAD } });
  const p = C.montarLista(false), j = C.montarLista(true);
  return !('modo' in p) && !('modo' in j) && p.id === 'SANTIGO1';
});
t('(b) com p2050_lead gravado, a consultoria vai sem "modo" (como já ia)', () => {
  const { C } = navegador({ local: { p2050_lead: LEAD } });
  return !('modo' in C.montarConsultoria(false, 'Até R$ 300 mil', ''));
});
t('(b) na home (com o gancho da simulação) a lista segue como antes: "lista de espera" mesmo com contato guardado', () => {
  const { C } = navegador({ local: { p2050_lead: LEAD }, ganchos: { dadosDaSimulacao: () => null } });
  return C.montarLista(false).modo === 'lista de espera';
});

console.log('\n=== quem já simulou ===');
t('(c) com p2050_sim completo no sessionStorage, nenhum campo da simulação vai no envio', () => {
  const { C } = navegador({ sessao: { p2050_sim: SIM } });
  const ps = [C.montarLista(false), C.montarLista(true), C.montarConsultoria(true, 'Até R$ 300 mil', ''), C.payload('simulador')];
  return ps.every(p => CHAVES_SIMULACAO.every(k => !(k in p)));
});
t('(c) jaSimulou: completo vale; faltando aporte, chute ou dólar não vale; investido 0 dispensa o dólar', () => {
  const com = s => navegador({ sessao: s ? { p2050_sim: s } : {} }).C.jaSimulou();
  return com(SIM) === true && com({ ...SIM, investido: 0, dolar: null }) === true && com({ ...SIM, aporte: null }) === false && com({ ...SIM, chute: null }) === false &&
    com({ ...SIM, investido: 5, dolar: null }) === false && com({ ...SIM, pais: '' }) === false && com({ ...SIM, uf: '' }) === false && com(null) === false;
});
t('(c) sessionStorage com lixo não derruba a página', () => {
  const n = navegador({});
  n.lojaSessao.setItem('p2050_sim', '{lixo');
  return n.C.jaSimulou() === false;
});
t('(c) na home, quem decide se já simulou é o gancho dadosDaSimulacao, e o que ele devolve entra no envio', () => {
  const dados = { estado_brasil: 'São Paulo', custo_mensal_brl: 20000, relatorio: { numero: 1 } };
  const { C } = navegador({ ganchos: { dadosDaSimulacao: () => dados } });
  const p = C.montarLista(false);
  return C.jaSimulou() === true && p.modo === 'lista + simulador' && p.estado_brasil === 'São Paulo' && p.relatorio.numero === 1;
});

console.log('\n=== o ref_lead sai do endereço depois de lido ===');
const COM_REF = { busca: '?utm_source=indicacao&ref_lead=ABC12345&q=1', hash: '#sim' };
t('lida a origem, só o ref_lead sai do endereço (o resto da query e o hash ficam), e indicado_por segue no envio e no armazenamento', () => {
  const n = navegador(COM_REF);
  return JSON.stringify(n.trocas) === JSON.stringify(['https://www.projeto2050.com/assinatura/?utm_source=indicacao&q=1#sim']) &&
    n.C.payload('lista de espera').indicado_por === 'ABC12345' && lerLoja(n.lojaLocal, 'p2050_origem').indicado_por === 'ABC12345';
});
t('sem ref_lead o endereço não é reescrito', () => navegador({}).trocas.length === 0);
t('sem history no navegador a página carrega e indicado_por segue no envio', () => navegador({ ...COM_REF, semHistory: true }).C.payload('lista de espera').indicado_por === 'ABC12345');

console.log('\n=== a medição do GA4 (js/medicao.js) ===');
const SUJO = 'https://www.projeto2050.com/?utm_source=x&ref_lead=ABC12345&nome=Fulano#sim';
function medicao({ url = SUJO, referrer = 'https://www.projeto2050.com/?ref_lead=ABC12345', semOcioso = false } = {}) {
  const scripts = [], ouvintes = {}, ociosos = [], prazos = [], timers = [];
  const sandbox = { URL, URLSearchParams, location: { href: url, hostname: new URL(url).hostname }, document: { referrer, createElement: () => ({}), head: { appendChild: s => scripts.push(s) } },
    addEventListener: (tipo, f) => { ouvintes[tipo] = f; }, setTimeout: f => timers.push(f) };
  if (!semOcioso) sandbox.requestIdleCallback = (f, o) => { ociosos.push(f); prazos.push(o && o.timeout); };
  sandbox.window = sandbox;
  vm.createContext(sandbox);
  vm.runInContext(fonte('js/medicao.js'), sandbox, { filename: 'js/medicao.js' });
  const fila = () => (sandbox.dataLayer || []).map(a => [...a]);
  return { w: sandbox, scripts, ouvintes, ociosos, prazos, timers, fila, eventos: () => fila().filter(a => a[0] === 'event').map(a => a.slice(1)) };
}
const ajustes = m => (m.fila().find(a => a[0] === 'set') || [])[1] || {};

t('o endereço e a página anterior limpos entram por "set", antes de tudo (o gtag.js real ignora o que vai no config): ref_lead e nome não vão, utm_source fica', () => {
  const m = medicao(), [set, js, config] = m.fila(), tudo = JSON.stringify(m.fila());
  return set[0] === 'set' && js[0] === 'js' && config[0] === 'config' && config[1] === 'G-FRLXTSDM2T' &&
    set[1].page_location === 'https://www.projeto2050.com/?utm_source=x' && set[1].page_referrer === 'https://www.projeto2050.com/' &&
    !tudo.includes('ABC12345') && !tudo.includes('Fulano') && !tudo.includes('#sim');
});
t('sem sinais do Google nem de personalização de anúncios', () => {
  const o = ajustes(medicao());
  return o.allow_google_signals === false && o.allow_ad_personalization_signals === false;
});
t('do endereço ficam os utm_*, gclid, gbraid e wbraid, e só eles', () => {
  const o = ajustes(medicao({ url: 'https://projeto2050.com/blog/x/?utm_medium=b&q=Fulano&utm_campaign=c&gclid=g1&gbraid=g2&wbraid=g3&ref=amigo&email=a%40b.com#x' }));
  return o.page_location === 'https://projeto2050.com/blog/x/?utm_medium=b&utm_campaign=c&gclid=g1&gbraid=g2&wbraid=g3';
});
t('utm_source "blog" ou "site" é link de dentro do site: nenhum utm_* vai ao GA4, nem do endereço nem da página anterior; o gclid fica', () =>
  ['blog', 'site'].every(origem => {
    const u = 'https://www.projeto2050.com/?utm_source=' + origem + '&utm_medium=artigo&utm_campaign=c&gclid=g1#sim';
    const o = ajustes(medicao({ url: u, referrer: u }));
    return o.page_location === 'https://www.projeto2050.com/?gclid=g1' && o.page_referrer === 'https://www.projeto2050.com/?gclid=g1';
  }) && ajustes(medicao({ url: 'https://www.projeto2050.com/?utm_source=blogueiro&utm_medium=b' })).page_location === 'https://www.projeto2050.com/?utm_source=blogueiro&utm_medium=b');
t('a página anterior de fora vai só com origem e caminho; a do próprio site mantém os utm; sem página anterior, vazio; a que não é endereço não quebra', () => {
  const de = referrer => ajustes(medicao({ referrer })).page_referrer;
  return de('https://exemplo.com/a/b?utm_source=z&q=Fulano#x') === 'https://exemplo.com/a/b' && de('android-app://com.google.android.gm/') === 'android-app://com.google.android.gm/' &&
    de('https://projeto2050.com/dados/?utm_source=y&ref_lead=ABC12345') === 'https://projeto2050.com/dados/?utm_source=y' && de('') === '' && de('não é endereço') === '';
});
t('fora de projeto2050.com (local, prévia) nada vai para a fila e nenhum script é pedido', () =>
  ['http://localhost:8000/', 'http://127.0.0.1:5500/index.html', 'https://piassumtheodoro.github.io/projeto2050/'].every(url => {
    const m = medicao({ url });
    return m.w.dataLayer === undefined && m.w.gtag === undefined && m.w.medir === undefined && !m.ouvintes.load && m.scripts.length === 0;
  }));
t('o gtag.js só é pedido depois do load, num momento ocioso, com prazo de 2 s (aparelho que nunca fica ocioso também conta)', () => {
  const m = medicao(), antes = m.scripts.length;
  m.ouvintes.load();
  const noLoad = m.scripts.length;
  m.ociosos.forEach(f => f());
  return antes === 0 && noLoad === 0 && m.prazos.join() === '2000' && m.scripts.length === 1 && m.scripts[0].src === 'https://www.googletagmanager.com/gtag/js?id=G-FRLXTSDM2T' && m.scripts[0].async === true;
});
t('sem requestIdleCallback, o setTimeout pede o gtag.js depois do load', () => {
  const m = medicao({ semOcioso: true }), antes = m.timers.length + m.scripts.length;
  m.ouvintes.load(); m.timers.forEach(f => f());
  return antes === 0 && m.scripts.length === 1;
});
t('cada formulário sai como generate_lead com o seu valor fixo; content_name desconhecido sai sem o parâmetro', () => {
  const m = medicao();
  ['Simulador vida global', 'Lista de espera', 'Lista Jovem 2050', 'Consultoria Global', 'fulano@exemplo.com'].forEach(n => m.w.medir('Lead', { content_name: n, email: 'a@b.com' }));
  return JSON.stringify(m.eventos()) === JSON.stringify([...['simulador', 'lista_espera', 'jovem_2050', 'consultoria_global'].map(f => ['generate_lead', { formulario: f }]), ['generate_lead', {}]]);
});
t('os outros eventos saem com o nome do GA4 e sem parâmetro nenhum; SubmitApplication e nome fora do mapa não saem', () => {
  const m = medicao();
  ['InitiateCheckout', 'SimuladorInicio', 'Chute', 'BaixarPDF', 'Compartilhar', 'SubmitApplication', 'PageView', 'Outro', 'toString'].forEach(n => m.w.medir(n, { content_name: 'Consultoria Global', value: 1 }));
  return JSON.stringify(m.eventos()) === JSON.stringify(['consultoria_abrir', 'simulador_inicio', 'simulador_chute', 'baixar_pdf', 'share'].map(n => [n, {}]));
});
t('um erro na medição não sai dela: dataLayer estragada e evento sem dados não quebram a página', () => {
  const m = medicao();
  m.w.medir('Lead');
  m.w.dataLayer = null;
  m.w.medir('Chute');
  return true;
});

const marcaTres = n => { n.C.evento('Lead', { content_name: 'Lista de espera' }); n.C.evento('Chute', {}, true); n.C.evento('InitiateCheckout', { content_name: 'Consultoria Global' }); };
const doPixel = n => JSON.stringify(n.w.fbq.queue.map(a => [...a]));
const PIXEL = () => JSON.stringify([['init', navegador({}).cfg().META_PIXEL_ID], ['track', 'PageView'], ['track', 'Lead', { content_name: 'Lista de espera' }], ['trackCustom', 'Chute', {}], ['track', 'InitiateCheckout', { content_name: 'Consultoria Global' }]]);
t('evento() de js/cadastro.js: sem o medicao.js o pixel recebe o de sempre e nada quebra', () => {
  const n = navegador({});
  marcaTres(n);
  return doPixel(n) === PIXEL();
});
t('evento() passa o mesmo nome e os mesmos dados à medição, sem mudar o que o pixel recebe, mesmo se a medição falhar', () => {
  const n = navegador({}), falha = navegador({}), vistos = [];
  n.w.medir = (nome, dados) => vistos.push([nome, dados]);
  falha.w.medir = () => { throw new Error('x'); };
  marcaTres(n); marcaTres(falha);
  return doPixel(n) === PIXEL() && doPixel(falha) === PIXEL() && vistos.map(v => v[0]).join() === 'Lead,Chute,InitiateCheckout' && vistos[0][1].content_name === 'Lista de espera';
});
t('um pixel que falha não tira o evento da medição', () => {
  const n = navegador({}), vistos = [];
  n.w.fbq = () => { throw new Error('x'); };
  n.w.medir = nome => vistos.push(nome);
  n.C.evento('Chute', {}, true);
  return vistos.join() === 'Chute';
});

console.log('\n=== o envio, a fila e a identidade ===');
const ok = () => Promise.resolve({});
const falha = () => Promise.reject(new TypeError('Failed to fetch'));
(async () => {
  const resultados = [];
  const ta = (msg, fn) => resultados.push([msg, fn]);

  ta('(d) fetch que falha põe o envio em p2050_pendentes e devolve "pendente"', async () => {
    const n = navegador({ fetch: falha });
    const p = n.C.montarLista(false);
    const r = await n.C.enviar(p);
    const fila = lerLoja(n.lojaLocal, 'p2050_pendentes');
    return r === 'pendente' && fila.length === 1 && fila[0].modo === 'lista de espera' && !('chave' in fila[0]);
  });
  ta('(d) a fila guarda no máximo os 5 últimos', async () => {
    const n = navegador({ fetch: falha });
    for (let i = 0; i < 7; i++) await n.C.enviar({ id: 'S' + i });
    const fila = lerLoja(n.lojaLocal, 'p2050_pendentes');
    return fila.length === 5 && fila[0].id === 'S2' && fila[4].id === 'S6';
  });
  ta('(d) um carregamento seguinte reenvia a fila e a esvazia', async () => {
    const velho = navegador({ fetch: falha });
    await velho.C.enviar(velho.C.montarLista(false));
    const fila = lerLoja(velho.lojaLocal, 'p2050_pendentes');
    const novo = navegador({ local: { p2050_pendentes: fila, p2050_lead: LEAD }, fetch: ok });
    await new Promise(r => setTimeout(r, 20));
    return novo.chamadas.length === 1 && novo.chamadas[0].corpo.modo === 'lista de espera' && novo.chamadas[0].corpo.chave === LEAD.chave &&
      JSON.stringify(lerLoja(novo.lojaLocal, 'p2050_pendentes')) === '[]';
  });
  ta('(d) o reenvio que falha de novo volta para a fila', async () => {
    const fila = [{ id: 'S1', modo: 'lista de espera' }];
    const n = navegador({ local: { p2050_pendentes: fila }, fetch: falha });
    await new Promise(r => setTimeout(r, 20));
    const depois = lerLoja(n.lojaLocal, 'p2050_pendentes');
    return depois.length === 1 && depois[0].id === 'S1';
  });
  ta('(d) o envio vai ao ENDPOINT, como texto, com a chave na frente do corpo; sem ENDPOINT nada é enviado e devolve "demo"', async () => {
    const n = navegador({ fetch: ok });
    const r = await n.C.enviar({ id: 'S1' });
    const c = n.chamadas[0];
    const sem = navegador({ fetch: ok });
    sem.cfg().ENDPOINT = '';
    const r2 = await sem.C.enviar({ id: 'S1' });
    return r === 'ok' && c.u === n.cfg().ENDPOINT && /^https:\/\/script\.google\.com\//.test(c.u) && c.o.method === 'POST' && c.o.mode === 'no-cors' &&
      c.o.headers['Content-Type'] === 'text/plain;charset=utf-8' && Object.keys(c.corpo)[0] === 'chave' && r2 === 'demo' && sem.chamadas.length === 0;
  });
  ta('(e) o id e a chave lidos de p2050_lead são os do envio', async () => {
    const n = navegador({ local: { p2050_lead: LEAD }, fetch: ok });
    const p = n.C.montarLista(false);
    await n.C.enviar(p);
    return p.id === LEAD.id && n.chamadas[0].corpo.id === LEAD.id && n.chamadas[0].corpo.chave === LEAD.chave && n.C.leadId === LEAD.id;
  });
  ta('(e) quem tem id e não tem chave ganha uma, gravada em p2050_lead, que vale no envio', async () => {
    const n = navegador({ local: { p2050_lead: { id: 'S9', contato: LEAD.contato } }, fetch: ok });
    await n.C.enviar({ id: 'S9' });
    const gravada = lerLoja(n.lojaLocal, 'p2050_lead');
    return /^k[0-9a-z]{20,}$/.test(gravada.chave) && gravada.id === 'S9' && n.chamadas[0].corpo.chave === gravada.chave;
  });
  ta('(e) a origem da primeira visita (p2050_origem) vale nas páginas seguintes, e a utm da visita nova só entra se ainda não há origem', async () => {
    const guardada = { utm_source: 'insta', utm_medium: 'bio', utm_campaign: 'c1', utm_content: '', ref: '', indicado_por: '', referrer: '' };
    const velha = navegador({ local: { p2050_origem: guardada } });
    const nova = navegador({});
    return velha.C.montarLista(false).utm_source === 'insta' && JSON.stringify(lerLoja(velha.lojaLocal, 'p2050_origem')) === JSON.stringify(guardada) &&
      lerLoja(nova.lojaLocal, 'p2050_origem').utm_source === 'teste';
  });

  // ---------- o formulário (ligarForm) com um DOM falso ----------
  const prepara = (n, pre) => {
    const g = id => n.pegar(pre + id);
    return { g, enviar: async () => { const f = n.forms.get(pre.replace('-', '')); let parou = false; await f.ouvintes.submit[0]({ preventDefault() { parou = true; } }); return parou; } };
  };
  const preencheValido = (g, aceite = true) => { g('nome').value = ' Ana Teste '; g('email').value = ' Ana@Exemplo.com '; g('whats').value = '(48) 99999-9999'; g('aceite').checked = aceite; g('empresa').value = ''; };

  ta('o envio vazio mostra as mensagens de erro na tela, não grava contato e não envia', async () => {
    const n = navegador({ fetch: ok });
    const textos = n.w.Cadastro.TEXTO_ACEITE;
    let depois = 0;
    n.C.ligarForm('l-', { whatsOpcional: true, texto: textos }, async () => { depois++; });
    const { g, enviar } = prepara(n, 'l-');
    await enviar();
    return g('nome-erro').textContent === 'Erro: escreva seu nome.' && g('email-erro').textContent === 'Erro: confira o e-mail, ele precisa ter @ e domínio.' &&
      g('whats-erro').textContent === '' && g('aceite-erro').textContent === 'Erro: marque o aceite para continuar.' &&
      g('nome').focado && depois === 0 && n.lojaLocal.getItem('p2050_lead') === null && n.chamadas.length === 0;
  });
  ta('WhatsApp fora do formato, obrigatório na consultoria, mostra o erro; o extra da consultoria também', async () => {
    const n = navegador({ fetch: ok });
    n.C.ligarForm('k-', { whatsOpcional: false, texto: n.C.TEXTO_ACEITE_CONS, extra: marca => marca(n.pegar('k-faixa'), n.pegar('k-faixa').value ? '' : 'escolha a faixa de patrimônio.') }, async () => {});
    const { g, enviar } = prepara(n, 'k-');
    preencheValido(g); g('whats').value = '';
    await enviar();
    const a = g('whats-erro').textContent, f = g('faixa-erro').textContent;
    return a === 'Erro: use DDD + número, como (48) 99999-9999.' && f === 'Erro: escolha a faixa de patrimônio.';
  });
  ta('o envio válido grava o contato com aceite e a chave, chama o gancho aoGravarContato e depois o resto do fluxo', async () => {
    const vistos = [];
    const n = navegador({ fetch: ok, ganchos: { aoGravarContato: f => vistos.push(f) } });
    let depois = 0;
    n.C.ligarForm('l-', { whatsOpcional: true, texto: n.C.TEXTO_ACEITE }, async () => { depois++; });
    const { g, enviar } = prepara(n, 'l-');
    preencheValido(g);
    n.pegar('l-enviar');
    await enviar();
    const gravado = lerLoja(n.lojaLocal, 'p2050_lead');
    return depois === 1 && /^S[0-9A-Z]{6,}$/.test(gravado.id) && /^k[0-9a-z]{20,}$/.test(gravado.chave) && gravado.contato.nome === 'Ana Teste' && gravado.contato.email === 'ana@exemplo.com' &&
      gravado.contato.whatsapp === '48999999999' && JSON.stringify(gravado.contato.aceites) === JSON.stringify([n.C.TEXTO_ACEITE]) && vistos.join() === 'gravado' &&
      n.C.leadId === gravado.id && n.C.contato.email === 'ana@exemplo.com' && n.pegar('l-enviar').disabled === true && n.pegar('l-enviar').textContent === 'Enviando…';
  });
  ta('o campo de armadilha (empresa) preenchido vai no contato e o aceite de outro formulário se soma, sem repetir', async () => {
    const n = navegador({ fetch: ok, local: { p2050_lead: { ...LEAD, contato: { ...LEAD.contato, aceites: [] } } } });
    n.C.ligarForm('l-', { whatsOpcional: true, texto: n.C.TEXTO_ACEITE }, async () => {});
    n.C.ligarForm('k-', { whatsOpcional: false, texto: n.C.TEXTO_ACEITE_CONS }, async () => {});
    const l = prepara(n, 'l-'), k = prepara(n, 'k-');
    preencheValido(l.g); l.g('empresa').value = 'Spam Ltda'; await l.enviar();
    const p1 = n.C.payload('lista de espera');
    preencheValido(k.g); await k.enviar(); await l.enviar();
    const p2 = n.C.payload('consultoria global');
    return p1.empresa === 'Spam Ltda' && p2.consentimento_texto === n.C.TEXTO_ACEITE + ' | ' + n.C.TEXTO_ACEITE_CONS;
  });

  // ---------- as janelas ----------
  ta('a lista numa página sem simulador: tela de sucesso convida ao simulador por /#sim, e o envio sai sem os campos da simulação', async () => {
    const n = navegador({ fetch: ok });
    n.C.abrirLista(false);
    const abriu = n.pegar('dlg-c').innerHTML, dlg = n.pegar('dlg');
    const { g, enviar } = prepara(n, 'l-'); preencheValido(g); await enviar();
    const html = n.pegar('dlg-c').innerHTML;
    return dlg.open && /id="l-enviar"/.test(abriu) && /Pronto, Ana\. Você está na lista\./.test(html) && /<a class="sim-btn" href="\/\?utm_source=site&utm_medium=pagina&utm_campaign=assinatura#sim" data-fechar>Fazer meu planejamento global<\/a>/.test(html) &&
      /São sete perguntas\./.test(html) && n.chamadas.length === 1 && n.chamadas[0].corpo.modo === 'lista de espera' && CHAVES_SIMULACAO.every(k => !(k in n.chamadas[0].corpo));
  });
  ta('o convite ao simulador leva a marcação de origem da página de onde a pessoa veio (o mesmo que o gerador põe nos links do corpo)', async () => {
    const n = navegador({ fetch: ok, url: 'https://www.projeto2050.com/jovem-2050/' });
    n.C.abrirLista(true);
    const { g, enviar } = prepara(n, 'l-'); preencheValido(g); await enviar();
    return /href="\/\?utm_source=site&utm_medium=pagina&utm_campaign=jovem-2050#sim" data-fechar/.test(n.pegar('dlg-c').innerHTML);
  });
  ta('a lista de quem já simulou: sem convite ao simulador, botão Fechar, e nenhum campo da simulação no envio', async () => {
    const n = navegador({ fetch: ok, sessao: { p2050_sim: SIM } });
    n.C.abrirLista(false);
    const { g, enviar } = prepara(n, 'l-'); preencheValido(g); await enviar();
    const html = n.pegar('dlg-c').innerHTML;
    return !/#sim/.test(html) && !/São sete perguntas/.test(html) && /<button type="button" class="sim-btn" data-fechar>Fechar<\/button>/.test(html) && CHAVES_SIMULACAO.every(k => !(k in n.chamadas[0].corpo));
  });
  ta('a lista de quem já tem contato vai sem "modo", mesmo depois de preencher o formulário de novo', async () => {
    const n = navegador({ fetch: ok, local: { p2050_lead: LEAD } });
    n.C.abrirLista(true);
    const { g, enviar } = prepara(n, 'l-'); preencheValido(g); await enviar();
    const c = n.chamadas[0].corpo;
    return !('modo' in c) && c.interesse_jovem === 'sim' && c.id === LEAD.id && c.chave === LEAD.chave;
  });
  ta('a lista da home: o convite leva a #sim (sem a barra) e, depois do envio, o gancho aoGravarContato("lista") roda', async () => {
    const vistos = [];
    const n = navegador({ fetch: ok, ganchos: { dadosDaSimulacao: () => null, aoGravarContato: f => vistos.push(f) } });
    n.C.abrirLista(false);
    const { g, enviar } = prepara(n, 'l-'); preencheValido(g); await enviar();
    return /<a class="sim-btn" href="#sim" data-fechar>/.test(n.pegar('dlg-c').innerHTML) && vistos.join() === 'gravado,lista';
  });
  ta('a lista cujo envio falha avisa na tela e entra na fila', async () => {
    const n = navegador({ fetch: falha });
    n.C.abrirLista(false);
    const { g, enviar } = prepara(n, 'l-'); preencheValido(g); await enviar();
    return /Não conseguimos registrar seu contato agora\. Tentamos de novo na sua próxima visita\./.test(n.pegar('dlg-c').innerHTML) && lerLoja(n.lojaLocal, 'p2050_pendentes').length === 1;
  });
  ta('a consultoria: faixa vem do gancho faixaSugerida (e fica vazia sem ele), a aplicação sai com os campos da seção 8 e a tela de sucesso aparece', async () => {
    const sem = navegador({ fetch: ok });
    sem.C.abrirConsultoria();
    const htmlSem = sem.pegar('dlg-c').innerHTML;
    const n = navegador({ fetch: ok, ganchos: { faixaSugerida: () => 'De R$ 300 mil a R$ 1 milhão' } });
    n.C.abrirConsultoria();
    const html = n.pegar('dlg-c').innerHTML;
    n.pegar('k-faixa').value = 'De R$ 1 a 5 milhões'; n.pegar('k-msg').value = ' Quero organizar ';
    const { g, enviar } = prepara(n, 'k-'); preencheValido(g); await enviar();
    const c = n.chamadas[0].corpo;
    return !/<option selected>/.test(htmlSem) && /<option selected>De R\$ 300 mil a R\$ 1 milhão<\/option>/.test(html) &&
      c.modo === 'consultoria global' && c.interesse_consultoria === 'sim' && c.patrimonio_faixa === 'De R$ 1 a 5 milhões' && c.consultoria_mensagem === 'Quero organizar' &&
      /Pedido recebido, Ana\./.test(n.pegar('dlg-c').innerHTML);
  });
  ta('o pixel marca o clique no botão de aplicar (InitiateCheckout) e a aplicação enviada (Lead e SubmitApplication); a lista não marca aplicação', async () => {
    const nomes = n => n.w.fbq.queue.map(a => [...a]).filter(a => a[0] === 'track').map(a => a[1] + (a[2] && a[2].content_name ? ':' + a[2].content_name : ''));
    const n = navegador({ fetch: ok });
    n.C.abrirConsultoria();
    const aoAbrir = nomes(n).join();
    n.pegar('k-faixa').value = 'De R$ 1 a 5 milhões';
    const { g, enviar } = prepara(n, 'k-'); preencheValido(g); await enviar();
    const l = navegador({ fetch: ok });
    l.C.abrirLista(false);
    const f = prepara(l, 'l-'); preencheValido(f.g); await f.enviar();
    return aoAbrir === 'PageView,InitiateCheckout:Consultoria Global' &&
      nomes(n).join() === 'PageView,InitiateCheckout:Consultoria Global,Lead:Consultoria Global,SubmitApplication:Consultoria Global' &&
      nomes(l).join() === 'PageView,Lead:Lista de espera';
  });
  ta('com CONSULTORIA_URL preenchida o botão abre o endereço, como na home, e nenhuma janela abre', async () => {
    const n = navegador({ config: { CONSULTORIA_URL: 'https://wa.me/5548999999999' } });
    n.C.abrirConsultoria();
    return n.abertos.length === 1 && n.abertos[0][0] === 'https://wa.me/5548999999999' && !n.pegar('dlg').open;
  });
  ta('a janela abre com o foco no título e fecha (X, fundo); a ordem do Esc é do <dialog>', async () => {
    const n = navegador({ fetch: ok });
    n.C.abrirLista(false);
    const t = n.pegar('dlg-t'), dlg = n.pegar('dlg');
    const abriu = dlg.open && t.focado && t.tabIndex === -1;
    n.C.fecharDlg();
    return abriu && dlg.open === false;
  });

  // ---------- a caixa de verificação (Turnstile, PRD 18 do CRM): nada de Cloudflare é carregado de verdade ----------
  const CHAVE = '0xCHAVE_PUBLICA_DE_TESTE';
  const tick = () => new Promise(r => setTimeout(r, 0));
  const submeter = (n, pre) => n.forms.get(pre.replace('-', '')).ouvintes.submit[0]({ preventDefault() {} });   // sem esperar o fim: a espera é o que se mede
  const abrirLista = async (n, jovem = false) => { n.C.abrirLista(jovem); await tick(); n.pegar('l-enviar').textContent = 'Entrar na lista'; const { g } = prepara(n, 'l-'); preencheValido(g); return g; };
  const corpoDe = n => n.chamadas.map(c => c.corpo);

  ta('caixa: sem a chave no CONFIG não há caixa, nem script, nem render', async () => {
    const n = navegador({ fetch: ok });
    n.C.abrirLista(false); await tick();
    return n.C.campoCaptcha('l-') === '' && !/captcha/.test(n.pegar('dlg-c').innerHTML) && n.scripts.length === 0 && n.renders.length === 0 && n.cfg().TURNSTILE_SITEKEY === '';
  });
  ta('caixa: com a chave e sem id guardado, a lista, a consultoria e o simulador desenham a caixa e o espaço do erro (role alert)', async () => {
    const n = navegador({ fetch: ok, config: { TURNSTILE_SITEKEY: CHAVE } });
    const c = n.C.campoCaptcha('c-');
    n.C.abrirLista(false); const lista = n.pegar('dlg-c').innerHTML;
    n.C.abrirConsultoria(); const cons = n.pegar('dlg-c').innerHTML;
    const antesDoBotao = h => h.indexOf('id="x-captcha-erro"'.replace('x-', h === lista ? 'l-' : 'k-')) < h.indexOf('<div class="acao-fixa">') && h.indexOf('<div class="acao-fixa">') > 0;
    return /id="c-captcha"/.test(c) && /<span class="erro" id="c-captcha-erro" role="alert"><\/span>/.test(c) &&
      /id="l-captcha"/.test(lista) && /id="l-captcha-erro" role="alert"/.test(lista) && antesDoBotao(lista) &&
      /id="k-captcha"/.test(cons) && /id="k-captcha-erro" role="alert"/.test(cons) && antesDoBotao(cons);
  });
  ta('caixa: quem já tem id guardado não vê a caixa e o Cloudflare nem é carregado', async () => {
    const n = navegador({ fetch: ok, local: { p2050_lead: LEAD }, config: { TURNSTILE_SITEKEY: CHAVE } });
    n.C.abrirLista(false); await tick();
    n.C.abrirConsultoria(); await tick();
    return n.C.campoCaptcha('l-') === '' && !/captcha/.test(n.pegar('dlg-c').innerHTML) && n.scripts.length === 0 && n.renders.length === 0;
  });
  ta('caixa: o script é uma tag criada pelo código, uma só, mesmo com a janela aberta várias vezes; cada abertura renderiza de novo e tira a caixa da anterior', async () => {
    const n = navegador({ fetch: ok, config: { TURNSTILE_SITEKEY: CHAVE } });
    n.C.abrirLista(false); await tick();
    n.C.abrirLista(true); await tick();
    n.C.abrirConsultoria(); await tick();
    return n.scripts.length === 1 && n.scripts[0].src === 'https://challenges.cloudflare.com/turnstile/v0/api.js?render=explicit' && n.renders.length === 3 && n.removidos.join() === 'w1,w2' &&
      n.renders.map(r => r.el.id).join() === 'l-captcha,l-captcha,k-captcha' && n.renders[0].o.sitekey === CHAVE;
  });
  ta('caixa: dois formulários com caixa ao mesmo tempo (simulador e diálogo): abrir o diálogo não remove a caixa do simulador, que envia com a prova dela', async () => {
    const n = navegador({ fetch: ok, config: { TURNSTILE_SITEKEY: CHAVE } });
    n.C.ligarForm('c-', { whatsOpcional: true, texto: n.C.TEXTO_ACEITE }, async prova => { await n.C.enviar(n.C.payload('simulador'), prova); });
    await tick();
    n.C.abrirLista(false); await tick();
    n.C.fecharDlg();
    const semRemover = n.removidos.length === 0;
    n.renders[0].o.callback('TOKEN-SIM');
    preencheValido(prepara(n, 'c-').g);
    await submeter(n, 'c-');
    return n.renders.map(r => r.el.id).join() === 'c-captcha,l-captcha' && semRemover && n.chamadas.length === 1 && n.chamadas[0].corpo.captcha_token === 'TOKEN-SIM';
  });
  ta('caixa: redesenho do diálogo (contêiner anterior desconectado) remove a caixa antiga uma vez e só ela', async () => {
    const n = navegador({ fetch: ok, config: { TURNSTILE_SITEKEY: CHAVE } });
    n.C.abrirLista(false); await tick();
    const antigo = n.renders[0].el;
    n.C.abrirConsultoria(); await tick();
    return antigo.isConnected === false && n.removidos.join() === 'w1' && n.renders.length === 2;
  });
  ta('caixa: a caixa que continua pedindo o clique não prende a pessoa: o segundo aperto envia sem prova', async () => {
    const n = navegador({ fetch: ok, config: { TURNSTILE_SITEKEY: CHAVE } });
    await abrirLista(n);
    n.renders[0].o['before-interactive-callback']();
    await submeter(n, 'l-');
    const primeiro = n.chamadas.length === 0 && n.pegar('l-captcha-erro').textContent === 'Marque a caixa de verificação para enviar.' && n.lojaLocal.getItem('p2050_lead') === null;
    await submeter(n, 'l-');
    return primeiro && n.chamadas.length === 1 && !('captcha_token' in n.chamadas[0].corpo) && n.pegar('l-captcha-erro').textContent === '' && /Pronto, Ana/.test(n.pegar('dlg-c').innerHTML);
  });
  ta('caixa: quando a caixa pede o clique, ela é trazida para a vista uma vez, no centro', async () => {
    const n = navegador({ fetch: ok, config: { TURNSTILE_SITEKEY: CHAVE } });
    await abrirLista(n);
    n.renders[0].o['before-interactive-callback']();
    await submeter(n, 'l-');
    const cx = n.renders[0].el;
    return cx.rolagens.length === 1 && cx.rolagens[0].block === 'center' && n.pegar('l-captcha-erro').textContent === 'Marque a caixa de verificação para enviar.';
  });
  ta('caixa: depois do envio com prova a caixa é solta uma vez, e o redesenho seguinte não a remove de novo', async () => {
    const n = navegador({ fetch: ok, config: { TURNSTILE_SITEKEY: CHAVE } });
    await abrirLista(n);
    n.renders[0].o.callback('TOKEN-E');
    await submeter(n, 'l-');   // o sucesso redesenha o diálogo
    const depoisDoEnvio = n.removidos.join();
    n.C.abrirConsultoria(); await tick();
    return n.chamadas[0].corpo.captcha_token === 'TOKEN-E' && depoisDoEnvio === 'w1' && n.removidos.join() === 'w1';
  });
  ta('caixa: durante a espera da prova o campo muda: o envio sai com o valor já validado', async () => {
    const n = navegador({ fetch: ok, relogio: true, config: { TURNSTILE_SITEKEY: CHAVE } });
    const g = await abrirLista(n);
    const p = submeter(n, 'l-'); await tick();
    g('email').value = 'isto nao e um email'; g('nome').value = 'x'; g('empresa').value = 'Spam Ltda';
    n.renders[0].o.callback('TOKEN-F'); await p;
    return n.chamadas.length === 1 && n.chamadas[0].corpo.email === 'ana@exemplo.com' && n.chamadas[0].corpo.nome === 'Ana Teste' && n.chamadas[0].corpo.empresa === '' && lerLoja(n.lojaLocal, 'p2050_lead').contato.email === 'ana@exemplo.com';
  });
  ta('caixa: a janela fecha durante a espera da prova: nada é enviado nem gravado, e o botão volta ao rótulo', async () => {
    const n = navegador({ fetch: ok, relogio: true, config: { TURNSTILE_SITEKEY: CHAVE } });
    await abrirLista(n);
    const p = submeter(n, 'l-'); await tick();
    n.C.fecharDlg(); n.dispara(200);
    n.renders[0].o.callback('TOKEN-G'); await p;
    const b = n.pegar('l-enviar');
    return n.pegar('dlg').open === false && n.chamadas.length === 0 && n.lojaLocal.getItem('p2050_lead') === null && b.disabled === false && b.textContent === 'Entrar na lista' && n.removidos.length === 0 && !/Pronto/.test(n.pegar('dlg-c').innerHTML);
  });
  ta('caixa: as opções do render são as do Cloudflare (sitekey, language, theme, size flexible e os cinco callbacks), no idioma e no tema da página', async () => {
    const n = navegador({ fetch: ok, config: { TURNSTILE_SITEKEY: CHAVE } });
    n.C.abrirLista(false); await tick();
    const o = n.renders[0].o;
    const callbacks = ['callback', 'expired-callback', 'error-callback', 'before-interactive-callback', 'after-interactive-callback'];
    const escuro = navegador({ fetch: ok, config: { TURNSTILE_SITEKEY: CHAVE } });
    escuro.w.document.documentElement.lang = 'en';
    escuro.C.abrirLista(false); escuro.forms.get('l').attrs['data-fundo'] = 'tinta'; await tick();
    return o.language === 'pt-br' && o.theme === 'light' && o.size === 'flexible' && callbacks.every(k => typeof o[k] === 'function') && Object.keys(o).length === 9 &&
      escuro.renders[0].o.language === 'en' && escuro.renders[0].o.theme === 'dark';
  });
  ta('caixa: o token vai no corpo do envio do formulário e só nele; não fica em p2050_lead, no armazenamento nem na fila', async () => {
    const n = navegador({ fetch: ok, config: { TURNSTILE_SITEKEY: CHAVE } });
    await abrirLista(n);
    n.renders[0].o.callback('TOKEN-A');
    await submeter(n, 'l-');
    const guardado = [...n.lojaLocal.m.values(), ...n.lojaSessao.m.values()].join('|');
    await n.C.enviar({ id: 'S1', baixou_pdf: 'sim' });   // o aviso do PDF, a simulação e a fila vão sem prova
    return n.chamadas.length === 2 && corpoDe(n)[0].captcha_token === 'TOKEN-A' && !('captcha_token' in corpoDe(n)[1]) && !guardado.includes('TOKEN-A');
  });
  ta('caixa: o envio que falha entra na fila sem o token', async () => {
    const n = navegador({ fetch: falha, config: { TURNSTILE_SITEKEY: CHAVE } });
    await abrirLista(n);
    n.renders[0].o.callback('TOKEN-B');
    await submeter(n, 'l-');
    const fila = lerLoja(n.lojaLocal, 'p2050_pendentes');
    return n.chamadas.length === 1 && n.chamadas[0].corpo.captcha_token === 'TOKEN-B' && fila.length === 1 && !JSON.stringify(fila).includes('TOKEN-B') && !('captcha_token' in fila[0]) && !n.lojaLocal.getItem('p2050_lead').includes('TOKEN-B');
  });
  ta('caixa: esperando o clique, enviar mostra a frase, não envia nem grava o contato; ao marcar a caixa o envio segue sozinho', async () => {
    const n = navegador({ fetch: ok, config: { TURNSTILE_SITEKEY: CHAVE } });
    const g = await abrirLista(n);
    n.renders[0].o['before-interactive-callback']();
    await submeter(n, 'l-');
    const msg = n.pegar('l-captcha-erro').textContent, parado = n.chamadas.length === 0 && n.lojaLocal.getItem('p2050_lead') === null && n.pegar('l-enviar').disabled !== true && n.pegar('l-enviar').textContent === 'Entrar na lista';
    n.renders[0].o.callback('TOKEN-C'); await tick();
    return msg === 'Marque a caixa de verificação para enviar.' && parado && n.chamadas.length === 1 && n.chamadas[0].corpo.captcha_token === 'TOKEN-C' && n.pegar('l-captcha-erro').textContent === '' && /Pronto, Ana/.test(n.pegar('dlg-c').innerHTML) && !!g;
  });
  ta('caixa: ainda verificando, o botão vai a "Enviando…" e o envio sai com o token que chega', async () => {
    const n = navegador({ fetch: ok, relogio: true, config: { TURNSTILE_SITEKEY: CHAVE } });
    await abrirLista(n);
    const p = submeter(n, 'l-'); await tick();
    const espera = n.pegar('l-enviar').disabled === true && n.pegar('l-enviar').textContent === 'Enviando…' && n.chamadas.length === 0 && n.lojaLocal.getItem('p2050_lead') === null;
    n.renders[0].o.callback('TOKEN-D'); await p;
    return espera && n.chamadas.length === 1 && n.chamadas[0].corpo.captcha_token === 'TOKEN-D';
  });
  ta('caixa: ainda verificando depois de 5 segundos, o envio sai sem token', async () => {
    const n = navegador({ fetch: ok, relogio: true, config: { TURNSTILE_SITEKEY: CHAVE } });
    await abrirLista(n);
    const p = submeter(n, 'l-'); await tick();
    const antes = n.chamadas.length;
    n.dispara(3000); await tick();   // o prazo do receptor (3 s) não é o da caixa
    const meio = n.chamadas.length;
    n.dispara(5000); await p;
    return antes === 0 && meio === 0 && n.chamadas.length === 1 && !('captcha_token' in n.chamadas[0].corpo);
  });
  ta('caixa: ainda verificando e a caixa pede o clique: devolve o botão e mostra a frase', async () => {
    const n = navegador({ fetch: ok, relogio: true, config: { TURNSTILE_SITEKEY: CHAVE } });
    await abrirLista(n);
    const p = submeter(n, 'l-'); await tick();
    n.renders[0].o['before-interactive-callback'](); await p;
    return n.pegar('l-enviar').disabled !== true && n.pegar('l-enviar').textContent === 'Entrar na lista' && n.pegar('l-captcha-erro').textContent === 'Marque a caixa de verificação para enviar.' && n.chamadas.length === 0;
  });
  ta('caixa: o script bloqueado ou que falha deixa o formulário enviar sem token, sem esperar', async () => {
    const n = navegador({ fetch: ok, script: 'falha', relogio: true, config: { TURNSTILE_SITEKEY: CHAVE } });
    await abrirLista(n);
    await submeter(n, 'l-');
    return n.scripts.length === 1 && n.renders.length === 0 && n.chamadas.length === 1 && !('captcha_token' in n.chamadas[0].corpo) && /Pronto, Ana/.test(n.pegar('dlg-c').innerHTML);
  });
  ta('caixa: o script que nunca responde não segura o envio além dos 5 segundos', async () => {
    const n = navegador({ fetch: ok, script: 'nunca', relogio: true, config: { TURNSTILE_SITEKEY: CHAVE } });
    await abrirLista(n);
    const p = submeter(n, 'l-'); await tick();
    const antes = n.chamadas.length;
    n.dispara(5000); await p;
    return antes === 0 && n.chamadas.length === 1 && !('captcha_token' in n.chamadas[0].corpo);
  });
  ta('caixa: o error-callback libera o envio sem token, inclusive quando a pessoa já via a frase do clique', async () => {
    const n = navegador({ fetch: ok, relogio: true, config: { TURNSTILE_SITEKEY: CHAVE } });
    await abrirLista(n);
    n.renders[0].o['error-callback']();
    await submeter(n, 'l-');
    const direto = n.chamadas.length === 1 && !('captcha_token' in n.chamadas[0].corpo);
    const m = navegador({ fetch: ok, relogio: true, config: { TURNSTILE_SITEKEY: CHAVE } });
    await abrirLista(m);
    m.renders[0].o['before-interactive-callback']();
    await submeter(m, 'l-');
    m.renders[0].o['error-callback'](); await tick();
    return direto && m.chamadas.length === 1 && !('captcha_token' in m.chamadas[0].corpo) && m.pegar('l-captcha-erro').textContent === '';
  });
  ta('caixa: o expired-callback apaga o token, e o envio não usa o vencido', async () => {
    const n = navegador({ fetch: ok, relogio: true, config: { TURNSTILE_SITEKEY: CHAVE } });
    await abrirLista(n);
    n.renders[0].o.callback('TOKEN-VELHO');
    n.renders[0].o['expired-callback']();
    const p = submeter(n, 'l-'); await tick();
    n.dispara(5000); await p;
    return n.chamadas.length === 1 && !('captcha_token' in n.chamadas[0].corpo) && !JSON.stringify(n.chamadas).includes('TOKEN-VELHO');
  });
  ta('caixa: os erros de campo vêm antes e não gastam a espera nem a prova', async () => {
    const n = navegador({ fetch: ok, relogio: true, config: { TURNSTILE_SITEKEY: CHAVE } });
    n.C.abrirLista(false); await tick();
    await submeter(n, 'l-');   // nada preenchido
    return n.renders.length === 1 && n.pegar('l-nome-erro').textContent !== '' && n.chamadas.length === 0 && n.pegar('l-captcha-erro').textContent === '' && n.pegar('l-enviar').disabled !== true;
  });

  for (const [msg, fn] of resultados) {
    feitos++;
    let r, erro = '';
    try { r = await fn(); } catch (e) { r = false; erro = ' (erro: ' + e.message + ')'; }
    if (!r) falhas++;
    console.log((r ? '  ✓ ' : '  ✗ FALHOU: ') + msg + erro);
  }
  console.log('\n' + (feitos - falhas) + ' de ' + feitos + ' passaram.');
  process.exit(falhas ? 1 : 0);
})();
