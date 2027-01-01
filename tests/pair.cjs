const fs = require('node:fs'), assert = require('node:assert/strict');
const {collect,page}=require('../examples/news.cjs');
const read = name => fs.readFileSync(process.argv[2]+'/application/'+name,'utf8');
const worker = JSON.parse(read('worker.json')).map(read).join('\n;\n');
const skillPackage=new Function(worker+'\nreturn skillPackage')();
// Replace only the device transport. Production discovery, dispatch and data tools run unchanged.
function connect(active, getLive=()=>active) {
  const skills = Object.entries(active).filter(([path])=>path.endsWith('/skill.json')).map(([,raw])=>{
    const spec=JSON.parse(raw);
    return {...spec,tools:Object.keys(spec.tools)};
  });
  const prompt=frame=>{
    const request=JSON.parse(frame);
    assert.deepEqual(request,{op:'skill',namespace:'application_service',action:'assets',scope:'active'});
    const source=getLive();
    return JSON.stringify({value:{ok:true,assets:source,source}});
  };
  return new Function('prompt','skills',worker+'\nsession={state:skillState({skills})}; return skillAction;')(prompt,skills);
}
const result={};
for(const key of ['first','second','disabled','removed','reenabled','incompatible']){
  const active=JSON.parse(fs.readFileSync(key+'.json'));
  if(key==='first')skillPackage(active,'application_service').validate();
  const snapshot=collect(connect(active));
  if(key==='first'){
    const current=JSON.parse(fs.readFileSync('second.json'));
    for (const replacement of [{},current]) {
      const stale=connect(active,()=>replacement);
      assert.throws(()=>stale({action:'run',namespace:'application_service',name:'sources',args:{}}));
      assert.equal(collect(stale).feeds.length,0);
    }
  }
  result[key]=snapshot;
  console.log(key,snapshot.status,snapshot.version||'-');
  if(process.argv[3])fs.writeFileSync(process.argv[3]+'/'+key+'.html',page(snapshot));
}
assert.equal(result.first.status,'ready');
assert.equal(result.first.feeds[0].items[0].url,'https://arts.example.org/studio');
assert.equal(result.first.feeds[1].items.length,2);
assert.equal(result.second.status,'partial');
assert.equal(result.second.feeds[0].items[0].title,'Design archive reopens');
assert.equal(result.second.feeds[1].items.length,0);
assert.deepEqual(result.reenabled,result.second);
for(const key of ['disabled','removed','incompatible']){
  assert.deepEqual(result[key].feeds,[]);
  assert(!page(result[key]).includes('archive reopens'));
}
assert.equal(result.incompatible.status,'upgrade_required');
assert(!page({feeds:[{source:'a',status:'ok',items:[{title:'<script>alert(0)</script>',url:'https://example.org'}]}]}).includes('<script>'));
