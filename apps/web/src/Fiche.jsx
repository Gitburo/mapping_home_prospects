import React, { useState } from 'react'

const RISQUE_LABEL = {
  inondation: 'Inondation',
  mvt_terrain: 'Mouvement de terrain',
  seisme: 'Séisme',
  feu_foret: 'Feu de forêt',
  industriel: 'Risque industriel',
  transport_matiere_dangereuse: 'Transport de matières dangereuses',
}

function L({ href, children }) {
  return <li><a href={href} target="_blank" rel="noreferrer">{children}</a></li>
}

function hms(min) {
  const m = Math.round(min)
  return Math.floor(m / 60) + ':' + String(m % 60).padStart(2, '0')
}

export default function Panel({ p, score, train, nuanceLabel, blocLabel, onClose }) {
  const [open, setOpen] = useState(true)
  const [side, setSide] = useState('droite')
  if (!open) {
    return (
      <div className={'local_dessus bar ' + (side === 'droite' ? '' : 'gauche')}>
        <strong>{p.nom}</strong>
        <button type="button" onClick={() => setOpen(true)} aria-label="Déplier">⌄</button>
        <button type="button" aria-label="Fermer" onClick={onClose}>✕</button>
      </div>
    )
  }

  const risques = (p.rl || '').split(' ').filter(Boolean)
  const stabRows = [
    ['Municipales 2020', p.m20n, p.m20b],
    ['Présidentielle 2022 (T1, commune)', p.p22c, p.p22b],
    ['Législatives 2022 (circo.)', p.l22n, p.l22b],
    ['Législatives 2024 (député élu)', p.l24n, p.l24b],
  ]

  return (
    <div className={'local_dessus ' + (side === 'droite' ? '' : 'gauche')} id="local_dessus">
      <button type="button" className="local_dessus_fermer" onClick={() => setOpen(false)} aria-label="Replier">⌃</button>
      <button type="button" className="local_dessus_deplacer" onClick={() => setSide(side === 'droite' ? 'gauche' : 'droite')} aria-label="Déplacer">⇄</button>
      <button type="button" className="local_dessus_close" onClick={onClose} aria-label="Fermer">✕</button>

      <div className="local_dessus_info">
        <h4>{p.nom}</h4>
        <p className="muted small">
          {p.dep} — {p.deplab} · INSEE {p.insee}
          {p.pop ? ` · ${Number(p.pop).toLocaleString('fr-FR')} hab.` : ''}
          {p.segment ? ` · secteur ${p.segment}` : ''}
        </p>
        <div className="scorebox">
          <span className="big">{score == null ? '–' : Math.round(score)}</span>
          <span className="muted">score d’adéquation / 100</span>
        </div>
      </div>

      <h4 className="local_soustitre">Municipales 2026</h4>
      <table className="elec-res">
        <tbody>
          {p.nuance ? (
            <>
              <tr><th>Orientation</th><td>{p.orientation}</td></tr>
              <tr><th>Nuance</th><td>{p.nuance} — {nuanceLabel(p.nuance)}</td></tr>
              <tr><th>Liste gagnante</th><td>{p.liste}</td></tr>
              <tr><th>Tête de liste (élue)</th><td>{p.head || '—'}</td></tr>
              <tr><th>Tour décisif</th><td>{p.tour}</td></tr>
              <tr><th>Voix</th><td className="tc_nombre">{p.voix} {p.pexpr ? `(${p.pexpr})` : ''}</td></tr>
              <tr><th>Sièges</th><td className="tc_nombre">{p.sieges}</td></tr>
            </>
          ) : (
            <tr><td>Aucune donnée municipale 2026 (commune &lt; 1 000 hab. ou non renseignée)</td></tr>
          )}
        </tbody>
      </table>

      <h4 className="local_soustitre">Stabilité politique (2020 → 2024)</h4>
      {p.stab != null && p.stab !== '' ? (
        <table className="elec-res">
          <tbody>
            <tr className="th2">
              <th>Scrutin</th><th>Bloc majoritaire</th><th>= 2026 ?</th>
            </tr>
            {stabRows.map(([label, nuance, bloc]) => (
              <tr key={label}>
                <td>{label}</td>
                <td>
                  {nuance
                    ? `${nuance} (${blocLabel(bloc) || 'n/d'})`
                    : <i className="muted">n/d</i>}
                </td>
                <td className="tc_nombre">
                  {nuance && bloc
                    ? (bloc === p.orientation ? '✓' : '✗')
                    : '—'}
                </td>
              </tr>
            ))}
            <tr>
              <th>Concordance</th>
              <td colSpan="2">
                {p.stab}/{p.stabn} scrutins alignés sur le bloc 2026
              </td>
            </tr>
          </tbody>
        </table>
      ) : (
        <p className="muted small">Stabilité non calculée pour cette commune.</p>
      )}

      <h4 className="local_soustitre">Accès train</h4>
      <table className="elec-res">
        <tbody>
          <tr><th>Gare de proximité</th><td>{p.tgn || <i className="muted">n/d</i>}</td></tr>
          <tr><th>Accès à la gare</th><td className="tc_nombre">{p.tak ? p.tak + ' km' : 'n/d'}</td></tr>
          <tr><th>Temps de train depuis Paris</th><td className="tc_nombre">{p.tpm ? hms(Number(p.tpm)) : 'n/d'}</td></tr>
          {train && (
            <tr>
              <th>Temps depuis {train.origin}</th>
              <td className="tc_nombre">{train.total != null ? hms(train.total) : <i className="muted">hors réseau</i>}</td>
            </tr>
          )}
        </tbody>
      </table>

      <h4 className="local_soustitre">Marché immobilier (DVF)</h4>
      {p.dvp ? (
        <table className="elec-res">
          <tbody>
            <tr>
              <th>Prix médian au m² (DVF {p.dvan})</th>
              <td className="tc_nombre">{Number(p.dvp).toLocaleString('fr-FR')} €/m²</td>
            </tr>
            {p.dvpm && <tr><th>Maisons</th><td className="tc_nombre">{Number(p.dvpm).toLocaleString('fr-FR')} €/m²</td></tr>}
            {p.dvpa && <tr><th>Appartements</th><td className="tc_nombre">{Number(p.dvpa).toLocaleString('fr-FR')} €/m²</td></tr>}
            <tr>
              <th>Ventes (fenêtre {p.dvper || 'n/d'})</th>
              <td className="tc_nombre">{p.dvn || 'n/d'}</td>
            </tr>
            {p.dve != null && p.dve !== '' && (
              <tr>
                <th>Évolution moyenne annuelle ({p.dvad} → {p.dvan})</th>
                <td className="tc_nombre">{p.dve} %/an</td>
              </tr>
            )}
          </tbody>
        </table>
      ) : (
        <p className="muted small">
          Prix non disponible : moins de 5 ventes de maisons/appartements par an sur la fenêtre {p.dvper || 'DVF'}.
          Aucune médiane pluriannuelle n&apos;est calculée : les prix fluctuent trop pour qu&apos;un lissage sur l&apos;ensemble de la période soit fiable.
        </p>
      )}

      <h4 className="local_soustitre">Géorisques</h4>
      <table className="elec-res">
        <tbody>
          <tr><th>Zone sismique</th><td>{p.sdl || <i className="muted">n/d</i>}</td></tr>
          <tr><th>Radon</th><td>Classe {p.rdc || 'n/d'} (potentiel 1 = faible, 3 = élevé)</td></tr>
          <tr><th>Retrait-gonflement argiles</th><td>{p.rgal ? `Exposition ${p.rgal.replace('Exposition ', '').toLowerCase()}` : 'n/d'}</td></tr>
          <tr><th>Argiles (BRGM/ClimaScore)</th><td>{p.arc ? `Classe ${p.arc}` : 'n/d'}</td></tr>
          <tr>
            <th>Risques Signalés (GASPAR)</th>
            <td>
              {p.rn ? `${p.rn} type(s) : ${risques.map((r) => RISQUE_LABEL[r] || r).join(', ')}` : 'aucun renseigné'}
            </td>
          </tr>
          <tr><th>PPRn</th><td className="tc_nombre">{p.ppn != null && p.ppn !== '' ? p.ppn : 'n/d'}</td></tr>
          <tr><th>Cat'Nat (arrêtés au total/10 ans)</th><td className="tc_nombre">{p.ctot ?? 'n/d'} / {p.c10 ?? 'n/d'}</td></tr>
          <tr><th>Incendies (2010-2023)</th><td className="tc_nombre">{p.fen ?? 'n/d'}{p.fs ? ` · ${p.fs} ha` : ''}</td></tr>
        </tbody>
      </table>

      <h4 className="local_soustitre">Climat (normales 1991-2020 vs 1961-1990)</h4>
      <table className="elec-res">
        <tbody>
          <tr><th>T° moyenne annuelle</th><td className="tc_nombre">{p.tann} °C</td></tr>
          <tr><th>Évolution T° depuis 1961-1990</th><td className="tc_nombre">+{p.tsh} °C</td></tr>
          <tr><th>Précipitations annuelles</th><td className="tc_nombre">{p.pann} mm</td></tr>
          <tr><th>Évolution précipitations</th><td className="tc_nombre">{p.psh} %</td></tr>
          <tr><th>T° janvier / juillet</th><td className="tc_nombre">{p.tjan} °C / {p.tjul} °C</td></tr>
        </tbody>
      </table>

      <h4 className="local_soustitre">Végétation & biodiversité</h4>
      <p className="small">
        {p.zn === '1'
          ? `Au moins une ZNIEFF de type 1 intersecte la commune (${p.znn} site(s) dans la boîte englobante).`
          : p.zn === '0'
            ? 'Aucune ZNIEFF de type 1 identifiée dans la boîte englobante de la commune.'
            : <span className="muted">n/d (hors métropole ou couche manquante)</span>}
      </p>

      <h4 className="local_soustitre">Forêt (Inventaire forestier · BD Forêt v2)</h4>
      <table className="elec-res">
        <tbody>
          <tr>
            <th>Taux de boisement</th>
            <td className="tc_nombre">{p.ffx != null && p.ffx !== '' ? `${p.ffx} %` : <i className="muted">n/d</i>}</td>
          </tr>
          <tr>
            <th>Surface forestière</th>
            <td className="tc_nombre">
              {p.fha != null && p.fha !== ''
                ? `${Number(p.fha).toLocaleString('fr-FR')} ha${p.fan ? ` (millésime photo ${p.fan})` : ''}`
                : <i className="muted">n/d</i>}
            </td>
          </tr>
          {(p.fff || p.ffc || p.ffm) && (
            <tr>
              <th>Composition (ha)</th>
              <td>
                {[
                  p.fff ? `feuillus ${Number(p.fff).toLocaleString('fr-FR')}` : '',
                  p.ffc ? `conifères ${Number(p.ffc).toLocaleString('fr-FR')}` : '',
                  p.ffm ? `mixtes ${Number(p.ffm).toLocaleString('fr-FR')}` : '',
                ].filter(Boolean).join(' · ')}
              </td>
            </tr>
          )}
          <tr>
            <th>Essences dominantes</th>
            <td>
              {p.fe1
                ? [
                    [p.fe1, p.fep], [p.fe2, p.feq], [p.fe3, p.fer],
                  ].filter(([e]) => e)
                    .map(([e, q]) => `${e} (${Number(q).toLocaleString('fr-FR')} %)`)
                    .join(' · ')
                : <i className="muted">n/d (hors couverture BD Forêt v2 : DROM)</i>}
            </td>
          </tr>
        </tbody>
      </table>

      <h4 className="local_soustitre">Occupation du sol (CES-Bio/THEIA OSO 2023)</h4>
      <table className="elec-res">
        <tbody>
          {[
            ['Naturelle (forêt + prairies + landes + eau)', p.onat],
            ['Artificialisée', p.oart],
            ['Cultures', p.ocul],
            ['Prairies', p.opra],
            ['Forêt', p.ofor],
            ['Vergers, vignes, serres', p.ovvg],
            ['Pelouses, landes ligneuses', p.oplo],
            ['Eau, surfaces minérales', p.oeau],
          ].some(([, v]) => v !== '' && v != null) ? (
            [
              ['Naturelle (forêt + prairies + landes + eau)', p.onat],
              ['Artificialisée', p.oart],
              ['Cultures', p.ocul],
              ['Prairies', p.opra],
              ['Forêt', p.ofor],
              ['Vergers, vignes, serres', p.ovvg],
              ['Pelouses, landes ligneuses', p.oplo],
              ['Eau, surfaces minérales', p.oeau],
            ].filter(([, v]) => v !== '' && v != null).map(([l, v]) => (
              <tr key={l}><th>{l}</th><td className="tc_nombre">{Number(v).toLocaleString('fr-FR')} %</td></tr>
            ))
          ) : (
            <tr><th>Occupation du sol</th><td><i className="muted">n/d (hors couverture OSO : DROM)</i></td></tr>
          )}
        </tbody>
      </table>

      <h4 className="local_soustitre">Cultures déclarées (RPG 2025)</h4>
      {p.rha != null && p.rha !== '' ? (
        <table className="elec-res">
          <tbody>
            <tr>
              <th>Surface agricole déclarée</th>
              <td className="tc_nombre">{Number(p.rha).toLocaleString('fr-FR')} ha{p.rpx !== '' && p.rpx != null ? ` (${Number(p.rpx).toLocaleString('fr-FR')} % de la commune)` : ''}</td>
            </tr>
            <tr>
              <th>Principales cultures</th>
              <td>
                {[
                  [p.rg1, p.rgp], [p.rg2, p.rgq], [p.rg3, p.rgr],
                ].filter(([g]) => g)
                  .map(([g, q]) => `${g} (${Number(q).toLocaleString('fr-FR')} %)`)
                  .join(' · ')}
              </td>
            </tr>
          </tbody>
        </table>
      ) : (
        <p className="small muted">Aucune parcelle RPG 2025 déclarée sur la commune.</p>
      )}

      <h4 className="local_soustitre">Liens officiels</h4>
      <ul className="liens_officiels">
        <L href={`https://www.georisques.gouv.fr/mes-risques/connaitre-les-risques-pres-de-chez-moi/rapport?code_insee=${p.insee}`}>
          Fiche Géorisques de la commune →
        </L>
        {p.wiki && <L href={p.wiki}>Page Wikipédia de la commune →</L>}
        {p.curl && <L href={p.curl}>Fiche climat weatheo de la commune →</L>}
        <L href="https://inpn.mnhn.fr/zone/znieff">INPN — Zones naturelles ZNIEFF →</L>
        <L href="https://www.data.gouv.fr/fr/datasets/bd-foret-r/">
          data.gouv — BD Forêt (couverture et essences forestières) →
        </L>
        <L href="https://entrepot.recherche.data.gouv.fr/dataset.xhtml?persistentId=doi:10.57745/UZ2NJ7">
          data.gouv — CES-Bio/THEIA OSO (occupation du sol 10 m) →
        </L>
        <L href="https://www.data.gouv.fr/fr/datasets/registre-parcellaire-graphique-rpg-contours-des-parcelles-et-ilots-culturaux-et-leur-groupe-de-cultures-majoritaire/">
          data.gouv — Registre Parcellaire Graphique (RPG) →
        </L>
        <L href="https://www.data.gouv.fr/fr/datasets/demandes-de-valeurs-foncieres-geolocalisees/">
          data.gouv — DVF (demandes de valeurs foncières) →
        </L>
        <L href="https://www.data.gouv.fr/fr/datasets/elections-municipales-2026-resultats-du-premier-tour/">
          data.gouv — municipales 2026 (T1) →
        </L>
        <L href="https://www.data.gouv.fr/fr/datasets/elections-municipales-2026-resultats-du-second-tour/">
          data.gouv — municipales 2026 (T2) →
        </L>
        <L href="https://www.georisques.gouv.fr/mes-risques/connaitre-les-risques-pres-de-chez-moi">
          Géorisques — connaître les risques près de chez moi →
        </L>
      </ul>
    </div>
  )
}
