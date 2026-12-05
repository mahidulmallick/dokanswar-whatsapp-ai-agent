# Send fake WhatsApp webhooks to n8n and read what the bot sent back (via the mock Graph API log).
import json, sys, time, urllib.request, urllib.parse
N8N='http://127.0.0.1:5678'; M='http://127.0.0.1:9100'
def get(u):
    with urllib.request.urlopen(u) as f: return json.loads(f.read())
def post(u, obj):
    r=urllib.request.Request(u, data=json.dumps(obj).encode(), headers={'content-type':'application/json'}, method='POST')
    with urllib.request.urlopen(r) as f: return f.status, f.read().decode()
n=[0]
def payload(frm, msg, name='Test Buyer', pnid='1234567890'):
    n[0]+=1
    m={'from':frm,'id':f'wamid.T{time.time_ns()}{n[0]}','timestamp':str(int(time.time()))}; m.update(msg)
    return {'object':'whatsapp_business_account','entry':[{'id':'WABA','changes':[{'field':'messages','value':{'messaging_product':'whatsapp','metadata':{'display_phone_number':'15550000000','phone_number_id':pnid},'contacts':[{'profile':{'name':name},'wa_id':frm}],'messages':[m]}}]}]}
def reset(): get(M+'/_reset')
def sent(wait=6):
    deadline=time.time()+wait; last=None
    while time.time()<deadline:
        log=[e for e in get(M+'/_log') if e['m']=='POST' and e['p'].endswith('/messages') and isinstance(e.get('json'),dict) and e['json'].get('type') in ('text','audio')]
        if log and log==last: return log
        last=log; time.sleep(1.2)
    return last or []
def say(frm, text, **kw):
    reset(); post(N8N+'/webhook/whatsapp', payload(frm, {'type':'text','text':{'body':text}}, **kw)); return sent()
def voice(frm, **kw):
    reset(); post(N8N+'/webhook/whatsapp', payload(frm, {'type':'audio','audio':{'id':'MEDIA123','mime_type':'audio/ogg; codecs=opus','voice':True}}, **kw)); return sent(10)
def show(label, out):
    print('>>', label)
    for e in out:
        j=e['json']; print('   to', j.get('to'), '|', j['type'], '|', (j.get('text') or {}).get('body', j.get('audio')).__str__().replace('\n',' / ')[:400])
