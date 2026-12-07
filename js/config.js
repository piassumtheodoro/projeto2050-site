/* ===== CONFIGURAÇÃO: edite só este bloco ===== */
const CONFIG = {
  ENDPOINT: "https://script.google.com/macros/s/AKfycbzx5rFXEl-zj0Bbe2Mu2nfc_7mu_Ty9dZHv-_YACLjeYYdsJq6os5KVjT07s-FunHGf/exec",   // App da Web do Apps Script ligado à planilha "Projeto 2050 · Leads" (apps-script.gs). Vazio = nada é salvo nem enviado por e-mail; o visitante não vê aviso, só o console do navegador registra.
  ENVIA_EMAIL: true,       // deixe igual a ENVIAR_RESULTADO no Apps Script. Com false, a página deixa de prometer o relatório por e-mail.
  WHATSAPP_GRUPO: "",      // link do grupo ou comunidade do lançamento (opcional)
  CONSULTORIA_URL: "",     // se preenchido, "Quero aplicar" abre este link (formulário externo, WhatsApp ou agenda) em vez do formulário da página
  CONSULTORIA_MIN_BRL: 1000000, // a partir deste valor investido, o relatório destaca a Consultoria Global
  LIVRO_URL: "https://www.amazon.com.br/Declare-independ%C3%AAncia-matem%C3%A1tica-vidas-Brasil/dp/6586788072", // link do livro na Amazon. Vazio = o botão não aparece.
  NEWSLETTER_URL: "",      // link da newsletter. Vazio = a linha não aparece no rodapé.
  POLITICA_URL: "/privacidade/", // política de privacidade (recomendado pela LGPD)
  SITE_NOME: "projeto2050.com", // endereço escrito no rodapé do relatório em PDF
  CONTA_GLOBAL_URL: "https://rivool.finance/app/link-advisor/tiago-piassum",    // para onde vai o botão "Abra sua conta global" do PDF. Vazio = leva ao site acima.
  META_PIXEL_ID: "1467694318211278",     // Pixel da Meta (opcional)
  TURNSTILE_SITEKEY: "0x4AAAAAAGk4dADIjiLW-o7o",   // chave pública do widget Cloudflare Turnstile do Projeto 2050 (feita para ir na página, não é segredo). Vazia = a caixa de verificação nunca aparece e nada do Cloudflare é carregado.
  FONTES_ESTADOS: "",      // PREENCHA ANTES DE DIVULGAR: fonte dos índices de custo de vida por estado (Brasil e EUA)
  CAMBIO: 5.40,            // R$ por US$
  PPC: 2.49,               // R$ por dólar internacional (PPC do Brasil, Banco Mundial 2024)
  RETORNO_REAL_ANO: 0.04,
  RETIRADA_MES: 0.004,
  ANO_ALVO: 2050
};
/* ============================================== */
