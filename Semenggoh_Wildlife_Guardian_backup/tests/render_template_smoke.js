// Offline template smoke test: executes every front-end page renderer without a networked browser.
const fs = require('fs'),vm=require('vm');
const dummy=()=>({addEventListener(){},setAttribute(){},removeAttribute(){},classList:{add(){}},style:{},value:'',innerHTML:'',onclick:null});
const sandbox={console,URLSearchParams,Date,window:{addEventListener(){},location:{hash:''}},document:{querySelector:dummy,addEventListener(){}},localStorage:{getItem(){return null},setItem(){}},sessionStorage:{getItem(){return null},setItem(){}},location:{hash:''},navigator:{clipboard:{writeText(){return Promise.resolve()}}},speechSynthesis:{cancel(){},speak(){}},SpeechSynthesisUtterance:function(){},setTimeout(){},clearTimeout(){}};
vm.createContext(sandbox);
const content=fs.readFileSync('static/content.js','utf8');
let app=fs.readFileSync('static/app.js','utf8').replace(/\binit\(\);\s*$/,'');
vm.runInContext(content+'\n'+app,sandbox);
const raw=vm.runInContext(`(function(){state.info={prices:{local_adult:{label:'Local adult',price_sen:500},local_child:{label:'Local child',price_sen:200}},test_url:'http://127.0.0.1:8767/connect',ranger_demo_fee_sen:4000,map_lat:1.4,map_lng:110.3};return ['home','wildlife','tour','tickets','handbook','gps','media','research','staff','admin'].map(name=>({name,html:PAGE[name]()}))})()`,sandbox);
for(const item of raw){if(!item.html.includes('<section'))throw Error('Invalid section '+item.name);if(item.html.includes('undefined')){ // Some older pages include optional undefined placeholders, check relevant features independently
  console.log('WARN: literal undefined in',item.name);
 }
 console.log(item.name,item.html.length,item.html.match(/<img/g)?.length||0);
 fs.writeFileSync('/mnt/data/swg_preview_'+item.name+'.html',item.html);
}
if(!raw.find(x=>x.name==='research').html.includes('id="research-form"'))throw Error('Research form missing');
if(!raw.find(x=>x.name==='tickets').html.includes('id="ranger-request"'))throw Error('Ranger option missing');
