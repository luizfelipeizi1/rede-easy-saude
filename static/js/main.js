/* ═══════════════════════════════════════════════════════════
   Rede Easy Saúde — main.js v2
   ═══════════════════════════════════════════════════════════ */

document.addEventListener('DOMContentLoaded', () => {

  // ── Auto-dismiss alerts ──────────────────────────────────
  document.querySelectorAll('.alert[data-auto-dismiss]').forEach(el => {
    setTimeout(() => {
      el.style.transition = 'opacity .4s, transform .4s';
      el.style.opacity = '0';
      el.style.transform = 'translateY(-6px)';
      setTimeout(() => el.remove(), 400);
    }, 5500);
  });

  // ── Fechar alert manualmente ─────────────────────────────
  document.querySelectorAll('.alert-close').forEach(btn => {
    btn.addEventListener('click', () => {
      const alert = btn.closest('.alert');
      alert.style.transition = 'opacity .3s';
      alert.style.opacity = '0';
      setTimeout(() => alert.remove(), 300);
    });
  });

  // ── Saldo em tempo real no form de movimentação ──────────
  const selProduto = document.getElementById('id_produto');
  const saldoDiv   = document.getElementById('saldo-atual');
  if (selProduto && saldoDiv) {
    const fetchSaldo = (id) => {
      if (!id) { saldoDiv.innerHTML = ''; return; }
      fetch(`/api/produto/${id}/saldo/`)
        .then(r => r.json())
        .then(d => {
          const pct = d.limite_minimo > 0
            ? Math.min(100, Math.round((d.quantidade_atual / (d.limite_minimo * 3)) * 100))
            : 100;
          const cls = d.critico ? 'danger' : (pct < 60 ? 'warning' : 'ok');
          const cor = d.critico ? 'var(--vermelho)' : (cls === 'warning' ? 'var(--amarelo-dark)' : 'var(--verde-dark)');
          saldoDiv.innerHTML = `
            <div style="background:${d.critico ? '#FFF8F8' : '#F8FAFC'};border:1px solid ${d.critico ? 'rgba(239,68,68,.2)' : 'var(--border)'};border-radius:var(--radius);padding:12px 14px;">
              <div style="display:flex;align-items:center;justify-content:space-between;margin-bottom:8px">
                <span style="font-size:.8rem;font-weight:600;color:var(--cinza)">Saldo disponível</span>
                <span style="font-size:1.1rem;font-weight:800;color:${cor}">${d.quantidade_atual} un.</span>
              </div>
              <div class="stock-bar-track">
                <div class="stock-bar-fill ${cls}" style="width:${pct}%"></div>
              </div>
              <div style="display:flex;justify-content:space-between;margin-top:5px">
                <span style="font-size:.72rem;color:var(--cinza-light)">Mínimo: ${d.limite_minimo}</span>
                ${d.critico ? '<span style="font-size:.72rem;font-weight:700;color:var(--vermelho)">⚠ Estoque crítico!</span>' : ''}
              </div>
            </div>`;
        })
        .catch(() => { saldoDiv.innerHTML = ''; });
    };
    selProduto.addEventListener('change', e => fetchSaldo(e.target.value));
    if (selProduto.value) fetchSaldo(selProduto.value);
  }

  // ── Confirmação destrutiva ───────────────────────────────
  document.querySelectorAll('[data-confirm]').forEach(el => {
    el.addEventListener('click', e => {
      if (!confirm(el.dataset.confirm)) e.preventDefault();
    });
  });

  // ── Toggle sidebar mobile ────────────────────────────────
  const toggleBtn = document.getElementById('sidebar-toggle');
  const sidebar   = document.querySelector('.sidebar');
  const overlay   = document.getElementById('sidebar-overlay');
  if (toggleBtn && sidebar) {
    toggleBtn.addEventListener('click', () => {
      sidebar.classList.toggle('open');
      if (overlay) overlay.classList.toggle('active');
    });
  }
  if (overlay) {
    overlay.addEventListener('click', () => {
      sidebar.classList.remove('open');
      overlay.classList.remove('active');
    });
  }

  // ── Animar stat cards no carregamento ───────────────────
  document.querySelectorAll('.stat-card, .card').forEach((el, i) => {
    el.style.opacity = '0';
    el.style.transform = 'translateY(12px)';
    setTimeout(() => {
      el.style.transition = 'opacity .4s ease, transform .4s ease';
      el.style.opacity = '1';
      el.style.transform = 'translateY(0)';
    }, 60 + i * 40);
  });

  // ── Animar contadores nos stat-cards ────────────────────
  document.querySelectorAll('.stat-value[data-count]').forEach(el => {
    const target = parseInt(el.dataset.count, 10);
    let current = 0;
    const duration = 800;
    const step = target / (duration / 16);
    const timer = setInterval(() => {
      current = Math.min(current + step, target);
      el.textContent = Math.floor(current);
      if (current >= target) clearInterval(timer);
    }, 16);
  });

});
