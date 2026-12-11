// Ein fremdes YouTube-Video „ansehen“, so gut es von hier aus erlaubt geht (z. B. wenn der Nutzer einen Link schickt):
//   node ansehen.js <link|id> [<link|id> …]   → out/ansehen/<id>.jpg (Bogen ANSEHEN) + Zahlen, Kanal und Top-Kommentare auf der Konsole
// Von der Cloud aus zeigt YouTube beim Abspielen „Melde dich an, damit wir sehen, dass du kein Bot bist“ – das wird NICHT umgangen.
// Stattdessen: offizielle YouTube Data API (Zahlen, Kanal, Kommentare) + die offiziellen Standbilder, die YouTube zu jedem Video
// bereitstellt (Vorschaubild + Bilder bei 25/50/75 %). Kein Download, nichts wird wiederverwendet – nur Stil und Aufbau abschauen.
// Volles Ansehen (Ton, jeder Schnitt) ginge nur auf dem PC des Nutzers in einem normalen Browser (siehe data/offene-bitten.md).
const fs = require('fs');
const path = require('path');
const { execFileSync } = require('child_process');
const env = k => (process.env[k] || '').trim();
const secs = d => { const m = /PT(?:(\d+)H)?(?:(\d+)M)?(?:(\d+)S)?/.exec(d) || []; return (+m[1] || 0) * 3600 + (+m[2] || 0) * 60 + (+m[3] || 0); };

(async () => {
  const ids = process.argv.slice(2).map(a => (/(?:shorts\/|v=|youtu\.be\/)([\w-]{11})/.exec(a) || [, a])[1]).filter(x => /^[\w-]{11}$/.test(x));
  if (!ids.length) throw new Error('Aufruf: node ansehen.js <youtube-link oder id> …');
  const t = (await (await fetch('https://oauth2.googleapis.com/token', { method: 'POST', headers: { 'Content-Type': 'application/x-www-form-urlencoded' },
    body: new URLSearchParams({ client_id: env('YT_CLIENT_ID'), client_secret: env('YT_CLIENT_SECRET'), refresh_token: env('YT_REFRESH_TOKEN'), grant_type: 'refresh_token' }) })).json()).access_token;
  if (!t) throw new Error('YouTube-Zugang abgelehnt');
  const get = async p => { const r = await (await fetch(`https://www.googleapis.com/youtube/v3/${p}`, { headers: { Authorization: `Bearer ${t}` } })).json(); if (r.error) throw new Error(r.error.message); return r; };
  const dir = path.join('out', 'ansehen'); fs.mkdirSync(dir, { recursive: true });
  const vs = (await get(`videos?part=snippet,statistics,contentDetails&id=${ids.join(',')}`)).items;
  for (const v of vs) {
    const st = v.statistics, views = +st.viewCount || 0;
    const ch = (await get(`channels?part=snippet,statistics&id=${v.snippet.channelId}`)).items[0];
    const alter = Math.round((Date.now() - Date.parse(ch.snippet.publishedAt)) / 864e5);
    console.log(`\n=== ${v.snippet.title}\n${v.snippet.channelTitle} (${ch.statistics.subscriberCount} Abos, Kanal ${alter} Tage alt, ${ch.statistics.videoCount} Videos)`);
    console.log(`${views} Aufrufe, ${st.likeCount} Likes (${views ? (100 * st.likeCount / views).toFixed(1) : 0} %), ${st.commentCount} Kommentare, ${secs(v.contentDetails.duration)} s, hochgeladen ${v.snippet.publishedAt.slice(0, 16)}`);
    if (v.snippet.description) console.log(`Beschreibung: ${v.snippet.description.replace(/\s+/g, ' ').slice(0, 300)}`);
    try {
      const c = await get(`commentThreads?part=snippet&videoId=${v.id}&order=relevance&maxResults=8&textFormat=plainText`);
      for (const it of c.items) { const s = it.snippet.topLevelComment.snippet; console.log(`  💬 (${s.likeCount}) ${s.textDisplay.replace(/\s+/g, ' ').slice(0, 160)}`); }
    } catch (e) { console.log(`  Kommentare: ${e.message}`); }
    const files = [];
    for (const n of ['maxresdefault', 'hq1', 'hq2', 'hq3']) {
      const r = await fetch(`https://i.ytimg.com/vi/${v.id}/${n}.jpg`); if (!r.ok) continue;
      const f = path.join(dir, `_${n}.jpg`); fs.writeFileSync(f, Buffer.from(await r.arrayBuffer())); files.push(f);
    }
    // Hochkant-Mitte jedes Standbilds nebeneinander (Shorts liegen mittig im 16:9-Bild)
    const scale = files.map((_, i) => `[${i}:v]scale=-2:720,crop=ih*9/16:ih[v${i}]`).join(';');
    execFileSync('ffmpeg', ['-y', '-loglevel', 'error', ...files.flatMap(f => ['-i', f]), '-filter_complex', `${scale};${files.map((_, i) => `[v${i}]`).join('')}hstack=inputs=${files.length}`, '-frames:v', '1', path.join(dir, `${v.id}.jpg`)]);
    for (const f of files) fs.unlinkSync(f);
    console.log(`Bogen (Vorschaubild, 25 %, 50 %, 75 %): ${path.join(dir, v.id + '.jpg')}`);
  }
})().catch(e => { console.error(e.message); process.exit(1); });
