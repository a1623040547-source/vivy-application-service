"""Verify the isolated Android 1303 install, scheduled reads and revocation trace."""
import json
import re
import sys
from pathlib import Path

if not __debug__:
    raise RuntimeError('Run with assertions enabled')
run = Path(sys.argv[1])
wire = run/'wire'
service = 'application_service'


def messages(n):
    return json.loads((wire/f'{n}.json').read_text())['messages']


def pair(n, tool, action=None):
    call, reply = messages(n)[-2:]
    item, = call['tool_calls']
    assert reply['role']=='tool' and item['id']==reply['tool_call_id']
    fn = item['function']
    args = json.loads(fn['arguments'])
    assert fn['name']==tool
    if action:
        assert args['action']==action
    return args, reply['content']


def operation(n, tool, action):
    args, body = pair(n, tool, action)
    return args, json.loads(body)


def invoke(n, source=None):
    args, response = operation(n,'skill_call','run')
    entry = 'headlines' if source else 'sources'
    assert args['namespace']==response['skill']==service
    assert args['args']==dict(name=entry,args={'source':source} if source else {})
    assert response['scope']=='active' and response['entry']==entry
    result = response['result']
    assert result['api']==1
    if source:
        assert result['source']==source and result['status']=='ok' and result['items']
    return result


def schedule(n):
    request, receipt = operation(n,'schedule','create')
    row, = [x for x in receipt['schedules'] if x['id']==receipt['scheduleId']]
    assert row['registered'] and row['state']=='armed' and request['prompt']==row['body']
    return row


ref = (run/'release').read_text().strip()
assert re.fullmatch('[0-9a-f]{40}',ref)
inspect, found = operation(2,'skill_call','inspect_skill')
install, installed = operation(5,'skill_call','install_data')
assert inspect['namespace']==install['namespace']=='skill_creator'
assert inspect['args']['key']==service and inspect['args']['commit']==ref
assert inspect['args']['url']=='https://github.com/a1623040547-source/vivy-application-service'
assert install['args']==dict(inspect['args'],digest=found['data']['digest'])
for reply in (found,installed):
    data=reply['data']
    assert reply['ok'] and data['id']==service and data['commit']==ref
    assert data['digest']==found['data']['digest'] and data['dataOnly'] and not data['hostChanges']
assert data['installed'] and data['enabled']
assert invoke(11)['sources']==['arts','science']
arts,science=invoke(12,'arts'),invoke(13,'science')
assert invoke(8,'science')==science
request,current=operation(15,'vivy_application','create')
assert current['registered'] and current['id']==request['id']=='news_actual'
labels=dict(json.loads((run/'news.json').read_text()))
for item in arts['items']+science['items']:
    assert item['title'] in request['html'] and item['title'] in labels
repeat=schedule(17)
assert repeat['period']==900000
cancel,response=operation(20,'schedule','delete')
assert cancel['id']==repeat['id']==response['scheduleId']
assert not operation(21,'schedule','list')[1]['schedules']
once=schedule(22)
assert messages(23)[-1]['content']==once['body'] and invoke(25,'arts')==arts
assert any(r['id']==once['id'] and r['state']=='done' for r in operation(28,'schedule','list')[1]['schedules'])
old=operation(29,'vivy_application','read')[1]
assert old['revision']==current['revision'] and old['html']==request['html']
for n in (30,36):
    query,body=pair(n,'core_info')
    assert query['member']==service and json.loads(body)['error']=='no_matching_member'
args,denial=pair(31,'skill_call','run')
assert args==pair(8,'skill_call')[0] and denial.startswith('Invalid arguments for skill_call')
refresh=schedule(34)
assert messages(35)[-1]['content']==refresh['body']
before=operation(37,'vivy_application','read')[1]
update,receipt=operation(38,'vivy_application','update')
after=operation(39,'vivy_application','read')[1]
assert before['revision']==old['revision']==update['revision']!=after['revision']==receipt['revision']
assert old['id']==update['id']==after['id'] and after['html']==update['html']
assert 'News service unavailable' in after['html'] and all(i['title'] not in after['html'] for i in arts['items']+science['items'])
assert 'News service unavailable' in dict(json.loads((run/'unavailable.json').read_text()))
done=operation(42,'schedule','list')[1]['schedules']
assert {x['id'] for x in done}=={once['id'],refresh['id']} and all(x['state']=='done' for x in done)
cleanup,removed=operation(43,'vivy_application','remove')
assert cleanup['revision']==after['revision'] and removed['removed']==cleanup['id']==after['id']
assert (run/'after.log').read_text().split()[0] in (run/'install.log').read_text()
print('PASS: controlled public install, active reads, cancellation, scheduled read and disabled refresh')
