"""Check a controlled on-device local view trace without shipping raw chat requests."""
import json, sys, base64, hashlib
from pathlib import Path
if not __debug__:
    raise RuntimeError("Assertions required")
root=Path(__file__).resolve().parents[1]
run=Path(sys.argv[1])
page=(root/'examples/news.html').read_text()
token=page.split('{{local:')[1].split('}}')[0]
binding=json.loads(base64.urlsafe_b64decode(token+'==='))
def response(i):
    packet=json.loads((run/f'wire/{i}.json').read_text())
    return json.loads(packet['messages'][-1]['content'])
def labels(name):
    return {label for label,bounds in json.loads((run/(name+'.json')).read_text())}
assert binding['version']==response(5)['data']['version']
assert response(5)['data']['id']==binding['skill']
assert response(5)['ok'] and response(5)['data']['dataOnly'] and not response(5)['data']['hostChanges']
assert response(5)['data']['digest']==response(2)['data']['digest']
assert response(14)['registered'] and response(17)['registered']
assert response(14)['id']==response(17)['id']=='news_actual'
assert response(14)['revision']!=response(17)['revision']
command=json.loads((run/'wire/14.json').read_text())['messages'][-2]['tool_calls'][0]['function']
assert command['name']=='vivy_application' and json.loads(command['arguments'])['html']==page
edit=json.loads((run/'wire/17.json').read_text())['messages'][-2]['tool_calls'][0]['function']
args=json.loads(edit['arguments'])
assert edit['name']=='vivy_application' and args['revision']==response(14)['revision']
assert args['find']=='Field edition' and args['replace']=='Morning edition' and 'html' not in args
assert not (run/'offline-reverse.log').read_text().strip()
articles={}
for idx,call in enumerate(binding['calls']):
    receipt=response(10+idx)
    assert receipt['scope']=='active' and receipt['skill']==binding['skill']
    result=receipt['result']
    source=call['args']['source']
    assert result['source']==source and result['api']==1 and result['status']=='ok'
    articles[source]={item['title'] for item in result['items']}
    assert articles[source] and all(title not in page for title in articles[source])
all_titles=articles['arts']|articles['science']
stamp='Application Service '+binding['version']+' · '+response(5)['data']['digest'][:10]
for active in ['first','hidden','updated','restart','restored']:
    assert stamp in labels(active)
assert stamp not in labels('off')
for full in ['first','restored']:
    assert all_titles <= labels(full)
for filtered in ['hidden','updated','restart']:
    visible=labels(filtered)
    assert not articles['arts'] & visible and articles['science'] <= visible and 'Show arts' in visible
assert 'Field edition' in labels('first') and 'Morning edition' in labels('restart')
assert 'Application Service is off.' in labels('off') and not labels('off') & all_titles
assert 'No saved articles are displayed.' in labels('off')
assert (run/'after.log').read_text().split()[0] in (run/'nextinstall.log').read_text()
print('PASS',len(all_titles),'titles, local filtering, revision, restart and revocation',hashlib.sha256(page.encode()).hexdigest())
