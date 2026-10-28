const test=require('node:test');
const assert=require('node:assert/strict');
const {visibleStatus,reasons}=require('../web/monitor_state.js');
function fixture(){return {online:true,valid_for_ms:15000,bins:[{category:'glass',sensor_ok:true,stale:false,fill_pct:40,valid_for_ms:1000,measurement_state:'valid'}]};}
test('local expiry hides a percentage without another server reply',()=>{
 const raw=fixture();assert.equal(visibleStatus(raw,0).bins[0].fill_pct,40);
 assert.equal(visibleStatus(raw,1000).bins[0].fill_pct,null);
 assert.equal(visibleStatus(raw,1000).bins[0].measurement_state,'stale');
 assert.equal(raw.bins[0].fill_pct,40);
});
test('stale or invalid measurements never show their old number',()=>{
 for(const extra of [{stale:true},{sensor_ok:false},{fill_pct:'40'},{fill_pct:NaN}]){
  const raw=fixture();Object.assign(raw.bins[0],extra);
  assert.equal(visibleStatus(raw,0).bins[0].fill_pct,null);
 }
});
test('fresh sensor fault stays distinct from stale and missing',()=>{
 const raw=fixture();Object.assign(raw.bins[0],{sensor_ok:false,fill_pct:null,measurement_state:'invalid',valid_for_ms:0});
 const bin=visibleStatus(raw,0).bins[0];assert.equal(bin.stale,false);assert.equal(bin.measurement_state,'invalid');
});
test('offline state cannot retain a percentage and new sample recovers',()=>{
 const raw=fixture();assert.equal(visibleStatus(raw,15000).online,false);
 assert.equal(visibleStatus(raw,15000).bins[0].fill_pct,null);
 assert.equal(visibleStatus(fixture(),0).bins[0].fill_pct,40);
});
test('explicit missing and bad clocks are retained',()=>{
 for(const state of ['missing','clock_error']){
  const raw=fixture();Object.assign(raw.bins[0],{measurement_state:state,fill_pct:null,stale:true,valid_for_ms:0});
  assert.equal(visibleStatus(raw,0).bins[0].measurement_state,state);
 }
 assert.equal(reasons.uncertain_prediction,'Model sonucu belirsiz');
});
