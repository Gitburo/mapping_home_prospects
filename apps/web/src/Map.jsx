import React, { forwardRef, useEffect, useRef } from 'react'
import L from 'leaflet'

const PaneId = 'communes-pane'

const CommunesMap = forwardRef(function CommunesMap({ features, colorFn, tooltipFn, onSelect }, ref) {
  const el = useRef(null)
  const map = useRef(null)
  const layer = useRef(null)
  const byInsee = useRef(new Map())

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
        byInsee.current.set(f.properties.insee, ly)
        ly.bindTooltip(() => tooltipFn(f.properties), {
          sticky: true,
          direction: 'top',
          className: 'commune-tip',
          opacity: 1,
        })
        ly.on('click', () => onSelect(f))
        ly.on('mouseover', () => ly.setStyle({ weight: 1.5, fillOpacity: 0.95 }))
        ly.on('mouseout', () => ly.setStyle({ weight: 0.3, fillOpacity: 0.75 }))
      },
    }).addTo(map.current)
    return () => map.current.remove()
  }, [])

  useEffect(() => {
    if (!layer.current) return
    byInsee.current.clear()
    layer.current.clearLayers()
    layer.current.addData({
      type: 'FeatureCollection',
      features: features.filter((f) => f.geometry),
    })
    layer.current.setStyle((f) => ({
      fillColor: colorFn(f.properties),
      color: '#7d7d7d',
      weight: 0.3,
      fillOpacity: 0.75,
    }))
  }, [features, colorFn])

  useEffect(() => {
    if (ref) ref.current = { flyTo: (insee) => {
      const ly = byInsee.current.get(insee)
      if (ly && map.current) {
        map.current.flyToBounds(ly.getBounds(), { maxZoom: 12, duration: 0.8 })
        ly.fire('mouseover')
      }
    } }
  }, [ref])

  return <div ref={el} className="map" />
})

export default CommunesMap
