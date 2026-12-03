/* O botão permite interromper a animação; a preferência fica apenas neste navegador. */
const botaoMovimento = document.querySelector('.motion-toggle');
const movimentoReduzido = window.matchMedia('(prefers-reduced-motion: reduce)').matches;
let movimentoPausado = movimentoReduzido;
try { movimentoPausado = movimentoReduzido || localStorage.getItem('faro-movimento') === 'pausado'; } catch (erro) { /* Navegadores podem bloquear armazenamento. */ }
function atualizarMovimento() {
  document.documentElement.classList.toggle('sem-movimento', movimentoPausado);
  botaoMovimento.setAttribute('aria-pressed', String(movimentoPausado));
  botaoMovimento.textContent = movimentoPausado ? '▶ Ativar animações' : '⏸ Pausar animações';
}
if (botaoMovimento) {
  // A preferência do sistema prevalece sobre o controle da página.
  botaoMovimento.hidden = movimentoReduzido;
  atualizarMovimento();
  botaoMovimento.addEventListener('click', () => {
    movimentoPausado = !movimentoPausado;
    atualizarMovimento();
    try { localStorage.setItem('faro-movimento', movimentoPausado ? 'pausado' : 'ativo'); } catch (erro) { /* O botão ainda funciona nesta página. */ }
  });
}
/* A informação nunca depende da animação para ficar visível. */
if ('IntersectionObserver' in window && !movimentoReduzido) {
  const observer = new IntersectionObserver((entries, watch) => {
    entries.forEach((entry) => {
      if (entry.isIntersecting) {
        entry.target.classList.add('visivel');
        watch.unobserve(entry.target);
      }
    });
  }, { threshold: 0.08 });
  document.querySelectorAll('.section-heading, .asset, .form-panel, .guide, .risk-brief').forEach((item) => {
    item.classList.add('entrada');
    observer.observe(item);
  });
}
