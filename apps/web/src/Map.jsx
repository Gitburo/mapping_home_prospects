import React, { forwardRef, useEffect, useRef } from 'react'
import L from 'leaflet'

const PaneId = 'communes-pane'

const Map = forwardRef(function Map({ all, mode, onSelect }, ref) {
  const el = useRef(null)
  const map = useRef(null)
  const layer = useRef(null)

  useEffect(() => {
    map.current = L.map(el.current, {
      center: [46.6, 2.4],
      zoom: 6,
      minZoom: 5,
      preferCanvas: true,
      zoomControl: true,
    })
    L.tileLayer('https://tile.openstreetmap.org/{z}/{x}/{y}.png', {
      maxZoom: 18,
      attribution: '&copy; OpenStreetMap',
    }).addTo(map.current)
    map.current.createPane(PaneId).style.zIndex = 350
    layer.current = L.geoJSON(null, {
      pane: PaneId,
      style: () => ({ weight: 0.3, color: '#7d7d7d', fillOpacity: 0.75 }),
      onEachFeature: (f, ly) => {
        ly.on('click', () => onSelect(f))
        ly.on('mouseover', () => ly.setStyle({ weight: 1.5, fillOpacity: 0.95 }))
        ly.on('mouseout', () => ly.setStyle({ weight: 0.3, fillOpacity: 0.75 }))
      },
    }).addTo(map.current)
    return () => map.current.remove()
  }, [])

  function fillColor(p, currentMode) {
    if (currentMode === 'orientation') {
      const c = {
        gauche: '#d64545',
        'extrême droite': '#2d2a4a',
        'droite/centre': '#4a6fc4',
        'autre/div': '#9aa0a6',
      }
      return c[p.orientation] || '#c8ccd0'
    }
    if (p.score_elect == null) return '#c8ccd0'
    const t = Math.max(0, Math.min(1, p.score_elect / 100))
    return `hsl(${10 + t * 110}, 62%, 48%)`
  }

  function setFeatures(features, currentMode) {
    layer.current.clearLayers()
    layer.current.addData({
      type: 'FeatureCollection',
      features: features.filter((f) => f.geometry),
    })
    layer.current.setStyle((f) => ({
      fillColor: fillColor(f.properties, currentMode),
      color: '#7d7d7d',
      weight: 0.3,
      fillOpacity: 0.75,
    }))
  }

  useEffect(() => {
    ref.current = { setFeatures }
  }, [mode, all])

  return <div ref={el} className="map" />
})

export default Map
