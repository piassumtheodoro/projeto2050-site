/* Medição de visitas com o Google Analytics 4. A fila existe na hora; o gtag.js só é baixado depois do load.
   Nada de dado pessoal sai daqui: do endereço ficam só os parâmetros de campanha (o ref_lead do link de compartilhar identifica uma pessoa). */
(function(){
"use strict";
const ID = "G-FRLXTSDM2T";   // ID de medição: é público (aparece no navegador), não é segredo
if (!["www.projeto2050.com", "projeto2050.com"].includes(location.hostname)) return;   // teste local e prévia não entram nos números
// nome no pixel -> nome no GA4; SubmitApplication fica de fora: é o mesmo envio do Lead da Consultoria e contaria em dobro
const EVENTOS = new Map([["Lead", "generate_lead"], ["InitiateCheckout", "consultoria_abrir"], ["SimuladorInicio", "simulador_inicio"],
  ["Chute", "simulador_chute"], ["BaixarPDF", "baixar_pdf"], ["Compartilhar", "share"]]);
const FORMULARIOS = new Map([["Simulador vida global", "simulador"], ["Lista de espera", "lista_espera"], ["Lista Jovem 2050", "jovem_2050"], ["Consultoria Global", "consultoria_global"]]);
function limpar(endereco){   // página do site: fica a campanha; página de fora: só origem e caminho; o que não é endereço vira ""
  try{
    const u = new URL(endereco), q = u.searchParams;
    const interna = /^(blog|site)$/.test(q.get("utm_source"));   // link de dentro do site: no GA4, apagaria a origem verdadeira da visita
    const fica = /^(www\.)?projeto2050\.com$/.test(u.hostname) ? new URLSearchParams([...q].filter(([k]) => /^(gclid|gbraid|wbraid)$/.test(k) || (!interna && /^utm_\w+$/.test(k)))).toString() : "";
    return u.protocol + "//" + u.host + u.pathname + (fica ? "?" + fica : "");
  }catch(e){ return ""; }
}
try{
  window.dataLayer = window.dataLayer || [];
  const gtag = window.gtag = function(){ window.dataLayer.push(arguments); };
  // primeiro item da fila, e por "set": a tag do Google ignora o que vai no "config" e mandaria o endereço inteiro
  gtag("set", { page_location: limpar(location.href), page_referrer: limpar(document.referrer), allow_google_signals: false, allow_ad_personalization_signals: false });
  gtag("js", new Date());
  gtag("config", ID);
  window.medir = (nome, dados) => {
    try{
      const evento = EVENTOS.get(nome);
      if (!evento) return;
      const formulario = nome === "Lead" && dados && FORMULARIOS.get(dados.content_name);
      gtag("event", evento, formulario ? { formulario } : {});
    }catch(e){}
  };
  const baixar = () => { const s = document.createElement("script"); s.async = true; s.src = "https://www.googletagmanager.com/gtag/js?id=" + ID; document.head.appendChild(s); };
  window.addEventListener("load", () => { if (window.requestIdleCallback) requestIdleCallback(baixar, { timeout: 2000 }); else setTimeout(baixar, 1); });
}catch(e){}
})();
