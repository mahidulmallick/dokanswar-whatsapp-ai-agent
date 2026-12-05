import sys, json, time; sys.path.insert(0,'/home/claude/tools'); from wa import *
A='8801711000002'; B='8801711000003'
show('A list', say(A,'কি কি পণ্য আছে?'))
show('A voice note (STT->AI buy 2 bags)', voice(A))
log=get(M+'/_log'); stt=[e for e in log if e['p']=='/v1/audio/transcriptions']; print('   STT calls:',len(stt), 'model field ok:', 'mock-whisper' in (stt[0]['raw'] if stt else ''))
print('   voice upload:', [e['p'] for e in log if e['p'].endswith('/media')], [e['json']['audio'] for e in log if isinstance(e.get('json'),dict) and e['json'].get('type')=='audio'])
print('   free tts calls:', len([e for e in log if e['p']=='/translate_tts']))
show('B (separate customer) English', say(B,'what is the weather today?'))
show('B Hindi', say(B,'PANJABI kitna hai?'))
show('B hindi agent', say(B,'प्रतिनिधि'))
show('A mid-order cancel', say(A,'বাতিল'))
# duplicate message id
reset(); p=payload(A,{'type':'text','text':{'body':'হ্যালো'}}); post(N8N+'/webhook/whatsapp',p); post(N8N+'/webhook/whatsapp',p); out=sent(); print('>> duplicate id -> replies:',len(out))
# status-only webhook
reset(); post(N8N+'/webhook/whatsapp',{'object':'whatsapp_business_account','entry':[{'changes':[{'value':{'metadata':{'phone_number_id':'1234567890'},'statuses':[{'id':'x','status':'read'}]}}]}]}); print('>> status webhook -> replies:',len(sent(4)))
# image (unsupported)
reset(); post(N8N+'/webhook/whatsapp',payload(A,{'type':'image','image':{'id':'IMG'}})); show('image', sent())
# AI down -> rules fallback
get(M+'/_mode/down'); show('AI down: "ব্যাগের দাম?"', say(A,'ব্যাগের দাম?')); 
get(M+'/_mode/garbage'); show('AI garbage: "delivery charge koto?"', say(A,'delivery charge koto?')); get(M+'/_mode/ok')
show('A typing indicator sent?', [])
log=get(M+'/_log'); print('   read+typing payloads:', sum(1 for e in log if isinstance(e.get('json'),dict) and e['json'].get('status')=='read'))
