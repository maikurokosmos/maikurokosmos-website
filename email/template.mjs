// How the emails look: incoming() arrives at info@maikurokosmos.com, reply() is what kosmo sends back.
// Email programs ignore most modern styles, so this is tables, inline styles and pictures from static/img/email/.
export const SITE = 'https://www.maikurokosmos.com';
export const TOPICS = {
  tech: {en: 'about tech', zh: '关于技术', icon: 'crt', color: '#C6F6FF'},
  linguistics: {en: 'about linguistics', zh: '关于语言学', icon: 'bubble', color: '#FFF3A0'},
  music: {en: 'about music', zh: '关于音乐', icon: 'vinyl', color: '#FFD6EA'},
  others: {en: 'others', zh: '其他', icon: 'letter', color: '#E6DBFF'},
};
const MONO = "'Space Mono','Courier New',Menlo,monospace", BODY = "'Noto Sans SC','PingFang SC','Microsoft YaHei',Helvetica,Arial,sans-serif";
export const esc = s => String(s).replace(/[&<>"']/g, c => ({'&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;'}[c]));
const lines = s => esc(s).replace(/\r?\n/g, '<br>');
const img = (n, w, h, alt = '') => `<img src="${SITE}/img/email/${n}.png" width="${w}" height="${h}" alt="${alt}" style="display:block;border:0;width:${w}px;height:${h}px">`;
const T = 'role="presentation" cellpadding="0" cellspacing="0" border="0"';

// one window: title bar with the icon and the three round buttons, then the rows
function frame(icon, title, rows) {
  return `<table ${T} width="100%" bgcolor="#EAF2FD" style="background-color:#EAF2FD"><tr><td align="center" style="padding:28px 12px">
<table ${T} width="100%" style="max-width:600px;border:3px solid #0A2A5C;border-radius:10px;border-collapse:separate;overflow:hidden;background-color:#FFFFFF" bgcolor="#FFFFFF">
<tr><td bgcolor="#C2F3FF" style="background-color:#C2F3FF;background-image:linear-gradient(110deg,#FFC4EC 0%,#C2F3FF 17%,#DFFFB4 33%,#E6D2FF 50%,#FFF2A8 66%,#B4EBFF 83%,#FFC4EC 100%);border-radius:7px 7px 0 0;border-bottom:3px solid #0A2A5C;padding:6px 8px">
<table ${T} width="100%"><tr><td width="32">${img(icon, 24, 24)}</td><td style="font:bold 13px/20px ${MONO};color:#0A2A5C">${esc(title)}</td><td width="80" align="right">${img('buttons', 78, 24)}</td></tr></table></td></tr>
${rows}
</table></td></tr></table>`;
}
const foot = (left, right) => `<tr><td bgcolor="#F6F9FF" style="background-color:#F6F9FF;border-radius:0 0 7px 7px;border-top:2px solid #C9D9F0;padding:12px 20px"><table ${T} width="100%"><tr>${left}<td align="right" style="font:12px/18px ${MONO};color:#4E5D7A">${right}</td></tr></table></td></tr>`;
const a = (href, t) => `<a href="${esc(href)}" style="color:#0A58BA;text-decoration:underline">${t}</a>`;
const page = (title, body, lang) => `<!DOCTYPE html><html lang="${lang === 'zh' ? 'zh-CN' : 'en'}"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><meta name="color-scheme" content="light only"><title>${esc(title)}</title></head><body style="margin:0;padding:0;background-color:#EAF2FD">${body}</body></html>`;

// m: {email, topic, subject, message, lang}
export function incoming(m) {
  const zh = m.lang === 'zh', t = TOPICS[m.topic], l = zh ? 'zh' : 'en';
  const row = (k, v) => `<tr><td width="76" valign="top" style="font:12px/22px ${MONO};color:#4E5D7A;padding:3px 0">${k}</td><td style="font:14px/22px ${BODY};color:#0A2A5C;padding:3px 0;word-break:break-word">${v}</td></tr>`;
  const body = frame('letter', zh ? '新邮件.eml' : 'new_message.eml',
`<tr><td style="padding:18px 20px 12px"><table ${T} width="100%">
${row(zh ? '来自' : 'from', a('mailto:' + m.email, esc(m.email)))}
${row(zh ? '分类' : 'category', `<table ${T}><tr><td bgcolor="${t.color}" style="background-color:${t.color};border:2px solid #0A58BA;border-radius:999px;padding:1px 12px 1px 8px"><table ${T}><tr><td style="padding-right:6px">${img(t.icon, 12, 12)}</td><td style="font:bold 12px/18px ${BODY};color:#0A2A5C">${t[l]}</td></tr></table></td></tr></table>`)}
</table></td></tr>
<tr><td style="padding:0 20px"><table ${T} width="100%"><tr><td style="border-top:2px dotted #7FB0EE;font-size:0;line-height:0">&nbsp;</td></tr></table></td></tr>
<tr><td style="padding:12px 20px 6px;font:bold 20px/28px ${BODY};color:#0A2A5C;word-break:break-word">${esc(m.subject)}</td></tr>
<tr><td style="padding:4px 20px 28px;font:15px/26px ${BODY};color:#0A2A5C;word-break:break-word">${lines(m.message)}</td></tr>
${foot(`<td style="font:12px/18px ${BODY};color:#4E5D7A">${zh ? '直接回复，对方就能收到' : 'reply to this email to answer them'}</td>`, a(SITE, 'maikurokosmos.com'))}`);
  return {
    subject: `[${t[l]}] ${m.subject}`,
    html: page(m.subject, body, m.lang),
    text: `${zh ? '来自' : 'from'}: ${m.email}\n${zh ? '分类' : 'category'}: ${t[l]}\n${zh ? '主题' : 'subject'}: ${m.subject}\n\n${m.message}\n`,
  };
}

// r: {message, lang}; the text is always kosmo's own
export function reply(r) {
  const zh = r.lang === 'zh', nav = [['tech', zh ? '技术' : 'te(k)h'], ['linguistics', zh ? '语言学' : 'linguisti(k)s'], ['music', zh ? '音乐' : 'musi(k)']];
  return frame('smile', zh ? '回信.eml' : 'reply_from_kosmo.eml',
`<tr><td style="padding:24px 24px 28px;font:15px/26px ${BODY};color:#0A2A5C;word-break:break-word">${lines(r.message)}</td></tr>
${foot(`<td width="52">${img('goose', 42, 42)}</td><td style="font:bold 14px/20px ${BODY};color:#0A2A5C">kosmo<br><span style="font:12px/18px ${MONO}">${a(SITE, 'maikurokosmos.com')}</span></td>`, nav.map(([u, t]) => a(`${SITE}/${u}`, t)).join('<br>'))}`);
}
