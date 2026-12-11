// Vorbild-Radar: Welche deutschen Wissens-KANÄLE wachsen gerade am schnellsten – und wie sehen ihre besten Videos aus?
//   node vorbilder.js            → data/vorbilder.md (lesen!), data/vorbilder.json, out/vorbilder/*.jpg (Standbilder ansehen!)
// Wunsch des Nutzers (11.12.): „Recherche viel weiter öffnen“ – Anlass war „Ab ins Weltall“ (seit 10.11., 3.280 Abos),
// den hype.js/trends.js nie gefunden haben, weil der Kanal keine Beschreibung/Tags nutzt und unsere Suchwörter zu eng waren.
// Vorgehen: ~20 breite Suchen (30 Tage) → alle Kanäle der gefundenen Shorts → Kanal-Statistik (Alter, Abos, Aufrufe)
// → „Aufsteiger“ = junge Kanäle mit vielen Aufrufen pro Tag → deren beste Videos über die Upload-Playlist (billig)
// → je Video die drei offiziellen Standbilder bei 25/50/75 % (i.ytimg.com/vi/<id>/hq1-3.jpg) als Bogen.
// Nur offizielle YouTube Data API und offizielle Vorschaubilder; nichts wird heruntergeladen oder wiederverwendet –
// nur Format, Bildsprache, Hook und Länge abschauen. Kostet ca. 2.500 Quota-Einheiten – deshalb nur montags und donnerstags (YouTube-Limit 10.000/Tag).
const fs = require('fs');
const path = require('path');
const { execFileSync } = require('child_process');
const API = 'https://www.googleapis.com/youtube/v3';
const env = k => (process.env[k] || '').trim();
// Thema × Format: Einzelwörter („tiere“) liefern fast nur Unterhaltung/Memes; erst die Kombination findet Wissens-Kanäle
// (Test 11.12.: „was passiert wenn“ fand „Ab ins Weltall“ nicht, „weltall was passiert“ auf Platz 5).
const THEMEN = ['weltall', 'tiere', 'physik', 'erde', 'ozean', 'dinosaurier', 'mensch', 'geschichte'];
const FORMATE = ['was passiert wenn', 'warum', 'fakten'];
const QUERIES = THEMEN.flatMap(t => FORMATE.map(f => `${t} ${f}`));
// Kein Vorbild: Memes, Gaming, Comedy, Promi/Lifestyle, Nachrichten
const KEIN_VORBILD = /meme|gaming|gta|minecraft|fortnite|comedy|prank|pole|model|vlog|bodycam|blaulicht|nachrichten|tagesschau|zdf|ard|news|familie verschwieg/i;
const secs = d => { const m = /PT(?:(\d+)H)?(?:(\d+)M)?(?:(\d+)S)?/.exec(d) || []; return (+m[1] || 0) * 3600 + (+m[2] || 0) * 60 + (+m[3] || 0); };
const german = v => /^de/.test(v.snippet.defaultAudioLanguage || v.snippet.defaultLanguage || '') || /\b(der|die|das|und|ist|nicht|wie|warum|wenn|wird|passiert|wäre)\b/i.test(v.snippet.title);
const fmt = n => n >= 1e6 ? (n / 1e6).toFixed(1).replace('.', ',') + ' Mio.' : n >= 1e4 ? Math.round(n / 1e3) + 'k' : String(n);
const median = a => { const s = a.slice().sort((x, y) => x - y), m = Math.floor(s.length / 2); return s.length ? (s.length % 2 ? s[m] : (s[m - 1] + s[m]) / 2) : 0; };

async function token() {
  const r = await (await fetch('https://oauth2.googleapis.com/token', { method: 'POST', headers: { 'Content-Type': 'application/x-www-form-urlencoded' },
    body: new URLSearchParams({ client_id: env('YT_CLIENT_ID'), client_secret: env('YT_CLIENT_SECRET'), refresh_token: env('YT_REFRESH_TOKEN'), grant_type: 'refresh_token' }) })).json();
  if (!r.access_token) throw new Error('YouTube-Zugang abgelehnt');
  return r.access_token;
}

async function bild(url, file) {
  const r = await fetch(url); if (!r.ok) return false;
  fs.writeFileSync(file, Buffer.from(await r.arrayBuffer())); return true;
}

(async () => {
  const t = await token();
  const get = async p => { const r = await (await fetch(`${API}/${p}`, { headers: { Authorization: `Bearer ${t}` } })).json(); if (r.error) throw new Error(r.error.message); return r; };
  const since = new Date(Date.now() - 30 * 864e5).toISOString();
  const ids = new Set();
  for (const q of QUERIES) {
    try {
      const s = await get(`search?part=id&type=video&videoDuration=short&relevanceLanguage=de&regionCode=DE&order=viewCount&maxResults=50&publishedAfter=${since}&q=${encodeURIComponent(q)}`);
      for (const it of s.items) ids.add(it.id.videoId);
    } catch (e) { console.error(`Suche „${q}“: ${e.message}`); }
  }
  const arr = [...ids], vids = [];
  for (let i = 0; i < arr.length; i += 50) vids.push(...(await get(`videos?part=snippet,statistics,contentDetails&id=${arr.slice(i, i + 50).join(',')}`)).items);
  const treffer = vids.filter(v => german(v) && secs(v.contentDetails.duration) <= 180 && (+v.statistics.viewCount || 0) >= 3000);
  // Fest beobachtete Vorbilder (data/vorbilder-liste.json, z. B. vom Nutzer geschickt) – immer dabei, auch wenn die Suche sie nicht findet
  const FEST = fs.existsSync('data/vorbilder-liste.json') ? JSON.parse(fs.readFileSync('data/vorbilder-liste.json', 'utf8')) : [];
  const chIds = [...new Set([...FEST.map(f => f.id), ...treffer.map(v => v.snippet.channelId)])];
  const chans = [];
  for (let i = 0; i < chIds.length; i += 50) chans.push(...(await get(`channels?part=snippet,statistics,contentDetails&id=${chIds.slice(i, i + 50).join(',')}`)).items);

  const now = Date.now();
  const alt = fs.existsSync('data/vorbilder.json') ? JSON.parse(fs.readFileSync('data/vorbilder.json', 'utf8')) : { kanaele: [] };
  const vorher = Object.fromEntries((alt.kanaele || []).map(k => [k.id, k]));
  let kan = chans.map(c => {
    const tage = Math.max(1, (now - Date.parse(c.snippet.publishedAt)) / 864e5);
    const views = +c.statistics.viewCount || 0, subs = +c.statistics.subscriberCount || 0, n = +c.statistics.videoCount || 0;
    const v = vorher[c.id];
    return { fest: FEST.some(f => f.id === c.id), id: c.id, name: c.snippet.title, handle: c.snippet.customUrl || '', tage: Math.round(tage), subs, views, videos: n,
      proTag: Math.round(views / tage), proVideo: n ? Math.round(views / n) : 0, aboProTag: +(subs / tage).toFixed(1),
      aboZuwachs: v ? subs - v.subs : null, seit: v ? v.datum : null,
      uploads: c.contentDetails?.relatedPlaylists?.uploads, beschreibung: (c.snippet.description || '').replace(/\s+/g, ' ').slice(0, 140),
      treffer: treffer.filter(x => x.snippet.channelId === c.id).map(x => x.snippet.title).slice(0, 2) };
  }).filter(k => k.subs < 2e6 && !KEIN_VORBILD.test(`${k.name} ${k.handle} ${k.beschreibung} ${k.treffer.join(' ')}`));   // große Sender/Medienhäuser sind kein Vorbild für einen kleinen Kanal
  // Aufsteiger: höchstens 1 Jahr alt, sortiert nach Aufrufen pro Tag seit Gründung
  const auf = kan.filter(k => k.tage <= 365).sort((a, b) => b.proTag - a.proTag);
  const etabliert = kan.filter(k => k.tage > 365).sort((a, b) => b.proVideo - a.proVideo);

  // Beste Videos der Top-Aufsteiger über die Upload-Playlist (je 1–2 Einheiten statt 100 für eine Suche)
  const dir = path.join('out', 'vorbilder'); fs.mkdirSync(dir, { recursive: true });
  for (const f of fs.readdirSync(dir)) fs.unlinkSync(path.join(dir, f));
  const TOP = [...kan.filter(k => k.fest), ...auf.filter(k => !k.fest).slice(0, 8)];
  for (const k of TOP) {
    try {
      const pl = await get(`playlistItems?part=contentDetails&maxResults=50&playlistId=${k.uploads}`);
      const vid = pl.items.map(i => i.contentDetails.videoId);
      const vs = (await get(`videos?part=snippet,statistics,contentDetails&id=${vid.join(',')}`)).items;
      const best = vs.map(v => ({ id: v.id, title: v.snippet.title, views: +v.statistics.viewCount || 0, likes: +v.statistics.likeCount || 0,
        kommentare: +v.statistics.commentCount || 0, s: secs(v.contentDetails.duration), datum: v.snippet.publishedAt.slice(0, 10) }))
        .sort((a, b) => b.views - a.views);
      k.medianDauer = median(vs.map(v => secs(v.contentDetails.duration)));
      k.medianAufrufe = median(best.map(b => b.views));
      k.best = best.slice(0, 5);
      // Standbilder-Bogen: 3 beste Videos × (Vorschaubild + 25/50/75 %), jeweils der mittlere Hochkant-Ausschnitt
      const files = [];
      for (const b of best.slice(0, 3)) for (const n of ['hqdefault', 'hq1', 'hq2', 'hq3']) {
        const f = path.join(dir, `_${b.id}-${n}.jpg`);
        if (await bild(`https://i.ytimg.com/vi/${b.id}/${n}.jpg`, f)) files.push(f);
      }
      if (files.length) {
        const name = (k.handle || k.name).replace(/[^\wäöüß-]+/gi, '').slice(0, 40) || k.id;
        const cols = 4, rows = Math.ceil(files.length / cols);
        const inputs = files.flatMap(f => ['-i', f]);
        const scale = files.map((_, i) => `[${i}:v]scale=480:360,crop=210:360:135:0[v${i}]`).join(';');
        const layout = files.map((_, i) => `${(i % cols) * 210}_${Math.floor(i / cols) * 360}`).join('|');
        execFileSync('ffmpeg', ['-y', '-loglevel', 'error', ...inputs, '-filter_complex', `${scale};${files.map((_, i) => `[v${i}]`).join('')}xstack=inputs=${files.length}:layout=${layout}:fill=black`, '-frames:v', '1', path.join(dir, `${name}.jpg`)]);
        k.bogen = path.join(dir, `${name}.jpg`);
        void rows;
      }
      for (const f of files) fs.unlinkSync(f);
    } catch (e) { console.error(`${k.name}: ${e.message}`); }
  }

  const datum = new Date().toISOString().slice(0, 10);
  const L = [`# Vorbild-Radar ${datum} (deutsche Wissens-Kanäle, gefunden über ${QUERIES.length} Suchen der letzten 30 Tage)`, '',
    'Aufsteiger = Kanal höchstens 1 Jahr alt, sortiert nach Aufrufen pro Tag seit Gründung. Standbilder-Bögen in `out/vorbilder/` ANSEHEN',
    '(je Video: Vorschaubild + Bild bei 25/50/75 %) – Bildsprache, Untertitel-Stil, Schnitt-Tempo abschauen, nichts kopieren.', '',
    '## Aufsteiger (⭐ = fest beobachtetes Vorbild aus data/vorbilder-liste.json)', '', '| Kanal | Alter (Tage) | Abos | Abos/Tag | Zuwachs seit letztem Lauf | Aufrufe/Tag | Videos | Median-Länge | Median-Aufrufe |', '|---|---|---|---|---|---|---|---|---|'];
  for (const k of [...kan.filter(k => k.fest), ...auf.filter(k => !k.fest).slice(0, 20)]) L.push(`| ${k.fest ? '⭐ ' : ''}${k.name} ${k.handle} | ${k.tage} | ${fmt(k.subs)} | ${k.aboProTag} | ${k.aboZuwachs == null ? '–' : (k.aboZuwachs >= 0 ? '+' : '') + k.aboZuwachs + ' (seit ' + k.seit + ')'} | ${fmt(k.proTag)} | ${k.videos} | ${k.medianDauer ? k.medianDauer + ' s' : '–'} | ${k.medianAufrufe ? fmt(k.medianAufrufe) : '–'} |`);
  L.push('', '### Beste Videos der Top-Aufsteiger', '');
  for (const k of TOP.filter(k => k.best)) {
    L.push(`**${k.name}** (${k.handle}, ${k.tage} Tage, ${fmt(k.subs)} Abos) – „${k.beschreibung}“${k.bogen ? ` – Bogen: \`${k.bogen}\`` : ''}`);
    for (const b of k.best) L.push(`- ${fmt(b.views)} Aufrufe, ${b.s} s, ${b.views ? (100 * b.likes / b.views).toFixed(1) : 0} % Likes: ${b.title} (https://youtube.com/shorts/${b.id})`);
    L.push('');
  }
  L.push('## Etablierte kleine/mittlere Kanäle (älter als 1 Jahr, nach Aufrufen pro Video)', '');
  for (const k of etabliert.slice(0, 12)) L.push(`- ${k.name} ${k.handle}: ${fmt(k.subs)} Abos, ${fmt(k.proVideo)} Aufrufe/Video, ${k.videos} Videos – z. B. „${k.treffer[0] || ''}“`);
  fs.writeFileSync('data/vorbilder.md', L.join('\n') + '\n');
  fs.writeFileSync('data/vorbilder.json', JSON.stringify({ datum, kanaele: kan.map(({ best, uploads, ...k }) => ({ ...k, datum })) }, null, 1));
  console.log(`${treffer.length} Shorts, ${kan.length} Kanäle, ${auf.length} Aufsteiger → data/vorbilder.md, Bögen in ${dir}/`);
  for (const k of auf.slice(0, 10)) console.log(`  ${k.name}: ${k.tage} Tage, ${fmt(k.subs)} Abos, ${fmt(k.proTag)} Aufrufe/Tag`);
})().catch(e => { console.error(e.message); process.exit(1); });
