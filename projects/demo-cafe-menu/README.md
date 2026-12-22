# ☕ Café Website + AI Helper “Ask Gul” (demo)

A sample website for a local café, built to show shops what I can make for them. **Gul & Bean is not a real café.**

- Menu that customers browse on their phone, with categories
- English ⇄ Kurdish (Sorani) switch, with right-to-left layout and Kurdish numbers
- Cart with quantities and total in IQD
- "Order on WhatsApp" builds the order message (in a real shop it opens WhatsApp with the message ready)
- **Ask Gul**, a chat helper that understands Kurdish (Sorani) and English:
  - suggests items by taste (cold, hot, sweet, fruity), caffeine, breakfast or budget ("something cold under 5,000", "کەمتر لە ٤٠٠٠ دینار")
  - handles spelling variants and Kurdish/Arabic digits
  - adds items straight to the order and suggests pairings
  - answers opening hours, location and how to order
  - runs fully in the browser, so a shop pays nothing per message
- One HTML file, no frameworks, loads fast on any phone

**Live demo:** [open it](https://nazabdalla44-del.github.io/projects/demo-cafe-menu/)

Built by Naz Diyari 💖

## Real WhatsApp orders (new)
The café owner types their WhatsApp number in the order window ("For the café owner"), or uses a link like `?wa=07701234567`. After that, "Send order on WhatsApp" opens WhatsApp with the order message ready to send.

## AI meaning search + food cards (new)
Ask Gul uses the same in-browser language model as Birsima (`ai-meaning.js`, BGE-small). "I didn't eat this morning" gets breakfast, "energy for studying" gets coffee and "a hot afternoon" gets iced drinks. Kurdish questions use the keyword brain. Menu pictures are now illustrated cards (`food-art.js`).
