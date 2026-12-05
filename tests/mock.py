# Mock of: WhatsApp Graph API, an OpenAI-compatible LLM/STT/TTS server, and Google free TTS.
import json, sys, re, threading
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from urllib.parse import urlparse, parse_qs
LOG=[]
MODE={'llm':'ok'}
class H(BaseHTTPRequestHandler):
    def log_message(self,*a): pass
    def _send(self,code,obj=None,raw=None,ctype='application/json'):
        b=raw if raw is not None else json.dumps(obj,ensure_ascii=False).encode()
        self.send_response(code); self.send_header('Content-Type',ctype); self.send_header('Content-Length',str(len(b))); self.end_headers(); self.wfile.write(b)
    def body(self):
        n=int(self.headers.get('Content-Length') or 0); return self.rfile.read(n) if n else b''
    def do_GET(self):
        u=urlparse(self.path); q=parse_qs(u.query)
        LOG.append({'m':'GET','p':u.path,'q':q,'auth':self.headers.get('Authorization')})
        if u.path=='/_log': return self._send(200,LOG)
        if u.path=='/_reset': LOG.clear(); return self._send(200,{'ok':1})
        if u.path.startswith('/_mode/'): MODE['llm']=u.path.split('/')[-1]; return self._send(200,MODE)
        if u.path=='/graph/v25.0/MEDIA123': return self._send(200,{'url':'http://127.0.0.1:9100/media/MEDIA123.bin','mime_type':'audio/ogg; codecs=opus','id':'MEDIA123'})
        if u.path.startswith('/media/'):
            if self.headers.get('Authorization')!='Bearer TESTTOKEN': return self._send(401,{'error':'bad auth'})
            return self._send(200,raw=b'OggS'+b'\x00'*200,ctype='audio/ogg')
        if u.path=='/translate_tts': return self._send(200,raw=b'\xff\xfb\x90\x00'+('MP3:'+q.get('q',[''])[0]).encode()+b'\x00'*50,ctype='audio/mpeg')
        return self._send(404,{'error':'nf '+u.path})
    def do_POST(self):
        u=urlparse(self.path); raw=self.body(); ct=self.headers.get('Content-Type','')
        entry={'m':'POST','p':u.path,'auth':self.headers.get('Authorization'),'ct':ct.split(';')[0]}
        if 'json' in ct:
            try: entry['json']=json.loads(raw)
            except Exception: entry['raw']=raw[:300].decode('latin1')
        else: entry['raw']=raw[:600].decode('utf8','replace')
        LOG.append(entry)
        if re.match(r'/graph/v25\.0/\d+/messages',u.path):
            if self.headers.get('Authorization')!='Bearer TESTTOKEN': return self._send(401,{'error':{'message':'Invalid OAuth access token'}})
            return self._send(200,{'messaging_product':'whatsapp','messages':[{'id':'wamid.OUT'}]})
        if re.match(r'/graph/v25\.0/\d+/media',u.path): return self._send(200,{'id':'UPLOADED_MEDIA_1'})
        if u.path=='/v1/chat/completions':
            if self.headers.get('Authorization')!='Bearer LLMKEY': return self._send(401,{'error':{'message':'bad key'}})
            if MODE['llm']=='down': return self._send(500,{'error':'down'})
            msgs=entry['json']['messages']; last=msgs[-1]['content'].split("Customer's last message:")[-1]
            if MODE['llm']=='garbage': c='Sure! I think the user wants something.'
            elif 'ব্যাগ' in last and 'দুটো' in last: c='```json\n{"intent":"buy","sku":"BAG-03","qty":2,"lang":"bn","answer":""}\n```'
            elif 'ব্যাগ' in last: c='{"intent":"info","sku":"BAG-03","qty":null,"lang":"bn","answer":""}'
            elif 'weather' in last.lower(): c='{"intent":"other","sku":"","qty":null,"lang":"en","answer":"I can only help with our shop. Would you like to see our products?"}'
            elif 'সালাম' in last: c='<think>greeting</think>{"intent":"greet","sku":"","qty":null,"lang":"bn","answer":"ওয়ালাইকুম আসসালাম! কী সাহায্য করতে পারি?"}'
            else: c='{"intent":"unknown","sku":"","qty":null,"lang":"bn","answer":""}'
            return self._send(200,{'choices':[{'message':{'role':'assistant','content':c}}]})
        if u.path=='/v1/audio/transcriptions':
            if self.headers.get('Authorization')!='Bearer LLMKEY': return self._send(401,{'error':'bad key'})
            ok=('filename="voice.ogg"' in entry['raw']) and ('OggS' in entry['raw'])
            return self._send(200 if ok else 400,{'text':'আমি লেদার ব্যাগ দুটো নিতে চাই'} if ok else {'error':'invalid file'})
        if u.path=='/v1/audio/speech': return self._send(200,raw=b'\xff\xfbAPI-MP3'+b'\x00'*400,ctype='audio/mpeg')
        return self._send(404,{'error':'nf'})
ThreadingHTTPServer(('127.0.0.1',9100),H).serve_forever()
