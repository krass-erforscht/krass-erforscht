// Pflicht-Hörprüfung vor jedem Upload (Wunsch des Nutzers, 11.12.): ruft stimmcheck.py auf und bricht ab, wenn
// Knackser, fremde Geräusche/Wörter, fehlende Wörter oder ein abgeschnittenes Ende gefunden werden.
// Notfalls überspringen (nur wenn der Nutzer es ausdrücklich will): STIMMCHECK=aus
const fs = require('fs'), path = require('path');
const { spawnSync } = require('child_process');
const PY = process.env.STIMME_PY || '/tmp/cb/bin/python';

// Text, gegen den geprüft wird: Sprechertext des Posts – bei Geschichten die text.txt der passenden Geschichte
function textQuelle(post) {
  if (post.video?.voice?.length) return { src: `posts/${post.id}.json` };
  for (const d of fs.existsSync('geschichten') ? fs.readdirSync('geschichten') : []) {
    const sz = path.join('geschichten', d, 'szenen.json');
    try { if (JSON.parse(fs.readFileSync(sz, 'utf8')).post === post.id) return { src: path.join('geschichten', d, 'text.txt') }; } catch {}
  }
  return null;
}

function pruefeStimme(post, file, { kurz = 0 } = {}) {
  if (process.env.STIMMCHECK === 'aus') { console.log('Hörprüfung übersprungen (STIMMCHECK=aus)'); return; }
  const q = textQuelle(post);
  if (!q) { console.log(`Hörprüfung: kein Sprechertext für ${post.id} gefunden – übersprungen`); return; }
  if (!fs.existsSync(PY)) throw new Error(`Hörprüfung nicht möglich: ${PY} fehlt (Stimm-Umgebung einrichten) – nicht posten`);
  const ok = (post.stimmcheckOk || []).map(o => o.zeit).filter(z => typeof z === 'number');   // von Hand geprüfte Fehlalarme mit Begründung
  const args = [path.join(__dirname, 'stimmcheck.py'), file, q.src, ...(kurz ? ['--kurz', String(kurz)] : []), ...(ok.length ? ['--ok', ok.join(',')] : [])];
  const r = spawnSync(PY, args, { encoding: 'utf8' });
  const out = (r.stdout || '').trim();
  console.log(out);
  if (r.status !== 0) throw new Error(`Hörprüfung fehlgeschlagen für ${file} – NICHT gepostet. Klicks: stimmcheck.py --reparieren <voice.wav>, Video neu bauen; Wörter: Satz neu aufnehmen.`);
}

module.exports = { pruefeStimme };
