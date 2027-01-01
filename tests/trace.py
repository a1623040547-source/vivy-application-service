"""Check only a synthetic News run. UI observation is a separate gate."""
from pathlib import Path
import json,sys
run,expected=map(Path,sys.argv[1:])
def receipt(n):
    msgs=json.loads((run/'wire'/f'{n}.json').read_text())['messages']
    call,=msgs[-2]['tool_calls']
    assert msgs[-1]['role']=='tool' and msgs[-1]['tool_call_id']==call['id']
    assert call['function']['name']=='vivy_application'
    req=json.loads(call['function']['arguments'])
    assert req['id']=='news_service_test'
    result=json.loads(msgs[-1]['content'])
    assert 'error' not in result
    return req,result

revision=None
for n,key in [(1,'first'),(4,'second'),(7,'disabled')]:
    request,reply=receipt(n)
    assert request['action']==('create' if revision is None else 'update')
    assert request.get('revision')==revision
    assert reply['registered'] and reply['enabled'] and reply['revision']!=revision
    query,read=receipt(n+1)
    assert query['action']=='read' and query['id']==read['id']==reply['id']
    assert read['revision']==reply['revision'] and read['version']==reply['version']
    assert request['html']==read['html']==(expected/(key+'.html')).read_text()
    revision=reply['revision']
request,reply=receipt(10)
assert request['action']=='remove' and request['revision']==revision and reply['removed']==request['id']
print('Verified initial, partial and disabled News snapshots and cleanup')
