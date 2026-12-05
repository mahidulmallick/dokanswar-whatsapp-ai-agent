#!/usr/bin/env python3
"""Generates the importable n8n workflow JSON files. Run: python3 gen.py"""
import json, uuid, os
HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "out")
os.makedirs(OUT, exist_ok=True)
CORE = open(os.path.join(HERE, "core.js"), encoding="utf8").read()
NS = uuid.UUID("6f1c3c1e-2d9b-4a51-9e57-3b1f0a7d2c11")
def nid(name): return str(uuid.uuid5(NS, name))

def node(name, typ, ver, pos, params, **extra):
    n = {"parameters": params, "id": nid(name), "name": name, "type": "n8n-nodes-base." + typ, "typeVersion": ver, "position": pos}
    n.update(extra)
    return n

def code(name, pos, js, mode="runOnceForAllItems", **extra):
    p = {"jsCode": js}
    if mode != "runOnceForAllItems": p["mode"] = mode
    return node(name, "code", 2, pos, p, **extra)

def http(name, pos, method, url, headers=None, json_body=None, multipart=None, timeout=30000, file_response=False, on_error=True):
    p = {"method": method, "url": url, "options": {"timeout": timeout}}
    if headers:
        p["sendHeaders"] = True
        p["headerParameters"] = {"parameters": [{"name": k, "value": v} for k, v in headers]}
    if json_body is not None:
        p["sendBody"] = True; p["specifyBody"] = "json"; p["jsonBody"] = json_body
    if multipart is not None:
        p["sendBody"] = True; p["contentType"] = "multipart-form-data"
        p["bodyParameters"] = {"parameters": multipart}
    if file_response:
        p["options"]["response"] = {"response": {"responseFormat": "file"}}
    extra = {"onError": "continueRegularOutput"} if on_error else {}
    return node(name, "httpRequest", 4.2, pos, p, **extra)

def iff(name, pos, left, op="true"):
    cond = {"options": {"caseSensitive": True, "leftValue": "", "typeValidation": "loose", "version": 2},
            "conditions": [{"id": nid(name + "c"), "leftValue": left, "rightValue": "",
                            "operator": {"type": "boolean", "operation": "true", "singleValue": True}}],
            "combinator": "and"}
    return node(name, "if", 2.2, pos, {"conditions": cond, "looseTypeValidation": True, "options": {}})

def sticky(name, pos, text, w=420, h=300, color=None):
    p = {"content": text, "width": w, "height": h}
    if color: p["color"] = color
    return node(name, "stickyNote", 1, pos, p)

def connect(conns, a, b, out=0, inp=0):
    lst = conns.setdefault(a, {"main": []})["main"]
    while len(lst) <= out: lst.append([])
    lst[out].append({"node": b, "type": "main", "index": inp})

def settings_node(name, pos, fields):
    return node(name, "set", 3.4, pos, {
        "mode": "manual", "includeOtherFields": True, "include": "all", "options": {},
        "assignments": {"assignments": [{"id": nid(name + k), "name": k, "value": v, "type": "string"} for k, v in fields]}})

# ------------------------------------------------------------------------------------------
# WORKFLOW 1 — WhatsApp agent that runs fully inside n8n
# ------------------------------------------------------------------------------------------
S = "⚙️ Settings"
SETTINGS = [
    ("WA_ACCESS_TOKEN", ""),                       # Meta > WhatsApp > API Setup > Access token
    ("WA_VERIFY_TOKEN", "dokanswar-verify-2026"),  # যেকোনো গোপন শব্দ; Meta webhook-এ একই শব্দ দেবেন
    ("GRAPH_API_URL", "https://graph.facebook.com/v25.0"),
    ("AI_BASE_URL", ""),       # যেকোনো OpenAI-compatible সার্ভিসের Base URL (খালি = AI ছাড়া নিয়মভিত্তিক মোড)
    ("AI_API_KEY", ""),
    ("AI_MODEL", ""),
    ("STT_BASE_URL", ""),      # খালি রাখলে AI_BASE_URL ব্যবহার হবে
    ("STT_API_KEY", ""),       # খালি রাখলে AI_API_KEY ব্যবহার হবে
    ("STT_MODEL", ""),
    ("VOICE_REPLY", "auto"),   # auto = ভয়েস পেলে ভয়েসে উত্তর, always = সবসময়, off = শুধু লেখা
    ("TTS_MODE", "free"),      # free = চাবি ছাড়া টেস্ট কণ্ঠ, api = যেকোনো OpenAI-compatible /audio/speech
    ("TTS_BASE_URL", ""), ("TTS_API_KEY", ""), ("TTS_MODEL", ""), ("TTS_VOICE", ""),
    ("FREE_TTS_URL", "https://translate.google.com/translate_tts"),
    ("ADMIN_PIN", ""),         # প্রোফাইল ফর্ম ও অর্ডার পেজের পিন (কমপক্ষে ৬ অক্ষর)
    ("OWNER_ALERTS", "on"),
]
CFG_KEYS = [k for k, _ in SETTINGS]

PAGE_JS = r"""const esc = s => String(s ?? '').replace(/[&<>"']/g, c => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;' }[c]));
const page = (title, body, status = 200) => [{ json: { status, html: `<!doctype html><html lang="bn"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>${esc(title)}</title><style>body{font-family:system-ui,'Noto Sans Bengali',sans-serif;max-width:980px;margin:24px auto;padding:0 14px;color:#1d2b24;background:#f7faf8}h1{font-size:22px}h2{font-size:17px;margin-top:28px;border-bottom:2px solid #1f7a4d;padding-bottom:4px}table{border-collapse:collapse;width:100%;font-size:14px;background:#fff}td,th{border:1px solid #d5e2da;padding:6px 8px;text-align:left;vertical-align:top}th{background:#e8f3ec}pre{background:#fff;border:1px solid #d5e2da;padding:10px;white-space:pre-wrap}.warn{background:#fff4e5;border:1px solid #f0b46a;padding:10px;border-radius:6px}.ok{background:#e9f7ef;border:1px solid #7cc49a;padding:10px;border-radius:6px}label{display:block;margin-top:14px;font-weight:600}input,select,textarea{width:100%;box-sizing:border-box;padding:9px;border:1px solid #b9cfc2;border-radius:6px;font:inherit;background:#fff}textarea{min-height:90px}small{color:#5b6f63;font-weight:400}button{margin-top:18px;background:#1f7a4d;color:#fff;border:0;padding:11px 22px;border-radius:6px;font:inherit;font-weight:600;cursor:pointer}a{color:#1f7a4d}</style></head><body>${body}</body></html>` } }];
const NEEDPIN = () => page('PIN দরকার', `<h1>⚠️ ADMIN_PIN সেট করা নেই</h1><p class="warn">n8n-এ <b>⚙️ Settings</b> নোডে <b>ADMIN_PIN</b>-এ কমপক্ষে ৬ অক্ষরের একটি গোপন পিন লিখুন, Save ও Publish করুন। তারপর ঠিকানার শেষে <code>?pin=আপনার_পিন</code> যোগ করে খুলুন।</p>`, 403);
const BADPIN = () => page('ভুল পিন', '<h1>ভুল বা অনুপস্থিত পিন</h1><p>ঠিকানার শেষে <code>?pin=আপনার_পিন</code> দিন (Settings-এর ADMIN_PIN)।</p>', 403);
"""

ROUTER = r"""// কোন ট্রিগার থেকে এসেছে তা ঠিক করে: WhatsApp verify / WhatsApp message / admin page / profile form
const it = $input.first().json;
const KEYS = %s;
const cfg = {};
for (const k of KEYS) cfg[k] = String(it[k] ?? '').trim();
cfg.GRAPH_API_URL = (cfg.GRAPH_API_URL || 'https://graph.facebook.com/v25.0').replace(/\/+$/, '');
const sdk = $getWorkflowStaticData('global');
if (!cfg.AI_API_KEY && sdk.aiKey) cfg.AI_API_KEY = sdk.aiKey;   // প্রোফাইল ফর্মে দেওয়া চাবি
const q = it.query || {};
const url = String(it.webhookUrl || '');
let route = 'ignore';
const out = { cfg };
if (url.includes('dokan-profile')) {
  const b = it.body || {};
  if (b && typeof b === 'object' && b.business !== undefined) { route = 'profile_save'; out.form = b; }
  else { route = 'profile_form'; out.pin = String(q.pin || ''); }
} else if (url.includes('dokan-demo-tts')) {
  route = 'demo_tts'; out.q = String(q.q || '').slice(0, 200); out.tl = ['bn', 'hi', 'en'].includes(q.tl) ? q.tl : 'bn';
} else if (url.includes('dokan-demo-chat')) {
  route = 'demo_chat'; out.chat = it.body || {};
} else if (url.includes('dokan-demo')) {
  route = 'demo_page';
} else if (url.includes('dokan-admin')) {
  route = 'admin'; out.pin = String(q.pin || '');
} else if (q['hub.mode'] !== undefined || (q.hub && q.hub.mode !== undefined)) {
  route = 'verify';
  const mode = q['hub.mode'] ?? q.hub?.mode, token = q['hub.verify_token'] ?? q.hub?.verify_token, ch = q['hub.challenge'] ?? q.hub?.challenge;
  const ok = mode === 'subscribe' && cfg.WA_VERIFY_TOKEN && token === cfg.WA_VERIFY_TOKEN;
  out.status = ok ? 200 : 403; out.text = ok ? String(ch ?? '') : 'Verify token mismatch';
} else if (it.body && it.body.object) {
  route = 'message'; out.body = it.body;
}
out.route = route;
return [{ json: out }];
""" % json.dumps(CFG_KEYS)

PARSE = r"""// WhatsApp-এর webhook থেকে আসল মেসেজ বের করে। একই মেসেজ দুইবার এলে বাদ দেয়।
const r = $input.first().json;
const sd = $getWorkflowStaticData('global');
sd.seen = sd.seen || [];
const out = [];
for (const e of r.body.entry || []) for (const ch of e.changes || []) {
  const v = ch.value || {};
  if (!Array.isArray(v.messages)) continue;            // delivery/read status — উত্তর লাগবে না
  const pnid = String(v.metadata?.phone_number_id || '');
  const names = {};
  for (const c of v.contacts || []) names[c.wa_id] = c.profile?.name || '';
  for (const m of v.messages) {
    if (!m.id || sd.seen.includes(m.id)) continue;
    sd.seen.push(m.id);
    if (m.timestamp && Date.now() / 1000 - Number(m.timestamp) > 3600) continue;   // ১ ঘণ্টার পুরনো
    let type = 'unsupported', text = '', audioId = '';
    if (m.type === 'text') { type = 'text'; text = m.text?.body || ''; }
    else if (m.type === 'audio') { type = 'audio'; audioId = m.audio?.id || ''; }
    else if (m.type === 'interactive') { type = 'text'; text = m.interactive?.button_reply?.title || m.interactive?.list_reply?.title || ''; }
    else if (m.type === 'button') { type = 'text'; text = m.button?.text || ''; }
    out.push({ json: { cfg: r.cfg, pnid, from: String(m.from), name: names[m.from] || '', msgId: m.id, type, text: String(text).slice(0, 1500), audioId } });
  }
}
sd.seen = sd.seen.slice(-500);
return out;
"""

DOWNLOAD = r"""// WhatsApp থেকে ভয়েস ফাইল নামায় (voice.ogg)। সমস্যা হলে error লিখে এগিয়ে যায়।
const out = [];
for (const [i, item] of $input.all().entries()) {
  const m = item.json, cfg = m.cfg;
  try {
    const meta = await this.helpers.httpRequest({ method: 'GET', url: `${cfg.GRAPH_API_URL}/${m.audioId}`, headers: { Authorization: `Bearer ${cfg.WA_ACCESS_TOKEN}` }, json: true });
    const raw = await this.helpers.httpRequest({ method: 'GET', url: meta.url, headers: { Authorization: `Bearer ${cfg.WA_ACCESS_TOKEN}` }, encoding: 'arraybuffer' });
    const bin = await this.helpers.prepareBinaryData(Buffer.from(raw), 'voice.ogg', 'audio/ogg');
    out.push({ json: { ok: true }, binary: { data: bin }, pairedItem: { item: i } });
  } catch (e) {
    out.push({ json: { ok: false, error: 'voice download failed: ' + (e.message || e) }, pairedItem: { item: i } });
  }
}
return out;
"""

PREPARE = CORE + r"""
// ---- Prepare: দোকানের প্রোফাইল + কথোপকথন লোড করে, AI-কে কী পাঠাবে তা তৈরি করে ----
const m = $('Parse Message').item.json;
const cfg = m.cfg;
let text = m.text || '', voiceFail = false, sttNote = '';
if (m.type === 'audio') {
  text = String($json.text || '').trim().slice(0, 1500);
  if (!text) { voiceFail = true; sttNote = JSON.stringify($json.error || $json).slice(0, 300); }
}
const sd = $getWorkflowStaticData('global');
const profile = (sd.profiles && (sd.profiles[m.pnid] || sd.profiles.default)) || DEMO_PROFILE;
const st0 = sd.sessions && sd.sessions[m.pnid + ':' + m.from];
const st = (st0 && Date.now() - (st0.updated || 0) < 24 * 3600 * 1000) ? st0 : newSession(profile.lang || 'bn');
const base = String(cfg.AI_BASE_URL || '').trim().replace(/\/+$/, '');
const s = norm(text);
const needAI = !!(base && cfg.AI_MODEL && text && !voiceFail && m.type !== 'unsupported' && st.stage === 'browse' && !CONFIRM.has(s) && !CANCEL.has(s) && !AGENT.has(s));
const hist = (st.history || []).slice(-6).map(h => `Customer: ${h.u}\nShop: ${h.a}`).join('\n');
const user = (hist ? `Conversation so far:\n${hist}\n\n` : '') + `Customer's last message: ${text}`;
const aiBody = { model: cfg.AI_MODEL, temperature: 0.2, max_tokens: 400,
  messages: [{ role: 'system', content: systemPrompt(profile, st.stage) }, { role: 'user', content: user }] };
return { json: { m, text, voiceFail, sttNote, needAI, aiUrl: base + '/chat/completions', aiKey: cfg.AI_API_KEY || 'none', aiBody } };
"""

BRAIN = CORE + r"""
// ---- Brain: AI-এর প্রস্তাব যাচাই করে, অর্ডারের ধাপ চালায়, সব কিছু সংরক্ষণ করে ----
const P = $('Prepare').item.json, m = P.m, cfg = m.cfg;
const sd = $getWorkflowStaticData('global');
sd.profiles = sd.profiles || {}; sd.sessions = sd.sessions || {}; sd.orders = sd.orders || []; sd.leads = sd.leads || [];
const pkey = sd.profiles[m.pnid] ? m.pnid : 'default';
if (!sd.profiles[pkey]) sd.profiles[pkey] = JSON.parse(JSON.stringify(DEMO_PROFILE));
const profile = sd.profiles[pkey];
const key = m.pnid + ':' + m.from;
let st = sd.sessions[key];
if (!st || Date.now() - (st.updated || 0) > 24 * 3600 * 1000) st = newSession(profile.lang || 'bn');
const isNew = !(st.history && st.history.length);
const catalog = profile.products || [];
let sug = null, aiNote = '';
if (P.needAI) {
  const content = $json?.choices?.[0]?.message?.content;
  sug = parseAI(content, catalog, st.lang);
  if (!sug) aiNote = $json.error ? 'AI error: ' + JSON.stringify($json.error).slice(0, 300) : 'AI reply was not JSON: ' + String(content).slice(0, 200);
}
const rl = rules(P.text, catalog, st.last, st.lang);
if (!sug) sug = rl;
else {
  if (!sug.sku && rl.sku && (sug.intent === 'info' || sug.intent === 'buy')) sug.sku = rl.sku;
  if (sug.intent === 'unknown' && rl.intent !== 'unknown') sug = { ...rl, qty: sug.qty };   // AI বুঝতে না পারলে নিয়ম
  if (/[\u0980-\u09ff]/.test(P.text)) sug.lang = 'bn'; else if (/[\u0900-\u097f]/.test(P.text)) sug.lang = 'hi';   // লিপি দেখে ভাষা নিশ্চিত
}
if (isNew && st.stage === 'browse' && ['unknown', 'other'].includes(sug.intent) && !sug.answer) sug.intent = 'greet';
let res;
if (P.voiceFail) res = { reply: say(st.lang, 'voice_fail'), order: null, lead: null };
else if (m.type === 'unsupported') res = { reply: say(st.lang, 'unsupported'), order: null, lead: null };
else res = respond(profile, st, P.text, sug, { from: m.from, name: m.name });
const reply = res.reply.slice(0, 4000);
st.history = (st.history || []).concat([{ u: P.text || '[' + m.type + ']', a: reply }]).slice(-8);
st.updated = Date.now();
sd.sessions[key] = st;
// পুরনো কথোপকথন মুছে ফেলা (৭ দিন)
for (const k of Object.keys(sd.sessions)) if (Date.now() - (sd.sessions[k].updated || 0) > 7 * 86400000) delete sd.sessions[k];
let ownerText = '';
if (res.order) {
  sd.orders.unshift({ ...res.order, shop: profile.business, pnid: m.pnid });
  sd.orders = sd.orders.slice(0, 500);
  ownerText = `🛒 নতুন অর্ডার ${res.order.ref}\n${res.order.product} × ${res.order.qty} = ${res.order.total} টাকা (ডেলিভারিসহ)\nপ্রাপক: ${res.order.buyer}\nঠিকানা: ${res.order.address}\nক্রেতার WhatsApp: +${m.from}`;
}
if (res.lead) {
  sd.leads.unshift({ reason: res.lead.reason, text: res.lead.text, customer: m.from, name: m.name, shop: profile.business, pnid: m.pnid, created: new Date().toISOString() });
  sd.leads = sd.leads.slice(0, 500);
  ownerText = `📞 ${res.lead.reason === 'supplier' ? 'সরবরাহকারী/পাইকারি' : 'প্রতিনিধি'} চাইছেন: +${m.from} ${m.name || ''}\nবার্তা: ${res.lead.text}`;
}
const owner = String(profile.owner || '').replace(/[^\d]/g, '');
if (!owner || cfg.OWNER_ALERTS === 'off' || owner === m.from) ownerText = '';
const wantVoice = cfg.TTS_MODE !== 'off' && cfg.VOICE_REPLY !== 'off' && (cfg.VOICE_REPLY === 'always' || m.type === 'audio');
const ttsText = reply.replace(/[•✅🛒📞*_]/g, ' ').replace(/\n+/g, '। ').replace(/\s+/g, ' ').trim();
return { json: { cfg, pnid: m.pnid, to: m.from, reply, lang: st.lang, stage: st.stage, intent: sug.intent, sku: sug.sku || '', usedAI: !!(P.needAI && !aiNote), aiNote, sttNote: P.sttNote, wantVoice, ttsText, owner, ownerText } };
"""

CHECK_SEND = r"""// WhatsApp উত্তর পাঠাতে ব্যর্থ হলে Executions তালিকায় লাল দাগ + কারণ দেখাবে
const e = $json.error;
if (e) {
  const t = typeof e === 'string' ? e : String(e.message || '') + ' ' + String(e.description || '') + ' ' + JSON.stringify(e.cause || '').slice(0, 200);
  let hint = '';
  if (!$('Brain').item.json.cfg.WA_ACCESS_TOKEN) hint = '⚙️ Settings-এ WA_ACCESS_TOKEN খালি — Meta API Setup থেকে টোকেন বসান।';
  else if (/190|401|OAuth|expired|Session has expired/i.test(t)) hint = 'টোকেন ভুল বা মেয়াদ শেষ (temporary token ২৪ ঘণ্টা চলে) — Meta থেকে নতুন টোকেন নিয়ে Settings-এ বসান।';
  else if (/131030|not in allowed list|recipient/i.test(t)) hint = 'এই নম্বরটি Meta API Setup-এর "To" তালিকায় যোগ করা নেই — Manage phone number list-এ যোগ করুন।';
  else if (/131047|24 hours|re-engagement/i.test(t)) hint = '২৪ ঘণ্টার বেশি পুরনো কথোপকথন — ক্রেতাকে আবার মেসেজ দিতে বলুন।';
  else if (/ENOTFOUND|ECONNREFUSED|ETIMEDOUT/i.test(t)) hint = 'ইন্টারনেট/GRAPH_API_URL পরীক্ষা করুন।';
  throw new Error('WhatsApp উত্তর যায়নি: ' + t.slice(0, 300) + (hint ? '  👉 ' + hint : ''));
}
return $input.item;
"""

MAKE_VOICE = r"""// উত্তরটিকে কণ্ঠে (mp3) রূপান্তর। free = চাবি ছাড়া টেস্ট কণ্ঠ; api = যেকোনো OpenAI-compatible /audio/speech
const out = [];
for (const [i, item] of $input.all().entries()) {
  const b = $('Brain').itemMatching(i).json, cfg = b.cfg;
  let buf = null, err = '';
  try {
    if (cfg.TTS_MODE === 'api') {
      const base = (cfg.TTS_BASE_URL || cfg.AI_BASE_URL || '').replace(/\/+$/, '');
      const r = await this.helpers.httpRequest({ method: 'POST', url: base + '/audio/speech', encoding: 'arraybuffer',
        headers: { Authorization: 'Bearer ' + (cfg.TTS_API_KEY || cfg.AI_API_KEY || 'none'), 'Content-Type': 'application/json' },
        body: JSON.stringify({ model: cfg.TTS_MODEL, input: b.ttsText, voice: cfg.TTS_VOICE || 'alloy', response_format: 'mp3' }) });
      buf = Buffer.from(r);
    } else {
      // ছোট ছোট অংশে ভাগ (প্রতি অংশ ~180 অক্ষর)
      const parts = [], words = b.ttsText.slice(0, 1200).split(' ');
      let cur = '';
      for (const w of words) { if ((cur + ' ' + w).length > 180 && cur) { parts.push(cur); cur = w; } else cur = cur ? cur + ' ' + w : w; }
      if (cur) parts.push(cur);
      const bufs = [];
      for (const p of parts) {
        const url = `${cfg.FREE_TTS_URL}?ie=UTF-8&client=tw-ob&tl=${b.lang}&q=${encodeURIComponent(p)}`;
        const r = await this.helpers.httpRequest({ method: 'GET', url, encoding: 'arraybuffer', headers: { 'User-Agent': 'Mozilla/5.0' } });
        bufs.push(Buffer.from(r));
      }
      buf = Buffer.concat(bufs);
    }
  } catch (e) { err = String(e.message || e); }
  if (buf && buf.length > 64) {
    out.push({ json: { pnid: b.pnid, to: b.to, cfg }, binary: { data: await this.helpers.prepareBinaryData(buf, 'reply.mp3', 'audio/mpeg') }, pairedItem: { item: i } });
  }
  else out.push({ json: { pnid: b.pnid, to: b.to, cfg, ttsError: err || 'empty audio — TTS settings দেখুন' }, pairedItem: { item: i } });
  // কণ্ঠ তৈরি না হলে "Voice Ready?" এখানেই থামায় — লেখা উত্তর আগেই চলে গেছে; কারণ ttsError-এ দেখা যাবে
}
return out;
"""

ADMIN = r"""// অর্ডার, লিড, পণ্য ও প্রোফাইল দেখার ছোট পেজ:  /webhook/dokan-admin?pin=আপনার_পিন
const r = $input.first().json, cfg = r.cfg;
""" + PAGE_JS + r"""if (!cfg.ADMIN_PIN || cfg.ADMIN_PIN.length < 6) return NEEDPIN();
if (r.pin !== cfg.ADMIN_PIN) return BADPIN();
const sd = $getWorkflowStaticData('global');
const profiles = sd.profiles || {};
let body = `<h1>🛍️ দোকানস্বর — অর্ডার ও প্রোফাইল</h1><p>সময়: ${esc(new Date().toLocaleString('en-GB', { timeZone: 'Asia/Dhaka' }))} (ঢাকা)। নতুন তথ্য দেখতে পেজটি রিফ্রেশ করুন।</p>`;
if (!Object.keys(profiles).length) body += `<p class="warn">এখনো কোনো প্রোফাইল সংরক্ষণ হয়নি — বট এখন <b>ডেমো দোকান</b>-এর তথ্য দিয়ে চলছে। <a href="dokan-profile?pin=${encodeURIComponent(r.pin)}">প্রোফাইল তৈরি করুন</a></p>`;
body += `<p><a href="dokan-profile?pin=${encodeURIComponent(r.pin)}">✏️ প্রোফাইল ও পণ্য বদলান</a></p>`;
for (const [k, p] of Object.entries(profiles)) {
  body += `<h2>প্রোফাইল: ${esc(p.business)} <small>(${k === 'default' ? 'সব নম্বরের জন্য' : 'Phone Number ID ' + esc(k)})</small></h2>
  <table><tr><th>মালিকের WhatsApp</th><td>${esc(p.owner || '—')}</td></tr><tr><th>ভাষা</th><td>${esc(p.lang)}</td></tr><tr><th>ডেলিভারি চার্জ</th><td>${esc(p.fee)} টাকা</td></tr><tr><th>ডেলিভারি</th><td>${esc(p.delivery)}</td></tr><tr><th>ফেরত নীতি</th><td>${esc(p.returns)}</td></tr><tr><th>সময়</th><td>${esc(p.hours)}</td></tr><tr><th>অন্যান্য তথ্য</th><td>${esc(p.faq)}</td></tr></table>
  <p>পণ্যের তালিকা (ফর্মে আবার পেস্ট করে বদলাতে পারবেন — স্টক এখানে সর্বশেষ):</p><pre>${esc((p.products || []).map(x => [x.sku, x.name, x.price, x.stock, x.details].join(' | ')).join('\n'))}</pre>`;
}
const orders = sd.orders || [], leads = sd.leads || [];
body += `<h2>অর্ডার (${orders.length})</h2>` + (orders.length ? `<table><tr><th>নম্বর</th><th>সময়</th><th>পণ্য</th><th>পরিমাণ</th><th>মোট</th><th>প্রাপক</th><th>ঠিকানা</th><th>WhatsApp</th></tr>${orders.map(o => `<tr><td>${esc(o.ref)}</td><td>${esc(new Date(o.created).toLocaleString('en-GB', { timeZone: 'Asia/Dhaka' }))}</td><td>${esc(o.product)}</td><td>${esc(o.qty)}</td><td>${esc(o.total)}৳</td><td>${esc(o.buyer)}</td><td>${esc(o.address)}</td><td>+${esc(o.customer)}</td></tr>`).join('')}</table>` : '<p>এখনো কোনো অর্ডার নেই।</p>');
body += `<h2>প্রতিনিধি/সরবরাহকারীর অনুরোধ (${leads.length})</h2>` + (leads.length ? `<table><tr><th>সময়</th><th>ধরন</th><th>নাম</th><th>WhatsApp</th><th>বার্তা</th></tr>${leads.map(l => `<tr><td>${esc(new Date(l.created).toLocaleString('en-GB', { timeZone: 'Asia/Dhaka' }))}</td><td>${esc(l.reason)}</td><td>${esc(l.name)}</td><td>+${esc(l.customer)}</td><td>${esc(l.text)}</td></tr>`).join('')}</table>` : '<p>কোনো অনুরোধ নেই।</p>');
body += `<h2>চলমান কথোপকথন</h2><p>${Object.keys(sd.sessions || {}).length}টি (২৪ ঘণ্টা পর নিজে থেকে নতুন হয়)।</p>`;
return page('দোকানস্বর অ্যাডমিন', body);
"""

PROFILE_FORM = r"""// প্রোফাইল তৈরি/বদলানোর ফর্ম:  /webhook/dokan-profile?pin=আপনার_পিন
const r = $input.first().json, cfg = r.cfg;
""" + PAGE_JS + r"""if (!cfg.ADMIN_PIN || cfg.ADMIN_PIN.length < 6) return NEEDPIN();
if (r.pin !== cfg.ADMIN_PIN) return BADPIN();
const sd = $getWorkflowStaticData('global');
const p = (sd.profiles && sd.profiles.default) || { business: '', owner: '', lang: 'bn', fee: 60, delivery: '', returns: '', hours: '', faq: '', products: [] };
const prod = (p.products || []).map(x => [x.sku, x.name, x.price, x.stock, x.details].join(' | ')).join('\n');
const opt = v => `<option value="${v}" ${p.lang === v ? 'selected' : ''}>${{ bn: 'বাংলা', hi: 'हिन्दी', en: 'English' }[v]}</option>`;
const body = `<h1>🛍️ দোকানের প্রোফাইল তৈরি / আপডেট</h1><p>এই তথ্য দিয়েই WhatsApp এজেন্ট ক্রেতাকে উত্তর দেবে ও অর্ডার নেবে। <a href="dokan-admin?pin=${encodeURIComponent(r.pin)}">অর্ডার পেজ</a></p>
<form method="post" action="dokan-profile" accept-charset="utf-8"><input type="hidden" name="pin" value="${esc(r.pin)}">
<label>দোকানের নাম *<input name="business" required maxlength="100" value="${esc(p.business)}"></label>
<label>মালিকের WhatsApp নম্বর <small>(দেশের কোডসহ, + ছাড়া, যেমন 8801712345678 — নতুন অর্ডার/অনুরোধের খবর এখানে যাবে)</small><input name="owner" inputmode="numeric" value="${esc(p.owner)}"></label>
<label>প্রধান ভাষা<select name="lang">${opt('bn')}${opt('hi')}${opt('en')}</select></label>
<label>ডেলিভারি চার্জ (টাকা) *<input name="fee" required inputmode="numeric" value="${esc(p.fee)}"></label>
<label>ডেলিভারির তথ্য <small>(কোথায়, কত দিনে, কীভাবে টাকা দেবে)</small><textarea name="delivery" maxlength="500">${esc(p.delivery)}</textarea></label>
<label>ফেরত/বদল নীতি<textarea name="returns" maxlength="500">${esc(p.returns)}</textarea></label>
<label>খোলার সময়<input name="hours" maxlength="250" value="${esc(p.hours)}"></label>
<label>অন্যান্য তথ্য / সাধারণ প্রশ্নের উত্তর <small>(AI শুধু এখানকার তথ্য দিয়ে সাধারণ প্রশ্নের উত্তর দেবে)</small><textarea name="faq" maxlength="1500">${esc(p.faq)}</textarea></label>
<label>পণ্যের তালিকা * <small>— প্রতি লাইনে একটি পণ্য:  কোড | নাম | দাম | স্টক | বিবরণ</small><textarea name="products" required style="min-height:200px" placeholder="TSHIRT-01 | সুতি টি-শার্ট | 450 | 20 | ১০০% সুতি, সাইজ M/L/XL">${esc(prod)}</textarea></label>
<label>AI API key <small>(ঐচ্ছিক — Groq/অন্য যেকোনো OpenAI-compatible সার্ভিসের চাবি এখানে পেস্ট করুন; খালি রাখলে আগেরটাই থাকবে। এখন: ${sd.aiKey ? 'চাবি দেওয়া আছে ✅' : 'চাবি নেই'})</small><input name="ai_key" type="password" autocomplete="off" placeholder="gsk_..."></label>
<button type="submit">💾 সংরক্ষণ করুন</button></form>`;
return page('দোকানের প্রোফাইল', body);
"""

SAVE_PROFILE = CORE + r"""
// ফর্ম থেকে দোকানের তথ্য সংরক্ষণ
const r = $input.first().json, cfg = r.cfg, f = r.form;
""" + PAGE_JS + r"""if (!cfg.ADMIN_PIN || cfg.ADMIN_PIN.length < 6) return NEEDPIN();
const pin = String(f.pin || '').trim();
if (pin !== cfg.ADMIN_PIN) return BADPIN();
const back = `<p><a href="dokan-profile?pin=${encodeURIComponent(pin)}">← ফর্মে ফিরে যান</a></p>`;
const products = parseProducts(f.products);
if (!products.length) return page('পণ্য পড়া যায়নি', `<h1>❌ পণ্যের তালিকা পড়া যায়নি</h1><p class="warn">প্রতি লাইনে লিখুন:<br><code>কোড | নাম | দাম | স্টক | বিবরণ</code><br>যেমন: <code>TSHIRT-01 | সুতি টি-শার্ট | 450 | 20 | সাইজ M/L/XL</code></p>${back}`, 422);
const profile = {
  business: String(f.business || 'আমার দোকান').trim().slice(0, 100) || 'আমার দোকান',
  owner: String(f.owner || '').replace(/[^\d]/g, '').slice(0, 15),
  lang: ['bn', 'hi', 'en'].includes(f.lang) ? f.lang : 'bn',
  fee: Math.max(0, parseInt(toAsciiDigits(String(f.fee || '0')).replace(/[^\d]/g, ''), 10) || 0),
  delivery: String(f.delivery || '').slice(0, 500), returns: String(f.returns || '').slice(0, 500),
  hours: String(f.hours || '').slice(0, 250), faq: String(f.faq || '').slice(0, 1500), products,
  updated: new Date().toISOString()
};
const sd = $getWorkflowStaticData('global');
sd.profiles = sd.profiles || {};
sd.profiles.default = profile;
const newKey = String(f.ai_key || '').trim();
if (newKey) sd.aiKey = newKey.slice(0, 300);
return page('সংরক্ষিত', `<h1>✅ প্রোফাইল সংরক্ষিত হয়েছে</h1><p class="ok"><b>${esc(profile.business)}</b> — ${products.length}টি পণ্য, ডেলিভারি চার্জ ${profile.fee} টাকা। এখন থেকে WhatsApp এজেন্ট এই তথ্য ব্যবহার করবে। আপনার WhatsApp থেকে “হ্যালো” লিখে পরীক্ষা করুন।</p>${back}<p><a href="dokan-admin?pin=${encodeURIComponent(pin)}">অর্ডার পেজ দেখুন →</a></p>`);
"""

DEMO_CHAT = CORE + r"""
// ডেমো চ্যাট: ব্রাউজার থেকে লেখা/কণ্ঠ — WhatsApp ছাড়াই একই দোকান-লজিক
const r = $input.first().json, cfg = r.cfg, c = r.chat || {};
const text = String(c.text || '').trim().slice(0, 1500);
const uid = 'demo:' + String(c.user || 'guest').replace(/[^\w-]/g, '').slice(0, 40);
const sd = $getWorkflowStaticData('global');
sd.profiles = sd.profiles || {}; sd.sessions = sd.sessions || {}; sd.orders = sd.orders || []; sd.leads = sd.leads || [];
if (!sd.profiles.default) sd.profiles.default = JSON.parse(JSON.stringify(DEMO_PROFILE));
const profile = sd.profiles.default;
let st = sd.sessions[uid];
if (c.reset || !st || Date.now() - (st.updated || 0) > 24 * 3600 * 1000) st = newSession(profile.lang || 'bn');
if (!text) { sd.sessions[uid] = st; return [{ json: { reply: say(st.lang, 'hello', { shop: profile.business }), lang: st.lang, ai: false } }]; }
const isNew = !(st.history && st.history.length);
const catalog = profile.products || [];
const base = String(cfg.AI_BASE_URL || '').replace(/\/+$/, '');
let sug = null, aiNote = '';
if (base && cfg.AI_MODEL && st.stage === 'browse' && !CONFIRM.has(norm(text)) && !CANCEL.has(norm(text))) {
  try {
    const hist = (st.history || []).slice(-6).map(h => `Customer: ${h.u}\nShop: ${h.a}`).join('\n');
    const res = await this.helpers.httpRequest({ method: 'POST', url: base + '/chat/completions', json: true, timeout: 40000,
      headers: { Authorization: 'Bearer ' + (cfg.AI_API_KEY || 'none') },
      body: { model: cfg.AI_MODEL, temperature: 0.2, max_tokens: 400, messages: [{ role: 'system', content: systemPrompt(profile, st.stage) }, { role: 'user', content: (hist ? `Conversation so far:\n${hist}\n\n` : '') + `Customer's last message: ${text}` }] } });
    sug = parseAI(res?.choices?.[0]?.message?.content, catalog, st.lang);
  } catch (e) { aiNote = String(e.message || e).slice(0, 200); }
}
const rl = rules(text, catalog, st.last, st.lang);
if (!sug) sug = rl;
else {
  if (!sug.sku && rl.sku && (sug.intent === 'info' || sug.intent === 'buy')) sug.sku = rl.sku;
  if (sug.intent === 'unknown' && rl.intent !== 'unknown') sug = { ...rl, qty: sug.qty };
  if (/[\u0980-\u09ff]/.test(text)) sug.lang = 'bn'; else if (/[\u0900-\u097f]/.test(text)) sug.lang = 'hi';
}
if (isNew && st.stage === 'browse' && ['unknown', 'other'].includes(sug.intent) && !sug.answer) sug.intent = 'greet';
const out = respond(profile, st, text, sug, { from: uid, name: 'ডেমো' });
st.history = (st.history || []).concat([{ u: text, a: out.reply }]).slice(-8);
st.updated = Date.now(); sd.sessions[uid] = st;
if (out.order) { sd.orders.unshift({ ...out.order, shop: profile.business, pnid: 'demo' }); sd.orders = sd.orders.slice(0, 500); }
if (out.lead) { sd.leads.unshift({ reason: out.lead.reason, text, customer: uid, name: 'ডেমো', shop: profile.business, pnid: 'demo', created: new Date().toISOString() }); }
return [{ json: { reply: out.reply, lang: st.lang, stage: st.stage, ai: !!(base && cfg.AI_MODEL && !aiNote), aiNote, order: out.order ? out.order.ref : null } }];
"""

DEMO_TTS = r"""// ডেমোর কণ্ঠ: সার্ভার থেকে mp3 এনে দেয় (ব্রাউজার সরাসরি আনতে পারে না)
const r = $input.first().json, cfg = r.cfg;
let buf = null;
try {
  if (cfg.TTS_MODE === 'api' && (cfg.TTS_BASE_URL || cfg.AI_BASE_URL)) {
    const base = (cfg.TTS_BASE_URL || cfg.AI_BASE_URL).replace(/\/+$/, '');
    buf = Buffer.from(await this.helpers.httpRequest({ method: 'POST', url: base + '/audio/speech', encoding: 'arraybuffer', headers: { Authorization: 'Bearer ' + (cfg.TTS_API_KEY || cfg.AI_API_KEY || 'none'), 'Content-Type': 'application/json' }, body: JSON.stringify({ model: cfg.TTS_MODEL, input: r.q, voice: cfg.TTS_VOICE || 'alloy', response_format: 'mp3' }) }));
  } else {
    buf = Buffer.from(await this.helpers.httpRequest({ method: 'GET', url: `${cfg.FREE_TTS_URL}?ie=UTF-8&client=tw-ob&tl=${r.tl}&q=${encodeURIComponent(r.q)}`, encoding: 'arraybuffer', headers: { 'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/130 Safari/537.36', Referer: 'https://translate.google.com/' } }));
  }
} catch (e) { buf = null; }
if (!buf || buf.length < 32) return [{ json: { ok: false }, binary: { data: await this.helpers.prepareBinaryData(Buffer.from('no audio'), 'error.txt', 'text/plain') } }];   // পেজ তখন ব্রাউজারের নিজস্ব কণ্ঠ ব্যবহার করবে
return [{ json: { ok: true }, binary: { data: await this.helpers.prepareBinaryData(buf, 'tts.mp3', 'audio/mpeg') } }];
"""

DEMO_PAGE = r"""// ডেমো পেজ: /webhook/dokan-demo  — লিখুন বা 🎤 চেপে কথা বলুন
const html = String.raw`<!doctype html><html lang="bn"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>দোকানস্বর ডেমো</title>
<style>body{margin:0;font-family:system-ui,'Noto Sans Bengali',sans-serif;background:#e5ddd5;height:100vh;display:flex;flex-direction:column}header{background:#075e54;color:#fff;padding:12px 16px;display:flex;align-items:center;gap:10px}header b{flex:1;font-size:17px}select,header button{border:0;border-radius:6px;padding:6px 8px;font:inherit}#log{flex:1;overflow:auto;padding:14px;display:flex;flex-direction:column;gap:8px}.m{max-width:78%;padding:8px 11px;border-radius:9px;white-space:pre-wrap;line-height:1.45;box-shadow:0 1px 1px #0002}.u{align-self:flex-end;background:#dcf8c6}.b{align-self:flex-start;background:#fff}form{display:flex;gap:8px;padding:10px;background:#f0f0f0}#t{flex:1;padding:11px;border-radius:22px;border:1px solid #ccc;font:inherit}form button{width:46px;height:46px;border-radius:50%;border:0;background:#075e54;color:#fff;font-size:19px;cursor:pointer}#mic.on{background:#c62828}#call.on{background:#c62828!important}small{opacity:.8}</style></head><body>
<header><b>🛍️ দোকানস্বর এআই — ডেমো<br><small id="st">লিখুন বা 🎤 চেপে কথা বলুন</small></b>
<select id="lang"><option value="bn-BD">বাংলা</option><option value="hi-IN">हिन्दी</option><option value="en-US">English</option></select>
<label style="font-size:13px"><input type="checkbox" id="voice" checked> 🔊</label><button id="call" title="কল মোড" style="background:#25d366;color:#fff;font-weight:600">📞 কল</button><button id="reset" title="নতুন কথোপকথন">↺</button></header>
<div id="log"></div>
<form id="f"><button type="button" id="mic" title="কথা বলুন">🎤</button><input id="t" autocomplete="off" placeholder="যেমন: কি কি পণ্য আছে?"><button>➤</button></form>
<script>
const log=document.getElementById('log'),t=document.getElementById('t'),st=document.getElementById('st');
let user=null;try{user=localStorage.getItem('dsu')}catch(e){}if(!user){user='u'+Math.random().toString(36).slice(2,9);try{localStorage.setItem('dsu',user)}catch(e){}}
function add(txt,cls){const d=document.createElement('div');d.className='m '+cls;d.textContent=txt;log.appendChild(d);log.scrollTop=1e9}
let q=[],playing=false;
function speak(txt,lang){if(!document.getElementById('voice').checked&&!callOn)return;const clean=txt.replace(/[•✅🛒📞*_]/g,' ').replace(/\n+/g,'। ').slice(0,900);const words=clean.split(' ');let cur='';for(const w of words){if((cur+' '+w).length>180&&cur){q.push([cur,lang]);cur=w}else cur=cur?cur+' '+w:w}if(cur)q.push([cur,lang]);if(!playing)next()}
function next(){const it=q.shift();if(!it){playing=false;if(callOn)setTimeout(listen,300);return}playing=true;const a=new Audio('dokan-demo-tts?tl='+it[1]+'&q='+encodeURIComponent(it[0]));a.onended=next;a.onerror=()=>{try{const u=new SpeechSynthesisUtterance(it[0]);u.lang=it[1];const v=speechSynthesis.getVoices().find(v=>v.lang.toLowerCase().startsWith(it[1]));if(v)u.voice=v;else{st.textContent='⚠️ কণ্ঠ পাওয়া যাচ্ছে না — Microsoft Edge-এ খুলুন';}u.onend=next;u.onerror=next;speechSynthesis.speak(u)}catch(e){next()}};a.play().catch(a.onerror)}
async function send(text,reset){if(text)add(text,'u');st.textContent='ভাবছি…';try{const r=await fetch('dokan-demo-chat',{method:'POST',headers:{'content-type':'application/json'},body:JSON.stringify({text,user,reset})});const j=await r.json();add(j.reply,'b');lastLang=j.lang;speak(j.reply,j.lang);st.textContent=j.ai?'AI চালু':'নিয়মভিত্তিক মোড (AI চাবি ছাড়া)'}catch(e){add('সংযোগে সমস্যা: '+e.message,'b');st.textContent='ত্রুটি'}}
let callOn=false,lastLang='bn',crec=null;const callBtn=document.getElementById('call');
function listen(){if(!callOn||playing||crec)return;const S=window.SpeechRecognition||window.webkitSpeechRecognition;if(!S){alert('এই ব্রাউজারে ভয়েস নেই — Chrome বা Edge ব্যবহার করুন।');endCall();return}
crec=new S();crec.lang=document.getElementById('lang').value;crec.interimResults=false;let got=false;
crec.onresult=e=>{got=true;const s=e.results[0][0].transcript;crec=null;send(s)};
crec.onerror=e=>{if(e.error==='not-allowed'){alert('মাইকের অনুমতি দিন (ঠিকানার পাশের 🔒 → Microphone → Allow)');endCall()}};
crec.onend=()=>{const was=got;crec=null;if(callOn&&!was&&!playing)setTimeout(listen,250)};
st.textContent='📞 কলে আছেন — শুনছি, কথা বলুন…';crec.start()}
function endCall(){callOn=false;callBtn.classList.remove('on');callBtn.textContent='📞 কল';try{crec&&crec.abort()}catch(e){}crec=null;q=[];st.textContent='কল শেষ'}
callBtn.onclick=()=>{if(callOn){endCall();return}callOn=true;callBtn.classList.add('on');callBtn.textContent='📴 কল কাটুন';q=[];listen()};
document.getElementById('f').onsubmit=e=>{e.preventDefault();const v=t.value.trim();if(!v)return;t.value='';send(v)};
document.getElementById('reset').onclick=()=>{log.innerHTML='';send('',true)};
const SR=window.SpeechRecognition||window.webkitSpeechRecognition,mic=document.getElementById('mic');let rec=null;
mic.onclick=()=>{if(!SR){alert('এই ব্রাউজারে ভয়েস নেই — Chrome বা Edge ব্যবহার করুন।');return}if(rec){rec.stop();return}rec=new SR();rec.lang=document.getElementById('lang').value;rec.interimResults=false;rec.onresult=e=>{const s=e.results[0][0].transcript;send(s)};rec.onend=()=>{rec=null;mic.classList.remove('on');st.textContent='লিখুন বা 🎤 চেপে কথা বলুন'};rec.onerror=e=>{st.textContent='মাইক: '+e.error};mic.classList.add('on');st.textContent='শুনছি… কথা বলুন';rec.start()};
send('',false);
</script></body></html>`;
return [{ json: { status: 200, html } }];
"""

def build_agent():
    N, C = [], {}
    A = lambda n: N.append(n)
    A(sticky("Note: Start here", [-1180, -560],
        "## 🛍️ দোকানস্বর — WhatsApp AI এজেন্ট (n8n)\n**১.** নিচের **⚙️ Settings** নোডে আপনার চাবিগুলো বসান (গাইড দেখুন)।\n**২.** ওপরে ডানে **Publish** চাপুন (workflow চালু হবে)।\n**৩.** Meta-তে Callback URL দিন: `https://<আপনার-টানেল>/webhook/whatsapp`\n**৪.** প্রোফাইল ফর্ম: `/webhook/dokan-profile?pin=আপনার_পিন`\n**৫.** অর্ডার দেখুন: `/webhook/dokan-admin?pin=আপনার_পিন`\n\nAI চাবি না দিলেও বট নিয়মভিত্তিক মোডে কাজ করবে। যেকোনো OpenAI-compatible সার্ভিস (ক্লাউড বা নিজের কম্পিউটারের লোকাল মডেল) বসানো যায় — শুধু Base URL, Key, Model বদলান।", 520, 330, 4))
    A(node("WhatsApp Verify (GET)", "webhook", 2, [-1100, -160], {"path": "whatsapp", "responseMode": "responseNode", "options": {}}, webhookId=nid("wh-get")))
    A(node("WhatsApp Messages (POST)", "webhook", 2, [-1100, 20], {"httpMethod": "POST", "path": "whatsapp", "responseMode": "responseNode", "options": {}}, webhookId=nid("wh-post")))
    A(node("Admin Page", "webhook", 2, [-1100, 200], {"path": "dokan-admin", "responseMode": "responseNode", "options": {}}, webhookId=nid("wh-admin")))
    A(node("Profile Page (GET)", "webhook", 2, [-1100, 380], {"path": "dokan-profile", "responseMode": "responseNode", "options": {}}, webhookId=nid("wh-prof-get")))
    A(node("Demo Page (GET)", "webhook", 2, [-1100, 740], {"path": "dokan-demo", "responseMode": "responseNode", "options": {}}, webhookId=nid("wh-demo-get")))
    A(node("Demo Chat (POST)", "webhook", 2, [-1100, 920], {"httpMethod": "POST", "path": "dokan-demo-chat", "responseMode": "responseNode", "options": {}}, webhookId=nid("wh-demo-post")))
    A(node("Profile Save (POST)", "webhook", 2, [-1100, 560], {"httpMethod": "POST", "path": "dokan-profile", "responseMode": "responseNode", "options": {}}, webhookId=nid("wh-prof-post")))
    A(sticky("Note: Settings", [-860, -560],
        "## ⚙️ শুধু এই নোডটি বদলাবেন\n- **WA_ACCESS_TOKEN**: Meta → WhatsApp → API Setup-এর টোকেন\n- **WA_VERIFY_TOKEN**: Meta webhook-এ একই শব্দ দিন\n- **AI_BASE_URL / AI_API_KEY / AI_MODEL**: যেকোনো OpenAI-compatible সার্ভিস বা লোকাল মডেল\n- **STT_***: ভয়েস → লেখা (খালি = AI-এর একই সার্ভিস)\n- **VOICE_REPLY**: auto / always / off\n- **TTS_MODE**: free (টেস্ট) / api\n- **ADMIN_PIN**: ৬+ অক্ষরের গোপন পিন\n\n⚠️ এই workflow অন্য কাউকে export করে দিলে আগে চাবিগুলো মুছে দিন।", 420, 330, 3))
    A(settings_node(S, [-820, 100], SETTINGS))
    A(code("Router", [-600, 100], ROUTER))
    sw_rules = []
    for r in ["verify", "message", "admin", "profile_form", "profile_save", "demo_page", "demo_chat", "demo_tts"]:
        sw_rules.append({"conditions": {"options": {"caseSensitive": True, "leftValue": "", "typeValidation": "strict", "version": 2},
            "conditions": [{"id": nid("sw" + r), "leftValue": "={{ $json.route }}", "rightValue": r, "operator": {"type": "string", "operation": "equals"}}],
            "combinator": "and"}, "renameOutput": True, "outputKey": r})
    A(node("Route", "switch", 3.2, [-380, 100], {"rules": {"values": sw_rules}, "options": {"fallbackOutput": "extra"}}))
    A(node("Ack 200", "respondToWebhook", 1.1, [-180, 20], {"respondWith": "text", "responseBody": "EVENT_RECEIVED", "options": {"responseCode": 200}}))
    A(node("Ignore", "respondToWebhook", 1.1, [-180, 760], {"respondWith": "text", "responseBody": "ignored", "options": {"responseCode": 200}}))
    A(node("Verify Reply", "respondToWebhook", 1.1, [-140, -160], {"respondWith": "text", "responseBody": "={{ $json.text }}", "options": {"responseCode": "={{ $json.status }}"}}))
    A(code("Parse Message", [20, 20], PARSE))
    A(http("Show Typing…", [100, -120], "POST", "={{ $json.cfg.GRAPH_API_URL }}/{{ $json.pnid }}/messages",
           [("Authorization", "=Bearer {{ $json.cfg.WA_ACCESS_TOKEN }}")],
           "={{ JSON.stringify({ messaging_product: 'whatsapp', status: 'read', message_id: $json.msgId, typing_indicator: { type: 'text' } }) }}", timeout=10000))
    A(iff("Voice Message?", [100, 60], "={{ $json.type === 'audio' }}"))
    A(code("Download Voice", [320, -40], DOWNLOAD))
    stt_base = "{{ (($('Parse Message').item.json.cfg.STT_BASE_URL || $('Parse Message').item.json.cfg.AI_BASE_URL) || 'http://missing-stt-url').replace(/\\/+$/, '') }}"
    A(http("Voice → Text (STT)", [540, -40], "POST", "=" + stt_base + "/audio/transcriptions",
           [("Authorization", "=Bearer {{ $('Parse Message').item.json.cfg.STT_API_KEY || $('Parse Message').item.json.cfg.AI_API_KEY || 'none' }}")],
           multipart=[{"parameterType": "formBinaryData", "name": "file", "inputDataFieldName": "data"},
                      {"name": "model", "value": "={{ $('Parse Message').item.json.cfg.STT_MODEL }}"},
                      {"name": "response_format", "value": "json"}], timeout=60000))
    A(code("Prepare", [760, 60], PREPARE, mode="runOnceForEachItem"))
    A(iff("Use AI?", [980, 60], "={{ $json.needAI }}"))
    A(http("AI Model (any OpenAI-compatible)", [1200, -40], "POST", "={{ $json.aiUrl }}",
           [("Authorization", "=Bearer {{ $json.aiKey }}")], "={{ JSON.stringify($json.aiBody) }}", timeout=45000))
    A(code("Brain", [1420, 60], BRAIN, mode="runOnceForEachItem"))
    A(http("Send Text Reply", [1660, -40], "POST", "={{ $json.cfg.GRAPH_API_URL }}/{{ $json.pnid }}/messages",
           [("Authorization", "=Bearer {{ $json.cfg.WA_ACCESS_TOKEN }}")],
           "={{ JSON.stringify({ messaging_product: 'whatsapp', recipient_type: 'individual', to: $json.to, type: 'text', text: { preview_url: false, body: $json.reply } }) }}"))
    A(code("Check WhatsApp Reply", [1880, -40], CHECK_SEND, mode="runOnceForEachItem"))
    A(iff("Voice Reply?", [2100, -40], "={{ $('Brain').item.json.wantVoice }}"))
    A(code("Make Voice (TTS)", [2320, -120], MAKE_VOICE))
    A(iff("Voice Ready?", [2540, -120], "={{ !$json.ttsError }}"))
    A(http("Upload Voice", [2760, -120], "POST", "={{ $json.cfg.GRAPH_API_URL }}/{{ $json.pnid }}/media",
           [("Authorization", "=Bearer {{ $json.cfg.WA_ACCESS_TOKEN }}")],
           multipart=[{"name": "messaging_product", "value": "whatsapp"}, {"name": "type", "value": "audio/mpeg"},
                      {"parameterType": "formBinaryData", "name": "file", "inputDataFieldName": "data"}]))
    A(http("Send Voice Reply", [2980, -120], "POST", "={{ $('Make Voice (TTS)').item.json.cfg.GRAPH_API_URL }}/{{ $('Make Voice (TTS)').item.json.pnid }}/messages",
           [("Authorization", "=Bearer {{ $('Make Voice (TTS)').item.json.cfg.WA_ACCESS_TOKEN }}")],
           "={{ JSON.stringify({ messaging_product: 'whatsapp', recipient_type: 'individual', to: $('Make Voice (TTS)').item.json.to, type: 'audio', audio: { id: $json.id } }) }}"))
    A(iff("Alert Owner?", [1660, 180], "={{ !!$json.ownerText }}"))
    A(http("Notify Owner", [1880, 180], "POST", "={{ $json.cfg.GRAPH_API_URL }}/{{ $json.pnid }}/messages",
           [("Authorization", "=Bearer {{ $json.cfg.WA_ACCESS_TOKEN }}")],
           "={{ JSON.stringify({ messaging_product: 'whatsapp', recipient_type: 'individual', to: $json.owner, type: 'text', text: { body: $json.ownerText } }) }}"))
    A(code("Build Admin Page", [-140, 220], ADMIN))
    A(code("Profile Form", [-140, 400], PROFILE_FORM))
    A(code("Save Profile", [-140, 580], SAVE_PROFILE))
    A(code("Demo Page", [-140, 760], DEMO_PAGE))
    A(code("Demo Chat", [-140, 940], DEMO_CHAT))
    A(node("Demo TTS (GET)", "webhook", 2, [-1100, 1100], {"path": "dokan-demo-tts", "responseMode": "responseNode", "options": {}}, webhookId=nid("wh-demo-tts")))
    A(code("Demo TTS", [-140, 1120], DEMO_TTS))
    A(node("Voice Reply Audio", "respondToWebhook", 1.1, [140, 1120], {"respondWith": "binary", "options": {"responseHeaders": {"entries": [{"name": "Content-Type", "value": "audio/mpeg"}, {"name": "Cache-Control", "value": "no-store"}]}}}))
    A(node("Demo Reply", "respondToWebhook", 1.1, [140, 940], {"respondWith": "json", "responseBody": "={{ JSON.stringify($json) }}", "options": {}}))
    A(node("Page Reply", "respondToWebhook", 1.1, [140, 400], {"respondWith": "text", "responseBody": "={{ $json.html }}",
        "options": {"responseCode": "={{ $json.status }}", "responseHeaders": {"entries": [{"name": "Content-Type", "value": "text/html; charset=utf-8"}, {"name": "Cache-Control", "value": "no-store"}]}}}))
    A(sticky("Note: Flow", [740, -560],
        "## কীভাবে কাজ করে\nমেসেজ → (ভয়েস হলে লেখায় রূপান্তর) → **Prepare** (দোকানের প্রোফাইল + আগের কথা) → **AI Model** শুধু বোঝে ক্রেতা কী চায় (intent + পণ্য কোড) → **Brain** দাম/স্টক/মোট নিজে হিসাব করে, অর্ডারের ধাপ চালায় → লেখা উত্তর → চাইলে কণ্ঠে উত্তর → নতুন অর্ডার হলে মালিককে WhatsApp।\n\nAI ব্যর্থ হলে বা চাবি না থাকলে **Brain** নিয়মভিত্তিক বোঝার পদ্ধতিতে চলে — বট থেমে যায় না।\n\nঅর্ডার/কথোপকথন n8n-এর ভেতরেই (workflow static data) জমা থাকে — Publish করা অবস্থায় আসল WhatsApp মেসেজে।", 560, 300, 5))
    for t in ["WhatsApp Verify (GET)", "WhatsApp Messages (POST)", "Admin Page", "Profile Page (GET)", "Profile Save (POST)", "Demo Page (GET)", "Demo Chat (POST)", "Demo TTS (GET)"]: connect(C, t, S)
    connect(C, S, "Router"); connect(C, "Router", "Route")
    connect(C, "Route", "Verify Reply", 0); connect(C, "Route", "Ack 200", 1); connect(C, "Ack 200", "Parse Message"); connect(C, "Route", "Demo Page", 5); connect(C, "Route", "Demo Chat", 6); connect(C, "Route", "Demo TTS", 7); connect(C, "Route", "Ignore", 8); connect(C, "Route", "Build Admin Page", 2); connect(C, "Route", "Profile Form", 3); connect(C, "Route", "Save Profile", 4)
    connect(C, "Parse Message", "Show Typing…"); connect(C, "Parse Message", "Voice Message?")
    connect(C, "Voice Message?", "Download Voice", 0); connect(C, "Voice Message?", "Prepare", 1)
    connect(C, "Download Voice", "Voice → Text (STT)"); connect(C, "Voice → Text (STT)", "Prepare")
    connect(C, "Prepare", "Use AI?"); connect(C, "Use AI?", "AI Model (any OpenAI-compatible)", 0); connect(C, "Use AI?", "Brain", 1)
    connect(C, "AI Model (any OpenAI-compatible)", "Brain")
    connect(C, "Brain", "Send Text Reply"); connect(C, "Brain", "Alert Owner?")
    connect(C, "Send Text Reply", "Check WhatsApp Reply"); connect(C, "Check WhatsApp Reply", "Voice Reply?"); connect(C, "Voice Reply?", "Make Voice (TTS)", 0)
    connect(C, "Make Voice (TTS)", "Voice Ready?"); connect(C, "Voice Ready?", "Upload Voice", 0); connect(C, "Upload Voice", "Send Voice Reply")
    connect(C, "Alert Owner?", "Notify Owner", 0)
    connect(C, "Build Admin Page", "Page Reply"); connect(C, "Profile Form", "Page Reply"); connect(C, "Save Profile", "Page Reply"); connect(C, "Demo Page", "Page Reply"); connect(C, "Demo Chat", "Demo Reply"); connect(C, "Demo TTS", "Voice Reply Audio")
    return {"name": "DokanSwar WhatsApp AI Agent", "nodes": N, "connections": C, "settings": {"executionOrder": "v1", "saveDataSuccessExecution": "all", "saveManualExecutions": True},
            "pinData": {}, "meta": {"templateCredsSetupCompleted": True}, "tags": []}

# ------------------------------------------------------------------------------------------
# WORKFLOW 2 — bridge for the existing DokanSwar FastAPI server (ENGINE=n8n-ai or n8n-rules)
# ------------------------------------------------------------------------------------------
BS = "⚙️ Bridge Settings"
BRIDGE_SETTINGS = [("SERVER_URL", "http://127.0.0.1:8080"), ("HOOK_KEY", ""), ("BRIDGE_KEY", ""),
                   ("AI_BASE_URL", ""), ("AI_API_KEY", ""), ("AI_MODEL", "")]
BRIDGE_CHECK = r"""// সার্ভার থেকে আসা অনুরোধ যাচাই (X-Workflow-Key = HOOK_KEY)
const it = $input.first().json;
const cfg = {}; for (const k of %s) cfg[k] = String(it[k] ?? '').trim();
cfg.SERVER_URL = cfg.SERVER_URL.replace(/\/+$/, '');
const got = String(it.headers?.['x-workflow-key'] || '');
const ok = cfg.HOOK_KEY.length >= 32 && cfg.BRIDGE_KEY.length >= 32 && got === cfg.HOOK_KEY;
const turn_id = String(it.body?.turn_id || '').slice(0, 80);
return [{ json: { ok: ok && !!turn_id, cfg, turn_id } }];
""" % json.dumps([k for k, _ in BRIDGE_SETTINGS])
BRIDGE_PREP = CORE + r"""
// সার্ভারের context থেকে AI-কে কী জিজ্ঞেস করবে তা তৈরি
const k = $('Check Key').item.json, cfg = k.cfg, ctx = $json;
const inp = ctx.input || {};
const base = cfg.AI_BASE_URL.replace(/\/+$/, '');
const needAI = !!(ctx.classify && base && cfg.AI_MODEL && inp.text);
const cat = (inp.catalog || []).map(p => `- ${p.sku} | ${p.name}`).join('\n');
const sys = `Classify a shop customer's utterance (Bangla, Hindi, English or mixed). Reply with ONLY JSON: {"intent":"info|buy|list|delivery|returns|hours|supplier|agent|unknown","sku":"<code from catalog or empty>","lang":"bn|hi|en"}. info=price/stock/details, buy=wants to order, list=what products exist, supplier=wholesale/supplier, agent=wants a human. Previous product: ${inp.last_sku || '-'}.\nCATALOG:\n${cat || '(empty)'}`;
return { json: { ctx, needAI, aiUrl: base + '/chat/completions', aiKey: cfg.AI_API_KEY || 'none',
  aiBody: { model: cfg.AI_MODEL, temperature: 0, max_tokens: 120, messages: [{ role: 'system', content: sys }, { role: 'user', content: String(inp.text || '') }] } } };
"""
BRIDGE_DECIDE = CORE + r"""
// AI-এর উত্তর যাচাই করে সার্ভারের Decision তৈরি (ভুল হলে নিয়মভিত্তিক)
const P = $('Build AI Request').item.json, ctx = P.ctx, inp = ctx.input || {};
const ALLOWED = ['info', 'buy', 'list', 'delivery', 'returns', 'hours', 'supplier', 'agent', 'unknown'];
let d = null;
if (!ctx.classify) d = ctx.default;
else {
  const cat = (inp.catalog || []).map(p => ({ sku: p.sku, name: p.name }));
  if (P.needAI) d = parseAI($json?.choices?.[0]?.message?.content, cat, inp.language || 'bn');
  if (!d) d = rules(inp.text || '', cat, inp.last_sku || '', inp.language || 'bn');
}
const intent = ALLOWED.includes(d.intent) ? d.intent : 'unknown';
const decision = { intent, sku: String(d.sku || '').slice(0, 32), lang: ['bn', 'hi', 'en'].includes(d.lang) ? d.lang : 'bn' };
return { json: { turn_id: ctx.turn_id, decision } };
"""
def build_bridge():
    N, C = [], {}
    A = lambda n: N.append(n)
    A(sticky("Note: Bridge", [-700, -420],
        "## দোকানস্বর সার্ভার ↔ n8n সেতু\nশুধু তখন লাগবে যখন আপনি snapshot-এর ওয়েবসাইট (server.py) `ENGINE=n8n-ai` দিয়ে চালাবেন।\nসার্ভারের `N8N_URL` = `http://127.0.0.1:5678/webhook/dokanswar-turn`\n`HOOK_KEY` ও `BRIDGE_KEY` সার্ভার ও এখানে একই দিন (প্রতিটি ৩২+ অক্ষর)।\nAI শুধু intent ও পণ্য কোড প্রস্তাব করে; দাম, স্টক ও অর্ডার সার্ভার নিজে যাচাই করে।", 460, 260, 4))
    A(node("Turn Webhook", "webhook", 2, [-700, 0], {"httpMethod": "POST", "path": "dokanswar-turn", "responseMode": "responseNode", "options": {}}, webhookId=nid("bridge-wh")))
    A(settings_node(BS, [-480, 0], BRIDGE_SETTINGS))
    A(code("Check Key", [-260, 0], BRIDGE_CHECK))
    A(iff("Key OK?", [-40, 0], "={{ $json.ok }}"))
    A(node("Reject", "respondToWebhook", 1.1, [180, 180], {"respondWith": "json", "responseBody": "={{ JSON.stringify({ error: 'forbidden' }) }}", "options": {"responseCode": 403}}))
    A(http("Get Context", [180, -60], "POST", "={{ $json.cfg.SERVER_URL }}/internal/context",
           [("x-bridge-key", "={{ $json.cfg.BRIDGE_KEY }}")], "={{ JSON.stringify({ turn_id: $json.turn_id }) }}", timeout=10000, on_error=False))
    A(code("Build AI Request", [400, -60], BRIDGE_PREP, mode="runOnceForEachItem"))
    A(iff("Use AI?", [620, -60], "={{ $json.needAI }}"))
    A(http("AI Model (any OpenAI-compatible)", [840, -160], "POST", "={{ $json.aiUrl }}",
           [("Authorization", "=Bearer {{ $json.aiKey }}")], "={{ JSON.stringify($json.aiBody) }}", timeout=15000))
    A(code("Decide", [1060, -60], BRIDGE_DECIDE, mode="runOnceForEachItem"))
    A(http("Apply Decision", [1280, -60], "POST", "={{ $('Check Key').item.json.cfg.SERVER_URL }}/internal/apply",
           [("x-bridge-key", "={{ $('Check Key').item.json.cfg.BRIDGE_KEY }}")], "={{ JSON.stringify($json) }}", timeout=10000, on_error=False))
    A(node("Done", "respondToWebhook", 1.1, [1500, -60], {"respondWith": "json", "responseBody": "={{ JSON.stringify({ ok: true }) }}", "options": {}}))
    connect(C, "Turn Webhook", BS); connect(C, BS, "Check Key"); connect(C, "Check Key", "Key OK?")
    connect(C, "Key OK?", "Get Context", 0); connect(C, "Key OK?", "Reject", 1)
    connect(C, "Get Context", "Build AI Request"); connect(C, "Build AI Request", "Use AI?")
    connect(C, "Use AI?", "AI Model (any OpenAI-compatible)", 0); connect(C, "Use AI?", "Decide", 1)
    connect(C, "AI Model (any OpenAI-compatible)", "Decide"); connect(C, "Decide", "Apply Decision"); connect(C, "Apply Decision", "Done")
    return {"name": "DokanSwar Server Bridge (optional)", "nodes": N, "connections": C, "settings": {"executionOrder": "v1"}, "pinData": {}, "meta": {"templateCredsSetupCompleted": True}, "tags": []}

if __name__ == "__main__":
    for fn, wf in [("DokanSwar-WhatsApp-AI-Agent.json", build_agent()), ("DokanSwar-Server-Bridge-optional.json", build_bridge())]:
        with open(os.path.join(OUT, fn), "w", encoding="utf8") as f: json.dump(wf, f, ensure_ascii=False, indent=2)
        print("wrote", fn, len(wf["nodes"]), "nodes")
