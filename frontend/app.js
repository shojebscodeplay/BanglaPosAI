// BanglaPosAI — Shared utilities
const BASE_URL = 'http://localhost:8000';

function getToken() { return localStorage.getItem('token'); }

function requireAuth() { if (!getToken()) window.location.href = 'login.html'; }

function logout() { localStorage.removeItem('token'); window.location.href = 'login.html'; }

async function apiFetch(path, options = {}) {
    const token = getToken();
    const headers = {
        'Content-Type': 'application/json',
        ...(token ? { 'Authorization': `Bearer ${token}` } : {}),
        ...(options.headers || {})
    };
    const res = await fetch(`${BASE_URL}${path}`, { ...options, headers });
    if (res.status === 401) { logout(); return; }
    return res;
}
function renderFooter() {
    const footer = document.createElement('footer');
    footer.style.cssText = `
        text-align: center;
        padding: 1.5rem 1rem;
        margin-top: 2rem;
        border-top: 1px solid #d4e4d4;
        color: #6b7c6b;
        font-family: 'Hind Siliguri', sans-serif;
        font-size: 0.82rem;
    `;
    footer.innerHTML = `
        © ${new Date().getFullYear()} BanglaPosAI — Developed by 
        <strong style="color:#1a6b3c;">Md Shojeb Hossain Shojol</strong><br>
        <a href="mailto:shojeb.ruetete18@gmail.com" style="color:#1a6b3c; text-decoration:none;">
            shojeb.ruetete18@gmail.com
        </a>
    `;
    document.body.appendChild(footer);
}

document.addEventListener('DOMContentLoaded', renderFooter);