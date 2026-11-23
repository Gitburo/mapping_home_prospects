import React from 'react'

export function Fiche({ p, score, onClose, nuanceLabel }) {
  return (
    <div className="fiche">
      <button className="close" type="button" onClick={onClose} aria-label="Fermer">✕</button>
      <h2>{p.nom}</h2>
      <p className="muted">{p.dep} — {p.deplab} · code INSEE {p.insee}{p.segment ? ` · ${p.segment}` : ''}</p>

      <div className="scorebox">
        <span className="big">{score == null ? 'n/d' : Math.round(score)}</span>
        <span className="muted">score d'adéquation /(100)</span>
      </div>

      <h3>Municipales 2026</h3>
      <table>
        <tbody>
          {p.nuance ? (
            <>
              <tr><th>Orientation</th><td>{p.orientation}</td></tr>
              <tr><th>Nuance</th><td>{p.nuance} — {nuanceLabel(p.nuance)}</td></tr>
              <tr><th>Liste gagnante</th><td>{p.liste}</td></tr>
              <tr><th>Tête de liste (maire)</th><td>{p.head || '—'}</td></tr>
              <tr><th>Tour décisif</th><td>{p.tour}</td></tr>
              <tr><th>Voix</th><td>{p.voix} ({p.pexpr})</td></tr>
              <tr><th>Sièges</th><td>{p.sieges}</td></tr>
            </>
          ) : (
            <tr><td>{'Commune non notée (< 1 000 hab.)'}</td></tr>
          )}
        </tbody>
      </table>

      {p.wiki && (
        <p>
          <a href={p.wiki} target="_blank" rel="noreferrer">Page Wikipédia de la commune →</a>
        </p>
      )}

      <p className="muted small">
        Prix immobilier (DVF), géorisques, climat/hygrométrie et végétation : couches en cours
        d'intégration (cf. docs/TODO.md — REF-09 à REF-18).
      </p>
    </div>
  )
}
