// Sucht frei nutzbare Fotos in mehreren Quellen:
//   node find-image.js "<englischer Suchbegriff>" <post-id> [--taxon "<wissenschaftlicher Name>"] [--mehr]
// Standard-Quellen: iNaturalist (Tiere, Pflanzen, Pilze), GBIF (Museums- und Forschungsfotos), NASA, Wikimedia Commons.
// Mit --mehr zusätzlich: ESA/Hubble, ESA/Webb, ESO (Weltraum), Smithsonian (Natur, Technik, Geschichte),
// Library of Congress (historische Fotos). Für den Fall, dass die Standard-Quellen nichts Passendes liefern.
// Für ein bei der Recherche gefundenes, ausdrücklich frei lizenziertes Bild (z. B. NASA Earth Observatory, gemeinfrei):
//   node find-image.js --url <bildadresse> <post-id> --credit "<Urheber>" --license "<Lizenz>" --page <quellseite>
// Lädt bis zu 8 Kandidaten nach images/candidates/<post-id>-<n>.jpg und gibt Bildnachweis + Lizenz als JSON aus.
// Danach jeden Kandidaten ansehen, den passendsten auswählen und in die Post-Datei unter "image" eintragen.
// Erlaubt sind nur Lizenzen ohne Einschränkung auf nicht-kommerzielle Nutzung: Public Domain, CC0, CC BY, CC BY-SA.
const fs = require('fs');
const UA = { 'User-Agent': 'krass-erforscht/0.2 (Instagram-Wissensseite; https://github.com/krass-erforscht/krass-erforscht)' };
const FREE_INAT = new Set(['cc0', 'cc-by', 'cc-by-sa']);
const FREE_TEXT = /^(public domain|pd|cc0|cc by(-sa)? [0-9.]+)/i;
const FREE_URL = /creativecommons\.org\/(publicdomain|licenses\/by\/|licenses\/by-sa\/)/i;
const sleep = ms => new Promise(r => setTimeout(r, ms));

// Holt JSON und wartet bei Überlastung (429) kurz, bevor es erneut versucht
async function getJson(url, tries = 3) {
  for (let i = 0; i < tries; i++) {
    const res = await fetch(url, { headers: UA });
    if (res.status === 429 || res.status === 503) { await sleep(3000 * (i + 1)); continue; }
    return res.json();
  }
  throw new Error(`zu viele Anfragen: ${new URL(url).host}`);
}

async function inaturalist(q, taxon, max) {
  // Nur mit wissenschaftlichem Namen: die Freitextsuche liefert bei iNaturalist meist fremde Arten.
  // Den Namen erst in eine Taxon-ID auflösen, sonst kommen bei manchen Namen verwandte Arten statt der gesuchten.
  if (!taxon) return [];
  const t = await getJson(`https://api.inaturalist.org/v1/taxa/autocomplete?q=${encodeURIComponent(taxon)}&per_page=5`);
  const match = t.results?.find(x => x.name.toLowerCase() === taxon.toLowerCase()) || t.results?.[0];
  if (!match) return [];
  const params = new URLSearchParams({ taxon_id: match.id, photo_license: 'cc0,cc-by,cc-by-sa', quality_grade: 'research', per_page: '15', order_by: 'votes', photos: 'true' });
  const r = await getJson(`https://api.inaturalist.org/v1/observations?${params}`);
  const out = [];
  for (const o of r.results || []) {
    const p = o.photos?.find(p => FREE_INAT.has(p.license_code));
    if (!p) continue;
    out.push({
      url: p.url.replace('/square.', '/large.'), title: o.taxon?.name, credit: `${o.user?.name || o.user?.login} / iNaturalist`,
      license: p.license_code.toUpperCase().replace('CC-', 'CC '), page: `https://www.inaturalist.org/observations/${o.id}`,
    });
    if (out.length >= max) break;
  }
  return out;
}

async function gbif(q, taxon, max) {
  if (!taxon) return [];
  const r = await getJson(`https://api.gbif.org/v1/occurrence/search?mediaType=StillImage&limit=40&scientificName=${encodeURIComponent(taxon)}`);
  const out = [];
  for (const o of r.results || []) {
    const m = o.media?.find(m => m.identifier && FREE_URL.test(m.license || ''));
    if (!m || /inaturalist/.test(m.identifier)) continue; // iNaturalist-Fotos kommen schon aus der eigenen Quelle
    out.push({ url: m.identifier, title: o.scientificName, credit: `${m.rightsHolder || m.creator || o.institutionCode || 'GBIF'} / GBIF`, license: m.license, page: `https://www.gbif.org/occurrence/${o.key}` });
    if (out.length >= max) break;
  }
  return out;
}

async function nasa(q, taxon, max) {
  const r = await getJson(`https://images-api.nasa.gov/search?media_type=image&q=${encodeURIComponent(q)}`);
  const out = [];
  for (const item of r.collection?.items?.slice(0, 15) || []) {
    if (out.length >= max) break;
    const d = item.data?.[0];
    if (!d || /copyright|©/i.test(JSON.stringify(d))) continue; // Bilder mit fremdem Copyright überspringen
    const assets = await getJson(item.href);
    const url = assets.find(u => /~(large|medium)\.jpg$/i.test(u)) || assets.find(u => /~orig\.jpg$/i.test(u));
    if (url) out.push({ url: url.replace('http://', 'https://'), title: d.title, credit: `NASA${d.center ? '/' + d.center : ''}`, license: 'Public Domain (NASA)', page: `https://images.nasa.gov/details/${d.nasa_id}` });
  }
  return out;
}

async function commons(q, taxon, max) {
  // Zwei kleine Abfragen statt einer kombinierten (generator=search + imageinfo wird seit 08.12. oft mit 429 abgelehnt)
  const sr = await getJson('https://commons.wikimedia.org/w/api.php?format=json&action=query&list=search&srnamespace=6&srlimit=15&srsearch=' +
    encodeURIComponent((taxon || q) + ' filetype:bitmap'));
  const titles = (sr.query?.search || []).map(x => x.title);
  if (!titles.length) return [];
  const r = await getJson('https://commons.wikimedia.org/w/api.php?format=json&action=query&prop=imageinfo&iiprop=url|extmetadata|mime&iiurlwidth=1600&titles=' +
    encodeURIComponent(titles.join('|')));
  for (const pg of Object.values(r.query?.pages || {})) pg.index = titles.indexOf(pg.title);
  const out = [];
  for (const p of Object.values(r.query?.pages || {}).sort((a, b) => a.index - b.index)) {
    if (out.length >= max) break;
    const ii = p.imageinfo?.[0], m = ii?.extmetadata || {};
    const lic = m.LicenseShortName?.value || '';
    if (ii?.mime !== 'image/jpeg' || !FREE_TEXT.test(lic)) continue;
    const artist = (m.Artist?.value || 'Unbekannt').replace(/<[^>]+>/g, '').trim().slice(0, 60);
    out.push({ url: ii.thumburl || ii.url, title: p.title, credit: `${artist} / Wikimedia Commons`, license: lic, page: ii.descriptionurl });
  }
  return out;
}

// ESA/Hubble, ESA/Webb und ESO veröffentlichen ihre Bilder unter CC BY 4.0; die Suchseiten enthalten die Bild-IDs als Text
function esaArchive(name, site, cdn, credit) {
  const fn = async (q, taxon, max) => {
    const html = await (await fetch(`${site}/images/?search=${encodeURIComponent(q)}`, { headers: UA })).text();
    const ids = [...html.matchAll(/id: '([a-z0-9_-]+)'/g)].map(m => m[1]);
    const titles = [...html.matchAll(/title: '([^']*)'/g)].map(m => m[1]);
    return ids.slice(0, max).map((id, i) => ({ url: `${cdn}/${id}.jpg`, title: titles[i] || id, credit, license: 'CC BY 4.0', page: `${site}/images/${id}/` }));
  };
  Object.defineProperty(fn, 'name', { value: name });
  return fn;
}
const hubble = esaArchive('hubble', 'https://esahubble.org', 'https://cdn.esahubble.org/archives/images/large', 'ESA/Hubble & NASA');
const webb = esaArchive('webb', 'https://esawebb.org', 'https://cdn.esawebb.org/archives/images/large', 'ESA/Webb, NASA & CSA');
const eso = esaArchive('eso', 'https://www.eso.org/public', 'https://cdn.eso.org/images/large', 'ESO');

// Smithsonian Open Access: nur CC0-Bilder. Ohne eigenen Schlüssel (SI_API_KEY) wird der öffentliche Testschlüssel genutzt.
async function smithsonian(q, taxon, max) {
  const key = process.env.SI_API_KEY || 'DEMO_KEY';
  const r = await getJson(`https://api.si.edu/openaccess/api/v1.0/search?rows=30&api_key=${key}&q=${encodeURIComponent((taxon || q) + ' AND online_media_type:"Images"')}`);
  if (r.error) throw new Error(r.error.code);
  const out = [];
  for (const row of r.response?.rows || []) {
    const m = row.content?.descriptiveNonRepeating?.online_media?.media?.find(m => m.usage?.access === 'CC0' && m.content);
    if (!m) continue;
    out.push({ url: `${m.content}&max=1600`, title: row.title, credit: `Smithsonian (${row.unitCode})`, license: 'CC0', page: row.content.descriptiveNonRepeating.record_link || 'https://www.si.edu/openaccess' });
    if (out.length >= max) break;
  }
  return out;
}

// Library of Congress: nur Fotos mit dem Vermerk "No known restrictions on publication"
async function loc(q, taxon, max) {
  const r = await getJson(`https://www.loc.gov/photos/?fo=json&c=30&q=${encodeURIComponent(q)}`);
  const out = [];
  for (const it of r.results || []) {
    const rights = [].concat(it.rights_advisory || it.item?.rights_advisory || []).join(' ');
    const url = [].concat(it.image_url || []).pop();
    if (!/no known restrictions/i.test(rights) || !url) continue;
    out.push({ url: url.replace(/#.*$/, ''), title: it.title, credit: 'Library of Congress', license: 'Public Domain (keine bekannten Einschränkungen)', page: it.id || it.url });
    if (out.length >= max) break;
  }
  return out;
}

(async () => {
  const args = process.argv.slice(2);
  const opt = name => { const i = args.indexOf(name); return i >= 0 ? args.splice(i, 2)[1] : null; };
  const manual = opt('--url');
  if (manual) {
    const credit = opt('--credit'), license = opt('--license'), page = opt('--page');
    if (!credit || !license || !FREE_TEXT.test(license.replace(/^public domain.*/i, 'public domain'))) throw new Error('--credit und eine freie --license angeben');
    fs.mkdirSync('images/candidates', { recursive: true });
    const file = `images/candidates/${args[0]}-url.jpg`;
    const res = await fetch(manual, { headers: UA });
    if (!res.ok || !/^image\//.test(res.headers.get('content-type') || '')) throw new Error(`Download fehlgeschlagen: ${res.status}`);
    fs.writeFileSync(file, Buffer.from(await res.arrayBuffer()));
    console.log(JSON.stringify([{ file, url: manual, credit, license, page: page || manual }], null, 2));
    return;
  }
  const ti = args.indexOf('--taxon');
  const taxon = ti >= 0 ? args.splice(ti, 2)[1] : null;
  const mi = args.indexOf('--mehr');
  const more = mi >= 0 && args.splice(mi, 1);
  const [q, id] = args;
  // Mit wissenschaftlichem Namen zuerst die Naturdatenbanken, sonst zuerst NASA und Wikimedia
  const sources = more ? [[hubble, 2], [webb, 2], [eso, 2], [smithsonian, 3], [loc, 2]]
    : taxon ? [[inaturalist, 3], [gbif, 2], [commons, 2], [nasa, 1]] : [[nasa, 3], [commons, 3], [inaturalist, 2]];
  const found = [];
  for (const [src, max] of sources) {
    try { found.push(...await src(q, taxon, max)); } catch (e) { console.error(`${src.name}: ${e.message}`); }
  }
  fs.mkdirSync('images/candidates', { recursive: true });
  const result = [];
  for (const img of found) {
    const file = `images/candidates/${id}-${result.length + 1}.jpg`;
    try {
      const res = await fetch(img.url, { headers: UA });
      if (!res.ok || !/^image\//.test(res.headers.get('content-type') || '')) throw new Error(res.status);
      fs.writeFileSync(file, Buffer.from(await res.arrayBuffer()));
      result.push({ file, ...img });
    } catch (e) { console.error(`Download fehlgeschlagen: ${img.url}`); }
  }
  console.log(JSON.stringify(result, null, 2));
})();
