// ctr-blocks.js — 検索の語への答え・表を、面の決めた場所に入れる（data/ctr-blocks.json）。何度流しても同じ結果・目印の無い面は触らない（2026-12-22）
//   組み立ての一番最後に呼ぶ： require('./tools/ctr-blocks.js').applyDir(<出力のフォルダ>, require('./data/ctr-blocks.json'))
//   手で： node tools/ctr-blocks.js <フォルダ> <json>
//   形： { "<面>/index.html": { title, desc, h1, edits:[[前,後],…], blocks:[{id, before|after:"目印の文", html}], faq:[[問,答],…], until:"YYYY-MM-DD" } }
//   until を過ぎた block は出さない（終わった行事の答えを残さない）
'use strict';
const fs = require('fs'), path = require('path');
const CSS = '<style>.ctrb{box-sizing:border-box;margin:14px 0 20px!important;padding:14px!important;line-height:1.75;background:#fff!important;color:#1b2733!important;border:1px solid #d5dce4!important;border-radius:12px;text-align:left;max-width:100%}.ctrb::before,.ctrb::after{display:none!important}.ctrb p,.ctrb li,.ctrb td,.ctrb th,.ctrb h2,.ctrb h3,.ctrb b{color:#1b2733!important}.ctrb a{color:#0b57b0!important;text-decoration:underline}.ctrb h2,.ctrb h3{background:none!important;border:0!important;padding:0!important;margin:14px 0 6px!important;font-size:1.12rem!important;line-height:1.5}.ctrb h2::before,.ctrb h2::after,.ctrb h3::before,.ctrb h3::after{display:none!important}.ctrb h2:first-child{margin-top:0!important}.ctrb h3{font-size:1rem!important}.ctrb .ctra{margin:0 0 10px!important;padding:10px 12px!important;border-left:5px solid #d9822b;background:#fdf3e7!important;border-radius:8px}.ctrb .ctrt{overflow-x:auto}.ctrb table{width:100%!important;min-width:0!important;max-width:100%;border-collapse:collapse;margin:8px 0;display:table;background:#fff!important}.ctrb tr{display:table-row;background:#fff!important}.ctrb th,.ctrb td{display:table-cell;border:1px solid #c5ced8!important;padding:7px 9px!important;text-align:left!important;vertical-align:top;font-size:15px!important;line-height:1.6;white-space:normal!important;word-break:normal;overflow-wrap:break-word;background:#fff!important}.ctrb thead th,.ctrb th[scope=row]{background:#eef2f6!important;font-weight:700}.ctrb th,.ctrb td{min-width:0!important}.ctrb th[scope=row]{width:28%;min-width:5em!important}.ctrb .ctrs{font-size:13px!important;margin:6px 0 0!important}</style>';
const esc = (s) => String(s).replace(/&(?!amp;|lt;|gt;|quot;|#)/g, '&amp;').replace(/</g, '&lt;').replace(/>/g, '&gt;').replace(/"/g, '&quot;');
const today = () => new Date(Date.now() + 9 * 36e5).toISOString().slice(0, 10);
function apply(html, s, log = () => {}) {
  let h = html; const nl = /\r\n/.test(h) ? '\r\n' : '\n';
  for (const [a, b] of s.edits || []) { if (h.includes(b) && !b.includes(a) && !h.includes(a)) continue; if (b.includes(a) && h.includes(b)) continue; const n = h.split(a).length - 1; if (n !== 1) { log('直す所が' + n + '個：' + a.slice(0, 50)); continue; } h = h.replace(a, () => b); }
  if (s.h1) h = h.replace(/(<h1\b[^>]*>)[\s\S]*?(<\/h1>)/, (m, a, b) => a + esc(s.h1) + b);
  for (const [k, keys] of [['title', ['og:title', 'twitter:title']], ['desc', ['description', 'og:description', 'twitter:description']]]) {
    if (!s[k]) continue; if (k === 'title') h = h.replace(/<title>[\s\S]*?<\/title>/, () => `<title>${esc(s.title)}</title>`);
    for (const key of keys) h = h.replace(new RegExp(`<meta\\b[^>]*(?:name|property)="${key}"[^>]*>`), (t) => t.replace(/content="[^"]*"/, () => `content="${esc(s[k])}"`));
  }
  if (s.sa) { // 「この面の答え」の箱（#short-answer）の問いと答えを書き直す。構造化データの同じ問いも
    const m = h.match(/<span class="q">([\s\S]*?)<\/span><br>([\s\S]*?)<\/p>/); if (!m) log('答えの箱が無い'); else {
      const old = m[1].replace(/<[^>]+>/g, '').trim(); h = h.replace(m[0], () => `<span class="q">${esc(s.sa[0])}</span><br>${esc(s.sa[1])}</p>`);
      h = h.replace(/(<script\b[^>]*application\/ld\+json[^>]*>)([\s\S]*?)(<\/script>)/g, (x, b, j, z) => { let o; try { o = JSON.parse(j); } catch { return x; } let ch = false; const walk = (v) => { if (!v || typeof v !== 'object') return; if (v['@type'] === 'Question' && v.name === old && v.acceptedAnswer) { if (v.name !== s.sa[0] || v.acceptedAnswer.text !== s.sa[1]) { v.name = s.sa[0]; v.acceptedAnswer.text = s.sa[1]; ch = true; } } Object.values(v).forEach(walk); }; walk(o); return ch ? b + JSON.stringify(o).replace(/</g, '\\u003c') + z : x; }); } }
  // 「この面の答え」の箱が無い土台（作り直し）では、最初の箱の頭に答えを入れる
  const noSa = s.sa && !/<span class="q">/.test(h), first = (s.blocks || [])[0];
  const bh = (b) => noSa && b === first ? b.html.replace(/^(<section class="ctrb">)/, (m) => m + '<p class="ctra"><b>答え：</b>' + esc(s.sa[1]) + '</p>') : b.html;
  let css = !/<!-- CTR:css -->/.test(h);
  for (const b of s.blocks || []) {
    const S = `<!-- CTR:${b.id}:start -->`, E = `<!-- CTR:${b.id}:end -->`, i = h.indexOf(S);
    if (i >= 0) { const j = h.indexOf(E, i); let k = j + E.length; if (h.startsWith(nl, k)) k += nl.length; h = h.slice(0, i) + h.slice(k); }
    if (b.until && today() > b.until) continue;
    let key = b.before || b.after, at = h.indexOf(key); if (at < 0) { const p0 = h.search(/<\/h1>/), m0 = p0 < 0 ? null : /(<section\b[^>]*>\s*)?<h2\b/.exec(h.slice(p0)); if (m0) { at = p0 + m0.index; log('目印が無いので最初の見出しの前へ：' + key.slice(0, 50)); h = h.slice(0, at) + S + bh(b) + E + nl + h.slice(at); continue; } log('目印が無い：' + key.slice(0, 60)); if (i >= 0) return html; continue; }
    if (h.indexOf(key, at + 1) >= 0 && !b.first) log('目印が2つ以上（最初を使う）：' + key.slice(0, 60));
    if (b.after) at += key.length;
    h = h.slice(0, at) + S + bh(b) + E + nl + h.slice(at);
  }
  h = h.replace(/<!-- CTR:css --><style>[\s\S]*?<\/style>/, () => '<!-- CTR:css -->' + CSS);
  if ((s.blocks || []).length && css && h.includes('<!-- CTR:')) h = h.replace(/<\/head>/, () => '<!-- CTR:css -->' + CSS + '</head>');
  if (s.faq) { // 面に見えている問いと答えだけを構造化データへ
    let done = false;
    h = h.replace(/(<script\b[^>]*application\/ld\+json[^>]*>)([\s\S]*?)(<\/script>)/g, (m, a, j, z) => { if (done) return m; let o; try { o = JSON.parse(j); } catch { return m; }
      const list = Array.isArray(o) ? o : o['@graph'] || [o], f = list.find((x) => x && x['@type'] === 'FAQPage'); if (!f) return m; done = true; let ch = false;
      for (const [q, t] of s.faq) { const e = (f.mainEntity || (f.mainEntity = [])).find((x) => x.name === q); if (e) { if (e.acceptedAnswer.text !== t) { e.acceptedAnswer.text = t; ch = true; } } else { f.mainEntity.unshift({ '@type': 'Question', name: q, acceptedAnswer: { '@type': 'Answer', text: t } }); ch = true; } }
      return ch ? a + JSON.stringify(o).replace(/</g, '\\u003c') + z : m; });
    if (!done) h = h.replace(/<\/head>/, () => '<script type="application/ld+json">' + JSON.stringify({ '@context': 'https://schema.org', '@type': 'FAQPage', mainEntity: s.faq.map(([q, t]) => ({ '@type': 'Question', name: q, acceptedAnswer: { '@type': 'Answer', text: t } })) }).replace(/</g, '\\u003c') + '</script></head>');
  }
  return h;
}
function applyDir(dir, spec) { let n = 0; for (const [f, s] of Object.entries(spec)) { if (f[0] === '_') continue; const p = path.join(dir, f); if (!fs.existsSync(p)) { console.log('ctr-blocks 面が無い', f); continue; } const o = fs.readFileSync(p, 'utf8'), x = apply(o, s, (m) => console.log('ctr-blocks', f, m)); if (x !== o) { fs.writeFileSync(p, x); n++; } } console.log('ctr-blocks：' + n + '面'); }
module.exports = { apply, applyDir };
if (require.main === module) applyDir(process.argv[2], JSON.parse(fs.readFileSync(process.argv[3], 'utf8')));
