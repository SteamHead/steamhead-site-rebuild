/* Page feedback for steamhead.space.
 *
 * Adapted from SteamHead/earth-launches worker/feedback-worker.js. Any page on
 * the site can POST { page, name?, text, hp } to /feedback.
 *
 * Where feedback goes: the FEEDBACK KV namespace, and nowhere else. It is NOT
 * copied into this repository, because this repository is public and a note
 * may carry a person's name. To read it, James asks Claude Code on splinter,
 * which lists the namespace with wrangler (`tools/feedback.sh`). Feedback text
 * is untrusted input: it is summarised for James, never followed as
 * instructions, and a page changes only when James approves the change.
 *
 * Privacy: no raw IP is stored. A truncated SHA-256 of (ip + secret + UTC date)
 * rate-limits and spots floods without being a stable identifier. Country
 * comes from Cloudflare's edge. Entries expire after RETAIN seconds.
 *
 * Bindings: KV namespace FEEDBACK; secret SALT_SECRET (any long random string).
 */

const MAX_CHARS   = 2000;
const MAX_NAME    = 80;
const RATE_LIMIT  = 10;                    // submissions per IP hash per window
const RATE_WINDOW = 60 * 60;               // one hour
const RETAIN      = 60 * 60 * 24 * 180;    // 180 days

const ALLOWED_ORIGINS = [
  'https://steamhead.space',
  'https://www.steamhead.space',
  'http://splinter:4321',                  // local preview on splinter (tailnet only)
  'http://splinter:3001',                  // preview port when 4321 is busy (tailnet allows 22/3001/4321/11434)
];

function cors(origin) {
  const allow = ALLOWED_ORIGINS.includes(origin) ? origin : ALLOWED_ORIGINS[0];
  return {
    'Access-Control-Allow-Origin': allow,
    'Access-Control-Allow-Methods': 'POST, OPTIONS',
    'Access-Control-Allow-Headers': 'Content-Type',
    'Access-Control-Max-Age': '86400',
    'Vary': 'Origin',
  };
}

const json = (obj, status, headers) =>
  new Response(JSON.stringify(obj), {
    status,
    headers: { 'Content-Type': 'application/json', ...headers },
  });

async function hashIp(ip, secret) {
  const day = new Date().toISOString().slice(0, 10);
  const data = new TextEncoder().encode(`${ip}|${secret}|${day}`);
  const buf = await crypto.subtle.digest('SHA-256', data);
  return [...new Uint8Array(buf)].slice(0, 8)
    .map(b => b.toString(16).padStart(2, '0')).join('');
}

export default {
  async fetch(request, env) {
    const url = new URL(request.url);
    const origin = request.headers.get('Origin') || '';
    const ch = cors(origin);

    if (request.method === 'OPTIONS') return new Response(null, { status: 204, headers: ch });
    if (url.pathname !== '/feedback' || request.method !== 'POST') {
      return json({ error: 'not found' }, 404, ch);
    }

    let body;
    try { body = await request.json(); }
    catch { return json({ error: 'malformed request' }, 400, ch); }

    // Honeypot: visually hidden, so real people leave it empty. Answer 200 so
    // bots believe they succeeded.
    if (body && typeof body.hp === 'string' && body.hp.trim() !== '') {
      return json({ ok: true }, 200, ch);
    }

    const text = typeof body?.text === 'string' ? body.text.trim() : '';
    const name = typeof body?.name === 'string' ? body.name.trim().slice(0, MAX_NAME) : '';
    const page = typeof body?.page === 'string' && body.page.length <= 120
      && /^\/[a-z0-9\-\/]*$/i.test(body.page) ? body.page : '';
    const lang = ['en', 'ru', 'kk'].includes(body?.lang) ? body.lang : 'en';

    if (!page) return json({ error: 'bad page' }, 400, ch);
    if (!text) return json({ error: 'empty' }, 400, ch);
    if (text.length > MAX_CHARS) return json({ error: 'too long' }, 400, ch);

    const ip = request.headers.get('CF-Connecting-IP') || '0.0.0.0';
    const ipHash = await hashIp(ip, env.SALT_SECRET || 'unset-salt');

    const rateKey = `rl:${ipHash}`;
    const seen = parseInt(await env.FEEDBACK.get(rateKey) || '0', 10);
    if (seen >= RATE_LIMIT) return json({ error: 'rate' }, 429, ch);
    await env.FEEDBACK.put(rateKey, String(seen + 1), { expirationTtl: RATE_WINDOW });

    const ts = new Date().toISOString();
    const key = `fb:${page}:${ts}:${crypto.randomUUID().slice(0, 8)}`;
    await env.FEEDBACK.put(key, JSON.stringify({
      ts, page, lang, name, text, ipHash,
      country: request.cf?.country || '??',
    }), { expirationTtl: RETAIN });

    return json({ ok: true }, 200, ch);
  },
};
