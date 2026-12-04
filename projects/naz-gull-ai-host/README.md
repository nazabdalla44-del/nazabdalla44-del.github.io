# 💃 Naz Gull — AI Virtual Host (Kurdish + English)

Naz Gull is a talking, moving virtual host I designed and built. She speaks **Sorani Kurdish and English** with lip-synced video, and plays animated moves (wave, clap, hair flip, heart hands, pout, think) between answers.

👉 **Live demo:** [nazabdalla44-del.github.io/projects/naz-gull-ai-host](https://nazabdalla44-del.github.io/projects/naz-gull-ai-host/)

## How it works
- **Look & moves:** character designed with AI image tools; single images turned into short animated clips
- **Voice:** Gemini text-to-speech with a custom style prompt for a warm Sulaymaniyah Kurdish voice
- **Lip-sync:** [LatentSync 1.5](https://github.com/bytedance/LatentSync) running locally on a laptop RTX 4050 GPU, with a custom face-tracking helper (no cloud GPU needed)
- **Brain (full version):** microphone input in Kurdish or English → BM25 search over a knowledge base + Gemini answers, full-screen on a smart board
- **Demo page:** plain HTML/JS that switches between an idle loop, talking clips and move clips

## Demo features
- 💬 **Ask box:** type in English, Kurdish script or Kurdish in Latin letters (e.g. "slaw") and she picks the right answer
- 🌍 **Language switch:** the whole demo works in English or Sorani Kurdish, with optional subtitles in both languages
- 👆 **Poke her:** tap Naz Gull for cute reactions, but poke her 4 times and she pouts 😤
- 💃 **Alive while idle:** she plays small moves on her own while you're not clicking
- 🎬 Answers are followed by a matching move (wave, clap, heart hands, goodbye)

## This demo
This public demo uses new lines written just for the portfolio (4 English + 4 Kurdish). The full version was built as a virtual host for a school screen; its private knowledge base isn't included here.

---
Made by **Naz Diyari** 💖 — [back to portfolio](../../README.md)
