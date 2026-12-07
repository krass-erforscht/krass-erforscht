// Nischen-Radar: Wäre ein anderes Account-Konzept erfolgreicher? (offizielle YouTube Data API, kostenlos, ca. 1.300 Quota-Einheiten)
//   node nischen.js   → data/nischen.md (lesen!) und data/nischen.json (Verlauf, eine Messung pro Tag)
// Vergleicht deutschsprachige Shorts der letzten 7 Tage je Nische. Entscheidend ist nicht, was große Kanäle schaffen,
// sondern was KLEINE Kanäle (unter 20.000 Abos) holen – das ist realistisch für einen neuen/kleinen Account wie unseren.
// Nur Nischen, die wir mit unseren Grundregeln umsetzen könnten (echte Fakten, frei lizenzierte Bilder/Videos, KI-Stimme).
const fs = require('fs');
const API = 'https://www.googleapis.com/youtube/v3';
const env = k => (process.env[k] || '').trim();
const NISCHEN = {
  'wissenschaft (aktuell)': 'wissenschaft fakten',
  tiere: 'tiere fakten',
  weltall: 'weltall fakten',
  geschichte: 'geschichte fakten',
  psychologie: 'psychologie fakten',
  'rätsel/illusion': 'rätsel test',
  natur: 'natur fakten',
  technik: 'technik erfindung',
  'körper (ohne Gesundheitstipps)': 'menschlicher körper fakten',
  'rekorde/superlative': 'größte der welt',
};

async function token() {
  const r = await (await fetch('https://oauth2.googleapis.com/token', { method: 'POST', headers: { 'Content-Type': 'application/x-www-form-urlencoded' },
    body: new URLSearchParams({ client_id: env('YT_CLIENT_ID'), client_secret: env('YT_CLIENT_SECRET'), refresh_token: env('YT_REFRESH_TOKEN'), grant_type: 'refresh_token' }) })).json();
  if (!r.access_token) throw new Error('YouTube-Zugang abgelehnt');
  return r.access_token;
}
const secs = d => { const m = /PT(?:(\d+)H)?(?:(\d+)M)?(?:(\d+)S)?/.exec(d) || []; return (+m[1] || 0) * 3600 + (+m[2] || 0) * 60 + (+m[3] || 0); };
const median = a => { const s = a.slice().sort((x, y) => x - y), m = Math.floor(s.length / 2); return s.length ? (s.length % 2 ? s[m] : (s[m - 1] + s[m]) / 2) : 0; };
const german = v => /^de/.test(v.snippet.defaultAudioLanguage || v.snippet.defaultLanguage || '') || /\b(der|die|das|und|ist|nicht|wie|warum|dieses|diese|wenn|wird)\b/i.test(v.snippet.title);

(async () => {
  const t = await token();
  const get = async p => { const r = await (await fetch(`${API}/${p}`, { headers: { Authorization: `Bearer ${t}` } })).json(); if (r.error) throw new Error(r.error.message); return r; };
  const since = new Date(Date.now() - 7 * 864e5).toISOString();
  const res = [];
  const chanCache = {};
  for (const [name, q] of Object.entries(NISCHEN)) {
    try {
      const s = await get(`search?part=id&type=video&videoDuration=short&relevanceLanguage=de&regionCode=DE&order=viewCount&maxResults=50&publishedAfter=${since}&q=${encodeURIComponent(q)}`);
      const ids = s.items.map(i => i.id.videoId);
      if (!ids.length) continue;
      const vids = (await get(`videos?part=snippet,statistics,contentDetails&id=${ids.join(',')}`)).items.filter(v => german(v) && secs(v.contentDetails.duration) <= 180);
      const ch = [...new Set(vids.map(v => v.snippet.channelId))].filter(c => !(c in chanCache));
      for (let i = 0; i < ch.length; i += 50) for (const c of (await get(`channels?part=statistics&id=${ch.slice(i, i + 50).join(',')}`)).items) chanCache[c.id] = +c.statistics.subscriberCount || 0;
      const rows = vids.map(v => {
        const h = Math.max(1, (Date.now() - Date.parse(v.snippet.publishedAt)) / 36e5);
        return { title: v.snippet.title, channel: v.snippet.channelTitle, subs: chanCache[v.snippet.channelId] ?? null, views: +v.statistics.viewCount || 0, proStunde: (+v.statistics.viewCount || 0) / h, s: secs(v.contentDetails.duration) };
      });
      const klein = rows.filter(r => r.subs !== null && r.subs < 20000);
      res.push({ nische: name, suche: q, shorts: rows.length, medianAufrufe: Math.round(median(rows.map(r => r.views))),
        kleineKanaele: klein.length, kleinMedian: Math.round(median(klein.map(r => r.views))),
        kleinUeber10k: klein.filter(r => r.views >= 10000).length, kleinUeber100k: klein.filter(r => r.views >= 100000).length,
        laengeMedian: median(rows.map(r => r.s)),
        bestesKlein: klein.sort((a, b) => b.views - a.views).slice(0, 3).map(r => `${r.title.slice(0, 70)} (${r.channel}, ${r.subs} Abos, ${r.views} Aufrufe)`) });
    } catch (e) { console.error(`Nische ${name}: ${e.message}`); }
  }
  // Punktzahl: Chancen für einen kleinen Kanal = Median kleiner Kanäle × Anteil kleiner Kanäle, die ≥ 10.000 Aufrufe schaffen
  for (const r of res) r.chance = r.kleineKanaele < 10 ? 0 : Math.round(r.kleinMedian * (r.kleineKanaele ? (1 + 5 * r.kleinUeber10k / r.kleineKanaele) : 0));
  res.sort((a, b) => b.chance - a.chance);
  const datum = new Date().toISOString().slice(0, 10);
  const hist = fs.existsSync('data/nischen.json') ? JSON.parse(fs.readFileSync('data/nischen.json')) : [];
  const verlauf = hist.filter(h => h.datum !== datum).concat([{ datum, nischen: res }]).slice(-30);
  fs.writeFileSync('data/nischen.json', JSON.stringify(verlauf, null, 1));
  // Platz unserer Nischen über alle Messungen (Wissenschaft, Tiere, Weltall sind unser jetziges Konzept)
  const platz = {};
  for (const m of verlauf) m.nischen.forEach((n, i) => (platz[n.nische] ||= []).push(i + 1));
  const L = [`# Nischen-Radar ${datum} (deutsche Shorts der letzten 7 Tage)`, '',
    'Frage: In welcher Nische schaffen **kleine Kanäle (< 20.000 Abos)** gerade die meisten Aufrufe? „Chance“ = Median-Aufrufe kleiner Kanäle,',
    'gewichtet mit dem Anteil, der ≥ 10.000 Aufrufe erreicht. Nur Nischen, die mit unseren Grundregeln machbar sind.', '',
    '| # | Nische | Chance | Median klein | klein ≥10k | klein ≥100k | Median alle | Länge | Ø Platz bisher |', '|---|---|---|---|---|---|---|---|---|',
    ...res.map((r, i) => `| ${i + 1} | ${r.nische} | ${r.kleineKanaele < 10 ? 'zu wenig Daten' : r.chance} | ${r.kleinMedian} | ${r.kleinUeber10k}/${r.kleineKanaele} | ${r.kleinUeber100k} | ${r.medianAufrufe} | ${r.laengeMedian} s | ${(platz[r.nische].reduce((a, b) => a + b, 0) / platz[r.nische].length).toFixed(1)} (${platz[r.nische].length}×) |`), '',
    '## Beste Shorts kleiner Kanäle je Nische (Muster abschauen, nie kopieren)', '',
    ...res.flatMap(r => [`**${r.nische}**`, ...r.bestesKlein.map(b => `- ${b.replace(/\|/g, '/')}`), '']),
    '**Entscheidungsregel (data/strategie.md, „Account-Konzept“):** Liegt eine Nische, die wir NICHT bedienen, in 3 Wochen-Messungen hintereinander',
    'deutlich (≥ 2×) vor unseren Nischen, schlage ich dem Nutzer einen Schwenk vor – erst als Testreihe auf dem jetzigen Account, ein neuer Account nur mit seiner Zustimmung.'];
  fs.writeFileSync('data/nischen.md', L.join('\n') + '\n');
  console.log(L.slice(0, 18).join('\n'));
})().catch(e => { console.error('Nischen-Radar fehlgeschlagen:', e.message); process.exit(1); });
