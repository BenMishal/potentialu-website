// PotentialU site script: menu, header edge, and every enquiry form.
(() => {
  // Mobile menu
  const menuBtn = document.getElementById('menuBtn');
  const drawer = document.getElementById('drawer');
  if (menuBtn && drawer) {
    menuBtn.addEventListener('click', () => {
      const open = drawer.classList.toggle('open');
      menuBtn.setAttribute('aria-expanded', String(open));
    });
    drawer.addEventListener('click', (e) => {
      if (e.target.closest('a')) { drawer.classList.remove('open'); menuBtn.setAttribute('aria-expanded', 'false'); }
    });
  }

  // Header edge once the page has scrolled
  const header = document.querySelector('.site-header');
  if (header) {
    const onScroll = () => header.classList.toggle('is-scrolled', window.scrollY > 8);
    onScroll();
    window.addEventListener('scroll', onScroll, { passive: true });
  }

  // Enquiry forms: <form data-send data-subject="..."> with fields named by their label.
  // Delivery is the same as before (FormSubmit email + a copy for the admin dashboard),
  // and the page only says "received" when the email was accepted.
  document.querySelectorAll('form[data-send]').forEach((form) => {
    const statusEl = form.querySelector('.form-status');
    const btn = form.querySelector('button[type="submit"]');
    const btnText = btn ? btn.textContent : '';
    form.setAttribute('novalidate', '');
    form.addEventListener('submit', async (e) => {
      e.preventDefault();
      if (!form.checkValidity()) { form.reportValidity(); return; }
      const fields = {};
      const record = { id: 'ENQ-' + Math.floor(1000 + Math.random() * 9000), status: 'Pending' };
      form.querySelectorAll('input, select, textarea').forEach((el) => {
        if (!el.id) return;
        const label = form.querySelector(`label[for="${el.id}"]`);
        const name = label ? label.textContent.replace(/\s*\*\s*$/, '').trim() : el.id;
        fields[name] = el.value;
        if (el.dataset.key) record[el.dataset.key] = el.value;
      });
      record.date = new Date().toLocaleString('en-GB', { day: 'numeric', month: 'short', year: 'numeric', hour: '2-digit', minute: '2-digit' });
      record.institution = record.institution || record.contactName || '—';
      record.country = record.country || '—';
      record.cohortType = record.cohortType || form.dataset.track || 'General';
      const subject = `${form.dataset.subject || 'New PotentialU Enquiry'}: ${record.institution}`;
      if (btn) { btn.disabled = true; btn.textContent = 'Sending…'; }
      if (statusEl) { statusEl.className = 'form-status'; statusEl.textContent = ''; }
      try {
        const res = await fetch('https://formsubmit.co/ajax/benmishal@potentialu.co.uk', {
          method: 'POST',
          headers: { 'Content-Type': 'application/json', 'Accept': 'application/json' },
          body: JSON.stringify({ _subject: subject, _template: 'table', _captcha: 'false', ...fields, 'Enquiry ID': record.id, 'Submitted At': record.date }),
        });
        if (!res.ok) throw new Error('HTTP ' + res.status);
        try {
          const list = JSON.parse(localStorage.getItem('pu_enquiries') || '[]');
          list.unshift(record);
          localStorage.setItem('pu_enquiries', JSON.stringify(list));
        } catch (_) { /* storage blocked: the email still went */ }
        form.reset();
        if (statusEl) {
          statusEl.className = 'form-status ok';
          statusEl.textContent = `Thank you${record.contactName ? ', ' + record.contactName : ''}. Your message has reached our team and we’ll reply soon.`;
        }
      } catch (err) {
        if (statusEl) {
          statusEl.className = 'form-status err';
          statusEl.textContent = 'Sorry, your message didn’t send. Please try again, or email info@potentialu.co.uk.';
        }
      } finally {
        if (btn) { btn.disabled = false; btn.textContent = btnText; }
      }
    });
  });
})();

// Beyond the Classroom: show the next session until it has finished, then the evergreen text;
// the bar can be hidden, and stays hidden for that session only.
(() => {
  const now = Date.now();
  document.querySelectorAll('[data-until]').forEach((el) => {
    const t = Date.parse(el.dataset.until);
    if (!isNaN(t) && now > t) el.classList.add('is-past');
  });
  const bar = document.getElementById('announce');
  if (!bar) return;
  const key = 'pu_announce_hidden_' + (bar.classList.contains('is-past') ? 'evergreen' : (bar.dataset.id || 'bar'));
  try { if (localStorage.getItem(key)) bar.hidden = true; } catch (_) {}
  const close = bar.querySelector('.announce__close');
  if (close) close.addEventListener('click', () => {
    bar.hidden = true;
    try { localStorage.setItem(key, '1'); } catch (_) {}
  });
})();
