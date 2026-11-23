import React, { useEffect, useMemo, useRef, useState } from 'react'
import { Fiche } from './Fiche.jsx'

const NUANCE_LABEL = {
  LSOC: 'Parti socialiste', LDVG: 'Divers gauche', LUG: 'Union de la gauche',
  LCOM: 'Parti communiste', LFI: 'La France insoumise', LEXG: 'Extrême gauche',
  LECO: 'Écologistes', LVEC: 'Les Écologistes', LDVC: 'Divers centre', LUC: 'Union du centre',
  LUDI: 'Divers centre (UDI)', LMDM: 'MoDem', LDVD: 'Divers droite', LUD: 'Union de la droite',
  LLR: 'Les Républicains', LREN: 'Renaissance', LREC: 'Reconquête', LUDR: 'UDI et droite',
  LHOR: 'Horizons', LDSV: 'Divers extrême droite',
  LRN: 'Rassemblement national', LEXD: 'Extrême droite', LUXD: 'Divers extrême droite',
  LREG: 'Régionalistes', LDIV: 'Divers',
}

const ORIENT = {
  gauche: '#d64545',
  'extrême droite': '#2d2a4a',
  'droite/centre': '#4a6fc4',
  'autre/div': '#9aa0a6',
}

function colorOrientation(o) {
  return ORIENT[o] || '#c8ccd0'
}

function colorScore(s) {
  if (s == null) return '#c8ccd0'
  const t = Math.max(0, Math.min(1, s / 100))
  const hue = 10 + t * 110
  return `hsl(${hue}, 62%, 48%)`
}

const DEFAULT_W = {
  elect: 35, georisques: 30, climat: 20, vegetation: 15,
}

function computeScore(p, weights) {
  if (p.score_elect == null) return null
  return (p.score_elect * weights.elect
    + (p.georisques ?? 50) * weights.georisques
    + (p.climat ?? 50) * weights.climat
    + (p.vegetation ?? 50) * weights.vegetation) / 100
}

export default function App() {
  const [data, setData] = useState(null)
  const [error, setError] = useState(null)
  const [filters, setFilters] = useState({ q: '', dep: '', orientation: 'tous', minScore: 0, segment: 'tous' })
  const [mode, setMode] = useState('score')
  const [weights, setWeights] = useState(DEFAULT_W)
  const [selected, setSelected] = useState(null)
  const mapRef = useRef(null)

  useEffect(() => {
    fetch('/data/communes.geojson')
      .then((r) => (r.ok ? r.json() : Promise.reject(new Error('GeoJSON introuvable (' + r.status + ')'))))
      .then(setData)
      .catch((e) => setError(e.message))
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

  const segments = useMemo(() => {
    if (!data) return []
    const s = new Set()
    for (const f of data.features) if (f.properties.segment) s.add(f.properties.segment)
    return [...s].sort()
  }, [data])

  const filtered = useMemo(() => {
    if (!data) return []
    return data.features.filter((f) => {
      const p = f.properties
      if (filters.q && !p.nom.toLowerCase().includes(filters.q.toLowerCase())) return false
      if (filters.dep && p.dep !== filters.dep) return false
      if (filters.segment !== 'tous' && p.segment !== filters.segment) return false
      if (filters.orientation !== 'tous') {
        if (filters.orientation === 'gauche') {
          if (p.orientation !== 'gauche') return false
        } else if (p.orientation !== filters.orientation) return false
      }
      const sc = computeScore(p, weights)
      if (filters.minScore > 0 && (sc == null || sc < filters.minScore)) return false
      return true
    })
  }, [data, filters, weights])

  useEffect(() => {
    if (mapRef.current) mapRef.current.setFeatures(filtered, mode)
  }, [filtered, mode])

  const totalScored = useMemo(
    () => (data ? data.features.filter((f) => f.properties.score_elect != null).length : 0),
    [data],
  )

  if (error) return <div className="error">{error}</div>
  if (!data) return <div className="loading">Chargement des données des communes…</div>

  return (
    <div className="app">
      <aside className="sidebar">
        <h1>Communes d'intérêt</h1>
        <p className="muted">{totalScored} communes notées (municipales 2026) · {data.features.length} au total</p>

        <label className="block">
          Recherche
          <input
            type="search"
            placeholder="Nom de commune…"
            value={filters.q}
            onChange={(e) => setFilters({ ...filters, q: e.target.value })}
          />
        </label>

        <label className="block">
          Département
          <select value={filters.dep} onChange={(e) => setFilters({ ...filters, dep: e.target.value })}>
            <option value="">Tous</option>
            {deps.map(([d, l]) => (
              <option key={d} value={d}>{d} — {l}</option>
            ))}
          </select>
        </label>

        <label className="block">
          Orientation municipale
          <select value={filters.orientation} onChange={(e) => setFilters({ ...filters, orientation: e.target.value })}>
            <option value="tous">Toutes</option>
            <option value="gauche">Gauche</option>
            <option value="droite/centre">Droite / centre</option>
            <option value="extrême droite">Extrême droite</option>
            <option value="autre/div">Autres / inconnues</option>
          </select>
        </label>

        {segments.length > 0 && (
          <label className="block">
            Segment
            <select value={filters.segment} onChange={(e) => setFilters({ ...filters, segment: e.target.value })}>
              <option value="tous">Tous</option>
              {segments.map((s) => <option key={s} value={s}>{s}</option>)}
            </select>
          </label>
        )}

        <div className="block">
          <div className="row-between">
            <span>Score minimum</span>
            <strong>{filters.minScore}</strong>
          </div>
          <input
            type="range" min="0" max="100" step="1"
            value={filters.minScore}
            onChange={(e) => setFilters({ ...filters, minScore: Number(e.target.value) })}
          />
        </div>

        <div className="block">
          <label className="inline">
            <input
              type="radio" name="mode" checked={mode === 'score'} onChange={() => setMode('score')}
            /> Score d'adéquation
          </label>
          <label className="inline">
            <input
              type="radio" name="mode" checked={mode === 'orientation'} onChange={() => setMode('orientation')}
            /> Orientation politique
          </label>
        </div>

        <div className="block weights">
          <h2>Pondérations du score</h2>
          {[
            ['elect', 'Vote à gauche'],
            ['georisques', 'Géorisques faibles'],
            ['climat', 'Climat & hygrométrie'],
            ['vegetation', 'Végétation & biodiversité'],
          ].map(([k, label]) => (
            <label key={k} className="row-between">
              <span>{label}</span>
              <input
                type="number" min="0" max="100"
                value={weights[k]}
                onChange={(e) => setWeights({ ...weights, [k]: Number(e.target.value) || 0 })}
              />
            </label>
          ))}
          <button type="button" onClick={() => setWeights(DEFAULT_W)}>Réinitialiser</button>
        </div>

        <p className="muted small">
          Seules les composantes « vote » sont alimentées ; géorisques / climat / végétation
          sont à 50 par défaut (neutres) tant que les couches correspondantes ne sont pas intégrées
          (cf. docs/TODO.md).
        </p>
      </aside>

      <main className="content">
        <Map
          ref={mapRef}
          all={filtered}
          mode={mode}
          onSelect={(f) => setSelected(f)}
        />
        {selected && (
          <Fiche
            p={selected.properties}
            score={computeScore(selected.properties, weights)}
            onClose={() => setSelected(null)}
            nuanceLabel={(n) => NUANCE_LABEL[n] || n}
          />
        )}
      </main>
    </div>
  )
}
