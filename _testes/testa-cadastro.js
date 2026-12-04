// O formulário de cadastro, em arquivo comum (PRD 10, seção 8). Uso: node _testes/testa-cadastro.js
// Carrega js/config.js e js/cadastro.js num contexto vm, com navegador falso (nada sai para a rede) e prova o contrato do envio:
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
    attrs: {}, classes: new Set(), focado: false,
    classList: { add: c => el.classes.add(c), remove: c => el.classes.delete(c), contains: c => el.classes.has(c) },
    setAttribute(k, v) { el.attrs[k] = String(v); }, removeAttribute(k) { delete el.attrs[k]; }, getAttribute: k => el.attrs[k] ?? null,
    addEventListener(tipo, f) { (ouvintes[tipo] = ouvintes[tipo] || []).push(f); },
    focus() { el.focado = true; }, showModal() { el.open = true; }, close() { el.open = false; }, closest: () => el,
    querySelector: () => null, querySelectorAll: () => []
  };
  return el;
}
function navegador({ local, sessao, url = 'https://www.projeto2050.com/assinatura/', fetch, ganchos, config = {}, mov = false, semDlg = false }) {
  const els = new Map(), forms = new Map(), chamadas = [], abertos = [];
  const pegar = id => { if (!els.has(id)) els.set(id, elemento(id)); return els.get(id); };
  const doc = {
    referrer: '', readyState: 'complete', documentElement: { classList: { contains: c => mov && c === 'mov' } },
    getElementById: id => {
      const el = pegar(id);
      if (!el.closestPronto) { el.closestPronto = true; el.closest = sel => { if (sel !== 'form') return el; const pre = id.split('-')[0]; if (!forms.has(pre)) forms.set(pre, elemento('form-' + pre)); return forms.get(pre); }; }
      return el;
    },
    querySelector: q => semDlg && q === '#dlg' ? null : q[0] === '#' ? doc.getElementById(q.slice(1)) : pegar(q), querySelectorAll: () => [], addEventListener() {},
    createElement: () => ({}), getElementsByTagName: () => [{ parentNode: { insertBefore() {} } }]   // o que o carregador do pixel usa
  };
  const sandbox = {
    document: doc, location: { href: url + '?utm_source=teste#x', search: '?utm_source=teste' }, navigator: { userAgent: 'Mozilla/5.0 (X11; Linux) teste' },
    localStorage: armazem(local), sessionStorage: armazem(sessao), URLSearchParams, console: { warn() {}, log() {}, error() {} },
    setTimeout: (f, ms) => { const h = setTimeout(f, ms); if (h.unref) h.unref(); return h; }, clearTimeout,
    fetch: (u, o) => { chamadas.push({ u, o, corpo: JSON.parse(o.body) }); return fetch ? fetch(u, o) : Promise.resolve({}); },
    open: (...a) => abertos.push(a)
  };
  sandbox.window = sandbox;
  vm.createContext(sandbox);
  vm.runInContext(fonte('js/config.js'), sandbox, { filename: 'js/config.js' });
  if (config.CONSULTORIA_URL !== undefined) vm.runInContext('CONFIG.CONSULTORIA_URL = ' + JSON.stringify(config.CONSULTORIA_URL), sandbox);
  vm.runInContext(fonte('js/cadastro.js'), sandbox, { filename: 'js/cadastro.js' });
  if (ganchos) Object.assign(sandbox.Cadastro.ganchos, ganchos);   // a home põe os ganchos depois do arquivo comum, pelo objeto exposto
  return { cfg: () => vm.runInContext('CONFIG', sandbox), w: sandbox, C: sandbox.Cadastro, els, pegar, forms, chamadas, abertos, lojaLocal: sandbox.localStorage, lojaSessao: sandbox.sessionStorage };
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
