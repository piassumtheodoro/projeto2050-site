/* Movimento das páginas: liga as animações (classe "mov") só se o aparelho não pede "reduzir movimento", e faz as entradas ".rev" aparecerem.
   Carregado no começo do <body>, para as classes valerem antes da primeira pintura. A home e as páginas de produto usam o mesmo arquivo.
   Para ver o movimento num aparelho com essa opção ligada, abra a página com ?movimento=1 no endereço.
   window.Movimento.aoEntrar(el), se a página o definir, roda quando uma entrada .rev aparece (a home conta números ali). */
(function(){var d=document.documentElement,q=location.search;
var r=!!(window.matchMedia&&matchMedia("(prefers-reduced-motion: reduce)").matches);
if(/[?&]movimento=1(&|#|$)/.test(q))r=false;
d.classList.add("js");if(!r)d.classList.add("mov");
var M=window.Movimento={aoEntrar:null};
function rev(){
  var els=Array.prototype.slice.call(document.querySelectorAll(".rev"));
  if(!("IntersectionObserver" in window)){els.forEach(function(el){el.classList.add("vis");});return;}   // sem o observador, tudo já aparece
  var io=new IntersectionObserver(function(es){es.forEach(function(en){if(en.isIntersecting){en.target.classList.add("vis");io.unobserve(en.target);if(M.aoEntrar)M.aoEntrar(en.target);}});},{rootMargin:"0px 0px -8% 0px"});
  els.forEach(function(el){io.observe(el);});
}
if(document.readyState==="loading")document.addEventListener("DOMContentLoaded",rev);else rev();
})();
