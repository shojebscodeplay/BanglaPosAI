const API = 'https://banglaposai.onrender.com';

const getToken = () => localStorage.getItem('bpos_token');
const setToken = t => localStorage.setItem('bpos_token', t);
const removeToken = () => localStorage.removeItem('bpos_token');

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

  if (res.status === 401) {
    throw new Error(data.detail || 'ফোন বা পাসওয়ার্ড ভুল');
  }

  if (res.status === 403) {
    toast('আপনার সাবস্ক্রিপশন শেষ হয়েছে।', 'error');
    return null;
  }

  if (!res.ok) {
    throw new Error(data.detail || 'কিছু একটা সমস্যা হয়েছে।');
  }

  return data;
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
  el.innerHTML = `<span>${type === 'success' ? '✓' : '✕'}</span><span>${msg}</span>`;
  wrap.appendChild(el);
  setTimeout(() => el.remove(), 3500);
}

function openModal(id) { document.getElementById(id)?.classList.add('show'); }
function closeModal(id) { document.getElementById(id)?.classList.remove('show'); }

function logout() { removeToken(); window.location.href = 'login.html'; }
function requireAuth() { if (!getToken()) window.location.href = 'login.html'; }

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
    if (!u) return;
    const el = document.getElementById('sidebar-user');
    if (el) el.innerHTML = `
      <div class="sb-avatar">${u.owner_name?.charAt(0) || '?'}</div>
      <div>
        <div class="sb-uname">${u.owner_name}</div>
        <div class="sb-shop">${u.shop_name}</div>
      </div>`;
  } catch(e) {}
}
