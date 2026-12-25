// Macht aus einem echten Video ein Reel im Stil „Aufnahme + große Überschrift + wechselnde Kurz-Fakten“:
//   node video-reel.js posts/<datei>.json
// Erwartet in der Post-Datei: "video": { "file", "start", "duration", "credit", "short", "license", "page", "symbolisch",
//   optional "headline" (sonst Titel der ersten Folie) und "captions" (sonst Überschriften der Inhaltsfolien) }.
// Ergebnis: out/<id>/video-reel.mp4 (9:16, Instagram), video-short.mp4 (9:16 mit sicherer Zone, YouTube) und video-45.mp4 (4:5, Karussell).
const fs = require('fs'), path = require('path');
const { execFileSync } = require('child_process');
const { chromium } = require('playwright-core');

const FPS = 30;
// Version des Layouts: ältere Reels (Text zu tief, von YouTube/Instagram-Bedienelementen verdeckt) werden vor einem YouTube-Upload neu gebaut
const LAYOUT_VERSION = 3; // 3: getrennte Fassungen für Instagram (video-reel.mp4) und YouTube (video-short.mp4)
const esc = s => String(s).replace(/[&<>"]/g, c => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;' }[c]));
const mark = s => esc(s).replace(/\*\*(.+?)\*\*/g, '<span class="hl">$1</span>');

// Layout je Format: wo die Überschrift steht, wo das Video sitzt und wo die Fakten erscheinen
const LAYOUTS = {
  // Instagram (Wunsch des Nutzers): Video groß, Texte darf weiter unten stehen.
  reel: { W: 1080, H: 1920, head: [200, 470], caption: [1250, 1640], headSize: 76, capSize: 58 },
  // YouTube Shorts: YouTube legt unten (ca. das letzte Drittel) Titel, Kanalname und Buttons und rechts die Like-Leiste über das Video.
  // Deshalb stehen Fakten und Nachweis oberhalb davon und halten rechts Abstand (sichere Zone).
  short: { W: 1080, H: 1920, head: [170, 430], caption: [1010, 1270], headSize: 72, capSize: 54, padRight: 180, footTop: 1290 },
  '45': { W: 1080, H: 1350, head: [40, 300], caption: [930, 1230], headSize: 64, capSize: 48 },
};

const css = (L) => `@font-face{font-family:"Emoji";src:local("Noto Color Emoji");unicode-range:U+1F000-1FAFF,U+2600-27BF,U+2B50,U+FE0F}
*{box-sizing:border-box}html,body{margin:0;width:${L.W}px;height:${L.H}px;background:transparent;font-family:"Emoji","DejaVu Sans",Arial,sans-serif}
.head{position:absolute;left:0;right:0;top:${L.head[0]}px;height:${L.head[1] - L.head[0]}px;background:${L.fill ? 'linear-gradient(rgba(0,0,0,.55),rgba(0,0,0,0))' : 'rgba(10,14,40,.92)'};display:flex;align-items:center;padding:0 64px}
${L.fill ? '.head h1{text-shadow:0 3px 14px rgba(0,0,0,.9),0 0 3px #000}' : ''}
.head h1{margin:0;color:#fff;font-size:${L.headSize}px;line-height:1.08;font-weight:800;letter-spacing:-.01em}
.hl{color:#ffe14d}
.cap{position:absolute;left:64px;right:${L.padRight || 64}px;top:${L.caption[0]}px;height:${L.caption[1] - L.caption[0]}px;display:flex;align-items:center}
.cap p{margin:0;${L.center ? 'width:100%;text-align:center;' : ''}color:#fff;font-size:${L.capSize}px;line-height:1.25;font-weight:700;text-shadow:0 3px 16px rgba(0,0,0,.8)}
.cap .hl{background:#ffe14d;color:#141a2e;padding:0 .12em;text-shadow:none;box-decoration-break:clone;-webkit-box-decoration-break:clone}
.foot{position:absolute;left:64px;right:${L.padRight || 64}px;${L.footTop ? `top:${L.footTop}px` : 'bottom:28px'};display:flex;justify-content:space-between;align-items:flex-end;gap:24px;
 font-family:"DejaVu Sans Mono",monospace;color:rgba(255,255,255,.85);font-size:${L.H === 1920 ? 30 : 24}px;text-shadow:0 2px 8px rgba(0,0,0,.8)}
.foot .credit{font-family:"DejaVu Sans",sans-serif;font-size:${L.H === 1920 ? 22 : 20}px;text-align:right;max-width:60%}`;

async function overlays(page, L, post, captions, tmp, tag) {
  await page.setViewportSize({ width: L.W, height: L.H });
  const headline = post.video.headline || post.slides[0].title;
  // Videos, die nur das Prinzip zeigen (nicht genau das Objekt aus dem Post), werden sichtbar als Symbolvideo gekennzeichnet
  const credit = post.video.short
    ? `${post.video.symbolisch && !/symbol/i.test(post.video.short) ? 'Symbolvideo · ' : ''}${post.video.short}`
    : `${post.video.symbolisch ? 'Symbolvideo' : 'Video'}: ${post.video.credit}`;
  await page.setContent(`<style>${css(L)}</style><div class="head"><h1>${mark(headline)}</h1></div>
    <div class="foot"><span>@krass.erforscht</span><span class="credit">${esc(credit)}</span></div>`);
  // Überschrift verkleinern, falls sie nicht ins Band passt
  await page.evaluate(() => { const h = document.querySelector('h1'), b = document.querySelector('.head');
    for (let k = 0; k < 30 && h.scrollHeight > b.clientHeight - 20; k++) h.style.fontSize = parseFloat(getComputedStyle(h).fontSize) * 0.95 + 'px'; });
  await page.screenshot({ path: path.join(tmp, `${tag}-frame.png`), omitBackground: true });
  for (const [i, c] of captions.entries()) {
    await page.setContent(`<style>${css(L)}</style><div class="cap"><p>${mark(c)}</p></div>`);
    await page.screenshot({ path: path.join(tmp, `${tag}-cap${i}.png`), omitBackground: true });
  }
}

// Das Video so groß wie möglich zwischen Überschrift und Fakten setzen, ohne dass sich beides überdeckt
function placement(L, file, fokus = 0.5) {
  if (L.fill) return { fill: true, fokus };
  const [w, h] = execFileSync('ffprobe', ['-v', 'error', '-select_streams', 'v:0', '-show_entries', 'stream=width,height', '-of', 'csv=p=0', file])
    .toString().trim().split(',').map(Number);
  const top = L.head[1] + 20, room = L.caption[0] - 20 - top;
  let fw = L.W, fh = Math.round(L.W * h / w);
  if (fh > room) { fh = room; fw = Math.round(room * w / h); }
  fw -= fw % 2; fh -= fh % 2; // H.264 braucht gerade Maße
  return { fw, fh, x: Math.round((L.W - fw) / 2), y: top + Math.round((room - fh) / 2) };
}

function render(L, post, captions, music, tmp, tag, out, voice) {
  const v = post.video;
  const p = placement(L, v.file, v.fokus ?? 0.5);
  const dur = v.duration;
  const per = dur / captions.length;
  // Mit Sprecherstimme: Fakten genau dann einblenden, wenn der passende Satz gesprochen wird
  const spans = voice?.spans ? voice.spans : voice && voice.times.length === captions.length
    ? voice.times.map((t, i) => [i === 0 ? 0 : t.start + voice.lead - 0.15, i === captions.length - 1 ? dur : voice.times[i + 1].start + voice.lead - 0.15])
    : captions.map((_, i) => [i * per, (i + 1) * per]);
  const args = ['-y', '-v', 'error',
    '-stream_loop', '-1', '-ss', String(v.start || 0), '-t', String(dur), '-i', v.file,
    '-i', path.join(tmp, `${tag}-frame.png`), ...captions.flatMap((_, i) => ['-i', path.join(tmp, `${tag}-cap${i}.png`)]),
    '-stream_loop', '-1', '-ss', String(music.start), '-i', music.file, ...(voice ? ['-i', voice.file] : [])];
  const musicIdx = 2 + captions.length;
  // Hintergrund: dasselbe Video vergrößert und unscharf; davor das Video in voller Breite
  const f = [
    `[0:v]fps=${FPS},split[a][b]`,
    ...(p.fill ? [`[a]scale=${L.W}:${L.H}:force_original_aspect_ratio=increase,crop=${L.W}:${L.H}:(in_w-${L.W})*${p.fokus}:(in_h-${L.H})/2[base]`, `[b]nullsink`]
      : [`[a]scale=${L.W}:${L.H}:force_original_aspect_ratio=increase,crop=${L.W}:${L.H},boxblur=30:3,eq=brightness=-0.15[bg]`,
        `[b]scale=${p.fw}:${p.fh}[fg]`,
        `[bg][fg]overlay=${p.x}:${p.y}[base]`]),
    `[base][1:v]overlay=0:0[o0]`,
  ];
  let last = 'o0';
  captions.forEach((_, i) => {
    const from = spans[i][0].toFixed(2), to = spans[i][1].toFixed(2);
    f.push(`[${last}][${2 + i}:v]overlay=0:0:enable='gte(t,${from})*lt(t,${to})'[o${i + 1}]`);
    last = `o${i + 1}`;
  });
  f.push(`[${last}]format=yuv420p[v]`);
  if (voice) {
    // Stimme vorne, Musik leise darunter
    f.push(`[${musicIdx}:a]atrim=0:${dur},volume=0.07,afade=t=in:d=0.6,afade=t=out:st=${(dur - 1.2).toFixed(2)}:d=1.2,aformat=sample_rates=44100:channel_layouts=stereo[mus]`);
    // Kurzfassung: Stimme endet vor dem nächsten Satz (sonst ragt dessen Anfang hinein, 17.12. Io), danach Ruhe bis Videoende
    const cutV = voice.audioEnd ? `,atrim=0:${voice.audioEnd.toFixed(2)},afade=t=out:st=${(voice.audioEnd - 0.06).toFixed(2)}:d=0.06` : '';
    f.push(`[${musicIdx + 1}:a]atempo=${voice.speed},adelay=${Math.round(voice.lead * 1000)}|${Math.round(voice.lead * 1000)},aresample=44100${cutV},pan=stereo|c0=c0|c1=c0,apad=pad_dur=${dur}[voc]`);
    f.push(`[voc][mus]amix=inputs=2:duration=longest:normalize=0,atrim=0:${dur},loudnorm=I=-15:TP=-1.5:LRA=11,alimiter=limit=0.89:level=false,aformat=sample_rates=44100:channel_layouts=stereo[aout]`);
  } else {
    f.push(`[${musicIdx}:a]atrim=0:${dur},afade=t=in:d=0.6,afade=t=out:st=${(dur - 1.2).toFixed(2)}:d=1.2,loudnorm=I=-16:TP=-1.5:LRA=11,aformat=sample_rates=44100:channel_layouts=stereo[aout]`);
  }
  args.push('-filter_complex', f.join(';'), '-map', '[v]', '-map', '[aout]', '-t', String(dur),
    '-c:v', 'libx264', '-preset', 'medium', '-crf', '20', '-r', String(FPS), '-c:a', 'aac', '-b:a', '128k', '-movflags', '+faststart', out);
  execFileSync('ffmpeg', args, { stdio: ['ignore', 'ignore', 'inherit'] });
}

(async () => {
  const post = JSON.parse(fs.readFileSync(process.argv[2], 'utf8'));
  const v = post.video;
  if (!v?.file) throw new Error('Kein "video" in der Post-Datei');
  const total = +execFileSync('ffprobe', ['-v', 'error', '-show_entries', 'format=duration', '-of', 'csv=p=0', v.file]).toString().trim();
  v.start = Math.max(0, Math.min(v.start || 0, total - 3));
  // 8 bis 30 Sekunden: lang genug für die Fakten, kurz genug, dass man bis zum Ende schaut
  v.duration = Math.max(8, Math.min(v.duration || 15, 30, total - v.start));
  let captions = v.captions || post.slides.filter(s => !s.type && s.title).map(s => s.title).slice(0, 4);

  const dir = path.join('out', post.id);
  fs.mkdirSync(dir, { recursive: true });
  // Sprecherstimme (Test „stimme“): "voice": ["Satz 1", "Satz 2", …] – am besten ein Satz pro eingeblendetem Fakt.
  // Gesprochen mit Stimme C (stimme/sprechen.py); das Video wird bei Bedarf verlängert (Schleife), damit der Text ganz hineinpasst.
  let voice = null;
  if (Array.isArray(v.voice) && v.voice.length) {
    const vf = path.join(dir, 'voice.wav'), txt = path.join(dir, 'voice.txt'), body = v.voice.join('\n');
    // Vergleich ohne Leerzeilen/Zeilenende am Schluss: sonst wurde eine fertige, von Hand nachgebesserte Aufnahme (NUR=…) jedes Mal neu gesprochen (Befund 25.12.)
    const cached = fs.existsSync(vf) && fs.existsSync(txt) && fs.readFileSync(txt, 'utf8').trim() === body.trim();
    if (!cached) {
      fs.writeFileSync(txt, body);
      execFileSync(process.env.STIMME_PY || '/tmp/cb/bin/python', [path.join(__dirname, 'stimme/sprechen.py'), txt, vf], { stdio: ['ignore', 'ignore', 'inherit'] });
    }
    // Tempo: Stimme C spricht ca. 140 Wörter/Min.; schneller (Standard 1,2 → ca. 170 Wörter/Min.) hält Zuschauer laut Studien länger
    const speed = v.voiceSpeed || 1.2;
    const times = JSON.parse(fs.readFileSync(vf.replace(/\.wav$/, '.json'))).map(t => ({ ...t, start: t.start / speed, end: t.end / speed }));
    // Die Stimme setzt fast sofort ein: gesprochene Worte in den ersten Sekunden halten mehr Leute am Video
    voice = { file: vf, times, lead: 0.15, speed };
    // Erst auf Tempo bringen, DANN Knackser entfernen: das Zeitstrecken erzeugt manchmal neue Klicks (Befund 12./14.12.),
    // die in voice.wav noch nicht da sind. Danach wird die schon schnelle Datei ohne weiteres atempo verwendet.
    try {
      execFileSync(process.env.STIMME_PY || '/tmp/cb/bin/python', [path.join(__dirname, 'stimmcheck.py'), '--reparieren', vf], { stdio: ['ignore', 'inherit', 'inherit'] });
      const vt = path.join(require('os').tmpdir(), `voice-tempo-${post.id}.wav`);
      execFileSync('ffmpeg', ['-nostdin', '-y', '-v', 'error', '-i', vf, '-af', `atempo=${speed},aresample=44100`, '-ac', '1', vt]);
      execFileSync(process.env.STIMME_PY || '/tmp/cb/bin/python', [path.join(__dirname, 'stimmcheck.py'), '--reparieren', vt], { stdio: ['ignore', 'inherit', 'inherit'] });
      voice = { ...voice, file: vt, speed: 1 };
    } catch (e) { console.log('Knackser-Reparatur nach Tempo übersprungen: ' + e.message.split('\n')[0]); }
    v.duration = Math.min(Math.max(v.duration, times.at(-1).end + voice.lead + 0.8), 45);
    // Untertitel zur Stimme: der gesprochene Text in Stücken von 2–3 Wörtern, genau dann, wenn er gesprochen wird
    // (viele schauen ohne Ton; mitlaufende Untertitel halten laut Plattformdaten länger). Angezeigt wird "voiceText"
    // (gleicher Satz, aber Zahlen als Ziffern), sonst der Sprechtext. Zahlen werden hervorgehoben.
    const shows = Array.isArray(v.voiceText) && v.voiceText.length === v.voice.length ? v.voiceText : v.voice;
    const chunks = [];
    times.forEach((t, i) => {
      const words = shows[i].split(/\s+/).filter(Boolean), groups = [];
      for (const w of words) {
        const g = groups.at(-1);
        if (!g || g.length >= 3 || /[.,:;?!]$/.test(g.at(-1))) groups.push([w]); else g.push(w);
      }
      const total = groups.reduce((a, g) => a + g.join(' ').length, 0);
      let at = t.start + voice.lead;
      for (const g of groups) {
        const len = (t.end - t.start) * g.join(' ').length / total;
        chunks.push({ text: g.join(' '), start: at, end: at + len }); at += len;
      }
    });
    chunks.forEach((c, i) => { c.end = i < chunks.length - 1 ? chunks[i + 1].start : v.duration; });
    chunks[0].start = 0;
    captions = chunks.map(c => c.text.replace(/(\d[\d.,]*(?:\s?(?:%|°C|Tage|Erdtage|Jahre|Grad|km|Meter|Millionen|Milliarden))?)/g, '**$1**'));
    voice.spans = chunks.map(c => [c.start, c.end]);
  }
  const tmp = fs.mkdtempSync('/tmp/vreel-');
  const browser = await chromium.launch({ executablePath: ['/opt/pw-browsers/chromium_headless_shell', '/opt/pw-browsers/chromium_headless_shell-1194/chrome-linux/headless_shell'].find(p => require('fs').existsSync(p)) });
  const page = await browser.newPage();
  // Untertitel zur Stimme größer und mittig, damit man sie auch ohne Ton gut mitlesen kann
  if (voice) { LAYOUTS.reel.capSize = 80; LAYOUTS.short.capSize = 78; LAYOUTS['45'].capSize = 62; LAYOUTS.reel.center = LAYOUTS.short.center = LAYOUTS['45'].center = true; }
  // Test „vollbild“ (ab 08.12.): Instagram-Reel bildschirmfüllend wie die Hype-Videos statt kleinem Video vor unscharfem Hintergrund
  if (post.video.vollbild) Object.assign(LAYOUTS.reel, { fill: true, head: [110, 400], caption: [1180, 1500] });
  // seit 12.12. auch YouTube bildschirmfüllend (Nutzer: Motiv war nur klein in der Mitte); Texte bleiben in der sicheren Zone
  if (post.video.vollbild) Object.assign(LAYOUTS.short, { fill: true });
  for (const [tag, L] of Object.entries(LAYOUTS)) await overlays(page, L, post, captions, tmp, tag);
  await browser.close();

  // Feste Musik möglich ("musik": "Cattails" → music/files/incompetech-Kevin_MacLeod-Cattails.mp3), weil die automatische
  // Auswahl manchmal Unpassendes liefert (02.12.: „Kitchen Noise“ unter einem Tier-Video)
  const fixed = v.musik && `music/files/incompetech-Kevin_MacLeod-${v.musik.replace(/ /g, '_')}.mp3`;
  const m = fixed && fs.existsSync(fixed)
    ? { file: fixed, seconds: +execFileSync('ffprobe', ['-v', 'error', '-show_entries', 'format=duration', '-of', 'csv=p=0', fixed]).toString(),
        title: v.musik, artist: 'Kevin MacLeod', source: 'incompetech', license: 'CC BY 4.0',
        credit: `Musik: „${v.musik}“ von Kevin MacLeod (incompetech), CC BY 4.0` }
    : JSON.parse(execFileSync('node', ['--max-http-header-size=262144', 'music.js', post.tone || 'staunen', String(Math.ceil(v.duration))],
      { env: process.env, stdio: ['ignore', 'pipe', 'inherit'] }).toString());
  const music = { file: m.file, start: m.seconds > v.duration + 30 ? Math.min(15, Math.round(m.seconds * 0.1)) : 0 };
  fs.writeFileSync(path.join(dir, 'video-music.json'), JSON.stringify({ title: m.title, artist: m.artist, source: m.source, license: m.license, credit: m.credit }, null, 2));

  // "kurz": n (ab 07.12.) → Instagram bekommt nur die ersten n Sätze (ca. 12–18 s, hoher Zuschau-Anteil; Analyse 06.12.:
  // Zuschau-Anteil und Reichweite korrelieren mit 0,7, Videos bis 15 s erreichten die meisten Konten). YouTube behält die volle Fassung.
  const kurz = voice && v.kurz > 0 && v.kurz < voice.times.length ? v.kurz : 0;
  if (kurz) {
    // Nach dem letzten Satz mind. 0,5 s Ruhe (Regel Hörprüfung); der Ton endet spätestens kurz vor dem nächsten Satz
    const cut = +(voice.times[kurz - 1].end + voice.lead + 0.6).toFixed(2);
    const audioEnd = Math.min(cut, voice.times[kurz].start + voice.lead - 0.15);
    const n = voice.spans.filter(sp => sp[0] < cut - 0.05).length;
    const vk = { ...voice, audioEnd, spans: voice.spans.slice(0, n).map((sp, i) => i === n - 1 ? [sp[0], cut] : sp) };
    render(LAYOUTS.reel, { ...post, video: { ...v, duration: cut } }, captions.slice(0, n), music, tmp, 'reel', path.join(dir, 'video-reel.mp4'), vk);
    console.log(`Instagram-Fassung gekürzt auf ${kurz} Sätze (${cut.toFixed(1)} s)`);
  } else render(LAYOUTS.reel, post, captions, music, tmp, 'reel', path.join(dir, 'video-reel.mp4'), voice);
  render(LAYOUTS.short, post, captions, music, tmp, 'short', path.join(dir, 'video-short.mp4'), voice);
  render(LAYOUTS['45'], post, captions, music, tmp, '45', path.join(dir, 'video-45.mp4'), voice);
  fs.rmSync(tmp, { recursive: true, force: true });
  fs.writeFileSync(path.join(dir, 'video-layout.json'), JSON.stringify({ version: LAYOUT_VERSION }));
  console.log(`Video-Reel (${v.duration.toFixed(1)} s${voice ? ', mit Sprecherstimme' : ''}, ${m.credit || 'eigene Klangfläche'}) -> ${dir}/video-reel.mp4 (Instagram), video-short.mp4 (YouTube) und video-45.mp4`);
})().catch(e => { console.error(e.message); process.exit(1); });
