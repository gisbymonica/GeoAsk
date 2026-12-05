/* Map outputs are styled by their output-layer filename, not by display text. */
window.geoRescuePendingLayers=[];
window.addLayer=(url,title,kind)=>{const item={url,title,kind};window.geoRescueMapReady?window.geoRescueMapReady(item):window.geoRescuePendingLayers.push(item)};
require(['esri/Map','esri/views/MapView','esri/layers/GeoJSONLayer','esri/widgets/LayerList','esri/widgets/Home'],(Map,MapView,GeoJSONLayer,LayerList,Home)=>{
 const map=new Map({basemap:'dark-gray-vector'});const view=new MapView({container:'viewDiv',map,center:[-95.39,29.709],zoom:13});
 const flood=new GeoJSONLayer({url:'/sample-data/flood_extent.geojson',title:'Selected flood extent',renderer:{type:'simple',symbol:{type:'simple-fill',color:[14,165,233,.32],outline:{color:'#7dd3fc',width:2.5,style:'short-dot'}}}});map.add(flood);
 flood.when(()=>flood.fullExtent&&view.goTo(flood.fullExtent.expand(1.08),{duration:900}));view.ui.add(new Home({view}),'top-left');view.ui.add(new LayerList({view}),'top-right');
 const home='data:image/svg+xml;utf8,'+encodeURIComponent('<svg xmlns="http://www.w3.org/2000/svg" width="48" height="48" viewBox="0 0 24 24"><path fill="#34d399" stroke="#fff" stroke-width="1.5" d="M3 10.5 12 3l9 7.5v10a1 1 0 0 1-1 1h-5v-6h-6v6H4a1 1 0 0 1-1-1z"/></svg>');
 const hospital={type:'text',text:'H',color:'#fff',font:{family:'Arial',size:14,weight:'bold'},haloColor:'#2563eb',haloSize:4};
 const facility={type:'simple-marker',style:'circle',color:'#ef4444',size:10,outline:{color:'#fff',width:1.5}};
 const shelter={type:'picture-marker',url:home,width:'28px',height:'28px'};
 const polygon={type:'simple-fill',color:[251,191,36,.42],outline:{color:'#fef3c7',width:1.5}};
 window.geoRescueMapReady=({url,title,kind})=>{const key=String(kind||title).toLowerCase();let renderer={type:'simple',symbol:polygon};
   if(key.includes('shelter_candidates')||key.includes('rank_shelter'))renderer={type:'simple',symbol:shelter};
   else if(key.includes('affected_facilities')||key.includes('identify_affected_facilities'))renderer={type:'unique-value',field:'source',defaultSymbol:facility,uniqueValueInfos:[{value:'hospitals',symbol:hospital,label:'Hospitals'},{value:'facilities',symbol:facility,label:'Facilities'}]};
   else if(key.includes('hospital'))renderer={type:'simple',symbol:hospital};
   const layer=new GeoJSONLayer({url,title,popupTemplate:{title:`${title}`,content:'{*}'},renderer});layer.when(()=>console.info(`GeoAsk layer loaded: ${title}`),e=>console.error(`GeoAsk layer failed: ${title}`,e));map.add(layer);
 };
 window.geoRescuePendingLayers.splice(0).forEach(window.geoRescueMapReady);
});
