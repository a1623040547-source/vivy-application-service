// Exercise the production package interpreter and the static reader without a device or model.
const assert = require('node:assert/strict')
const fs = require('node:fs')
const path = require('node:path')
const vm = require('node:vm')
const [host, service = path.resolve(__dirname, '..')] = process.argv.slice(2)
const html = fs.readFileSync(path.join(__dirname, '../examples/news.html'), 'utf8')
const [, marker] = html.match(/\{\{local:([\w-]+)\}\}/)
const q = JSON.parse(Buffer.from(marker, 'base64url'))
const root = 'application/skills/' + q.skill + '/'
const files = Object.fromEntries(fs.readdirSync(path.join(service,root)).map(n =>
  [root+n,fs.readFileSync(path.join(service,root,n),'utf8')]))
const manifest = JSON.parse(files[root+'skill.json'])
assert.equal(manifest.version,q.version)
const source = ['workspace','extensions','operations','toolkit','skills'].map(n =>
  fs.readFileSync(path.join(host,'application/evolution',n+'.js'),'utf8')).join('\n')
const context = {environment:{register(){},catalog(){return []}},inputs:files,binding:q}
const results = vm.runInNewContext(source+'\nconst pkg=skillPackage(inputs,binding.skill);binding.calls.map(c=>pkg.run(c.name,c.args,{}))',context,{timeout:1200})
const asset = {status:'ok',results,version:q.version,digest:'fixture',flags:0}
function render(data) {
  const nodes=[]
  const element=()=>({append:n=>nodes.push(n),replaceChildren:()=>{nodes.length=0}})
  const script=html.split('<script>')[1].split('</script>')[0].replace('{{local:'+marker+'}}',Buffer.from(JSON.stringify(data)).toString('base64'))
  vm.runInNewContext(script,{document:{querySelector:element,createElement:element},atob,TextDecoder,setTimeout:f=>f()},{timeout:500})
  return nodes
}
const nodes=render(asset)
const shows=(list,title)=>list.some(n=>n.textContent===title)
for (const r of results) {
  assert.ok(r.items.length)
  for (const a of r.items) assert.ok(!html.includes(a.title)&&shows(nodes,a.title))
}
for (const [status,items,expected] of [
  ['empty', [], 'No headlines.'],
  ['unavailable', [], 'Source unavailable.'],
  ['empty', results[0].items, 'Source unavailable.'],
  ['ok', [], 'Source unavailable.']
]) {
  const list=render({...asset,results:[{...results[0],status,items},results[1]]})
  assert.ok(shows(list,expected),status+' should display '+expected)
  assert.ok(!shows(list,results[0].items[0].title))
  assert.ok(shows(list,results[1].items[0].title))
}
const arts=nodes.find(n=>n.textContent==='Hide arts')
const science=nodes.find(n=>n.textContent==='Hide science')
arts.onclick()
science.onclick()
assert.equal(science.href,'vivy-flags:3')
assert.ok(!shows(nodes,results[0].items[0].title)&&!shows(nodes,results[1].items[0].title))
for(const status of ['disabled','missing','version_changed','changed','unavailable','access_required']) {
  const list=render({...asset,status})
  assert.ok(shows(list,'No saved articles are displayed.'))
  for(const r of results)for(const a of r.items)assert.ok(!shows(list,a.title))
}
console.log('PASS reader',results.map(r=>r.items.length),'items, stale data rejected')
