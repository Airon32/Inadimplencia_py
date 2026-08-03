function escapeHTML(value) {
  const span = document.createElement('span');
  span.textContent = String(value ?? '');
  return span.innerHTML;
}

function showToast(message, type = 'info') {
  const container = document.getElementById('toast-container');
  if (!container) return;
  const toast = document.createElement('div');
  toast.className = `toast toast-${type}`;
  toast.setAttribute('role', type === 'error' ? 'alert' : 'status');
  toast.textContent = String(message);
  container.appendChild(toast);
  window.setTimeout(() => toast.remove(), 4500);
}

async function switchRole(roleName) {
  const selector = document.getElementById('role-select');
  if (selector) selector.disabled = true;
  try {
    const formData = new FormData();
    formData.append('role', roleName);
    const response = await fetch('/auth/switch-role', {method:'POST', body:formData, credentials:'same-origin'});
    if (!response.ok) throw new Error('Não foi possível alterar o perfil de acesso.');
    window.location.reload();
  } catch (error) {
    if (selector) selector.disabled = false;
    showToast(error.message, 'error');
  }
}

function filterTable(inputId, tableId) {
  const input = document.getElementById(inputId), table = document.getElementById(tableId);
  if (!input || !table) return;
  const filter = input.value.toLocaleLowerCase('pt-BR');
  Array.from(table.tBodies[0]?.rows || []).forEach(row => {
    row.hidden = !row.textContent.toLocaleLowerCase('pt-BR').includes(filter);
  });
}

document.addEventListener('DOMContentLoaded', () => {
  const toggle = document.getElementById('menu-toggle');
  const closeButton = document.getElementById('sidebar-close');
  const sidebar = document.getElementById('sidebar');
  const backdrop = document.getElementById('sidebar-backdrop');
  const mobile = window.matchMedia('(max-width: 820px)');
  let menuOpen = false;
  let lastFocused = null;

  const focusable = () => Array.from(sidebar?.querySelectorAll('a[href], button:not([disabled]), select:not([disabled]), [tabindex]:not([tabindex="-1"])') || [])
    .filter(element => !element.hidden && element.getClientRects().length);

  const syncDrawerA11y = () => {
    if (!sidebar) return;
    if (mobile.matches) {
      sidebar.setAttribute('aria-hidden', String(!menuOpen));
      sidebar.inert = !menuOpen;
    } else {
      sidebar.removeAttribute('aria-hidden');
      sidebar.inert = false;
    }
  };

  const setOpen = (open, restoreFocus = true) => {
    menuOpen = Boolean(open && mobile.matches);
    sidebar?.classList.toggle('open', menuOpen);
    backdrop?.classList.toggle('open', menuOpen);
    document.body.classList.toggle('menu-open', menuOpen);
    toggle?.setAttribute('aria-expanded', String(menuOpen));
    toggle?.setAttribute('aria-label', menuOpen ? 'Fechar menu' : 'Abrir menu');
    syncDrawerA11y();
    if (menuOpen) {
      lastFocused = document.activeElement;
      window.requestAnimationFrame(() => (closeButton || focusable()[0])?.focus());
    } else if (restoreFocus && lastFocused instanceof HTMLElement) {
      lastFocused.focus();
    }
  };

  toggle?.addEventListener('click', () => setOpen(!menuOpen));
  closeButton?.addEventListener('click', () => setOpen(false));
  backdrop?.addEventListener('click', () => setOpen(false));
  sidebar?.querySelectorAll('.nav-link').forEach(link => link.addEventListener('click', () => {
    if (mobile.matches) setOpen(false, false);
  }));
  document.addEventListener('keydown', event => {
    if (event.key === 'Escape' && menuOpen) {
      event.preventDefault();
      setOpen(false);
      return;
    }
    if (event.key !== 'Tab' || !menuOpen) return;
    const items = focusable();
    if (!items.length) return;
    const first = items[0], last = items[items.length - 1];
    if (event.shiftKey && document.activeElement === first) {
      event.preventDefault();
      last.focus();
    } else if (!event.shiftKey && document.activeElement === last) {
      event.preventDefault();
      first.focus();
    }
  });
  mobile.addEventListener('change', () => setOpen(false, false));
  syncDrawerA11y();
});
