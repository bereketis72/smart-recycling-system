(function(root){
  'use strict';
  const reasons={accepted:'Ayrıldı',low_score:'Model skoru düşük',uncertain_prediction:'Model sonucu belirsiz',bin_full:'Bölme dolu',sensor_invalid:'Sensör geçersiz',camera_timeout:'Kamera zaman aşımı',camera_error:'Kamera hatası',not_calibrated:'Kalibrasyon bekliyor',input_not_clear:'Giriş henüz boşalmadı'};
  function ttl(value){return typeof value==='number'&&Number.isFinite(value)?Math.max(0,Math.min(15000,value)):15000;}
  function visibleStatus(status,elapsedMs){
    if(!status)return null;
    const elapsed=Math.max(0,elapsedMs);
    const online=status.online===true&&elapsed<ttl(status.valid_for_ms);
    const bins=(Array.isArray(status.bins)?status.bins:[]).map(bin=>{
      const finite=typeof bin.fill_pct==='number'&&Number.isFinite(bin.fill_pct)&&bin.fill_pct>=0&&bin.fill_pct<=100;
      const expired=!online||(finite&&bin.sensor_ok===true&&bin.stale===false&&elapsed>=ttl(bin.valid_for_ms));
      const valid=finite&&bin.sensor_ok===true&&bin.stale===false&&!expired;
      return {...bin,fill_pct:valid?bin.fill_pct:null,stale:bin.stale===true||expired,
        measurement_state:valid?'valid':['missing','clock_error'].includes(bin.measurement_state)?bin.measurement_state:expired?'stale':bin.measurement_state||'invalid'};
    });
    return {...status,online,bins};
  }
  const api={visibleStatus,reasons};
  root.BtuMonitorState=api;
  if(typeof module!=='undefined'&&module.exports)module.exports=api;
})(typeof globalThis!=='undefined'?globalThis:this);
