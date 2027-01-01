// An optional consumer. Read only from the currently active package set.
const ID = 'application_service';
function collect(dispatch) {
  const manifest = dispatch({action:'list'}).skills.find(entry=>entry.id===ID);
  const empty = status => ({status, feeds:[]});
  if (!manifest) return empty('missing');
  try {
    const info = manifest;
    const read = (name,args) => {
      const reply = dispatch({action:'run',namespace:ID,name,args});
      if (reply.scope!=='active'||reply.skill!==ID||reply.entry!==name) throw Error();
      return reply.result;
    };
    if (info.id !== ID || !/^1\.\d+\.\d+$/.test(info.version)) return empty('upgrade_required');
    const index = read('sources', {});
    if (index.api !== 1 || !Array.isArray(index.sources) || index.sources.length > 8)
      return empty('upgrade_required');
    const feeds = index.sources.map(source => {
      try {
        if (!/^[a-z][a-z0-9_]{0,30}$/.test(source)) throw Error();
        const result = read('headlines', {source});
        if (result.api !== 1 || result.source !== source ||
            !['ok','empty','unavailable'].includes(result.status) ||
            !Array.isArray(result.items) || result.items.length > 8 ||
            (result.status === 'ok') !== Boolean(result.items.length)) throw Error();
        const items = result.items.map(({title,url}) => {
          const link = new URL(url);
          if (!title || typeof title !== 'string' || title.length > 360 ||
              link.protocol !== 'https:' || link.username || link.password || link.search || link.hash)
            throw Error();
          return {title, url:link.href};
        });
        return {source,status:result.status,items};
      } catch { return {source,status:'unavailable',items:[]}; }
    });
    return {version:info.version,status:feeds.some(f=>f.status==='unavailable')?'partial':'ready',feeds};
  } catch { return empty('invalid'); }
}

const escape = text => text.replaceAll('&','&amp;').replaceAll('<','&lt;').replaceAll('>','&gt;');
function page(snapshot) {
  const cards = snapshot.feeds.map(({source,items,status}) =>
    '<section><h2>'+escape(source)+'</h2>' +
    (status==='ok' ? items.map(({title,url})=>'<article>'+escape(title)+'<small>'+
      escape(new URL(url).hostname)+'</small></article>').join('') :
      '<p>'+(status==='empty'?'No stories':'Source unavailable')+'</p>')+'</section>');
  return '<!doctype html><meta name="viewport" content="width=device-width,initial-scale=1">'+
    '<style>body{font:17px system-ui;margin:22px;color:#202020}h1{font:36px Georgia}h2,small{display:block;font:14px system-ui;color:#575757}h2{text-transform:uppercase;letter-spacing:2px}article{border-top:1px solid #ddd;padding:12px 0}small{margin-top:5px}section{margin-top:24px}button{padding:10px 18px;border:1px solid;border-radius:24px;background:white;font:inherit}</style>'+
    '<h1>News</h1><p>Offline snapshot</p>'+
    (cards.length ? '<button onclick="document.querySelectorAll(\'small\').forEach(s=>s.style.display=s.style.display===\'none\'?\'block\':\'none\');this.innerText=this.innerText===\'Hide sources\'?\'Show sources\':\'Hide sources\'">Hide sources</button>'+cards.join('') :
      '<p>News service unavailable</p>');
}
module.exports={collect,page};
