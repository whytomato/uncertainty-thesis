/* Evaluate the shipped v3.3.6 upload/store functions with controlled transport and clock. */
'use strict';
const fs = require('node:fs');
const path = require('node:path');
const crypto = require('node:crypto');
const vm = require('node:vm');
const assert = require('node:assert/strict');
const {stripTypeScriptTypes} = require('node:module');
const sourceDir = path.resolve(__dirname,'../../data/repositories/2026-11-23-components/immich-web');
const pins = {'file-uploader.ts':'c926fd9cb62307a406eb48112f5648786d24554d','upload.ts':'21929ab1e4796868f454505a7762c567fd6b8bdc',
  'UploadPanel.svelte':'a13c03cabf909ab6faf15987a28796cd02ad6b3d','UploadAssetPreview.svelte':'e5ab7ec28a9c8d04adb32af9b99e015b8f357103'};
function original(name) {
  const content=fs.readFileSync(path.join(sourceDir,name),'utf8').replace(/\r\n/g,'\n').trimEnd()+'\n';
  const got=crypto.createHash('sha1').update('blob '+Buffer.byteLength(content)+'\0'+content).digest('hex');
  assert.equal(got,pins[name]);return content;
}

function writable(value) {
  const listeners=new Set();
  function set(next){value=next;for(const fn of listeners)fn(value);}
  return {set,update(fn){set(fn(value));},subscribe(fn){listeners.add(fn);fn(value);return ()=>listeners.delete(fn);}};
}
function get(store){let value;const stop=store.subscribe(v=>{value=v;});stop();return value;}
function derived(store,fn){return {subscribe(listener){return store.subscribe(x=>listener(fn(x)));}};}
function gate(){let resolve;const promise=new Promise(r=>{resolve=r;});return {resolve,promise};}

const uploader=original('file-uploader.ts');
const store=original('upload.ts');
const card=original('UploadAssetPreview.svelte');
const panel=original('UploadPanel.svelte');
// Link the recorded state and callback to the expressions used by these specific views.
assert.match(card,/uploadAsset\.state === UploadState\.DONE\}\s*<Icon[^>]*asset_uploaded/);
assert.match(panel,/\{#if \$isUploading\}[\s\S]*?out:fade=\{\{ duration: 250 \}\}/);
const callback=panel.match(/onoutroend=\{(\(\) => \{[\s\S]*?\n    \})\}/)[1];
const uploaderCode=stripTypeScriptTypes(uploader.slice(uploader.indexOf('async function fileUploader('))+'\nfileUploader;');
const storeCode=stripTypeScriptTypes(store.slice(store.indexOf('function createUploadStore()'),store.indexOf('export const uploadAssetsStore'))+'\ncreateUploadStore();');

async function trial(mode) {
  const events=[],timers=[],toasts=[];
  const states={PENDING:'pending',STARTED:'started',DONE:'done',DUPLICATED:'duplicate',ERROR:'error'};
  const auth={authenticated:true,isSharedLink:false};
  const st=vm.runInNewContext(storeCode,{writable,derived,UploadState:states,console});
  const pending={};const albumEntered=gate(),albumResume=gate();
  const t=writable(k=>k);
  const fn=vm.runInNewContext(uploaderCode,{uploadAssetsStore:st, UploadState:states,authManager:auth,
    AssetMediaStatus:{Duplicate:'duplicate'},AssetUploadAction:{Reject:'reject'},get,t,FormData,File,
    tick:async()=>{},hashFile:async file=>file.name,checkBulkUpload:async()=>({results:[{action:'accept'}]}),
    asQueryString:()=>'',getBaseUrl:()=>'',handleError:e=>e.message,
    setTimeout:(cb,ms)=>timers.push({cb,ms}),
    addAssetsToAlbums:async()=>{albumEntered.resolve();await albumResume.promise;},
    uploadRequest:async ({data})=>{const n=data.get('assetData').name;pending[n].sent.resolve();return pending[n].reply.promise;}
  });
  const toastManager=Object.fromEntries(['primary','danger','warning'].map(kind=>[kind,(key)=>toasts.push([kind,key])]));
  function snapshot(point) {
    const files=get(st);
    events.push({point,cards:files.map(f=>[f.file.name,f.state]),successCount:get(st.stats).success,
                 panelOpen:get(st.isUploading),notifications:toasts.map(t=>t[1])});
  }
  function begin(name,albumId) {
    const file=new File(['fixture '+name],name,{type:'image/png',lastModified:0});
    pending[name]={sent:gate(),reply:gate()};
    st.addItem({id:name,file});
    return fn({assetFile:file,deviceAssetId:name,albumId});
  }
  async function reply(name,status=201) {
    await pending[name].sent.promise;
    pending[name].reply.resolve({status,data:{id:'asset-'+name,status:'created'}});
  }
  function expire() {
    for(const timer of timers.splice(0)){assert.equal(timer.ms,1000);timer.cb();}
  }
  const first=begin('red.png',mode==='upload-to-album'?'album':undefined);
  const batch=mode.startsWith('batch');
  const second=batch?begin('second.png'):null;
  await pending['red.png'].sent.promise;snapshot('before-upload-response');
  await reply('red.png');
  if(mode==='upload-to-album'){
    await albumEntered.promise;snapshot('album-call-pending');
    assert.equal(get(st.stats).success,1);assert.equal(get(st)[0].state,states.STARTED);
    albumResume.resolve();
  }
  assert.equal(await first,'asset-red.png');snapshot('target-DONE');
  assert.equal(get(st)[0].state,states.DONE);assert.equal(toasts.length,0);
  expire();snapshot('target-removal-timer-executed');
  if(batch) {
    assert.equal(get(st.isUploading),true);assert.equal(toasts.length,0);
    const fail=mode==='batch-second-error';
    await reply('second.png',fail?500:201);await second;snapshot('second-settled');
    if(fail){assert.equal(get(st)[0].state,states.ERROR);st.dismissErrors();}
    else{expire();}
  }
  assert.equal(get(st.isUploading),false);snapshot('panel-can-exit');
  // Invoke the actual exit callback at the transition boundary; no simulated wall-clock latency is reported.
  const onEnd=vm.runInNewContext('('+callback+')',{$stats:get(st.stats),$t:get(t),toastManager,uploadAssetsStore:st});
  onEnd();snapshot('after-panel-outro-callback');
  assert.equal(toasts[0][1],mode==='batch-second-error'?'upload_errors':'upload_success');
  return {mode,events,removalTimerMs:1000};
}
(async()=>{
  const result=[];
  for(const mode of ['single','upload-to-album','batch-second-pending','batch-second-error'])result.push(await trial(mode));
  fs.writeFileSync(process.argv[2],JSON.stringify({pins,runs:result},null,2)+'\n');
})().catch(error=>{console.error(error);process.exitCode=1;});

