# 🛍️ Jil: AI shopping assistant for clothing stores

**Live demo:** https://nazabdalla44-del.github.io/projects/jil/

Customers describe what they need in Kurdish or English, like "a black dress for a wedding under 100k", «کراس و کەوا بۆ نەورۆز» or "white sneakers size 39", and Jil finds it.

## What it does
- **Understands requests:** item type, men/women, color, occasion (wedding, work, university, Newroz, Eid, sport…), style (modest, elegant, cozy, traditional), season, budget and size. Kurdish word endings (قاتی، کراسەکە) are handled.
- **AI meaning search** for English with the same in-browser language model as Birsima (BGE-small, `ai-meaning.js`), so "something warm for university" works even without exact words.
- **Size and stock check:** sold-out sizes are crossed out, and it warns when only a few are left.
- **Complete the look:** suggests matching pieces (shoes, bag, coat…) in colors that go together and suit the same occasion.
- **Try it in the mirror:** tops and dresses open the [Reng AI mirror](../reng/) with that exact color, so customers can see it on themselves.
- **Ask the shop on WhatsApp:** a ready message with the item, color, size and price.
- **Reviews with fit feedback:** customers rate the item and say if it runs small, true to size or large. Jil then gives size advice like "Most customers say it runs small. Take M instead of S."
- **❤️ Saved items:** customers save favorites and ask the shop about all of them in one WhatsApp message.
- **"Tell me when it's back":** for a sold-out size, customers leave their name and WhatsApp number.
- **Shop owner dashboard 🏪:** customers waiting for stock (restock, then tell them on WhatsApp in one tap), what people searched for but couldn't find, items running low, fit complaints per item, latest reviews (hide any), and settings.
- Sample reviews and searches are marked "sample" and can be turned off.
- 91 items in 22 styles, including Kurdish traditional clothes (kras u kawa, rank u chogha). All drawn in code, so a real shop would just add its photos.

The shop and its stock are made up. Reviews, requests and favorites are saved in the browser in this demo.

---
Made by **Naz Diyari** 💖 — [back to portfolio](../../README.md)
