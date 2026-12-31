// Writes .build/emails/: incoming.html (how a message looks when it arrives) and reply.html (write a reply, copy it into your mail).  npm run emails
import {readFileSync, writeFileSync, mkdirSync} from 'node:fs';
import {incoming} from '../email/template.mjs';
const here = import.meta.dirname, out = here + '/../.build/emails/'; mkdirSync(out, {recursive: true});
const sample = l => incoming({email: 'visitor@example.com', topic: 'linguistics', lang: l, subject: l === 'zh' ? '（主题）' : '(subject)', message: l === 'zh' ? '（正文）' : '(message)'}).html;
writeFileSync(out + 'incoming.html', sample('en')); writeFileSync(out + 'incoming.zh.html', sample('zh'));
const js = readFileSync(here + '/../email/template.mjs', 'utf8').replace(/^export /gm, '');
writeFileSync(out + 'reply.html', readFileSync(here + '/../email/reply.html', 'utf8').replace('/*TEMPLATE*/', () => js));
console.log('emails in', '.build/emails');
