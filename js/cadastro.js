/* Cadastro do Projeto 2050: o contato, o envio ao receptor e as três janelas (lista de espera, Jovem 2050 e Consultoria Global).
   A home e as páginas de produto carregam este arquivo depois de js/config.js. Só a home tem simulador: ela preenche os ganchos
   (Cadastro.ganchos) com o que depende dele, e sem gancho o código segue sem a simulação.
   Quem já simulou numa página sem simulador: a simulação fica no sessionStorage (p2050_sim) e aqui só se lê se está completa; os campos
   dela nunca vão no envio. */
(function(){
"use strict";

/* ---------- ajudantes ---------- */
const $ = (q, el) => (el || document).querySelector(q);
const $$ = (q, el) => Array.from((el || document).querySelectorAll(q));
const esc = t => String(t).replace(/[&<>"']/g, c => ({"&":"&amp;","<":"&lt;",">":"&gt;",'"':"&quot;","'":"&#39;"}[c]));
const digitos = t => String(t || "").replace(/\D/g, "");
const nq = t => String(t).replace(/e-mail/g, '<span class="nq">e-mail</span>');   // na tela, "e-mail" não parte no hífen; o texto enviado com o lead segue puro
const FECHAR = '<svg width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" aria-hidden="true"><path d="M6 6l12 12M18 6 6 18"/></svg>';
const VISTO = '<svg width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="3.2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M20 6 9 17l-5-5"/></svg>';
const reduz = !document.documentElement.classList.contains("mov");   // decidido por js/movimento.js, no início do <body>

/* ---------- textos ---------- */
const FAIXAS_PATRIMONIO = ["Até R$ 300 mil","De R$ 300 mil a R$ 1 milhão","De R$ 1 a 5 milhões","De R$ 5 a 20 milhões","Acima de R$ 20 milhões"];
const TEXTO_ACEITE = "Aceito receber meu plano e conteúdos do Projeto 2050 por e-mail e WhatsApp, e que meus dados fiquem também no sistema da Rivool, como explica a política de privacidade. Posso sair quando quiser.";
const TEXTO_ACEITE_CONS = "Aceito ser contatado pela equipe do Tiago Piassum por e-mail e WhatsApp sobre a Consultoria Global, e que meus dados fiquem também no sistema da Rivool, como explica a política de privacidade. Posso sair quando quiser.";

/* ---------- ganchos: só a home os preenche, porque só ela tem simulador ----------
   dadosDaSimulacao()   devolve os campos da simulação (e o relatório) para o envio, ou nada se a simulação não está completa
   aoGravarContato(fase)  "gravado": o contato acabou de ser gravado; "lista": a lista de espera foi enviada e a tela de sucesso está aberta
   faixaSugerida()      a faixa de patrimônio já marcada na aplicação da consultoria, ou "" */
const ganchos = {};

/* ---------- estado (o navegador pode bloquear o armazenamento; a página funciona sem ele) ---------- */
function loja(tipo){ return tipo === "sessao" ? window.sessionStorage : window.localStorage; }
function ler(k, tipo){ try{ return JSON.parse(loja(tipo).getItem(k) || "null"); }catch(e){ return null; } }
function gravar(k, v, tipo){ try{ loja(tipo).setItem(k, JSON.stringify(v)); }catch(e){} }
const leadSalvo = ler("p2050_lead") || {};
// Aceites: a lista dos textos que a pessoa marcou, na ordem, sem repetição. O formato anterior guardava um só (aceiteTexto); contato de antes do texto (aceite: true) fica sem aceite e marca de novo.
const aceitesDe = c => Array.isArray(c.aceites) ? c.aceites : c.aceiteTexto ? [c.aceiteTexto] : [];
// um texto por formulário (o começo da frase diz qual): o novo toma o lugar do antigo, senão o registro passa dos 500 caracteres que o receptor guarda
const comAceite = (lista, texto) => [...new Map([...lista, texto].map(t => [t.slice(0, 20), t])).values()];
const contato = Object.assign({}, leadSalvo.contato);   // nunca se troca o objeto: quem o recebe de Cadastro.contato vê as mudanças
contato.aceites = aceitesDe(contato);
let leadId = leadSalvo.id || null;
// Chave secreta deste navegador: o receptor só deixa escrever na linha de quem a manda. O id vai no link de compartilhar; a chave nunca vai.
// Começa com letra, para a planilha não ler como número. Sem crypto no navegador, vale o sorteio comum: a página não pode parar por isso.
const novaChave = () => { try{ return "k" + Array.from(crypto.getRandomValues(new Uint8Array(16)), b => b.toString(16).padStart(2, "0")).join(""); }catch(e){ return "k" + (Math.random().toString(36) + Math.random().toString(36) + Math.random().toString(36)).replace(/[^a-z0-9]/g, "").slice(0, 32); } };
const leadChave = leadSalvo.chave || novaChave();
if (leadId && !leadSalvo.chave) gravar("p2050_lead", Object.assign({}, leadSalvo, { chave: leadChave }));

/* Quem já simulou: a mesma condição de simulacaoCompleta() da home. Na home quem responde é o gancho; numa página de produto, o sessionStorage. */
function jaSimulou(){
  if (ganchos.dadosDaSimulacao) return !!ganchos.dadosDaSimulacao();
  const s = ler("p2050_sim", "sessao");
  return !!(s && s.uf && s.custo && s.chute != null && s.pais && s.investido != null && (s.investido === 0 || s.dolar != null) && s.aporte != null);
}

/* ---------- origem do visitante ---------- */
const origem = (function(){
  let q = {}; try{ q = Object.fromEntries(new URLSearchParams(location.search)); }catch(e){}
  const agora = { utm_source:q.utm_source||"", utm_medium:q.utm_medium||"", utm_campaign:q.utm_campaign||"", utm_content:q.utm_content||"", ref:q.ref||"", indicado_por:q.ref_lead||"", referrer:document.referrer||"" };
  const primeira = ler("p2050_origem");
  if (!primeira && (agora.utm_source || agora.ref || agora.indicado_por)) gravar("p2050_origem", agora);
  return primeira || agora;
})();
// o ref_lead identifica quem indicou: já lido, sai da barra de endereço, para o pixel da Meta e a próxima página não o receberem
try{ const u = new URL(location.href); if (u.searchParams.has("ref_lead")){ u.searchParams.delete("ref_lead"); history.replaceState(history.state, "", u.href); } }catch(e){}

/* ---------- Pixel da Meta (opcional) ---------- */
if (CONFIG.META_PIXEL_ID){
  !function(f,b,e,v,n,t,z){if(f.fbq)return;n=f.fbq=function(){n.callMethod?n.callMethod.apply(n,arguments):n.queue.push(arguments)};if(!f._fbq)f._fbq=n;n.push=n;n.loaded=!0;n.version='2.0';n.queue=[];t=b.createElement(e);t.async=!0;t.src=v;z=b.getElementsByTagName(e)[0];z.parentNode.insertBefore(t,z)}(window,document,'script','https://connect.facebook.net/en_US/fbevents.js');
  try{ fbq('init', CONFIG.META_PIXEL_ID); fbq('track','PageView'); }catch(e){}
}
// o único ponto por onde passam os eventos: o pixel da Meta e, se js/medicao.js carregou, o Google Analytics
function evento(nome, dados, custom){
  try{ if (window.fbq) fbq(custom ? 'trackCustom' : 'track', nome, dados || {}); }catch(e){}
  try{ if (window.medir) window.medir(nome, dados); }catch(e){}
}

/* ---------- envio do lead (mesmo formato do apps-script.gs do simulador) ---------- */
const urlBase = () => String(location.href).split(/[?#]/)[0];
const novoId = () => "S" + Date.now().toString(36).toUpperCase() + Math.random().toString(36).slice(2,6).toUpperCase();
const ESPERA_RECEPTOR_MS = 3000;   // o receptor grava, desenha o PDF e manda e-mail antes de responder: a tela não espera mais que isso
async function enviar(p, prova){   // prova: o token da caixa de verificação, só no corpo deste envio; nunca na fila, no armazenamento nem no objeto p
  if (!CONFIG.ENDPOINT){ try{ console.warn("Projeto 2050: ENDPOINT vazio em CONFIG. O contato não foi salvo."); }catch(e){} return "demo"; }
  const req = fetch(CONFIG.ENDPOINT, { method:"POST", mode:"no-cors", keepalive:true, headers:{ "Content-Type":"text/plain;charset=utf-8" }, body: JSON.stringify(Object.assign({ chave: leadChave }, p, prova ? { captcha_token: prova } : {})) })
    .then(() => "ok", () => {
      const fila = ler("p2050_pendentes") || []; fila.push(p); gravar("p2050_pendentes", fila.slice(-5));
      return "pendente";
    });
  // passou do prazo: segue como "ok" e o fetch continua por trás (se falhar, entra na fila do mesmo jeito)
  return Promise.race([req, new Promise(ok => setTimeout(() => ok("ok"), ESPERA_RECEPTOR_MS))]);
}
(async function reenviar(){
  const fila = ler("p2050_pendentes"); if (!fila || !fila.length || !CONFIG.ENDPOINT) return;
  gravar("p2050_pendentes", []); for (const p of fila) await enviar(p);
})();
function payload(modo){
  const p = {
    id: leadId, empresa: contato.empresa || "",
    nome: contato.nome || "", email: contato.email || "", whatsapp: contato.whatsapp || "",
    utm_source: origem.utm_source, utm_medium: origem.utm_medium, utm_campaign: origem.utm_campaign, utm_content: origem.utm_content,
    ref: origem.ref, indicado_por: origem.indicado_por, referrer: origem.referrer, pagina: urlBase(),
    dispositivo: /Mobi|Android|iPhone/i.test(navigator.userAgent) ? "celular" : "computador",
    instagram_app: /Instagram/i.test(navigator.userAgent) ? "sim" : "não"
  };
  if (modo) p.modo = modo;
  // os textos que a pessoa marcou (o receptor corta em 500 caracteres); sem nenhum (contato guardado antes de o texto ser guardado) o envio não afirma aceite nenhum
  if (contato.aceites.length){ p.consentimento = "sim"; p.consentimento_texto = contato.aceites.join(" | "); }
  // a simulação só vai quando a página tem simulador (a home); o receptor mantém o que já tem quando o campo não vem
  const sim = ganchos.dadosDaSimulacao && ganchos.dadosDaSimulacao();
  if (sim) Object.assign(p, sim);
  return p;
}
// O que cada janela manda a mais. A lista de quem já deixou contato (numa página sem simulador) vai sem "modo", como a consultoria,
// para não gravar "lista de espera" por cima de "lista + simulador". Na home vale a regra de sempre.
function montarLista(jovem, eraNovo = !leadId){   // eraNovo: o contato ainda não existia quando a janela abriu (o envio grava o id antes de montar)
  const modo = ganchos.dadosDaSimulacao ? (jaSimulou() ? "lista + simulador" : "lista de espera") : (eraNovo ? "lista de espera" : "");
  const p = payload(modo);
  if (jovem) p.interesse_jovem = "sim";
  return p;
}
function montarConsultoria(eraNovo, faixa, mensagem){
  const p = payload(eraNovo ? "consultoria global" : "");
  Object.assign(p, { interesse_consultoria:"sim", patrimonio_faixa: faixa, consultoria_mensagem: mensagem });
  return p;
}

/* ---------- formulários de contato ---------- */
function camposContato(pre, o){
  return `
    <div class="campo"><label for="${pre}nome">Nome</label><input id="${pre}nome" type="text" autocomplete="name" value="${esc(contato.nome || "")}" aria-describedby="${pre}nome-erro"><span class="erro" id="${pre}nome-erro" role="alert"></span></div>
    <div class="campo"><label for="${pre}email">E-mail</label><input id="${pre}email" type="email" inputmode="email" autocomplete="email" autocapitalize="off" value="${esc(contato.email || "")}" aria-describedby="${pre}email-erro"><span class="erro" id="${pre}email-erro" role="alert"></span></div>
    <div class="campo"><label for="${pre}whats">WhatsApp${o.whatsOpcional ? " (opcional)" : ""}</label><input id="${pre}whats" type="tel" inputmode="tel" autocomplete="tel-national" placeholder="(48) 99999-9999" value="${esc(contato.whatsapp || "")}" aria-describedby="${pre}whats-erro"><span class="erro" id="${pre}whats-erro" role="alert"></span></div>
    <div class="pote" aria-hidden="true"><label for="${pre}empresa">Empresa</label><input id="${pre}empresa" type="text" tabindex="-1" autocomplete="off"></div>`;
}
function campoAceite(pre, texto){
  return `<div><label class="check" for="${pre}aceite"><input id="${pre}aceite" type="checkbox" aria-describedby="${pre}aceite-erro"><span class="cx" aria-hidden="true">${VISTO}</span><span>${nq(texto)}</span></label><span class="erro" id="${pre}aceite-erro" role="alert"></span></div>`;
}
/* ---------- caixa de verificação (Cloudflare Turnstile) ----------
   Só no primeiro envio de quem ainda não deixou contato neste navegador (é ele que cria o lead). A página nunca trava por causa dela:
   sem a chave, sem o script, ou com a caixa em erro, o formulário envia sem a prova, e quem confere (o receptor) segura o cadastro. */
const TURNSTILE_URL = "https://challenges.cloudflare.com/turnstile/v0/api.js?render=explicit";
const ESPERA_PROVA_MS = 5000;   // a caixa ainda verificando: o botão espera a prova até aqui e depois envia sem ela
const TEXTO_CAIXA = "Marque a caixa de verificação para enviar.";
let carregaTurnstile = null, caixas = [];   // caixas = [{ ts, id, el }]: as caixas desenhadas na página
function carregarTurnstile(){   // uma tag só, criada aqui; devolve a API, ou null se o navegador bloqueou o Cloudflare
  if (!carregaTurnstile) carregaTurnstile = new Promise(ok => {
    try{ const s = document.createElement("script"); s.src = TURNSTILE_URL; s.async = true; s.onload = () => ok(window.turnstile || null); s.onerror = () => ok(null); document.head.appendChild(s); }catch(e){ ok(null); }
  });
  return carregaTurnstile;
}
function campoCaptcha(pre){
  if (!CONFIG.TURNSTILE_SITEKEY || leadId) return "";
  return `<div><div class="captcha" id="${pre}captcha"></div><span class="erro" id="${pre}captcha-erro" role="alert"></span></div>`;
}
function ligarForm(pre, o, depois){
  const g = id => document.getElementById(pre + id);
  const form = g("nome").closest("form");
  // a caixa: estado "verificando" (ainda sem prova), "pronto" (com prova), "clique" (pede o clique da pessoa), "erro", ou "livre" (sem caixa neste formulário)
  const cx = g("captcha");
  let estado = cx ? "verificando" : "livre", prova = "", acordar = null, aguardaClique = false;
  const mudou = () => { if (acordar) acordar(); };
  const tirar = c => { try{ c.ts.remove(c.id); }catch(e){} return false; };   // solta a caixa no Cloudflare; false para o filter tirá-la da lista
  caixas = caixas.filter(c => c.el.isConnected || tirar(c));   // só some a caixa cujo contêiner saiu da página; a do simulador convive com a do diálogo
  if (cx) carregarTurnstile().then(ts => {
    if (!ts || cx.isConnected === false){ estado = "erro"; cx.hidden = true; return mudou(); }
    const sup = form.closest("[data-fundo],[data-tom]");
    try{
      const id = ts.render(cx, {
        sitekey: CONFIG.TURNSTILE_SITEKEY, language: (document.documentElement.lang || "pt-BR").toLowerCase(), size: "flexible",
        theme: sup && (sup.getAttribute("data-fundo") === "tinta" || sup.getAttribute("data-tom") === "azul") ? "dark" : "light",
        callback: t => { prova = t; estado = "pronto"; seAguardava(); mudou(); },
        "expired-callback": () => { prova = ""; estado = "verificando"; },
        "error-callback": () => { prova = ""; estado = "erro"; seAguardava(); mudou(); },
        "before-interactive-callback": () => { estado = "clique"; mudou(); },
        "after-interactive-callback": () => { if (estado === "clique") estado = "verificando"; }
      });
      caixas.push({ ts, id, el: cx });
    }catch(e){ estado = "erro"; cx.hidden = true; mudou(); }
  });
  const seAguardava = () => { if (!aguardaClique) return; aguardaClique = false; g("captcha-erro").textContent = ""; enviarForm(); };   // a pessoa viu a frase: marcou a caixa (ou a caixa falhou) e o envio segue
  // a prova do envio: o token, "" (segue sem ele) ou null (a caixa pede o clique). "Verificando" espera até ESPERA_PROVA_MS.
  const decide = () => estado === "pronto" ? prova : estado === "clique" ? null : estado === "verificando" ? undefined : "";
  const provaDoEnvio = () => {
    const r = decide(); if (r !== undefined) return r;
    return new Promise(ok => {
      const fim = v => { clearTimeout(t); acordar = null; ok(v); };
      const t = setTimeout(() => fim(""), ESPERA_PROVA_MS);
      acordar = () => { const v = decide(); if (v !== undefined) fim(v); };
    });
  };
  ["nome","email","whats","aceite"].forEach(id => g(id).addEventListener("input", () => { g(id).setAttribute("aria-invalid", "false"); g(id + "-erro").textContent = ""; }));
  form.addEventListener("submit", e => { e.preventDefault(); return enviarForm(); });
  let ocupado = false;
  async function enviarForm(){
    if (ocupado) return;
    let primeiro = null;
    const marca = (el, msg) => {
      el.setAttribute("aria-invalid", msg ? "true" : "false");
      document.getElementById(el.id + "-erro").textContent = msg ? "Erro: " + msg : "";
      if (!msg) return;
      if (!primeiro) primeiro = el;
      const alvo = el.closest(".check") || el;      // o campo com erro treme uma vez
      if (!reduz){ alvo.classList.remove("treme"); void alvo.offsetWidth; alvo.classList.add("treme"); }
    };
    marca(g("nome"), g("nome").value.trim().length < 2 ? "escreva seu nome." : "");
    marca(g("email"), /^[^@\s]+@[^@\s]+\.[^@\s]{2,}$/.test(g("email").value.trim()) ? "" : "confira o e-mail, ele precisa ter @ e domínio.");
    const wd = digitos(g("whats").value);
    const whatsOk = wd.length === 10 || wd.length === 11 || (o.whatsOpcional && wd.length === 0);
    marca(g("whats"), whatsOk ? "" : "use DDD + número, como (48) 99999-9999.");
    if (o.extra) o.extra(marca);
    marca(g("aceite"), g("aceite").checked ? "" : "marque o aceite para continuar.");
    if (primeiro){ primeiro.focus(); return; }
    const b = document.getElementById(pre + "enviar"), rotulo = b ? b.textContent : "";
    const nome = g("nome").value.trim(), email = g("email").value.trim().toLowerCase(), empresa = g("empresa").value;   // o que foi validado: depois da espera só estas constantes valem
    ocupado = true;
    if (b && cx && decide() === undefined){ b.disabled = true; b.textContent = "Enviando…"; }   // a caixa ainda verifica: o botão espera por ela
    let token = await provaDoEnvio();
    ocupado = false;
    const emDlg = form.closest("dialog");
    if (form.isConnected === false || (emDlg && !emDlg.open)){ if (b){ b.disabled = false; b.textContent = rotulo; } return; }   // a pessoa fechou ou reabriu a janela durante a espera: este envio não vale mais
    if (token === null){
      if (!aguardaClique){ if (b){ b.disabled = false; b.textContent = rotulo; } aguardaClique = true; g("captcha-erro").textContent = TEXTO_CAIXA; try{ cx.scrollIntoView({ block: "center" }); }catch(e){} return; }   // o botão fica fixo embaixo e a caixa pode estar fora da vista
      aguardaClique = false; g("captcha-erro").textContent = ""; token = "";   // a caixa segue pedindo o clique no segundo aperto: a página nunca trava, o envio vai sem prova e o receptor retém a linha
    }
    caixas = caixas.filter(c => c.el !== cx || tirar(c));   // a prova foi tirada: o formulário será redesenhado e a caixa não pode ficar órfã no Cloudflare
    Object.assign(contato, { nome, email, whatsapp: wd, aceites: comAceite(contato.aceites, o.texto), empresa });
    if (!leadId) leadId = novoId();
    gravar("p2050_lead", { id: leadId, chave: leadChave, contato: { nome: contato.nome, email: contato.email, whatsapp: contato.whatsapp, aceites: contato.aceites } });
    if (ganchos.aoGravarContato) ganchos.aoGravarContato("gravado");
    if (b){ b.disabled = true; b.textContent = "Enviando…"; }
    await depois(token);
  }
}

/* ---------- janelas: lista de espera, Jovem 2050 e consultoria ---------- */
const dlg = $("#dlg"), dlgC = $("#dlg-c");
let tFechar = null;
function abrirDlg(html){
  clearTimeout(tFechar); dlg.classList.remove("saindo");
  dlgC.innerHTML = html;
  if (!dlg.open){ if (dlg.showModal) dlg.showModal(); else dlg.setAttribute("open", ""); }
  dlg.scrollTop = 0;
  $$("[data-fechar]", dlg).forEach(b => b.addEventListener("click", fecharDlg));
  const t = $("#dlg-t"); if (t){ t.tabIndex = -1; t.style.outline = "none"; t.focus(); }
}
function fecharDlg(){
  const fecha = () => { dlg.classList.remove("saindo"); if (dlg.close) dlg.close(); else dlg.removeAttribute("open"); };
  if (reduz || !dlg.open){ fecha(); return; }
  dlg.classList.add("saindo"); clearTimeout(tFechar); tFechar = setTimeout(fecha, 200);   // espera a folha descer antes de fechar
}
if (dlg) dlg.addEventListener("click", e => { if (e.target === dlg) fecharDlg(); });   // sem o <dialog> a página carrega, e window.Cadastro existe do mesmo jeito
const dlgTopo = rotulo => `<div class="dlg-topo"><span class="olho">${rotulo}</span><button type="button" class="dlg-x" data-fechar aria-label="Fechar">${FECHAR}</button></div>`;
const avisoEnvio = r => r === "pendente" ? `<p class="demo">Não conseguimos registrar seu contato agora. Tentamos de novo na sua próxima visita.</p>` : "";

function abrirLista(jovem){
  const titulo = jovem ? "Avisamos quando o Jovem 2050 abrir." : "Entre na lista de espera.";
  const texto = jovem
    ? "O Jovem 2050 é a formação para jovens de 12 a 25 anos se tornarem cidadãos globais e livres. Deixe seu contato e avisamos você primeiro."
    : "O Projeto 2050 abre em breve: 20 trilhas em vídeo, o Plano de Voo até 2050 e uma comunidade. Quem está na lista recebe o aviso primeiro.";
  abrirDlg(`
    ${dlgTopo(jovem ? "Jovem 2050" : "Projeto 2050")}
    <h3 id="dlg-t">${titulo}</h3>
    <p>${texto}</p>
    <form id="f-lista" novalidate>
      ${camposContato("l-", { whatsOpcional:true })}
      ${campoAceite("l-", TEXTO_ACEITE)}
      ${campoCaptcha("l-")}
      <div class="acao-fixa"><button type="submit" class="sim-btn" id="l-enviar">${jovem ? "Quero ser avisado" : "Entrar na lista"}</button></div>
    </form>`);
  const eraNovo = !leadId;
  ligarForm("l-", { whatsOpcional:true, texto: TEXTO_ACEITE }, async prova => {
    const r = await enviar(montarLista(jovem, eraNovo), prova);
    evento("Lead", { content_name: jovem ? "Lista Jovem 2050" : "Lista de espera" });
    const nome = contato.nome.split(" ")[0], simulou = jaSimulou(), irSim = ganchos.dadosDaSimulacao ? "#sim" : "/?utm_source=site&utm_medium=pagina&utm_campaign=" + urlBase().split("/").filter(Boolean).pop() + "#sim";   // na home o link fica na página; numa página de produto leva a origem, como os links do corpo
    abrirDlg(`
      ${dlgTopo(jovem ? "Jovem 2050" : "Projeto 2050")}
      <h3 id="dlg-t">Pronto, ${esc(nome)}. Você está na lista.</h3>
      <div class="fio vis" data-fio="fim" aria-hidden="true"><svg viewBox="0 0 1000 40" preserveAspectRatio="none"><path pathLength="1" d="M0,20 C333,4 667,36 1000,20"/></svg></div>
      <p>Avisamos você assim que as inscrições abrirem.${simulou ? "" : " Enquanto isso, descubra a sua vida global: onde você quer viver e quanto custa, em dólar. São sete perguntas."}</p>
      ${avisoEnvio(r)}
      ${CONFIG.WHATSAPP_GRUPO ? `<a class="sim-btn claro" href="${esc(CONFIG.WHATSAPP_GRUPO)}" target="_blank" rel="noopener">Entrar no grupo do lançamento</a>` : ""}
      ${simulou ? `<button type="button" class="sim-btn" data-fechar>Fechar</button>` : `<a class="sim-btn" href="${irSim}" data-fechar>Fazer meu planejamento global</a>`}`);
    if (ganchos.aoGravarContato) ganchos.aoGravarContato("lista");
  });
}

function abrirConsultoria(){
  evento("InitiateCheckout", { content_name:"Consultoria Global" });   // o clique no botão de aplicar: o meio do funil dos anúncios
  if (CONFIG.CONSULTORIA_URL){ window.open(CONFIG.CONSULTORIA_URL, "_blank", "noopener"); return; }
  const sugerida = ganchos.faixaSugerida ? ganchos.faixaSugerida() : "";
  abrirDlg(`
    ${dlgTopo("Consultoria Global")}
    <h3 id="dlg-t">Pedido de conversa com Tiago Piassum</h3>
    <p>Etapa 1 de 2. Depois do pedido, quem tem o perfil é chamado para uma conversa individual com Tiago Piassum sobre o seu perfil e os seus desafios, para os dois verem se a Consultoria Global faz sentido para você. A conversa dura 30 minutos, sem custo e sem compromisso. O contato vem da equipe do Tiago, pelo WhatsApp ou pelo <span class="nq">e-mail</span> que você informar aqui.</p>
    <form id="f-cons" novalidate>
      ${camposContato("k-", { whatsOpcional:false })}
      <div class="campo"><label for="k-faixa">Quanto você tem investido hoje</label><select id="k-faixa" aria-describedby="k-faixa-erro"><option value="">Escolha uma faixa</option>${FAIXAS_PATRIMONIO.map(f => `<option${f === sugerida ? " selected" : ""}>${f}</option>`).join("")}</select><span class="erro" id="k-faixa-erro" role="alert"></span></div>
      <div class="campo"><label for="k-msg">O que você quer resolver? (opcional)</label><textarea id="k-msg" maxlength="500"></textarea></div>
      ${campoAceite("k-", TEXTO_ACEITE_CONS)}
      ${campoCaptcha("k-")}
      <div class="acao-fixa"><button type="submit" class="sim-btn" id="k-enviar">Enviar o pedido de conversa</button></div>
    </form>`);
  const faixa = $("#k-faixa");
  faixa.addEventListener("change", () => { faixa.setAttribute("aria-invalid", "false"); $("#k-faixa-erro").textContent = ""; });
  const eraNovo = !leadId;
  ligarForm("k-", { whatsOpcional:false, texto: TEXTO_ACEITE_CONS, extra: marca => marca(faixa, faixa.value ? "" : "escolha a faixa de patrimônio.") }, async prova => {
    const r = await enviar(montarConsultoria(eraNovo, faixa.value, $("#k-msg").value.trim()), prova);
    evento("Lead", { content_name:"Consultoria Global" });
    evento("SubmitApplication", { content_name:"Consultoria Global" });   // só a aplicação enviada: o Lead também dispara no simulador e nas listas
    abrirDlg(`
      ${dlgTopo("Consultoria Global")}
      <h3 id="dlg-t">Pedido recebido, ${esc(contato.nome.split(" ")[0])}.</h3>
      <div class="fio vis" data-fio="fim" aria-hidden="true"><svg viewBox="0 0 1000 40" preserveAspectRatio="none"><path pathLength="1" d="M0,20 C333,4 667,36 1000,20"/></svg></div>
      <p>Quem tem o perfil é chamado para a conversa individual com Tiago Piassum. O contato vem da equipe do Tiago, pelo WhatsApp ou pelo <span class="nq">e-mail</span> que você informou.</p>
      ${avisoEnvio(r)}
      <button type="button" class="sim-btn" data-fechar>Fechar</button>`);
  });
}

// os botões com data-abrir ("lista", "jovem" ou "consultoria") abrem a janela em qualquer página
document.addEventListener("click", e => {
  const ab = e.target.closest("[data-abrir]");
  if (ab){ e.preventDefault(); if (ab.dataset.abrir === "consultoria") abrirConsultoria(); else abrirLista(ab.dataset.abrir === "jovem"); }
});

/* ---------- o que a home e as páginas usam ---------- */
window.Cadastro = {
  ganchos, contato, get leadId(){ return leadId; },
  $, $$, esc, nq, digitos, VISTO, ler, gravar, evento, urlBase,
  TEXTO_ACEITE, TEXTO_ACEITE_CONS, FAIXAS_PATRIMONIO,
  payload, enviar, jaSimulou, camposContato, campoAceite, campoCaptcha, ligarForm, abrirLista, abrirConsultoria, fecharDlg, montarLista, montarConsultoria
};
})();
