// Hype-Check: Welche deutschen Wissens-Shorts gehen GERADE durch die Decke? (offizielle YouTube Data API, kostenlos)
//   node hype.js   → data/hype.md (lesen!), data/hype.json und out/hype/titelbilder.jpg (Titelbilder der Top 12 ansehen!)
// Anders als trends.js (meiste Aufrufe in 7 Tagen) misst hype.js die GESCHWINDIGKEIT: Aufrufe pro Stunde seit Upload,
// nur Shorts der letzten 72 Stunden. Analysiert werden nur öffentliche Metadaten und offizielle Vorschaubilder –
// Videos werden nicht heruntergeladen. Ziel: Format, Hook und Thema abschauen, nie Inhalte kopieren. Kostet ca. 800 Quota-Einheiten.
const fs = require('fs');
const path = require('path');
const { execFileSync } = require('child_process');
const API = 'https://www.googleapis.com/youtube/v3';
const env = k => (process.env[k] || '').trim();
const QUERIES = ['wissenschaft', 'fakten', 'tiere', 'weltall', 'physik experiment', 'wusstest du', 'natur', 'geschichte fakten'];
const STOP = new Set('der die das und ist ein eine in zu von mit den dem des im auf für nicht es sich wie was du ich er sie wir so an aus bei man auch noch nur hat sind wird kann dass als oder wenn shorts short fakten fakt wissen'.split(' '));

async function token() {
  const r = await (await fetch('https://oauth2.googleapis.com/token', { method: 'POST', headers: { 'Content-Type': 'application/x-www-form-urlencoded' },
    body: new URLSearchParams({ client_id: env('YT_CLIENT_ID'), client_secret: env('YT_CLIENT_SECRET'), refresh_token: env('YT_REFRESH_TOKEN'), grant_type: 'refresh_token' }) })).json();
  if (!r.access_token) throw new Error('YouTube-Zugang abgelehnt');
  return r.access_token;
}
const secs = d => { const m = /PT(?:(\d+)H)?(?:(\d+)M)?(?:(\d+)S)?/.exec(d) || []; return (+m[1] || 0) * 3600 + (+m[2] || 0) * 60 + (+m[3] || 0); };
const median = a => { const s = a.slice().sort((x, y) => x - y), m = Math.floor(s.length / 2); return s.length ? (s.length % 2 ? s[m] : (s[m - 1] + s[m]) / 2) : 0; };
const german = v => /^de/.test(v.snippet.defaultAudioLanguage || v.snippet.defaultLanguage || '') || /\b(der|die|das|und|ist|nicht|wie|warum|dieses|diese|wenn|wird)\b/i.test(v.snippet.title);
const muster = t => {
  const m = [];
  if (/\?/.test(t)) m.push('Frage');
  if (/^\s*(\d+|drei|fünf|zehn)\b/i.test(t)) m.push('Liste');
  if (/was wäre wenn|was passiert(,)? wenn/i.test(t)) m.push('Was-wäre-wenn');
  if (/größte|kleinste|schnellste|gefährlichste|älteste|tiefste|stärkste|teuerste|seltenste|giftigste|meist|einzige/i.test(t)) m.push('Superlativ');
  if (/warum|wieso|weshalb/i.test(t)) m.push('Warum');
  if (/wusstest du|niemand|keiner|unglaublich|krass|verrückt|schock/i.test(t)) m.push('Neugier-Wort');
  if (/\d/.test(t)) m.push('Zahl');
  if (/\p{Extended_Pictographic}/u.test(t)) m.push('Emoji');
  if (/[A-ZÄÖÜ]{4,}/.test(t)) m.push('GROSS');
  return m;
};

(async () => {
  const t = await token();
  const get = async p => { const r = await (await fetch(`${API}/${p}`, { headers: { Authorization: `Bearer ${t}` } })).json(); if (r.error) throw new Error(r.error.message); return r; };
  const since = new Date(Date.now() - 72 * 36e5).toISOString();
  const ids = new Set();
  for (const q of QUERIES) {
    try {
      const s = await get(`search?part=id&type=video&videoDuration=short&relevanceLanguage=de&regionCode=DE&order=viewCount&maxResults=50&publishedAfter=${since}&q=${encodeURIComponent(q)}`);
      for (const it of s.items) ids.add(it.id.videoId);
    } catch (e) { console.error(`Suche „${q}“: ${e.message}`); }
  }
  const vids = [], arr = [...ids];
  for (let i = 0; i < arr.length; i += 50) vids.push(...(await get(`videos?part=snippet,statistics,contentDetails&id=${arr.slice(i, i + 50).join(',')}`)).items);
  const now = Date.now();
  const rows = vids.filter(v => german(v) && secs(v.contentDetails.duration) <= 180).map(v => {
    const h = Math.max(1, (now - Date.parse(v.snippet.publishedAt)) / 36e5);
    const views = +v.statistics.viewCount || 0, likes = +v.statistics.likeCount || 0;
    return { id: v.id, title: v.snippet.title, channel: v.snippet.channelTitle, views, likes, h: +h.toFixed(1), proStunde: Math.round(views / h),
      likeQuote: views ? +(100 * likes / views).toFixed(1) : 0, s: secs(v.contentDetails.duration), muster: muster(v.snippet.title),
      thumb: (v.snippet.thumbnails.high || v.snippet.thumbnails.medium || v.snippet.thumbnails.default || {}).url };
  }).sort((a, b) => b.proStunde - a.proStunde);
  if (!rows.length) throw new Error('Keine Shorts gefunden');
  const top = rows.slice(0, 25), rest = rows.slice(25);

  // Was unterscheidet die Hype-Shorts vom Rest?
  const anteil = (list, m) => list.length ? Math.round(100 * list.filter(r => r.muster.includes(m)).length / list.length) : 0;
  const MUSTER = ['Frage', 'Warum', 'Liste', 'Was-wäre-wenn', 'Superlativ', 'Neugier-Wort', 'Zahl', 'Emoji', 'GROSS'];
  const musterVergleich = MUSTER.map(m => ({ muster: m, top: anteil(top, m), rest: anteil(rest, m) }));
  const woerter = {};
  for (const r of top) for (const w of new Set(r.title.toLowerCase().replace(/#\S+/g, '').match(/[a-zäöüß]{4,}/g) || [])) if (!STOP.has(w)) woerter[w] = (woerter[w] || 0) + 1;
  const topWoerter = Object.entries(woerter).filter(([, n]) => n >= 2).sort((a, b) => b[1] - a[1]).slice(0, 15);
  const laengen = { top: median(top.map(r => r.s)), rest: median(rest.map(r => r.s)) };
  const bins = [[0, 20], [21, 35], [36, 60], [61, 180]].map(([a, b]) => {
    const l = rows.filter(r => r.s >= a && r.s <= b);
    return { bereich: `${a}–${b} s`, anzahl: l.length, medianProStunde: Math.round(median(l.map(r => r.proStunde))) };
  });

  // Titelbilder der Top 12 als Bogen (offizielle Vorschaubilder der API) – zum Ansehen von Bildaufbau, Text im Bild, erstem Eindruck
  const dir = 'out/hype'; fs.mkdirSync(dir, { recursive: true });
  const files = [];
  for (const [i, r] of top.slice(0, 12).entries()) {
    try {
      const buf = Buffer.from(await (await fetch(r.thumb)).arrayBuffer());
      const f = path.join(dir, `t${i + 1}.jpg`); fs.writeFileSync(f, buf); files.push(f);
    } catch {}
  }
  if (files.length) {
    try {
      const inputs = files.flatMap(f => ['-i', f]);
      const scale = files.map((_, i) => `[${i}:v]scale=480:360:force_original_aspect_ratio=decrease,pad=480:360:(ow-iw)/2:(oh-ih)/2,drawtext=text='${i + 1}':x=10:y=10:fontsize=44:fontcolor=yellow:box=1:boxcolor=black@0.7[v${i}]`).join(';');
      const cols = 4, layout = files.map((_, i) => `${(i % cols) * 480}_${Math.floor(i / cols) * 360}`).join('|');
      execFileSync('ffmpeg', ['-y', '-loglevel', 'error', ...inputs, '-filter_complex', `${scale};${files.map((_, i) => `[v${i}]`).join('')}xstack=inputs=${files.length}:layout=${layout}:fill=black`, '-frames:v', '1', path.join(dir, 'titelbilder.jpg')]);
    } catch (e) { console.error('Bogen fehlgeschlagen:', e.message.split('\n')[0]); }
  }

  const datum = new Date().toISOString().slice(0, 10);
  fs.writeFileSync('data/hype.json', JSON.stringify({ datum, musterVergleich, topWoerter, laengen, bins, top }, null, 1));
  const L = [`# Hype-Check ${datum} (deutsche Wissens-Shorts der letzten 72 h, sortiert nach Aufrufen pro Stunde)`, '',
    `${rows.length} Shorts ausgewertet. Titelbilder der Top 12: \`out/hype/titelbilder.jpg\` (Nummer = Rang).`, '',
    '## Was die Top 25 anders machen als der Rest', '', '| Titel-Muster | Top 25 | Rest |', '|---|---|---|',
    ...musterVergleich.map(m => `| ${m.muster} | ${m.top} % | ${m.rest} % |`), '',
    `Länge (Median): Top 25 ${laengen.top} s, Rest ${laengen.rest} s.`, '',
    '| Länge | Shorts | Median Aufrufe/Stunde |', '|---|---|---|', ...bins.map(b => `| ${b.bereich} | ${b.anzahl} | ${b.medianProStunde} |`), '',
    `Häufige Wörter in Top-Titeln: ${topWoerter.map(([w, n]) => `${w} (${n})`).join(', ') || '–'}`, '',
    '## Top 25', '', '| # | Aufrufe/h | Aufrufe | Alter | Länge | Likes % | Titel | Kanal |', '|---|---|---|---|---|---|---|---|',
    ...top.map((r, i) => `| ${i + 1} | ${r.proStunde} | ${r.views} | ${Math.round(r.h)} h | ${r.s} s | ${r.likeQuote} | ${r.title.replace(/\|/g, '/')} | ${r.channel} |`), '',
    '**So nutzen:** Hook-Muster, Länge, Thema und Bildaufbau übernehmen, nie Inhalte, Texte oder Bilder kopieren. Fakten immer aus eigener seriöser Quelle.'];
  fs.writeFileSync('data/hype.md', L.join('\n') + '\n');
  console.log(L.slice(0, 30).join('\n'));
})().catch(e => { console.error('Hype-Check fehlgeschlagen:', e.message); process.exit(1); });
