/* Load the ArcGIS map when available; otherwise show local evidence without a basemap. */
(() => {
  const status = document.getElementById('map-status');
  const pending = [];
  let mode = 'loading';
  window.addLayer = (...args) => pending.push(args);
  function fallback() {
    if (mode !== 'loading') return;
    mode = 'fallback';
    status.textContent = 'Local evidence map — no basemap';
    const map = L.map('viewDiv', { attributionControl: false }).setView([29.709, -95.39], 12);
    const add = async (url, title, kind) => {
      try {
        const response = await fetch(url);
        if (!response.ok) throw new Error('Layer unavailable');
        const data = await response.json();
        const isFlood = kind === 'hazard';
        const isShelter = kind.includes('shelter');
        const layer = L.geoJSON(data, {
          style: { color: isFlood ? '#7dd3fc' : '#fcd34d', weight: 2, fillOpacity: .3 },
          pointToLayer: (feature, latlng) => {
            const hospital = feature.properties?.source === 'hospitals';
            if (isShelter || hospital) return L.marker(latlng, { icon: L.divIcon({className:'evidence-marker',html:isShelter?'&#8962;':'H',iconSize:[24,24]}) });
            return L.circleMarker(latlng, {radius:6,color:'#fff',weight:1,fillColor:'#ef4444',fillOpacity:1});
          },
          onEachFeature: (feature, entry) => { const label = document.createElement('span'); label.textContent = feature.properties?.name || title; entry.bindTooltip(label); }
        }).addTo(map);
        if (isFlood && layer.getBounds().isValid()) map.fitBounds(layer.getBounds(), {padding:[30,30]});
      } catch { status.textContent = `Local evidence map — could not load ${title}`; }
    };
    window.addLayer = add;
    add('/sample-data/flood_extent.geojson', 'Flood extent', 'hazard');
    pending.splice(0).forEach(args => add(...args));
  }
  function loadArcGIS() {
    const css=document.createElement('link'); css.rel='stylesheet'; css.href='https://js.arcgis.com/4.30/esri/themes/light/main.css'; document.head.append(css);
    const sdk=document.createElement('script'); sdk.src='https://js.arcgis.com/4.30/';
    sdk.onerror=fallback;
    sdk.onload=()=>{
      if (mode !== 'loading') return;
      const mapScript=document.createElement('script'); mapScript.src='/frontend/map.js';
      mapScript.onerror=fallback;
      mapScript.onload=()=>{ if(mode !== 'loading') return; mode='arcgis'; status.textContent='ArcGIS map'; pending.splice(0).forEach(args=>window.addLayer(...args)); };
      document.body.append(mapScript);
    };
    document.head.append(sdk);
    setTimeout(fallback, 10000);
  }
  try { if (document.createElement('canvas').getContext('webgl2')) loadArcGIS(); else fallback(); } catch { fallback(); }
})();
