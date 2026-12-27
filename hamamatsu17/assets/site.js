/* NOTE: innerHTML below receives only our own static build-time JSON embedded in this local site (verified CSV/JSON values), never user input. */
(function(){
"use strict";
const H={};
H.fmt=function(v){const n=Number(String(v).replace(/,/g,""));return (v!==""&&isFinite(n))?n.toLocaleString("ja-JP",{maximumFractionDigits:2}):v;};
H.renderTable=function(id,obj){
  const tb=document.getElementById(id); if(!tb) return;
  let h="<thead><tr>";
  obj.headers.forEach(x=>{h+="<th>"+x+"</th>";});
  h+="</tr></thead><tbody>";
  obj.rows.forEach(row=>{h+="<tr>";row.forEach(v=>{h+="<td>"+H.fmt(v)+"</td>";});h+="</tr>";});
  tb.innerHTML=h+"</tbody>";
};
H.renderSeries=function(canvasId,tableId,obj,title){
  const rows=obj.values||[];
  if(canvasId && window.Chart){
    new Chart(document.getElementById(canvasId),{type:obj.type||"bar",
      data:{labels:obj.labels,datasets:[{label:title||obj.title||"",data:rows,borderWidth:2,
        borderColor:"#1f6feb",backgroundColor:"rgba(31,111,235,.5)"}]},
      options:{responsive:true,plugins:{legend:{display:true}},scales:{y:{title:{display:!!obj.unit,text:obj.unit||""}}}}});
  }
  if(tableId){
    const tb=document.getElementById(tableId);
    if(tb){
      let h="<thead><tr><th>"+(obj.label||"項目")+"</th><th>"+(obj.unit||"値")+"</th></tr></thead><tbody>";
      obj.labels.forEach((l,i)=>{h+="<tr><td>"+l+"</td><td>"+H.fmt(rows[i])+"</td></tr>";});
      tb.innerHTML=h+"</tbody>";
    }
  }
};
H.renderGrouped=function(canvasId,tableId,obj){
  if(canvasId && window.Chart){
    new Chart(document.getElementById(canvasId),{type:"bar",
      data:{labels:obj.labels,datasets:obj.series.map(s=>({label:s.label,data:s.data,
        backgroundColor:s.color,borderWidth:1}))},
      options:{responsive:true,plugins:{legend:{display:true}},scales:{y:{beginAtZero:true,max:100,
        title:{display:true,text:"%"}}}}});
  }
  if(tableId){
    const tb=document.getElementById(tableId);
    if(tb){
      let h="<thead><tr><th>行政区</th>";
      obj.series.forEach(s=>{h+="<th>"+s.label+"</th>";});
      h+="</tr></thead><tbody>";
      obj.labels.forEach((l,i)=>{h+="<tr><td>"+l+"</td>";obj.series.forEach(s=>{h+="<td>"+H.fmt(s.data[i])+"</td>";});h+="</tr>";});
      tb.innerHTML=h+"</tbody>";
    }
  }
};
H.baseMap=function(elId,boundary,overlay,color){
  const map=L.map(elId).setView([34.98,137.75],10);
  L.tileLayer("https://cyberjapandata.gsi.go.jp/xyz/pale/{z}/{x}/{y}.png",{attribution:"国土地理院",maxZoom:18}).addTo(map);
  const ly=L.geoJSON(boundary,{style:{color:"#1f6feb",weight:2,fillOpacity:.08},
    onEachFeature:(f,l)=>{l.bindPopup("<b>"+(f.properties.ward||"浜松市")+"</b>");}}).addTo(map);
  try{map.fitBounds(ly.getBounds(),{padding:[18,18]});}catch(e){}
  if(overlay){
    L.geoJSON(overlay,{pointToLayer:(f,ll)=>L.circleMarker(ll,{radius:3,color:color||"#0a7a3d",fillOpacity:.7})}).addTo(map);
  }
  L.control.scale({metric:true,imperial:false}).addTo(map);
  return map;
};
window.HAMAMATSU=H;
})();
