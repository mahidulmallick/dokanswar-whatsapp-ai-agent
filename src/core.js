// ===== DokanSwar core: language templates, rule classifier, order state machine =====
// এই অংশ দাম/স্টক/মোট হিসাব নিজে করে। AI শুধু "কী চাইছে" (intent) আর কোন পণ্য (sku) প্রস্তাব করে।
const T = {
  hello:["আসসালামু আলাইকুম! আমি {shop}-এর এআই সহকারী। পণ্য, দাম, ডেলিভারি বা অর্ডার — যা জানতে চান লিখুন বা ভয়েস পাঠান। (हिन्दी / English-এও বলতে পারেন)","नमस्ते! मैं {shop} की एआई सहायक हूँ। उत्पाद, कीमत, डिलीवरी या ऑर्डर — कुछ भी पूछिए, लिखकर या वॉइस में।","Hello! I'm the AI assistant for {shop}. Ask me about products, prices, delivery or ordering — by text or voice note."],
  choose:["আমাদের পণ্য: {names}। কোনটি চান?","हमारे उत्पाद: {names}। कौन सा चाहिए?","Our products: {names}. Which one would you like?"],
  info:["{name} — দাম {price} টাকা, স্টকে আছে {stock}টি। {details}\nকিনতে চাইলে লিখুন “{name} নেব”।","{name} — कीमत {price} टका, स्टॉक {stock}। {details}\nखरीदने के लिए लिखें “{name} चाहिए”।","{name} costs {price} BDT, {stock} in stock. {details}\nTo buy, say “buy {name}”."],
  delivery:["ডেলিভারি চার্জ {fee} টাকা। {text}","डिलीवरी शुल्क {fee} टका। {text}","Delivery charge is {fee} BDT. {text}"],
  unknown:["দুঃখিত, এই তথ্য দোকান এখনো দেয়নি। মানুষের সাথে কথা বলতে লিখুন “প্রতিনিধি”।","माफ़ कीजिए, यह जानकारी अभी उपलब्ध नहीं है। इंसान से बात करने के लिए लिखें “प्रतिनिधि”।","Sorry, the shop hasn't shared that yet. Type “agent” to reach a person."],
  quantity:["{name} কয়টি চান? একটি সংখ্যা লিখুন (যেমন ২)।","{name} कितने चाहिए? एक संख्या लिखिए (जैसे 2)।","How many {name}? Please send a number (e.g. 2)."],
  stock:["দুঃখিত, এত পরিমাণ এখন নেই। বর্তমান স্টক {stock}টি।","माफ़ कीजिए, इतनी मात्रा उपलब्ध नहीं। स्टॉक {stock}।","Sorry, that quantity isn't available. Current stock is {stock}."],
  buyer:["যিনি পণ্যটি নেবেন তাঁর নাম লিখুন।","सामान लेने वाले का नाम लिखिए।","What is the recipient's name?"],
  address:["ডেলিভারির পূর্ণ ঠিকানা লিখুন (বাড়ি, এলাকা, জেলা)।","डिलीवरी का पूरा पता लिखिए (घर, इलाका, ज़िला)।","Please send the full delivery address (house, area, district)."],
  review:["অর্ডারের সারাংশ:\n• {name} × {qty} (প্রতিটি {price} টাকা)\n• ডেলিভারি {fee} টাকা\n• মোট {total} টাকা\n• প্রাপক: {buyer}\n• ঠিকানা: {address}\n\nঅর্ডার দিতে লিখুন “হ্যাঁ” বা “অর্ডার নিশ্চিত”; বাতিল করতে “বাতিল”।","ऑर्डर सारांश:\n• {name} × {qty} (प्रति {price} टका)\n• डिलीवरी {fee} टका\n• कुल {total} टका\n• प्राप्तकर्ता: {buyer}\n• पता: {address}\n\nपक्का करने के लिए “हाँ” लिखें; रद्द करने के लिए “रद्द”।","Order summary:\n• {name} × {qty} ({price} BDT each)\n• Delivery {fee} BDT\n• Total {total} BDT\n• Recipient: {buyer}\n• Address: {address}\n\nReply “yes” to confirm or “cancel” to cancel."],
  changed:["দাম বা চার্জ বদলেছে। নতুন হিসাব দেখুন।\n","कीमत या शुल्क बदल गया है। नया हिसाब देखें।\n","The price or fee changed. Here is the updated total.\n"],
  confirmed:["✅ আপনার অর্ডার নিশ্চিত হয়েছে! অর্ডার নম্বর {ref}। মোট {total} টাকা (ক্যাশ অন ডেলিভারি)। ধন্যবাদ!","✅ आपका ऑर्डर पक्का हो गया! ऑर्डर नंबर {ref}। कुल {total} टका। धन्यवाद!","✅ Your order is confirmed! Order number {ref}. Total {total} BDT. Thank you!"],
  cancel:["অর্ডারের খসড়া বাতিল করা হয়েছে। আর কিছু জানতে চাইলে লিখুন।","ऑर्डर का ड्राफ़्ट रद्द कर दिया गया।","The draft order has been cancelled."],
  lead:["ঠিক আছে, দোকানের একজন প্রতিনিধিকে জানানো হয়েছে — শীঘ্রই আপনার সাথে যোগাযোগ করবেন।","ठीक है, दुकान के प्रतिनिधि को सूचित कर दिया गया है — जल्द ही संपर्क करेंगे।","Done — the shop's representative has been notified and will contact you soon."],
  voice_fail:["দুঃখিত, ভয়েসটি বুঝতে পারিনি। আবার ভয়েস পাঠান বা লিখে জানান।","माफ़ कीजिए, वॉइस समझ नहीं पाई। फिर से भेजें या लिखकर बताएं।","Sorry, I couldn't understand the voice note. Please resend it or type your message."],
  unsupported:["আমি এখন শুধু লেখা আর ভয়েস মেসেজ বুঝি। অনুগ্রহ করে লিখে বা ভয়েসে জানান।","मैं अभी केवल टेक्स्ट और वॉइस संदेश समझती हूँ।","I can only read text and voice messages for now."]
};
const LI = {bn:0, hi:1, en:2};
const BN_DIGITS = "০১২৩৪৫৬৭৮৯";
function say(lang, key, v) {
  v = Object.assign({}, v || {});
  if (lang === "bn") for (const k of ["price","stock","qty","fee","total"]) if (v[k] !== undefined) v[k] = String(v[k]).replace(/\d/g, d => BN_DIGITS[d]);
  return T[key][LI[lang] ?? 0].replace(/\{(\w+)\}/g, (_, k) => (v[k] ?? "")).replace(/[ \t]+\n/g, "\n").trim();
}
function toAsciiDigits(s) {
  return String(s).replace(/[০-৯]/g, d => String(d.charCodeAt(0) - 0x09E6)).replace(/[०-९]/g, d => String(d.charCodeAt(0) - 0x0966));
}
function norm(s) {
  s = toAsciiDigits(String(s || "").normalize("NFKC")).toLowerCase().trim();
  return s.replace(/\s+/g, " ").replace(/^[\s.,!?।؟]+|[\s.,!?।؟]+$/g, "");
}
const CONFIRM = new Set(["অর্ডার নিশ্চিত","অর্ডার নিশ্চিত করুন","নিশ্চিত","হ্যাঁ","হ্যা","হাঁ","জি","জি হ্যাঁ","ঠিক আছে","কনফার্ম","confirm","confirm order","confirm my order","yes","ok","okay","haan","ha","hya","ji","ऑर्डर पक्का","ऑर्डर पक्का करें","पक्का","हाँ","हां","जी","जी हाँ","ठीक है"]);
const CANCEL = new Set(["বাতিল","বাতিল করুন","না","cancel","cancel order","no","रद्द","रद्द करें","नहीं"]);
const AGENT = new Set(["agent","human","প্রতিনিধি","মানুষ","प्रतिनिधि"]);
const WORDS = {"dui":2,"duita":2,"tin":3,"char":4,"pach":5,"ek":1,"ekta":1,"এক":1,"একটা":1,"একটি":1,"দুই":2,"দুটি":2,"দুটো":2,"তিন":3,"তিনটি":3,"চার":4,"চারটি":4,"পাঁচ":5,"পাঁচটি":5,"one":1,"two":2,"three":3,"four":4,"five":5,"एक":1,"दो":2,"तीन":3,"चार":4,"पाँच":5,"पांच":5};
function quantity(text) {
  const s = norm(text);
  if (WORDS[s]) return WORDS[s];
  const m = s.match(/^(\d{1,3})\s*(টি|টা|পিস|pcs|pc|piece|pieces|units?|ta|ti|nos|नग|पीस)?$/);
  if (m) return +m[1] > 0 ? +m[1] : null;
  if (s.length <= 30) {
    // ছোট বাক্য: "২ টা দিন", "dui ta lagbe", "I need 3"
    const nums = s.match(/\d{1,3}/g);
    if (nums && nums.length === 1 && +nums[0] > 0) return +nums[0];
    const w = s.split(" ").filter(x => WORDS[x]);
    if (w.length === 1) return WORDS[w[0]];
  }
  return null;
}
function language(text, fallback) {
  if (/[ঀ-৿]/.test(text)) return "bn";
  if (/[ऀ-ॿ]/.test(text)) return "hi";
  if (/[a-z]/i.test(text)) {
    if (/\b(ami|apni|apnar|koto|dam|nibo|nebo|chai|ache|kemon|bhai|vai|taka|koyta|ki)\b/i.test(text)) return "bn";
    if (/\b(kya|kitna|kitne|chahiye|hai|nahi|bhaiya|kaise|mujhe|aap)\b/i.test(text)) return "hi";
    return "en";
  }
  return fallback || "bn";
}
const GROUPS = [
  ["agent",["প্রতিনিধি","মানুষের সাথে","agent","human","प्रतिनिधि","insan"]],
  ["supplier",["সরবরাহ","সাপ্লায়ার","পাইকারি","supplier","wholesale","सप्लायर","थोक"]],
  ["delivery",["ডেলিভারি","ডেলিভারী","কুরিয়ার","delivery","shipping","courier","डिलीवरी"]],
  ["returns",["ফেরত","রিটার্ন","বদল","return","refund","exchange","वापस","रिटर्न"]],
  ["hours",["কখন খোলা","খোলা থাকে","সময়","hours","open","timing","समय","खुला"]],
  ["buy",["কিনব","কিনতে","নেব","নিবো","নিব","নিতে চাই","অর্ডার","buy","order","purchase","want","nibo","nebo","खरीद","ऑर्डर","चाहिए","लेना"]],
  ["info",["দাম","কত","স্টক","বিবরণ","price","cost","stock","detail","how much","dam","koto","कीमत","कितने","स्टॉक"]],
  ["list",["পণ্য","তালিকা","কি কি","কী কী","catalog","product","list","menu","उत्पाद","सूची"]],
  ["greet",["হ্যালো","হাই","সালাম","আসসালামু","hello","hi","hey","salam","assalamu","नमस्ते","हेलो"]]
];
function rules(text, catalog, last, lang) {
  const s = norm(text);
  let matched = catalog.filter(p => s.includes(norm(p.sku)) || s.includes(norm(p.name))).map(p => p.sku);
  if (!matched.length) {
    // আংশিক মিল: নামের কোনো শব্দ (যেমন "টি-শার্ট") বা কোডের প্রথম অংশ (যেমন "TSHIRT")
    let best = 0, hits = [];
    for (const p of catalog) {
      const toks = norm(p.name).split(/[\s,()/]+/).concat(norm(p.sku).split(/[-_.]/)).filter(t => t.length >= 3 && !/^\d+$/.test(t));
      const score = toks.filter(t => s.includes(t)).length;
      if (score > best) { best = score; hits = [p.sku]; } else if (score && score === best) hits.push(p.sku);
    }
    matched = hits;
  }
  const sku = matched.length === 1 ? matched[0] : "";
  let intent = "unknown";
  for (const [k, words] of GROUPS) {
    if (words.some(w => (/^[a-z ]+$/.test(w) ? new RegExp("\\b" + w + "\\b").test(s) : s.includes(w)))) { intent = k; break; }
  }
  if (intent === "unknown" && sku) intent = "info";
  if (matched.length > 1) return {intent:"list", sku:"", lang:language(text, lang)};
  return {intent, sku:(intent === "buy" || intent === "info") ? (sku || last || "") : sku, lang:language(text, lang)};
}
const INTENTS = ["info","buy","list","delivery","returns","hours","supplier","agent","greet","other","unknown"];
function parseAI(content, catalog, lang) {
  if (!content) return null;
  let s = String(content).replace(/<think>[\s\S]*?<\/think>/g, "");
  const a = s.indexOf("{"), b = s.lastIndexOf("}");
  if (a < 0 || b <= a) return null;
  try {
    const j = JSON.parse(s.slice(a, b + 1));
    const intent = INTENTS.includes(j.intent) ? j.intent : "unknown";
    const skus = new Set(catalog.map(p => p.sku));
    const sku = skus.has(String(j.sku || "").toUpperCase()) ? String(j.sku).toUpperCase() : "";
    const l = ["bn","hi","en"].includes(j.lang) ? j.lang : lang;
    const answer = typeof j.answer === "string" ? j.answer.trim().slice(0, 900) : "";
    const qty = Number.isInteger(+j.qty) && +j.qty > 0 && +j.qty < 1000 ? +j.qty : null;
    return {intent, sku, lang:l, answer, qty};
  } catch (e) { return null; }
}
function newSession(lang) { return {stage:"browse", lang:lang || "bn", last:"", draft:{}, history:[], updated:0}; }
// Returns {reply, order, lead}. Mutates st and profile (stock) — caller persists them.
function respond(profile, st, text, sug, ctx) {
  const cat = {}; for (const p of profile.products || []) cat[p.sku] = p;
  const s = norm(text);
  let lang = st.stage === "browse" ? (sug.lang || st.lang) : st.lang;
  if (!["bn","hi","en"].includes(lang)) lang = st.lang || "bn";
  st.lang = lang;
  const msg = (k, v) => say(lang, k, v);
  const reset = () => { st.draft = {}; st.stage = "browse"; };
  const names = () => Object.values(cat).filter(p => p.stock > 0).slice(0, 12).map(p => `${p.name} (${lang === "bn" ? String(p.price).replace(/\d/g, d => BN_DIGITS[d]) : p.price}৳)`).join(", ");
  const listing = () => Object.keys(cat).length ? msg("choose", {names:names() || Object.values(cat).map(p => p.name).join(", ")}) : msg("unknown");
  const out = {reply:"", order:null, lead:null};
  if (CANCEL.has(s) && st.stage !== "browse") { reset(); out.reply = msg("cancel"); return out; }
  if (AGENT.has(s) || (st.stage === "browse" && (sug.intent === "agent" || sug.intent === "supplier"))) {
    reset();
    out.lead = {reason: sug.intent === "supplier" ? "supplier" : "callback", text};
    out.reply = msg("lead"); return out;
  }
  if (st.stage === "browse") {
    const p = cat[sug.sku];
    switch (sug.intent) {
      case "delivery": out.reply = msg("delivery", {fee:profile.fee || 0, text:profile.delivery || ""}); return out;
      case "returns": out.reply = profile.returns || msg("unknown"); return out;
      case "hours": out.reply = profile.hours || msg("unknown"); return out;
      case "list": out.reply = listing(); return out;
      case "greet": out.reply = sug.answer || msg("hello", {shop:profile.business}); return out;
      case "info": case "buy":
        if (!p) { out.reply = listing(); return out; }
        st.last = p.sku;
        if (sug.intent === "info") { out.reply = msg("info", p); return out; }
        if (p.stock < 1) { out.reply = msg("stock", {stock:0}); return out; }
        const q0 = sug.qty && +sug.qty > 0 ? +sug.qty : null;
        st.draft = {sku:p.sku};
        if (q0 && q0 <= p.stock) { st.draft.qty = q0; st.stage = "buyer"; out.reply = msg("buyer"); return out; }
        st.stage = "quantity"; out.reply = msg("quantity", {name:p.name}); return out;
      default:
        out.reply = sug.answer || msg("unknown"); return out;
    }
  }
  const d = st.draft, p = cat[d.sku];
  if (!p) { reset(); out.reply = msg("unknown"); return out; }
  if (st.stage === "quantity") {
    const q = quantity(text);
    if (!q) { out.reply = msg("quantity", {name:p.name}); return out; }
    if (q > p.stock) { out.reply = msg("stock", {stock:p.stock}); return out; }
    d.qty = q; st.stage = "buyer"; out.reply = msg("buyer"); return out;
  }
  if (st.stage === "buyer") {
    const t = String(text).trim();
    if (t.length < 2 || t.length > 80 || CONFIRM.has(s)) { out.reply = msg("buyer"); return out; }
    d.buyer = t; st.stage = "address"; out.reply = msg("address"); return out;
  }
  const quote = () => {
    Object.assign(d, {name:p.name, price:+p.price, fee:+(profile.fee || 0)});
    d.total = d.price * d.qty + d.fee;
    return msg("review", d);
  };
  if (st.stage === "address") {
    const t = String(text).trim();
    if (t.length < 5 || t.length > 240 || CONFIRM.has(s)) { out.reply = msg("address"); return out; }
    d.address = t; st.stage = "review"; out.reply = quote(); return out;
  }
  if (st.stage === "review") {
    if (p.stock < d.qty) { st.stage = "quantity"; out.reply = msg("stock", {stock:p.stock}); return out; }
    if (d.price !== +p.price || d.fee !== +(profile.fee || 0) || d.name !== p.name) { out.reply = msg("changed") + quote(); return out; }
    if (!CONFIRM.has(s)) { out.reply = quote(); return out; }
    const ref = "DS" + Date.now().toString(36).toUpperCase().slice(-6);
    p.stock = p.stock - d.qty;
    out.order = {ref, sku:p.sku, product:p.name, qty:d.qty, price:d.price, fee:d.fee, total:d.total, buyer:d.buyer, address:d.address,
                 customer:(ctx && ctx.from) || "", customer_name:(ctx && ctx.name) || "", created:new Date().toISOString()};
    out.reply = msg("confirmed", {ref, total:d.total});
    reset(); return out;
  }
  reset(); out.reply = msg("unknown"); return out;
}
function parseProducts(text) {
  const list = [];
  for (const line of String(text || "").split(/\r?\n/)) {
    const parts = line.split("|").map(x => x.trim());
    if (parts.length < 3 || !parts[0]) continue;
    const sku = parts[0].toUpperCase().replace(/[^A-Z0-9._-]/g, "").slice(0, 32);
    const price = parseInt(toAsciiDigits(parts[2]).replace(/[^\d]/g, ""), 10);
    const stock = parseInt(toAsciiDigits(parts[3] || "0").replace(/[^\d]/g, ""), 10);
    if (!sku || !parts[1] || isNaN(price)) continue;
    list.push({sku, name:parts[1].slice(0, 100), price, stock:isNaN(stock) ? 0 : stock, details:(parts[4] || "").slice(0, 600)});
  }
  return list.slice(0, 200);
}
const DEMO_PROFILE = {
  business:"ডেমো দোকান", owner:"", lang:"bn", fee:60,
  delivery:"ঢাকার ভেতরে ১–২ দিন, ঢাকার বাইরে ৩–৫ দিন। ক্যাশ অন ডেলিভারি।",
  returns:"পণ্য হাতে পেয়ে ত্রুটি থাকলে ৩ দিনের মধ্যে বদলানো যাবে।",
  hours:"প্রতিদিন সকাল ১০টা থেকে রাত ৯টা।", faq:"",
  products:[
    {sku:"TSHIRT-01", name:"সুতি টি-শার্ট", price:450, stock:20, details:"১০০% সুতি, সাইজ M/L/XL।"},
    {sku:"PANJABI-02", name:"ঈদ পাঞ্জাবি", price:1450, stock:8, details:"কটন-লিনেন, সাইজ ৩৮–৪৪।"},
    {sku:"BAG-03", name:"লেদার ব্যাগ", price:2200, stock:5, details:"আসল চামড়া, ১ বছর ওয়ারেন্টি।"}
  ]
};
function systemPrompt(profile, stage) {
  const cat = (profile.products || []).map(p => `- ${p.sku} | ${p.name} | ${p.price} BDT | stock ${p.stock} | ${p.details || ""}`).join("\n");
  return `You are the WhatsApp sales assistant of the shop "${profile.business}" in Bangladesh. Customers write or speak Bangla, Hindi, English or mixed (Banglish/Hinglish).
Classify the customer's LAST message and reply with ONLY one JSON object, no other text:
{"intent":"<one of: info, buy, list, delivery, returns, hours, supplier, agent, greet, other>","sku":"<product code from the catalog or empty>","qty":<number or null>,"lang":"<bn|hi|en: the language the customer used; romanized Bangla = bn, romanized Hindi = hi>","answer":"<only for greet/other: a short friendly reply in that language>"}
Rules:
- info = asks price/stock/details of a product; buy = wants to order/purchase; list = asks what products exist.
- sku must be exactly one code from the catalog below, or "" if unsure. Use the conversation to resolve "this one"/"ওটা".
- For "answer": use ONLY the shop facts below. Never invent prices, discounts, stock, delivery times or promises. If unknown, say the shop will confirm. Max 2 sentences. Do not answer general-knowledge questions unrelated to the shop; politely steer back to the shop.
SHOP FACTS
Delivery fee: ${profile.fee || 0} BDT. Delivery: ${profile.delivery || "-"}
Returns: ${profile.returns || "-"}
Hours: ${profile.hours || "-"}
Other info: ${profile.faq || "-"}
CATALOG (code | name | price | stock | details)
${cat || "(empty)"}`;
}
// ===== end core =====
