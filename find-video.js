// Sucht frei nutzbare Videos, die zeigen, was der Post beschreibt:
//   node find-video.js "<englischer Suchbegriff>" <post-id>
//   node find-video.js --url <direkte-mp4-adresse> <post-id> --credit "<Urheber>" --license "<CC BY 4.0 …>" --page <quelle>
//     (für Videos, die bei der Recherche gefunden wurden, z. B. Zusatzmaterial einer Open-Access-Studie unter CC BY)
// Quellen: NASA und NPS (gemeinfrei), ESA/Webb, ESA/Hubble und ESO (CC BY 4.0), Wikimedia Commons (freie Lizenzen).
// Lädt bis zu 5 Kandidaten nach videos/candidates/<post-id>-v<n>.<ext> und legt je einen Bogen mit Standbildern
// daneben (…-v<n>-frames.jpg, 12 Bilder mit Zeitstempel). Die Standbilder ansehen: Nur ein Video nehmen, das wirklich das Beschriebene zeigt.
const fs = require('fs'), path = require('path');
const { execFileSync } = require('child_process');
const UA = { 'User-Agent': 'krass-erforscht/0.3 (Instagram-Wissensseite; https://github.com/krass-erforscht/krass-erforscht)' };
const DIR = 'videos/candidates';
const MAX_BYTES = 150e6;
const FREE_TEXT = /^(public domain|pd|cc0|cc by(-sa)? [0-9.]+)/i;
const sleep = ms => new Promise(r => setTimeout(r, ms));

async function getJson(url) {
  // Bei Überlastung (vor allem Wikimedia) länger warten: 5, 15, 30, 45 Sekunden
  for (const wait of [5, 15, 30, 45]) {
    const res = await fetch(url, { headers: UA });
    if (res.status === 429 || res.status >= 500) { await sleep(wait * 1000); continue; }
    return res.json();
  }
  throw new Error(`zu viele Anfragen: ${new URL(url).host}`);
}

async function nasa(q, max) {
  const r = await getJson(`https://images-api.nasa.gov/search?media_type=video&q=${encodeURIComponent(q)}`);
  const out = [];
  for (const item of r.collection?.items?.slice(0, 12) || []) {
    if (out.length >= max) break;
    const d = item.data?.[0];
    if (!d || /copyright|©|courtesy of/i.test(JSON.stringify(d))) continue; // fremde Rechte überspringen
    const assets = await getJson(item.href);
    const url = assets.find(u => /~(medium|mobile)\.mp4$/i.test(u)) || assets.find(u => /~orig\.mp4$/i.test(u));
    if (url) out.push({ url: url.replace('http://', 'https://'), title: d.title, credit: `NASA${d.center ? '/' + d.center : ''}`, license: 'Public Domain (NASA)', page: `https://images.nasa.gov/details/${d.nasa_id}` });
  }
  return out;
}

// US-Nationalparkbehörde (NPS): Tiervideos aus Nationalparks, als Werke der US-Regierung gemeinfrei (seit 23.12.;
// wichtig, weil Wikimedia oft mit 429 sperrt). Einträge mit ©/„courtesy“ werden übersprungen. Größte Fassung bis 1080p.
async function nps(q, max) {
  const r = await getJson(`https://developer.nps.gov/api/v1/multimedia/videos?q=${encodeURIComponent(q)}&limit=25&api_key=${process.env.NPS_API_KEY || 'DEMO_KEY'}`);
  const words = q.toLowerCase().split(/\s+/).filter(w => w.length > 2);
  const out = [];
  // Reine Naturaufnahmen (B-Roll, ohne Sprecher/Interview) zuerst – die passen am besten in unsere Szenen
  for (const v of [...(r.data || [])].sort((a, b) => (b.isBRoll === true) - (a.isBRoll === true))) {
    if (out.length >= max) break;
    const text = `${v.title} ${v.description} ${(v.tags || []).join(' ')}`.toLowerCase();
    if (/©|copyright|courtesy/i.test(`${v.credit} ${v.description}`) || !words.some(w => text.includes(w))) continue;
    const best = (v.versions || []).filter(x => x.heightPixels <= 1080).sort((a, b) => b.heightPixels - a.heightPixels)[0];
    if (best) out.push({ url: best.url, title: v.title, credit: `${v.credit ? v.credit + ', ' : ''}National Park Service`, license: 'Public Domain (NPS)', page: v.permalinkUrl });
  }
  return out;
}

// ESA/Webb, ESA/Hubble und ESO haben dieselbe Seitenstruktur; die Suchseite listet Video-IDs mit Vorschautitel
function esaVideos(name, site, cdn, credit) {
  const fn = async (q, max) => {
    const html = await (await fetch(`${site}/videos/?search=${encodeURIComponent(q)}`, { headers: UA })).text();
    const ids = [...new Set([...html.matchAll(/href="(?:\/public)?\/videos\/([a-z0-9_-]+)\/"/g)].map(m => m[1]))]
      .filter(id => !['feed', 'search', 'viewall', 'archive'].includes(id));
    const titles = [...html.matchAll(/alt="(?:Video thumbnail for )?([^"]+)"/g)].map(m => m[1]).filter(t => !/logo|Creative Commons/i.test(t));
    return ids.slice(0, max).map((id, i) => ({ url: `${cdn}/medium_podcast/${id}.mp4`, title: titles[i] || id, credit, license: 'CC BY 4.0', page: `${site}/videos/${id}/` }));
  };
  Object.defineProperty(fn, 'name', { value: name });
  return fn;
}
const webb = esaVideos('webb', 'https://esawebb.org', 'https://cdn.esawebb.org/archives/videos', 'ESA/Webb, NASA & CSA');
const hubble = esaVideos('hubble', 'https://esahubble.org', 'https://cdn.esahubble.org/archives/videos', 'ESA/Hubble & NASA');
const eso = esaVideos('eso', 'https://www.eso.org/public', 'https://cdn.eso.org/videos', 'ESO');

async function commons(q, max) {
  // Zwei kleine Abfragen statt einer kombinierten (generator=search + videoinfo wird seit 08.12. oft mit 429 abgelehnt)
  const sr = await getJson('https://commons.wikimedia.org/w/api.php?format=json&action=query&list=search&srnamespace=6&srlimit=15&srsearch=' +
    encodeURIComponent(q + ' filetype:video'));
  const titles = (sr.query?.search || []).map(x => x.title);
  if (!titles.length) return [];
  const r = await getJson('https://commons.wikimedia.org/w/api.php?format=json&action=query&prop=videoinfo&viprop=url|extmetadata|mime|derivatives&titles=' +
    encodeURIComponent(titles.join('|')));
  for (const pg of Object.values(r.query?.pages || {})) pg.index = titles.indexOf(pg.title);
  const out = [];
  for (const p of Object.values(r.query?.pages || {}).sort((a, b) => a.index - b.index)) {
    if (out.length >= max) break;
    const vi = p.videoinfo?.[0], m = vi?.extmetadata || {};
    const lic = m.LicenseShortName?.value || '';
    if (!vi || !FREE_TEXT.test(lic)) continue;
    // Eine mittlere Umwandlung laden statt des oft riesigen Originals
    // Seit 08.12. möglichst 1080p/720p: Instagram-Reels werden bildschirmfüllend zugeschnitten (Test „vollbild“), 480p wird dabei unscharf
    const der = vi.derivatives || [];
    const d = ['1080p', '720p', '480p'].map(q => der.find(x => (x.transcodekey || '').startsWith(q))).find(Boolean) || { src: vi.url };
    const artist = (m.Artist?.value || 'Unbekannt').replace(/<[^>]+>/g, '').trim().slice(0, 60);
    out.push({ url: d.src, title: p.title, credit: `${artist} / Wikimedia Commons`, license: lic, page: vi.descriptionurl });
  }
  return out;
}

// Lädt ein Video, prüft die Länge und legt einen Bogen mit 6 Standbildern daneben
async function fetchCandidate(c, file) {
  // Zwischen zwei Wikimedia-Downloads kurz warten, sonst lehnt der Server viele davon gleich ab
  if (/wikimedia\.org/.test(c.url)) await sleep(4000);
  let res;
  for (const wait of [10, 30, 60]) { // Wikimedia lehnt Downloads bei Andrang kurz ab
    res = await fetch(c.url, { headers: UA });
    if (res.status !== 429) break;
    await sleep(wait * 1000);
  }
  if (!res.ok) throw new Error(`HTTP ${res.status}`);
  if (+res.headers.get('content-length') > MAX_BYTES) throw new Error('zu groß');
  fs.writeFileSync(file, Buffer.from(await res.arrayBuffer()));
  const seconds = +execFileSync('ffprobe', ['-v', 'error', '-show_entries', 'format=duration', '-of', 'csv=p=0', file]).toString().trim();
  if (!(seconds > 3)) throw new Error('kein lesbares Video');
  const frames = file.replace(/\.[^.]+$/, '-frames.jpg');
  // 12 Standbilder mit Zeitstempel, damit man den besten Abschnitt für --start/--dauer wählen kann
  const font = '/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf';
  execFileSync('ffmpeg', ['-v', 'error', '-y', '-i', file, '-vf',
    `fps=12/${seconds.toFixed(2)},scale=320:-2,drawtext=fontfile=${font}:text='%{pts\\:hms}':x=8:y=8:fontsize=22:fontcolor=yellow:box=1:boxcolor=black@0.6,tile=4x3`,
    '-frames:v', '1', frames]);
  const info = { file, frames, seconds: Math.round(seconds), ...c };
  // Nachweis gleich mitspeichern (…-v<n>.json): spart spätere Abfragen bei Wikimedia, die oft mit 429 abgelehnt werden
  try { fs.writeFileSync(file.replace(/\.[^.]+$/, '.json'), JSON.stringify(info, null, 2)); } catch {}
  return info;
}

(async () => {
  const args = process.argv.slice(2);
  const opt = name => { const i = args.indexOf(name); return i >= 0 ? args.splice(i, 2)[1] : null; };
  const manual = opt('--url'), credit = opt('--credit'), license = opt('--license'), page = opt('--page');
  fs.mkdirSync(DIR, { recursive: true });
  let found = [];
  let id;
  if (manual) {
    id = args[0];
    if (!credit || !license) throw new Error('--credit und --license angeben');
    found = [{ url: manual, title: 'manuell', credit, license, page: page || manual }];
  } else {
    const [q] = args; id = args[1];
    for (const [src, max] of [[nasa, 2], [nps, 2], [webb, 2], [hubble, 1], [eso, 1], [commons, 3]]) {
      try { found.push(...await src(q, max)); } catch (e) { console.error(`${src.name}: ${e.message}`); }
    }
  }
  const result = [];
  // Weiterzählen statt überschreiben: ein zweiter Aufruf für denselben Post legt v2, v3 … an.
  const esc = id.replace(/[.*+?^${}()|[\]\\]/g, '\\$&');
  const start = Math.max(0, ...fs.readdirSync(DIR).map(f => +(new RegExp(`^${esc}-v(\\d+)\\.(mp4|webm|ogv|mov)$`).exec(f) || [])[1] || 0));
  for (const c of found) {
    if (result.length >= 5) break;
    const ext = (c.url.match(/\.(mp4|webm|ogv|mov)(\?|$)/i) || [, 'mp4'])[1].toLowerCase();
    try { result.push(await fetchCandidate(c, path.join(DIR, `${id}-v${start + result.length + 1}.${ext}`))); }
    catch (e) { console.error(`${c.url}: ${e.message}`); }
  }
  console.log(JSON.stringify(result, null, 2));
})().catch(e => { console.error(e.message); process.exit(1); });
