// Same origin as the page: the backend serves the frontend at /frontend,
// so this works on localhost and on Render without changes.
const API = '';

const getToken = () => localStorage.getItem('bpos_token');
const setToken = t => localStorage.setItem('bpos_token', t);
const removeToken = () => localStorage.removeItem('bpos_token');

const PAGES = '/frontend/';

async function apiFetch(method, path, body = null) {
  const headers = { 'Content-Type': 'application/json' };
  const token = getToken();
  if (token) headers['Authorization'] = `Bearer ${token}`;

  const res = await fetch(API + path, {
    method,
    headers,
    body: body ? JSON.stringify(body) : null
  });

  let data;
  try {
    data = await res.json();
  } catch {
    data = {};
  }
  const msg = typeof data.detail === 'string' ? data.detail
            : Array.isArray(data.detail) ? data.detail.map(d => d.msg.replace(/^Value error, /, '')).join(', ')
            : null;

  if (res.status === 401) {
    // Logged-in session expired or invalid: back to login
    if (token && !path.startsWith('/api/auth/login')) {
      removeToken();
      location.href = PAGES + 'login.html';
      return null;
    }
    throw new Error(msg || 'ফোন বা পাসওয়ার্ড ভুল');
  }

  if (res.status === 403) {
    const code = res.headers.get('X-Error-Code');
    if (code === 'subscription_expired') {
      if (!location.pathname.endsWith('/subscription.html')) location.href = PAGES + 'subscription.html';
      return null;
    }
    if (code === 'account_disabled') removeToken();
    throw new Error(msg || 'অনুমতি নেই।');
  }

  if (!res.ok) {
    throw new Error(msg || 'কিছু একটা সমস্যা হয়েছে।');
  }

  return data;
}

// Escape text before putting it into innerHTML
function esc(v) {
  return String(v ?? '').replace(/[&<>"']/g, c => ({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[c]));
}

// API dates are UTC without a timezone suffix
function parseUtc(s) { return s ? new Date(/[zZ]|[+-]\d\d:\d\d$/.test(s) ? s : s + 'Z') : null; }
function fmtDate(s, withTime = false) {
  const d = parseUtc(s);
  if (!d) return '—';
  const opt = { day: 'numeric', month: 'short', year: 'numeric' };
  if (withTime) Object.assign(opt, { hour: '2-digit', minute: '2-digit' });
  return d.toLocaleString('bn-BD', opt);
}
function daysLeft(s) {
  const d = parseUtc(s);
  return d ? Math.ceil((d - new Date()) / 86400000) : null;
}

// Fill a table body with the rows `render` returns. If loading fails, show the
// error and a retry button, instead of "লোড হচ্ছে..." staying there forever.
async function fillTable(tbodyId, cols, render) {
  const body = document.getElementById(tbodyId);
  try {
    const html = await render();
    if (html != null) body.innerHTML = html;
  } catch (e) {
    const msg = e instanceof TypeError ? 'সার্ভারে পৌঁছানো যায়নি। ইন্টারনেট দেখে আবার চেষ্টা করুন।' : e.message;
    body.innerHTML = `<tr><td colspan="${cols}" class="text-center" style="padding:20px;">
      <div class="text-red">${esc(msg)}</div>
      <button class="btn btn-outline btn-xs" style="margin-top:8px;">🔄 আবার চেষ্টা করুন</button></td></tr>`;
    body.querySelector('button').onclick = () => fillTable(tbodyId, cols, render);
  }
}

function toast(msg, type = 'success') {
  let wrap = document.getElementById('toast-wrap');
  if (!wrap) {
    wrap = document.createElement('div');
    wrap.id = 'toast-wrap';
    wrap.style.cssText = 'position:fixed;top:20px;right:20px;z-index:9999;display:flex;flex-direction:column;gap:10px;';
    document.body.appendChild(wrap);
  }
  const el = document.createElement('div');
  el.className = `bpos-toast bpos-toast-${type}`;
  el.innerHTML = `<span>${type === 'success' ? '✓' : '✕'}</span><span>${esc(msg)}</span>`;
  wrap.appendChild(el);
  setTimeout(() => el.remove(), 3500);
}

function openModal(id) { document.getElementById(id)?.classList.add('show'); }
function closeModal(id) { document.getElementById(id)?.classList.remove('show'); }

function logout() { removeToken(); window.location.href = PAGES + 'login.html'; }
function requireAuth() { if (!getToken()) window.location.href = PAGES + 'login.html'; }

function taka(n) { return '৳' + parseFloat(n || 0).toLocaleString('bn-BD'); }

function timeAgo(dateStr) {
  const d = new Date(dateStr);
  return d.toLocaleString('bn-BD', { day: 'numeric', month: 'short', hour: '2-digit', minute: '2-digit' });
}

function setActiveNav(page) {
  document.querySelectorAll('.nav-link[data-page]').forEach(a => {
    a.classList.toggle('active', a.dataset.page === page);
  });
}

async function loadSidebarUser() {
  try {
    const u = await apiFetch('GET', '/api/auth/me');
    if (!u) return null;
    const el = document.getElementById('sidebar-user');
    if (el) el.innerHTML = `
      <div class="sb-avatar">${esc(u.owner_name?.charAt(0) || '?')}</div>
      <div>
        <div class="sb-uname">${esc(u.owner_name)}</div>
        <div class="sb-shop">${esc(u.shop_name)}</div>
      </div>`;
    if (u.is_demo) showDemoBanner();
    // Admins get a link to the admin panel in the shop sidebar
    const nav = document.querySelector('.sb-nav');
    if (u.is_admin && nav && !location.pathname.includes('/admin/') && !nav.querySelector('[data-admin-link]')) {
      nav.insertAdjacentHTML('beforeend',
        `<a class="nav-link" href="${PAGES}admin/index.html" data-admin-link><span class="ni">🛡️</span><span class="nb">অ্যাডমিন প্যানেল</span></a>`);
    }
    return u;
  } catch(e) { return null; }
}

function showDemoBanner() {
  const main = document.querySelector('.main-area');
  if (!main || document.getElementById('demo-banner')) return;
  // Payments make no sense in a demo shop
  document.querySelector('.nav-link[data-page="subscription.html"]')?.remove();
  main.insertAdjacentHTML('afterbegin', `
    <div id="demo-banner" class="demo-banner">
      <span>🎯 <strong>ডেমো মোড · Demo mode</strong> — নমুনা ডেটা, যা খুশি চেষ্টা করুন। ২৪ ঘণ্টা পর মুছে যাবে।
        <span class="demo-en">Sample data — feel free to try anything. Resets after 24 hours.</span></span>
      <a href="#" onclick="logout();location.href=PAGES+'register.html';return false;">নিজের দোকান খুলুন · Create your shop →</a>
    </div>`);
}

// app.js-এর শেষে যোগ করো
function setupMobileMenu() {
  const menuBtn = document.getElementById('menu-btn');
  const sidebar  = document.getElementById('sidebar');
  if (!menuBtn || !sidebar) return;

  // Overlay
  let overlay = document.getElementById('sb-overlay');
  if (!overlay) {
    overlay = document.createElement('div');
    overlay.id = 'sb-overlay';
    overlay.style.cssText = `
      position:fixed;inset:0;background:rgba(0,0,0,.45);
      z-index:199;display:none;backdrop-filter:blur(2px);
    `;
    document.body.appendChild(overlay);
  }

  menuBtn.addEventListener('click', () => {
    const isOpen = sidebar.classList.toggle('open');
    overlay.style.display = isOpen ? 'block' : 'none';
    document.body.classList.toggle('sb-open', isOpen);
  });

  overlay.addEventListener('click', () => {
    sidebar.classList.remove('open');
    overlay.style.display = 'none';
    document.body.classList.remove('sb-open');
  });
}

document.addEventListener('DOMContentLoaded', setupMobileMenu);