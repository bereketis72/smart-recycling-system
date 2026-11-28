const fs=require('fs'),vm=require('vm'),assert=require('assert');
const html=fs.readFileSync('web/servo.html','utf8');
const buttons=[...html.matchAll(/<button data-action="([^"]+)"([^>]*)>/g)].map(m=>({dataset:{action:m[1]},id:m[1]==='stop'?'stop':'',disabled:m[2].includes('disabled'),addEventListener(_,fn){this.click=fn}}));
const elements=Object.fromEntries(['status','phase','calibration'].map(id=>[id,{textContent:''}]));
const health={setup_reset:true,service:'btu-servo',serial_port:'FAKE',lid_cycles:true,lid_cycle_version:3,lid_small_steps:true,lid_presets:true,bin_presets:true,pulse_targets:true,lid_calibrated:false,lid_trim_us:1000,lid_trim_valid:false,lid_close_us:1000,phase:'idle',last:'test'};
const actions=[];
const context={document:{getElementById:id=>elements[id],querySelectorAll:()=>buttons},location:{protocol:'http:'},setInterval:()=>1,clearInterval:()=>{},fetch:async(url,opts)=>{if(opts){const action=JSON.parse(opts.body).action;actions.push(action);if(action==='trim_close'){health.lid_trim_us=975;health.lid_trim_valid=true;}if(action==='save_closed'){health.lid_calibrated=true;health.lid_close_us=975;}return{ok:true,json:async()=>({message:'ok'})}}return{ok:true,json:async()=>({...health})}}};
vm.runInNewContext(html.split('<script>')[1].split('</script>')[0],context);
(async()=>{await new Promise(r=>setImmediate(r));const b=a=>buttons.find(x=>x.dataset.action===a);assert(buttons.filter(x=>x.id!=='stop').every(x=>x.disabled));assert(!b('stop').disabled);assert.deepEqual(actions,[]);console.log('Passive setup UI gates passed with fake fetch; no device/network used.');})().catch(e=>{console.error(e);process.exitCode=1});
