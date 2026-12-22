// Gedeeld door /beheer en /beheer/details: inloggen, thema en opmaakhulpjes. De pagina levert start().
const API = location.hostname === 'localhost' ? 'http://localhost:8001' : '';
let TOKEN = localStorage.getItem('ov_beheer_token') || '';
let VERVERS = localStorage.getItem('ov_beheer_refresh') || '';
const el = (id) => document.getElementById(id);
const veilig = (s) => String(s ?? '').replace(/[&<>"']/g, (c) => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;' }[c]));
const nl = (x, d = 0) => x == null ? '—' : Number(x).toLocaleString('nl-NL', { minimumFractionDigits: d, maximumFractionDigits: d });
const euro = (x) => x == null ? '—' : (x < 0 ? '−€ ' : '€ ') + nl(Math.abs(x));

const thema = localStorage.getItem('ov_thema');
if (thema) document.documentElement.dataset.theme = thema;
el('thema').onclick = () => {
  const donker = (document.documentElement.dataset.theme || (matchMedia('(prefers-color-scheme: dark)').matches ? 'dark' : 'light')) === 'dark';
  document.documentElement.dataset.theme = donker ? 'light' : 'dark';
  localStorage.setItem('ov_thema', document.documentElement.dataset.theme);
};

async function vernieuw() {
  if (!VERVERS) return 'uit';
  try {
    const r = await fetch(API + '/api/auth/refresh', { method: 'POST', headers: { 'Content-Type': 'application/json' }, body: JSON.stringify({ refresh_token: VERVERS }) });
    if (!r.ok) return (r.status === 401 || r.status === 403) ? 'uit' : 'hik';
    const d = await r.json();
    if (!d.access_token) return 'hik';
    TOKEN = d.access_token; localStorage.setItem('ov_beheer_token', TOKEN);
    if (d.refresh_token) { VERVERS = d.refresh_token; localStorage.setItem('ov_beheer_refresh', VERVERS); }
    return 'ok';
  } catch { return 'hik'; }
}
async function vraag(pad, body, nogmaals) {
  const r = await fetch(API + pad, { method: body ? 'POST' : 'GET', headers: { Authorization: 'Bearer ' + TOKEN, 'Content-Type': 'application/json' }, body: body && JSON.stringify(body) });
  if (r.status === 401 && !nogmaals) {
    const u = await vernieuw();
    if (u === 'ok') return vraag(pad, body, true);
    if (u === 'hik') throw new Error('server even niet bereikbaar');
  }
  if (r.status === 401 || r.status === 403) { toonInlog(); throw new Error('niet ingelogd'); }
  if (!r.ok) throw new Error('server ' + r.status);
  return r.json();
}
function toonInlog() { el('scherm').hidden = true; el('inlog').style.display = 'block'; }
el('inlog').onsubmit = async (e) => {
  e.preventDefault(); el('in-fout').textContent = '';
  try {
    const r = await fetch(API + '/api/auth/login', { method: 'POST', headers: { 'Content-Type': 'application/json' }, body: JSON.stringify({ email: el('in-email').value.trim(), password: el('in-wachtwoord').value }) });
    const d = await r.json();
    if (!r.ok || !d.access_token) { el('in-fout').textContent = d.detail || 'Inloggen mislukt.'; return; }
    TOKEN = d.access_token; VERVERS = d.refresh_token || '';
    localStorage.setItem('ov_beheer_token', TOKEN); localStorage.setItem('ov_beheer_refresh', VERVERS);
    start();
  } catch (err) { el('in-fout').textContent = 'Inloggen mislukt: ' + err.message; }
};

