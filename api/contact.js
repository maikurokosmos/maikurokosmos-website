// Receives the contact window and sends it to info@maikurokosmos.com through Resend (https://resend.com).
// Vercel needs the environment variable RESEND_API_KEY; without it the window offers the visitor's own mail program.
import {incoming, TOPICS} from '../email/template.mjs';
const TO = 'info@maikurokosmos.com', FROM = 'maikurokosmos.com <website@maikurokosmos.com>';
const answer = (status, error) => Response.json(error ? {error} : {ok: true}, {status});

export async function POST(request) {
  // only from this site's own pages
  let from; try { from = new URL(request.headers.get('origin')).host; } catch { return answer(403, 'origin'); }
  if (from !== request.headers.get('host')) return answer(403, 'origin');
  const raw = await request.text();
  if (raw.length > 30000) return answer(413, 'too long');
  let d; try { d = JSON.parse(raw); } catch { return answer(400, 'json'); }
  if (!d || typeof d !== 'object') return answer(400, 'json');
  if (d.trap) return answer(200); // a hidden field that only robots fill in
  const text = v => typeof v === 'string' ? v.trim() : '', line = v => text(v).replace(/[\s\u0000-\u001f\u007f]+/g, ' ');
  const m = {email: text(d.email), topic: d.topic, subject: line(d.subject), message: text(d.message), lang: d.lang === 'zh' ? 'zh' : 'en'};
  if (m.email.length > 254 || !/^[^\s@<>,;:"()[\]\\]+@[^\s@<>,;:"()[\]\\]+\.[^\s@<>,;:"()[\]\\]+$/.test(m.email)) return answer(400, 'email');
  if (!Object.hasOwn(TOPICS, String(m.topic))) return answer(400, 'topic');
  if (!m.subject || m.subject.length > 150) return answer(400, 'subject');
  if (!m.message || m.message.length > 5000) return answer(400, 'message');
  if (!process.env.RESEND_API_KEY) return answer(503, 'not set up');
  try {
    const r = await fetch(process.env.RESEND_URL || 'https://api.resend.com/emails', {
      method: 'POST', signal: AbortSignal.timeout(9000),
      headers: {authorization: `Bearer ${process.env.RESEND_API_KEY}`, 'content-type': 'application/json', 'user-agent': 'maikurokosmos-website'},
      body: JSON.stringify({from: FROM, to: [TO], reply_to: m.email, ...incoming(m)}),
    });
    if (r.ok) return answer(200);
    console.error('contact: Resend answered', r.status, (await r.text()).slice(0, 300));
  } catch (e) { console.error('contact:', e.name); }
  return answer(502, 'not sent');
}
