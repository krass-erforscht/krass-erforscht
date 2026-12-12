// Setzt mehrere Videoausschnitte zu einem Video zusammen (für erzählte Reels von 25–45 s, die mehr als eine Szene brauchen):
//   node clips.js videos/<post-id>.mp4 "<datei>|<start>|<dauer>" "<datei>|<start>|<dauer>" …
// Jeder Ausschnitt wird auf 1920×1080 (16:9) gebracht, mit --hoch auf 1080×1920; Bilder (.jpg/.png) werden zu ruhigen Standbild-Clips.
// KEIN Zoom mehr (Nutzer, 12.12.: „Die Videos wackeln sehr, weil es näher ran zoomt – muss vermieden werden“; ffmpeg-zoompan ruckelt).
// Optionales 4. Feld je Ausschnitt (wichtig mit --hoch): "<datei>|<start>|<dauer>|<fokus>"
//   fokus 0–1 = welcher Teil des Querformats im Hochformat zu sehen ist (0 links, 0.5 Mitte, 1 rechts),
//   fokus "ganz" = ganzes Bild zeigen (oben, volle Breite) vor unscharfem Hintergrund – für breite Motive, die sonst abgeschnitten würden
//   (Nutzer, 12.12.: beim Delfin war nur die Mitte zu sehen).
// Ergebnis ohne Ton, danach wie gewohnt in die Post-Datei („video.file“, start 0) eintragen und video-reel.js laufen lassen.
const { execFileSync } = require('child_process');
const fs = require('fs'), path = require('path'), os = require('os');
const [out, ...items] = process.argv.slice(2).filter(a => a !== '--hoch');
if (!out || !items.length) { console.error('Aufruf: node clips.js <ziel.mp4> "<datei>|<start>|<dauer>" …'); process.exit(1); }
const tmp = fs.mkdtempSync(path.join(os.tmpdir(), 'clips-'));
// --hoch: Hochformat 1080×1920 (für Fotos im Hochformat; Instagram-Vollbild ohne Qualitätsverlust)
const HOCH = process.argv.includes('--hoch');
const [W, H] = HOCH ? [1080, 1920] : [1920, 1080];
const parts = items.map((it, i) => {
  const [file, start = '0', dur = '6', fokus = '0.5'] = it.split('|');
  const p = path.join(tmp, `p${i}.mp4`);
  const img = /\.(jpe?g|png)$/i.test(file);
  const f = parseFloat(fokus);
  const vf = fokus === 'ganz'
    ? `split[a][b];[a]scale=${W}:${H}:force_original_aspect_ratio=increase,crop=${W}:${H},boxblur=30:3,eq=brightness=-0.2[bg];[b]scale=${W}:${H}:force_original_aspect_ratio=decrease[fg];[bg][fg]overlay=(W-w)/2:${HOCH ? 420 : '(H-h)/2'},fps=30,setsar=1,format=yuv420p`
    : `scale=${W}:${H}:force_original_aspect_ratio=increase,crop=${W}:${H}:(in_w-${W})*${isNaN(f) ? 0.5 : f}:(in_h-${H})/2,fps=30,setsar=1,format=yuv420p`;
  execFileSync('ffmpeg', ['-y', '-v', 'error', ...(img ? ['-loop', '1'] : ['-ss', start]), '-t', dur, ...(img ? ['-i', file] : ['-stream_loop', '-1', '-i', file]),
    '-t', dur, '-filter_complex', vf, '-an', '-c:v', 'libx264', '-crf', '23', '-maxrate', '6M', '-bufsize', '12M', '-r', '30', p]);
  return p;
});
fs.writeFileSync(path.join(tmp, 'list.txt'), parts.map(p => `file '${p}'`).join('\n'));
execFileSync('ffmpeg', ['-y', '-v', 'error', '-f', 'concat', '-safe', '0', '-i', path.join(tmp, 'list.txt'), '-c', 'copy', out]);
fs.rmSync(tmp, { recursive: true, force: true });
console.log(`${items.length} Ausschnitte -> ${out}`);
