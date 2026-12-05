# DokanSwar (দোকানস্বর) — Free Multilingual WhatsApp Voice/Text Sales Agent on n8n

**DokanSwar** ("shop voice") is a free, open-source AI sales assistant for small shops in Bangladesh and South Asia.
Customers message a shop on WhatsApp — **by text or voice note, in Bangla, Hindi, English or mixed (Banglish/Hinglish)** —
and the agent answers product questions, quotes prices, takes orders and alerts the shop owner. It runs entirely on a
self-hosted **n8n** instance on an ordinary Windows PC — **no GPU, no paid service required**.

Built with Claude (Anthropic) as a coding partner.

## Features

- 📱 **WhatsApp Cloud API** (official, no ban-risk unofficial libraries) — text + voice notes, read receipts and typing indicator
- 🗣️ **Voice in, voice out** — speech-to-text and text-to-speech; replies as a voice note when the customer sends one
- 🌏 **Bangla / Hindi / English** detection (script + romanized), Bangla numerals in replies
- 🧠 **Bring any LLM** — any OpenAI-compatible endpoint: free cloud tiers, paid APIs, or a local model (Ollama / LM Studio). Only *Base URL, API key, Model* change
- 🔒 **The LLM never sets prices** — it only proposes intent + product code; a deterministic state machine computes price, stock and totals
- 🛟 **Works with no AI key at all** — built-in rule-based classifier as fallback (also used when the LLM fails or returns junk)
- 🛒 **Order flow**: product → quantity → recipient → address → summary → confirm; stock decremented, owner notified on WhatsApp
- 🧾 **Shop profile form & admin page** served by n8n itself (PIN-protected): products, delivery fee, policies, orders, callback requests
- 🎙️ **Browser voice demo with "call mode"** — talk to the agent hands-free without WhatsApp setup
- 🪟 **One-click Windows setup** — private Node 24 runtime, n8n, Cloudflare quick tunnel, workflow import + publish
- 🔗 Optional **bridge workflow** for the companion FastAPI server (`ENGINE=n8n-ai`)

## Repository layout

| Path | What it is |
|---|---|
| `workflows/dokanswar-whatsapp-ai-agent.json` | Main n8n workflow (import into n8n) |
| `workflows/dokanswar-server-bridge-optional.json` | Optional bridge for the FastAPI server |
| `windows/SETUP-ALL.cmd` | One-click install: Node 24 (private), n8n, cloudflared, import + publish |
| `windows/START-n8n.cmd`, `START-TUNNEL.cmd`, `RESTART-n8n.cmd` | Daily start scripts |
| `windows/UPDATE-KEEP-DATA.cmd` + `merge-update.js` | Update the workflow while keeping profile, key and orders |
| `src/core.js` | Order state machine, rule classifier, language templates (shared by Code nodes) |
| `src/gen.py` | Generates the workflow JSON from source (`python3 src/gen.py`) |
| `tests/` | Mock Graph/LLM/STT/TTS server, webhook driver, scenario suite, test report |
| `docs/SETUP-GUIDE-Bangla.md` | Step-by-step setup guide in Bangla (Meta test number, free keys, webhook) |

## Quick start (Windows)

1. Download this repo (Code → Download ZIP) and extract.
2. Double-click `windows/SETUP-ALL.cmd` (10–20 min first time). n8n opens at `http://localhost:5678`; create your local owner account.
3. In the workflow's **⚙️ Settings** node set `ADMIN_PIN` (6+ chars) and, optionally, your AI provider (`AI_BASE_URL`, `AI_API_KEY`, `AI_MODEL`, `STT_MODEL`). Save + Publish.
4. Shop profile: `http://localhost:5678/webhook/dokan-profile?pin=YOUR_PIN` · Orders: `/webhook/dokan-admin?pin=YOUR_PIN`
5. Voice demo: `http://localhost:5678/webhook/dokan-demo` (press 📞 for call mode).
6. WhatsApp: follow `docs/SETUP-GUIDE-Bangla.md` (free Meta test number + Cloudflare tunnel → webhook `https://<tunnel>/webhook/whatsapp`).

## How it works

```
WhatsApp ─▶ n8n webhook ─▶ ack 200 ─▶ parse/dedupe ─▶ (voice? download → STT)
        ─▶ Prepare (shop profile + last turns) ─▶ LLM: intent/sku/qty/lang JSON (optional)
        ─▶ Brain: validate, rules fallback, deterministic order state machine, persist
        ─▶ text reply ─▶ (TTS → upload → voice reply) ─▶ owner alert on new order/lead
```
State (profiles, sessions, orders) lives in n8n workflow static data — no database needed for a pilot.

## Testing

Tested on n8n 2.49.9 / Node 24 against a format-faithful mock of the WhatsApp Graph API and OpenAI-compatible
chat/STT/TTS endpoints (`tests/mock.py`), plus the real companion server for the bridge. See `tests/TEST-REPORT.md`.

## Limitations

- Live WhatsApp *calls* are not supported (requires Meta Calling API + business verification); voice notes are.
- `TTS_MODE=free` uses an unofficial Google Translate endpoint — for testing only; use `TTS_MODE=api` for production.
- Meta test numbers can message up to 5 verified recipients; temporary tokens last 24 h (see guide for a permanent system-user token).

## License

MIT — see `LICENSE`.
