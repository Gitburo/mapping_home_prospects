import React, { useCallback, useEffect, useMemo, useRef, useState } from 'react'
import Map from './Map.jsx'
import Panel from './Fiche.jsx'

const NUANCE_LABEL = {
  LSOC: 'Parti socialiste', LDVG: 'Divers gauche', LUG: 'Union de la gauche',
  LCOM: 'Parti communiste', LFI: 'La France insoumise', LEXG: 'Extrême gauche',
  LECO: 'Écologistes', LVEC: 'Les Écologistes', LDVC: 'Divers centre', LUC: 'Union du centre',
  LUDI: 'Divers centre (UDI)', LMDM: 'MoDem', LDVD: 'Divers droite', LUD: 'Union de la droite',
  LLR: 'Les Républicains', LREN: 'Renaissance', LREC: 'Reconquête', LUDR: 'UDI et droite',
  LHOR: 'Horizons', LDSV: 'Divers extrême droite',
  LRN: 'Rassemblement national', LEXD: 'Extrême droite', LUXD: 'Divers extrême droite',
  LREG: 'Régionalistes', LDIV: 'Divers', LNC: 'Liste non cadrée',
}

const ORIENT = {
  gauche: '#d64545',
  'extrême droite': '#2d2a4a',
  'droite/centre': '#4a6fc4',
  'autre/div': '#9aa0a6',
}

const BLOC_LABEL = {
  gauche: 'Gauche', centre: 'Centre', droite: 'Droite',
  'extrême droite': 'Extrême droite', 'autre/div': 'Autre / non cadré',
}

const DEFAULT_W = { elect: 35, georisques: 30, climat: 20, vegetation: 15 }

const DEFAULT_P = {
  minScore: 0, stabMin: 0, geoMin: 0, znReq: false,
  tideal: 12, tAnnMin: -15, tAnnMax: 30, pAnnMin: 0, pAnnMax: 3000,
}

const num = (v) => (v === '' || v == null ? null : Number(v))

function climSub(p, prefs) {
  const t = num(p.tann)
  if (t == null) return null
  return Math.max(0, Math.min(100, 100 - Math.abs(t - prefs.tideal) * 6.5))
}

function geoSub(p) {
  return num(p.gsc)
}

function vegSub(p) {
  if (p.zn === '1') return Math.min(100, 50 + (num(p.znn) || 1) * 12)
  if (p.zn === '0') return 15
  return null
}

function electSub(p) {
  return p.score_elect == null ? null : Number(p.score_elect)
}

function computeScore(p, weights, prefs) {
  const parts = [
    [electSub(p), weights.elect],
    [geoSub(p), weights.georisques],
    [climSub(p, prefs), weights.climat],
    [vegSub(p), weights.vegetation],
  ].filter(([v]) => v != null)
  const totW = parts.reduce((s, [, w]) => s + w, 0)
  if (!totW) return null
  return parts.reduce((s, [v, w]) => s + v * w, 0) / totW
}

export default function App() {
  const [data, setData] = useState(null)
  const [error, setError] = useState(null)
  const [mode, setMode] = useState('orientation')
  const [filters, setFilters] = useState({ q: '', dep: '', orientation: 'tous', segment: 'tous' })
  const [weights, setWeights] = useState(DEFAULT_W)
  const [prefs, setPrefs] = useState(DEFAULT_P)
  const [selected, setSelected] = useState(null)
  const [geoLoading, setGeoLoading] = useState(true)
  const mapApi = useRef(null)

  useEffect(() => {
    fetch('/data/communes.geojson')
      .then((r) => (r.ok ? r.json() : Promise.reject(new Error('GeoJSON introuvable (' + r.status + ')'))))
      .then((d) => { setData(d); setGeoLoading(false) })
      .catch((e) => { setError(e.message); setGeoLoading(false) })
  }, [])

  const deps = useMemo(() => {
    if (!data) return []
    const m = new Map()
    for (const f of data.features) {
      const { dep, deplab } = f.properties
      if (dep && !m.has(dep)) m.set(dep, deplab || dep)
    }
    return [...m.entries()].sort((a, b) => a[0].localeCompare(b[0]))
  }, [data])

  const filtered = useMemo(() => {
    if (!data) return []
    const f0 = filters
    return data.features.filter((f) => {
      const p = f.properties
      if (f0.q && !p.nom.toLowerCase().includes(f0.q.toLowerCase())) return false
      if (f0.dep && p.dep !== f0.dep) return false
      if (f0.segment !== 'tous' && p.segment !== f0.segment) return false
      if (f0.orientation !== 'tous' && p.orientation !== f0.orientation) return false
      const sc = computeScore(p, weights, prefs)
      if (prefs.minScore > 0 && (sc == null || sc < prefs.minScore)) return false
      const g = geoSub(p)
      if (prefs.geoMin > 0 && (g == null || g < prefs.geoMin)) return false
      const st = num(p.stab)
      if (prefs.stabMin > 0 && (st == null || st < prefs.stabMin)) return false
      if (prefs.znReq && p.zn !== '1') return false
      const t = num(p.tann)
      if (t != null && (t < prefs.tAnnMin || t > prefs.tAnnMax)) return false
      const pr = num(p.pann)
      if (pr != null && (pr < prefs.pAnnMin || pr > prefs.pAnnMax)) return false
      return true
    })
  }, [data, filters, weights, prefs])

  const colorFn = useCallback((p) => {
    if (mode === 'orientation') return ORIENT[p.orientation] || '#c8ccd0'
    if (mode === 'score') {
      const s = computeScore(p, weights, prefs)
      if (s == null) return '#c8ccd0'
      return `hsl(${10 + Math.max(0, Math.min(1, s / 100)) * 110}, 62%, 48%)`
    }
    if (mode === 'stabilite') {
      const st = num(p.stab)
      if (st == null) return '#e6e8ea'
      return `hsl(${150 - st * 20}, 45%, ${72 - st * 9}%)`
    }
    if (mode === 'georisques') {
      const g = geoSub(p)
      if (g == null) return '#c8ccd0'
      return `hsl(${10 + (g / 100) * 110}, 62%, 48%)`
    }
    if (mode === 'climat') {
      const t = num(p.tann)
      if (t == null) return '#c8ccd0'
      const x = Math.max(0, Math.min(1, (t - -2) / 24))
      return `hsl(${220 - x * 220}, 55%, 50%)`
    }
    return '#c8ccd0'
  }, [mode, weights, prefs])

  const tooltipFn = useCallback((p) => {
    const l = []
    l.push('<strong>' + (p.nom || p.insee) + '</strong> (' + (p.dep || '?') + ')')
    if (p.orientation) l.push(NUANCE_LABEL[p.nuance] || p.nuance || '')
    const s = computeScore(p, weights, prefs)
    if (s != null) l.push('Score : ' + Math.round(s) + '/100')
    if (p.gsc !== '' && p.gsc != null) l.push('Géorisques : ' + p.gsc + '/100')
    if (p.tann != null && p.tann !== '') l.push('T° moy. annuelle : ' + p.tann + ' °C')
    if (p.zn === '1') l.push('ZNIEFF-1 présente')
    return l.join('<br/>')
  }, [weights, prefs])

  const selectAndFly = useCallback((f) => {
    setSelected(f)
    if (mapApi.current?.flyTo) mapApi.current.flyTo(f.properties.insee)
  }, [])

  const searchMatches = useMemo(() => {
    if (!data || !filters.qs || filters.qs.length < 2) return []
    const q = filters.qs.toLowerCase()
    return data.features
      .filter((f) => f.properties.nom && f.properties.nom.toLowerCase().includes(q))
      .slice(0, 12)
  }, [data, filters.qs])

  const scored = useMemo(
    () => (data ? data.features.filter((f) => f.properties.score_elect != null).length : 0),
    [data],
  )

  if (error) return <div className="error">{error}</div>

  const modes = [
    ['orientation', 'Orientation municipale'],
    ['score', 'Score d’adéquation'],
    ['stabilite', 'Stabilité du vote'],
    ['georisques', 'Géorisques'],
    ['climat', 'Climat (T° moy.)'],
  ]

  return (
    <div className="page">
      <h1 className="titre">Où habiter ? Communes d’intérêt — municipales 2026, géorisques, climat & biodiversité</h1>

      <nav className="carte-nav" aria-label="Navigation de la carte">
        <div className="nav-home">‹ Cartes</div>
        <div className="nav-toutes">Communes de France ≥ 1 000 hab. — municipales 2026</div>
        <div className="nav-label">Couleurs :</div>
        {modes.map(([m, label]) => (
          <div key={m} className={'nav-mode' + (mode === m ? ' actif' : '')}>
            <button type="button" onClick={() => setMode(m)}>{label}</button>
          </div>
        ))}
        <div className="nav-compteur">{scored} communes notées<br />{filtered.length} affichées</div>
      </nav>

      <div className="carte-zone">
        {geoLoading ? <div className="loading">Chargement des données des communes…</div> : null}
        <div className="mapwrap">
          <Map
            ref={mapApi}
            features={geoLoading ? [] : filtered}
            colorFn={colorFn}
            tooltipFn={tooltipFn}
            onSelect={(f) => selectAndFly(f)}
          />

          <Reglettes
            weights={weights} setWeights={setWeights}
            prefs={prefs} setPrefs={setPrefs}
            reset={() => { setWeights(DEFAULT_W); setPrefs(DEFAULT_P) }}
            filters={filters} setFilters={setFilters}
            deps={deps}
          />

          {selected && (
            <Panel
              p={selected.properties}
              score={computeScore(selected.properties, weights, prefs)}
              nuanceLabel={(n) => NUANCE_LABEL[n] || n}
              blocLabel={(b) => BLOC_LABEL[b] || b}
              onClose={() => setSelected(null)}
            />
          )}

          <div className="local_bas">
            <input
              type="search"
              placeholder="Rechercher une commune…"
              value={filters.qs || ''}
              onChange={(e) => setFilters({ ...filters, qs: e.target.value })}
            />
            {searchMatches.length > 0 && (
              <ul className="local_bas_results">
                {searchMatches.map((f) => (
                  <li key={f.properties.insee}>
                    <button
                      type="button"
                      onClick={() => {
                        setFilters({ ...filters, qs: '' })
                        selectAndFly(f)
                      }}
                    >
                      {f.properties.nom} <span className="muted">({f.properties.dep})</span>
                    </button>
                  </li>
                ))}
              </ul>
            )}
          </div>
        </div>
      </div>

      <footer className="pied">
        Données ouvertes : résultats élections (
        <a href="https://www.data.gouv.fr/fr/organizations/ministere-de-l-interieur/" target="_blank" rel="noreferrer">ministère de l’Intérieur / data.gouv</a>
        ) ·{' '}
        <a href="https://www.georisques.gouv.fr/" target="_blank" rel="noreferrer">Géorisques</a>{' '}
        (BRGM, GASPAR, BDIFF) · climat{' '}
        <a href="https://weatheo.com/" target="_blank" rel="noreferrer">weatheo / CODELIO</a>{' '}
        (dérivé Météo-France) · ZNIEFF de type 1{' '}
        <a href="https://inpn.mnhn.fr/zone/znieff" target="_blank" rel="noreferrer">INPN / MNHN</a>{' '}
        (WFS IGN). Licence Libre — réutilisation aux conditions des sources.
      </footer>
    </div>
  )
}

function Reglette({ label, value, set, min, max, step = 1, format = (v) => v, neutral }) {
  return (
    <div className="reglette">
      <div className="reglette-head">
        <span>{label}</span>
        <strong>{format(value)}</strong>
      </div>
      <input
        type="range" min={min} max={max} step={step} value={value}
        onChange={(e) => set(Number(e.target.value))}
      />
      {neutral && <span className="reglette-neutral">{neutral}</span>}
    </div>
  )
}

function Reglettes({ weights, setWeights, prefs, setPrefs, reset, filters, setFilters, deps }) {
  const [open, setOpen] = useState(true)
  const setP = (k) => (v) => setPrefs({ ...prefs, [k]: v })
  const setW = (k) => (v) => setWeights({ ...weights, [k]: v })
  const totW = weights.elect + weights.georisques + weights.climat + weights.vegetation

  return (
    <div className={'local_gauche' + (open ? '' : ' ferme')}>
      {open ? (
        <>
          <div className="local_titre">
            <span>Réglettes — pondération & filtres</span>
            <button type="button" onClick={() => setOpen(false)} aria-label="Replier">⌃</button>
          </div>

          <h4 className="local_soustitre">Pondération du score (somme {totW})</h4>
          <Reglette label="Vote municipal (gauche / stabilité)" value={weights.elect} set={setW('elect')} min={0} max={50} />
          <Reglette label="Géorisques faibles" value={weights.georisques} set={setW('georisques')} min={0} max={50} />
          <Reglette label="Climat & hygrométrie" value={weights.climat} set={setW('climat')} min={0} max={50} />
          <Reglette label="Végétation & biodiversité" value={weights.vegetation} set={setW('vegetation')} min={0} max={50} />

          <h4 className="local_soustitre">Filtres — élections</h4>
          <Reglette
            label="Score minimum (0 = pas de filtre)" value={prefs.minScore} set={setP('minScore')} min={0} max={100}
          />
          <Reglette
            label="Stabilité minimale (scrutins concordants, 0 = pas de filtre)"
            value={prefs.stabMin} set={setP('stabMin')} min={0} max={4}
          />
          <label className="inline">
            <input type="checkbox" checked={filters.orientation === 'gauche'}
              onChange={(e) => setFilters({ ...filters, orientation: e.target.checked ? 'gauche' : 'tous' })} />
            {' '}N’afficher que les communes de gauche
          </label>

          <h4 className="local_soustitre">Filtres — géorisques</h4>
          <Reglette
            label="Score géorisques minimum (100 = risque faible ; 0 = pas de filtre)"
            value={prefs.geoMin} set={setP('geoMin')} min={0} max={95}
          />

          <h4 className="local_soustitre">Climat — T° annuelle</h4>
          <Reglette
            label="Température idéale (détermine le sous-score climat)"
            value={prefs.tideal} set={setP('tideal')} min={0} max={25}
            format={(v) => v + ' °C'}
          />
          <Reglette
            label="T° annuelle minimale possible"
            value={prefs.tAnnMin} set={setP('tAnnMin')} min={-15} max={20}
            format={(v) => v + ' °C'}
          />
          <Reglette
            label="T° annuelle maximale possible"
            value={prefs.tAnnMax} set={setP('tAnnMax')} min={0} max={30}
            format={(v) => v + ' °C'}
          />
          <Reglette
            label="Précipitations maximales possibles"
            value={prefs.pAnnMax} set={setP('pAnnMax')} min={300} max={3000} step={50}
            format={(v) => v + ' mm'}
          />

          <h4 className="local_soustitre">Végétation</h4>
          <label className="inline">
            <input type="checkbox" checked={prefs.znReq}
              onChange={(e) => setPrefs({ ...prefs, znReq: e.target.checked })} />
            {' '}Exiger une ZNIEFF de type 1 (à proximité immédiate ou intersectée)
          </label>

          <button type="button" className="reinit" onClick={reset}>Réinitialiser les réglettes</button>

          <h4 className="local_soustitre">Filtres géographiques</h4>
          <label className="block small">
            Département
            <select value={filters.dep} onChange={(e) => setFilters({ ...filters, dep: e.target.value })}>
              <option value="">Tous</option>
              {deps.map(([d, l]) => <option key={d} value={d}>{d} — {l}</option>)}
            </select>
          </label>
        </>
      ) : (
        <button type="button" className="local_gauche_ouvrir" onClick={() => setOpen(true)}>
          ⌄ Réglettes
        </button>
      )}
    </div>
  )
}
