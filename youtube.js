// Lädt ein Video auf den YouTube-Kanal @krass.erforscht hoch (offizielle YouTube Data API, kostenlos).
//   node youtube.js test                                  → prüft den Zugang und zeigt den Kanal
//   node youtube.js reels posts/<datei>.json              → Video-Reel des Posts als YouTube Short (Folien-Reel nur mit --mit-folien)
//   node youtube.js short posts/<datei>.json              → nur das Video-Reel
//   node youtube.js nachholen [anzahl]                    → ältere Reels nachträglich hochladen (höchstens ~6 Uploads pro Tag)
//   node youtube.js vorschau posts/<datei>.json           → Titel und Beschreibungen ansehen, ohne hochzuladen
//   node youtube.js beschreibung <video-id> posts/<datei>.json → Beschreibung eines hochgeladenen Shorts aktualisieren
//   node youtube.js statistik                             → Aufrufe/Likes aller Videos holen, beste Uhrzeit anzeigen
// Shorts werden zur gelernten besten Uhrzeit veröffentlicht (publishAt): erst testen, dann die Zeit mit den meisten Aufrufen.
//   node youtube.js doku out/doku-<id>/meta.json        → fertige Kurz-Doku (doku.js) als normales Video
// Braucht YT_CLIENT_ID, YT_CLIENT_SECRET, YT_REFRESH_TOKEN. Jeder Upload wird in data/youtube.json vermerkt.
// Hinweis: Google stellt Uploads nicht überprüfter Apps meist auf „privat“; der Nutzer schaltet sie in YouTube Studio frei.
const fs = require('fs');

const API = 'https://www.googleapis.com/youtube/v3';
const LOG = 'data/youtube.json';
const env = k => (process.env[k] || '').trim();

async function accessToken() {
  const res = await fetch('https://oauth2.googleapis.com/token', {
    method: 'POST', headers: { 'Content-Type': 'application/x-www-form-urlencoded' },
    body: new URLSearchParams({ client_id: env('YT_CLIENT_ID'), client_secret: env('YT_CLIENT_SECRET'),
      refresh_token: env('YT_REFRESH_TOKEN'), grant_type: 'refresh_token' }),
  });
  const t = await res.json();
  if (!t.access_token) throw new Error(`YouTube-Zugang abgelehnt: ${t.error} ${t.error_description || ''}`);
  return t.access_token;
}

// Resumable Upload: erst Metadaten schicken, dann die Datei an die zurückgegebene Adresse
async function upload(token, file, meta) {
  const size = fs.statSync(file).size;
  const init = await fetch(`https://www.googleapis.com/upload/youtube/v3/videos?uploadType=resumable&part=snippet,status`, {
    method: 'POST',
    headers: { Authorization: `Bearer ${token}`, 'Content-Type': 'application/json; charset=UTF-8',
      'X-Upload-Content-Type': 'video/mp4', 'X-Upload-Content-Length': String(size) },
    body: JSON.stringify(meta),
  });
  if (!init.ok) {
    const body = await init.text();
    // Kanal-Limit (neue Kanäle dürfen nur begrenzt viele Videos pro Tag hochladen): kein Fehler im Ablauf, einfach morgen weiter
    if (/uploadLimitExceeded/.test(body)) { const e = new Error('YouTube-Upload-Limit des Kanals für heute erreicht – morgen erneut versuchen'); e.limit = true; throw e; }
    throw new Error(`Upload-Start fehlgeschlagen: ${init.status} ${body}`);
  }
  const res = await fetch(init.headers.get('location'), {
    method: 'PUT', headers: { 'Content-Type': 'video/mp4', 'Content-Length': String(size) }, body: fs.readFileSync(file),
  });
  const v = await res.json();
  if (!v.id) throw new Error(`Upload fehlgeschlagen: ${res.status} ${JSON.stringify(v.error || v)}`);
  return v;
}

async function thumbnail(token, videoId, file) {
  const res = await fetch(`https://www.googleapis.com/upload/youtube/v3/thumbnails/set?videoId=${videoId}`, {
    method: 'POST', headers: { Authorization: `Bearer ${token}`, 'Content-Type': 'image/jpeg' }, body: fs.readFileSync(file),
  });
  if (!res.ok) console.error(`Vorschaubild nicht gesetzt: ${res.status} ${(await res.text()).slice(0, 200)}`);
}

// YouTube erlaubt höchstens 100 Zeichen Titel, 5000 Zeichen Beschreibung und keine spitzen Klammern
const clean = (s, max) => s.replace(/[<>]/g, '').slice(0, max);
const tagsFrom = text => [...new Set((text.match(/#[\p{L}\d_]+/gu) || []).map(t => t.slice(1)))].slice(0, 10);

function meta({ title, description, tags, publishAt }) {
  return {
    snippet: { title: clean(title, 100), description: clean(description, 5000), tags, categoryId: '28', // Wissenschaft & Technik
      defaultLanguage: 'de', defaultAudioLanguage: 'de' },
    // Mit publishAt lädt YouTube das Video privat hoch und schaltet es zur gewählten Uhrzeit selbst frei
    status: publishAt ? { privacyStatus: 'private', publishAt, selfDeclaredMadeForKids: false, containsSyntheticMedia: true }
      : { privacyStatus: 'public', selfDeclaredMadeForKids: false, containsSyntheticMedia: true },
  };
}

function log(entry) {
  const all = fs.existsSync(LOG) ? JSON.parse(fs.readFileSync(LOG)) : [];
  all.push({ ...entry, uploadedAt: new Date().toISOString() });
  fs.writeFileSync(LOG, JSON.stringify(all, null, 2));
}

const ABO = '🔔 Jeden Tag eine echte, kuriose Entdeckung aus der Wissenschaft – abonnier @krass.erforscht!';

// Playlists (seit 16.12., Plan „Abo lohnt sich“): jede Serie/Nische bekommt eine öffentliche Playlist, neue Shorts landen automatisch darin.
// Zustand in data/youtube-playlists.json (Playlist-ID + schon eingetragene Videos). Kostet 50 Kontingent-Einheiten je Eintrag.
const PL_LOG = 'data/youtube-playlists.json';
const PLAYLISTS = [
  { key: 'rekorde', title: 'Krasse Rekorde 🏆', text: 'Die Serie „Krasse Rekorde“ der Reihe nach: das Größte, Schnellste und Extremste aus Natur und Weltall – echte Fakten aus seriösen Quellen.', match: p => p.serie?.name === 'Krasse Rekorde' },
  { key: 'tiere', title: 'Krasse Tierfakten 🐾', text: 'Echte, kuriose Fakten über Tiere – mit Quellen aus der Forschung. Jeden Tag neu.', match: p => p.topic === 'tiere' },
  { key: 'weltall', title: 'Krasse Weltall-Fakten 🌌', text: 'Planeten, Sterne und Rekorde aus dem All – Fakten von NASA und ESA.', match: p => p.topic === 'weltraum' },
];
async function playlistsSync(token, done) {
  const st = fs.existsSync(PL_LOG) ? JSON.parse(fs.readFileSync(PL_LOG)) : {};
  const H = { Authorization: `Bearer ${token}`, 'Content-Type': 'application/json' };
  const shorts = done.filter(d => d.type === 'short' && !d.deleted && d.videoId);
  for (const pl of PLAYLISTS) {
    const items = shorts.map(d => { try { return { d, p: JSON.parse(fs.readFileSync(`posts/${d.id}.json`, 'utf8')) }; } catch { return null; } })
      .filter(x => x && pl.match(x.p))
      .sort((a, b) => pl.key === 'rekorde' ? a.p.serie.teil - b.p.serie.teil : String(a.d.publishedAt).localeCompare(String(b.d.publishedAt)));
    if (!items.length) continue;
    if (!st[pl.key]) {
      const r = await fetch(`${API}/playlists?part=snippet,status`, { method: 'POST', headers: H,
        body: JSON.stringify({ snippet: { title: pl.title, description: pl.text + '\n\n' + ABO, defaultLanguage: 'de' }, status: { privacyStatus: 'public' } }) });
      const j = await r.json();
      if (!r.ok) { console.error('Playlist anlegen fehlgeschlagen', r.status, JSON.stringify(j).slice(0, 200)); return; }
      st[pl.key] = { id: j.id, title: pl.title, videos: [] };
      console.log(`Playlist angelegt: ${pl.title} https://www.youtube.com/playlist?list=${j.id}`);
    }
    const e = st[pl.key];
    for (const { d } of items) {
      if (e.videos.includes(d.videoId)) continue;
      const r = await fetch(`${API}/playlistItems?part=snippet`, { method: 'POST', headers: H,
        body: JSON.stringify({ snippet: { playlistId: e.id, resourceId: { kind: 'youtube#video', videoId: d.videoId } } }) });
      if (r.status === 409) { e.videos.push(d.videoId); continue; } // schon in der Playlist
      if (!r.ok) { console.error(`  ${d.id}: Eintrag fehlgeschlagen ${r.status} ${(await r.text()).slice(0, 150)}`); continue; }
      e.videos.push(d.videoId); console.log(`  ${pl.title} + ${d.id}`);
    }
    fs.writeFileSync(PL_LOG, JSON.stringify(st, null, 2));
  }
}
const PER_DAY = 6; // YouTube erlaubt pro Tag ca. 6 Uploads (10.000 Quota-Einheiten, 1.600 pro Upload)

// Hashtags: die des Instagram-Posts, dazu #Shorts und #wissenschaft, höchstens 6 (YouTube zeigt die ersten 3 über dem Titel)
function hashtags(post, extra = []) {
  const own = (post.caption.match(/#[\p{L}\d_]+/gu) || []);
  return [...new Set([...extra, ...own, '#wissenschaft'].map(t => t.toLowerCase() === '#shorts' ? '#Shorts' : t))].slice(0, 6).join(' ');
}

// Beschreibung für Shorts: Text des Posts ohne Hashtag-Zeile, Video-/Musiknachweis, Abo-Hinweis, Hashtags am Ende
function shortDescription(post, { musicFile, withVideo }) {
  const music = fs.existsSync(musicFile) ? JSON.parse(fs.readFileSync(musicFile)).credit : '';
  const body = post.caption.replace(/\n#[^\n]*$/s, '').replace(/\n*💬[^\n]*QUELLE[^\n]*/g, '').trim();   // Auf YouTube gibt es keine DMs
  const video = withVideo && post.video && !(post.caption || '').includes(post.video.credit) ? `${post.video.symbolisch ? 'Symbolvideo' : 'Video'}: ${post.video.credit} (${post.video.license})` : '';
  // Serie (Test „serie“ ab 08.12.): Hinweis auf den nächsten Teil – ein Grund zum Abonnieren
  const serie = post.serie ? `📺 ${post.serie.name} – Teil ${post.serie.teil}. Teil ${post.serie.teil + 1} kommt als Nächstes: abonnier, damit du ihn nicht verpasst!` : '';
  return [serie, body, [video, music].filter(Boolean).join('\n'), ABO, hashtags(post, ['#Shorts'])].filter(Boolean).join('\n\n');
}


// ---- Beste YouTube-Uhrzeit: lernt aus den Aufrufen der eigenen Videos (gleiche Regel wie choose.js für Instagram) ----
const { dayRandom, MIN_DATA, EXPLORE } = require('./choose');
const YT_SLOTS = { morgens: 7, mittags: 12, nachmittags: 16, abends: 19, spaet: 21 };
const berlinHour = d => +new Intl.DateTimeFormat('en-GB', { timeZone: 'Europe/Berlin', hour: '2-digit', hourCycle: 'h23' }).format(new Date(d));
const slotOfHour = h => Object.entries(YT_SLOTS).reduce((best, [k, v]) => Math.abs(v - h) < Math.abs(YT_SLOTS[best] - h) ? k : best, 'morgens');
function ytSlot(done, day = '') {
  // Nur Shorts zählen, die mindestens 2 Tage online sind (vorher sind die Aufrufzahlen noch nicht aussagekräftig)
  const data = done.filter(d => !d.deleted && d.type !== 'doku' && d.stats && d.privacy === 'public' && d.publishedAt && Date.now() - new Date(d.publishedAt) > 2 * 864e5);
  const med = a => { const s = a.slice().sort((x, y) => x - y), m = Math.floor(s.length / 2); return s.length ? (s.length % 2 ? s[m] : (s[m - 1] + s[m]) / 2) : 0; };
  // Aufrufe im Verhältnis zum Median der eigenen Art (Video-Short oder Folien-Reel), damit die Art die Uhrzeit nicht verfälscht
  const typeMed = t => Math.max(med(data.filter(d => d.type === t).map(d => d.stats.views)), 1);
  const rows = Object.keys(YT_SLOTS).map(o => { const v = data.filter(d => slotOfHour(berlinHour(d.publishedAt)) === o).map(d => d.stats.views / typeMed(d.type));
    return { option: o, posts: v.length, aufrufe: Math.round(med(v) * 100) / 100 }; });
  const fresh = rows.filter(r => r.posts < MIN_DATA).sort((a, b) => a.posts - b.posts);
  const ranked = rows.slice().sort((a, b) => b.aufrufe - a.aufrufe);
  if (fresh.length) { const f = fresh.filter(r => r.posts === fresh[0].posts); return { pick: f[Math.floor(dayRandom('yt' + day) * f.length)].option, why: 'noch kaum getestet', rows: ranked }; }
  if (dayRandom('yt' + day) >= EXPLORE) return { pick: ranked[0].option, why: 'meiste Aufrufe', rows: ranked };
  const o = ranked.slice(1); return { pick: o[Math.floor(dayRandom('ytx' + day) * o.length)].option, why: 'zum Weiterlernen', rows: ranked };
}
// Nächster Zeitpunkt der gewählten Uhrzeit (Berlin); n-tes Video des Tages jeweils 40 Minuten später, damit nicht alles auf einmal kommt
function publishTime(slot, n) {
  const now = Date.now();
  for (let add = 0; add < 3; add++) {
    const day = new Date(now + add * 864e5).toLocaleDateString('en-CA', { timeZone: 'Europe/Berlin' });
    // Berlin-Zeit in UTC umrechnen (Winter +1, Sommer +2): die Variante nehmen, die in Berlin wirklich die gewünschte Stunde ergibt
    for (const off of [1, 2]) {
      const base = new Date(`${day}T${String(YT_SLOTS[slot]).padStart(2, '0')}:00:00Z`).getTime() - off * 36e5;
      if (berlinHour(base) === YT_SLOTS[slot] && base > now + 20 * 6e4) return new Date(base + n * 40 * 6e4).toISOString();
    }
  }
  return null;
}
// Nicht zu viele Shorts auf einmal: höchstens 2 pro Tag und mindestens 6 Stunden Abstand (viele direkt hintereinander liefen
// am 9./10.11. kaum, die einzeln veröffentlichten dagegen sehr gut). Freie Plätze werden bis zu 4 Tage im Voraus belegt.
// 24.11.: Reichweite hat Vorrang (Nutzer) → Test mit bis zu 3 Shorts/Tag, 4 h Abstand; Statistik entscheidet, ob es dabei bleibt
const MAX_SHORTS_PER_DAY = 3, MIN_GAP_H = 4, DAYS_AHEAD = 4;
const berlinDay = t => new Date(t).toLocaleDateString('en-CA', { timeZone: 'Europe/Berlin' });
function atBerlin(day, hour) {
  for (const off of [1, 2]) { const t = new Date(`${day}T${String(hour).padStart(2, '0')}:00:00Z`).getTime() - off * 36e5; if (berlinHour(t) === hour) return t; }
}
// maxPerDay: neue Posts dürfen den 2. Platz eines Tages nehmen, Nachgeholtes nur einen, damit Platz für Neues bleibt
// Serien-Sperre (seit 12.12.: Teil 7 landete sonst vor Teil 6): Teil N frühestens am Berliner Tag NACH Teil N-1
function serienStart(post, done) {
  if (!post?.serie) return null;
  const vor = done.find(d => !d.deleted && d.type === 'short' && d.publishedAt && (() => {
    try { const p = JSON.parse(fs.readFileSync(`posts/${d.id}.json`, 'utf8')); return p.serie?.name === post.serie.name && p.serie.teil === post.serie.teil - 1; } catch { return false; }
  })());
  return vor ? berlinDay(new Date(vor.publishedAt).getTime() + 864e5) : null;
}

function nextFreeTime(done, maxPerDay = MAX_SHORTS_PER_DAY, abTag = null) {
  const times = done.filter(d => !d.deleted && d.type !== 'doku' && d.publishedAt).map(d => new Date(d.publishedAt).getTime());
  for (let add = 0; add <= DAYS_AHEAD + 2; add++) {
    const day = berlinDay(Date.now() + add * 864e5);
    if (abTag && day < abTag) continue;
    const sameDay = times.filter(t => berlinDay(t) === day);
    if (sameDay.length >= maxPerDay) continue;
    // Die Uhrzeit wird pro Tag gewählt, damit beim Lernen verschiedene Zeiten drankommen
    const plan = ytSlot(done, day);
    const order = [plan.pick, ...plan.rows.map(r => r.option).filter(o => o !== plan.pick)];
    for (const slot of order) {
      const t = atBerlin(day, YT_SLOTS[slot]);
      if (t < Date.now() + 20 * 6e4) continue;
      if (times.some(x => Math.abs(x - t) < MIN_GAP_H * 36e5)) continue;
      return { publishAt: new Date(t).toISOString(), slot, why: slot === plan.pick ? plan.why : 'zweiter Platz am Tag' };
    }
  }
  return null; // alle Plätze der nächsten Tage belegt
}

const plain = s => s.replace(/\*\*/g, '');
// Was zu einem Post hochgeladen werden kann: das Video-Reel (echtes Video) und das Folien-Reel
function uploadsFor(post) {
  const out = [];
  const shortFile = fs.existsSync(`out/${post.id}/video-short.mp4`) ? `out/${post.id}/video-short.mp4` : `out/${post.id}/video-reel.mp4`;
  if (fs.existsSync(shortFile)) out.push({ type: 'short', file: shortFile,
    title: plain(post.video?.headline || post.slides[0].title) + (post.serie ? ` | ${post.serie.name} Teil ${post.serie.teil}` : ''), description: shortDescription(post, { musicFile: `out/${post.id}/video-music.json`, withVideo: true }) });
  if (fs.existsSync(`out/${post.id}/reel.mp4`)) out.push({ type: 'reel', file: `out/${post.id}/reel.mp4`,
    title: plain(post.slides[0].title), description: shortDescription(post, { musicFile: `out/${post.id}/music.json`, withVideo: false }) });
  // Gleiche Titel vermeiden, wenn beide Reels dieselbe Überschrift hätten
  if (out.length === 2 && out[0].title === out[1].title) out[1].title += ' (in Bildern)';
  return out;
}

async function uploadPost(token, post, types, done, maxPerDay) {
  for (const u of uploadsFor(post).filter(u => types.includes(u.type))) {
    if (done.some(d => d.id === post.id && d.type === u.type && !d.deleted)) { console.log(`${post.id} (${u.type}): schon hochgeladen`); continue; }
    const when = nextFreeTime(done, maxPerDay, serienStart(post, done));
    // Ältere Video-Reels haben Text im unteren Drittel, wo YouTube Titel und Buttons darüberlegt → vorher im neuen Layout bauen
    if (u.type === 'short' && when && post.art !== 'mitmachen') {   // Mitmach-Videos (nachbild.py) sind schon fertig gebaut
      const lay = `out/${post.id}/video-layout.json`;
      if (!fs.existsSync(lay) || JSON.parse(fs.readFileSync(lay)).version < 3) {
        require('child_process').execFileSync('node', ['video-reel.js', `posts/${post.id}.json`], { stdio: ['ignore', 'ignore', 'inherit'] });
        Object.assign(u, uploadsFor(post).find(x => x.type === 'short')); // Beschreibung mit neuem Musiknachweis
      }
    }
    if (u.type === 'short' && when) {   // Pflicht-Hörprüfung (Knackser, fremde Töne, fehlende Wörter, Ende)
      try { require('./stimmpruefung').pruefeStimme(post, u.file); }
      catch (e) { console.log(`${post.id} (${u.type}): ${e.message}`); continue; }
    }
    if (!when) { console.log(`${post.id} (${u.type}): alle Plätze der nächsten ${DAYS_AHEAD} Tage belegt – später`); return false; }
    const tags = [...new Set([...tagsFrom(post.caption), 'Wissenschaft', 'Shorts'])];
    const v = await upload(token, u.file, meta({ title: u.title, description: u.description, tags, publishAt: when.publishAt }));
    const entry = { id: post.id, type: u.type, videoId: v.id, privacy: v.status?.privacyStatus, publishAt: when.publishAt, publishedAt: when.publishAt, ytSlot: when.slot };
    log(entry); done.push(entry);
    console.log(`${post.id} (${u.type}) hochgeladen: https://youtube.com/shorts/${v.id} – erscheint ${new Date(when.publishAt).toLocaleString('de-DE', { timeZone: 'Europe/Berlin' })} (${when.slot}, ${when.why})`);
  }
  return true;
}

// Das YouTube-Tageslimit wird um Mitternacht pazifischer Zeit zurückgesetzt
const ptDay = t => new Date(t).toLocaleDateString('en-CA', { timeZone: 'America/Los_Angeles' });

(async () => {
  const [mode, file, arg] = process.argv.slice(2);
  const token = await accessToken();
  if (mode === 'test') {
    const c = await (await fetch(`${API}/channels?part=snippet&mine=true`, { headers: { Authorization: `Bearer ${token}` } })).json();
    for (const ch of c.items || []) console.log(`Kanal: ${ch.snippet.title} ${ch.snippet.customUrl}`);
    return;
  }
  const done = fs.existsSync(LOG) ? JSON.parse(fs.readFileSync(LOG)) : [];
  if (mode === 'short' || mode === 'reels') {
    // Folien-Reels laufen auf YouTube kaum (1–22 Aufrufe gegenüber 755–1.085 bei echten Videos) – nur noch mit --mit-folien
    const post = JSON.parse(fs.readFileSync(file));
    await uploadPost(token, post, process.argv.includes('--mit-folien') ? ['short', 'reel'] : ['short'], done);
    await playlistsSync(token, JSON.parse(fs.readFileSync(LOG)));
  } else if (mode === 'nachholen') {
    // Ältere Video-Shorts nachträglich einplanen (auch von YouTube gelöschte), so dass höchstens 2 pro Tag erscheinen
    const left = Math.min(+(file || PER_DAY), PER_DAY - done.filter(d => d.uploadedAt && ptDay(d.uploadedAt) === ptDay(Date.now())).length);
    const posts = JSON.parse(fs.readFileSync('data/posted.json')).map(p => p.id).filter(id => fs.existsSync(`posts/${id}.json`));
    // Neueste zuerst: aktuelle Themen sind interessanter
    const todo = posts.reverse().flatMap(id => { const post = JSON.parse(fs.readFileSync(`posts/${id}.json`));
      return uploadsFor(post).filter(u => u.type === 'short' && !done.some(d => d.id === id && d.type === 'short' && !d.deleted)).map(u => ({ post, type: u.type })); });
    console.log(`Noch offen: ${todo.length} Video-Shorts, heute höchstens ${Math.max(left, 0)} Uploads`);
    for (const t of todo.slice(0, Math.max(left, 0))) if (!await uploadPost(token, t.post, [t.type], done, 1)) break;
  } else if (mode === 'doku') {
    const d = JSON.parse(fs.readFileSync(file));
    if (done.some(x => x.id === d.id && x.type === 'doku' && !x.deleted)) return console.log('Doku schon hochgeladen.');
    // Optional: node youtube.js doku <meta.json> <ISO-Zeitpunkt> → erscheint erst dann
    const publishAt = arg ? new Date(arg).toISOString() : undefined;
    const v = await upload(token, d.output, meta({ title: d.title, description: d.description, tags: d.tags || [], publishAt }));
    if (d.thumbnail && fs.existsSync(d.thumbnail)) await thumbnail(token, v.id, d.thumbnail);
    log({ id: d.id, type: 'doku', videoId: v.id, privacy: v.status?.privacyStatus, publishAt, publishedAt: publishAt || new Date().toISOString() });
    console.log(`Doku hochgeladen: https://youtu.be/${v.id} (${publishAt ? 'erscheint ' + new Date(publishAt).toLocaleString('de-DE', { timeZone: 'Europe/Berlin' }) : 'Status: ' + v.status?.privacyStatus})`);
  } else if (mode === 'ersetzen') {
    // Noch NICHT veröffentlichten, geplanten Short durch die neu gebaute Fassung ersetzen (gleicher Termin): node youtube.js ersetzen posts/<datei>.json
    // Nur für eigene, private, geplante Videos, deren Termin in der Zukunft liegt – veröffentlichte Videos werden nie gelöscht.
    const post = JSON.parse(fs.readFileSync(file, 'utf8'));
    const d = done.find(x => x.id === post.id && x.type === 'short' && !x.deleted);
    // --oeffentlich: auch einen schon veröffentlichten Short ersetzen (nur mit ausdrücklicher Zustimmung des Nutzers, Aufrufe gehen verloren –
    // z. B. 16.12. Sonnenrekord/Planetentag mit übersteuerter Stimme). Die neue Fassung bekommt den nächsten freien Termin.
    const OEFF = process.argv.includes('--oeffentlich');
    if (OEFF && d) { const w = nextFreeTime(done.filter(x => x !== d), MAX_SHORTS_PER_DAY, null); if (!w) { console.error('Kein freier Platz'); process.exit(1); } d.publishAt = w.publishAt; d.ytSlot = w.slot; d.privacy = 'private'; d.stats = undefined; }
    else if (!d || d.privacy !== 'private' || !d.publishAt || Date.parse(d.publishAt) < Date.now() + 15 * 6e4) { console.error('Kein geplanter, noch nicht veröffentlichter Short zu ' + post.id); process.exit(1); }
    const u = uploadsFor(post).find(x => x.type === 'short');
    require('./stimmpruefung').pruefeStimme(post, u.file);
    const del = await fetch(`${API}/videos?id=${d.videoId}`, { method: 'DELETE', headers: { Authorization: `Bearer ${token}` } });
    if (!del.ok) { console.error('Löschen fehlgeschlagen', del.status, (await del.text()).slice(0, 200)); process.exit(1); }
    const tags = [...new Set([...tagsFrom(post.caption), 'Wissenschaft', 'Shorts'])];
    const v = await upload(token, u.file, meta({ title: u.title, description: u.description, tags, publishAt: d.publishAt }));
    console.log(`${post.id}: alte Fassung ${d.videoId} gelöscht, neue https://youtube.com/shorts/${v.id} – erscheint ${new Date(d.publishAt).toLocaleString('de-DE', { timeZone: 'Europe/Berlin' })}`);
    Object.assign(d, { videoId: v.id, privacy: v.status?.privacyStatus, publishedAt: d.publishAt, ersetzt: new Date().toISOString() });
    fs.writeFileSync(LOG, JSON.stringify(done, null, 2));
  } else if (mode === 'verschieben') {
    // Geplanten Short auf den nächsten freien Platz legen (z. B. wenn er zu dicht an einem anderen liegt): node youtube.js verschieben <post-id>
    const d = done.find(x => x.id === file && x.type === 'short' && x.privacy === 'private' && x.publishAt);
    if (!d) { console.error('Kein geplanter Short zu ' + file); process.exit(1); }
    let p = null; try { p = JSON.parse(fs.readFileSync(`posts/${d.id}.json`, 'utf8')); } catch {}
    const when = nextFreeTime(done.filter(x => x !== d), MAX_SHORTS_PER_DAY, serienStart(p, done.filter(x => x !== d)));
    if (!when) { console.error('Kein freier Platz'); process.exit(1); }
    const r = await fetch(`${API}/videos?part=status`, { method: 'PUT', headers: { Authorization: `Bearer ${token}`, 'Content-Type': 'application/json' },
      body: JSON.stringify({ id: d.videoId, status: { privacyStatus: 'private', publishAt: when.publishAt, selfDeclaredMadeForKids: false, containsSyntheticMedia: true } }) });
    if (!r.ok) { console.error('Fehler', r.status, (await r.text()).slice(0, 300)); process.exit(1); }
    Object.assign(d, { publishAt: when.publishAt, publishedAt: when.publishAt, ytSlot: when.slot });
    fs.writeFileSync(LOG, JSON.stringify(done, null, 2));
    console.log(`${d.id} verschoben: erscheint ${new Date(when.publishAt).toLocaleString('de-DE', { timeZone: 'Europe/Berlin' })} (${when.slot})`);
  } else if (mode === 'statistik') {
    // Aufrufe, Likes und Kommentare aller eigenen Videos holen und in data/youtube.json speichern
    for (let i = 0; i < done.length; i += 50) {
      const ids = done.slice(i, i + 50).map(d => d.videoId).join(',');
      const r = await (await fetch(`${API}/videos?part=statistics,status,snippet&id=${ids}`, { headers: { Authorization: `Bearer ${token}` } })).json();
      const found = new Set((r.items || []).map(it => it.id));
      for (const d of done.slice(i, i + 50)) if (!found.has(d.videoId)) d.deleted = true;
      for (const it of r.items || []) {
        const d = done.find(x => x.videoId === it.id);
        d.stats = { views: +it.statistics.viewCount || 0, likes: +it.statistics.likeCount || 0, comments: +it.statistics.commentCount || 0 };
        d.privacy = it.status.privacyStatus;
        // Geplante Shorts: zählt die Freischalt-Zeit, nicht die Upload-Zeit (sonst landen zwei Shorts zu dicht beieinander, Fehler 01.12.)
        d.publishedAt = it.status.publishAt || d.publishAt || it.snippet.publishedAt; d.statsAt = new Date().toISOString();
      }
    }
    fs.writeFileSync(LOG, JSON.stringify(done, null, 2));
    const s = ytSlot(done);
    console.log(`${done.length} Videos, ${done.reduce((a, d) => a + (d.stats?.views || 0), 0)} Aufrufe gesamt. Nächste Uhrzeit: ${s.pick} (${s.why}) – ` +
      s.rows.map(r => `${r.option} ${r.aufrufe}× aus ${r.posts}`).join(', '));
  } else if (mode === 'beschreibung') {
    // Titel/Beschreibung/Tags eines schon hochgeladenen Shorts auf den aktuellen Stand bringen (braucht youtube.force-ssl)
    const post = JSON.parse(fs.readFileSync(arg)), u = uploadsFor(post).find(x => x.type === 'short');
    const tags = [...new Set([...tagsFrom(post.caption), 'Wissenschaft', 'Shorts'])];
    const m = meta({ title: u.title, description: u.description, tags });
    const r = await fetch(`${API}/videos?part=snippet`, { method: 'PUT', headers: { Authorization: `Bearer ${token}`, 'Content-Type': 'application/json' },
      body: JSON.stringify({ id: file, snippet: m.snippet }) });
    console.log(r.ok ? `Beschreibung aktualisiert: https://youtube.com/shorts/${file}` : `Fehler: ${r.status} ${(await r.text()).slice(0, 200)}`);
  } else if (mode === 'playlists') {
    // Alle Shorts den passenden Playlists zuordnen (legt fehlende Playlists an): node youtube.js playlists
    await playlistsSync(token, done);
  } else if (mode === 'vorschau') {
    // Zeigt Titel und Beschreibung, ohne hochzuladen
    for (const u of uploadsFor(JSON.parse(fs.readFileSync(file)))) console.log(`--- ${u.type}: ${u.title}\n${u.description}\n`);
  } else {
    console.error('Aufruf: node youtube.js test | short <post.json> | reels <post.json> | nachholen [anzahl] | doku <meta.json> | vorschau <post.json>');
    process.exit(1);
  }
})().catch(e => { console.error(e.message); process.exit(1); });
