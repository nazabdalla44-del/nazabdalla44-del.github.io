# 🎧 Sorani Kurdish TTS Listening Test

How well do AI voices speak **Central Kurdish (Sorani)**? I built a blind listening test to find out.

**▶ Try it:** https://nazabdalla44-del.github.io/projects/sorani-tts-listening-test/

## What it compares
| Voice | How it runs | License |
| --- | --- | --- |
| Vekol-TTS (RevgeAI) | Offline Piper / ONNX model, laptop CPU | CC BY-NC 4.0 |
| Gemini TTS (Callirrhoe) | Google cloud API | Google API output |

## How it works
- 15 test sentences, each aimed at a hard spot: dates and times, numbers, names, English words, abbreviations, questions, exclamations and long sentences.
- Each voice reads every sentence, which gives 30 clips. The clips play in random order with the voice name hidden.
- A native speaker rates **naturalness** and **pronunciation** from 1 to 5 and tags each mistake (wrong letter, stress, skipped word, number, name, English, intonation, glitch).
- Answers are saved in the browser and can be downloaded as CSV or JSON.
- Gemini read 5 sentences per recording to stay inside the free daily limit. I cut the recordings apart automatically at the silences, then checked that each clip's length matches its sentence.

## Results (native-speaker ratings, Dec 2026)
| Voice | Naturalness (1–5) | Pronunciation (1–5) |
| --- | --- | --- |
| Gemini TTS | **4.0** | **4.4** |
| Vekol-TTS | 2.8 | 3.5 |

- Vekol struggled with numbers, the abbreviation "د." and English words. On plain Kurdish sentences it scored 4/5.
- A text-normalization step (numbers, abbreviations and English written out as Kurdish words) is the clear next improvement for offline Sorani TTS.

## First measurements
- Vekol made each sentence in about 0.5 s on a normal laptop CPU, fully offline.
- On the sentence with numbers and the one with English words, Vekol's clips are about half as long as Gemini's. It may be skipping digits and Latin-script words, and the listening test will confirm it.

## Files
`index.html` (the test) · `sentences.json` · `manifest.json` (clips) · `results.json` (results) · `audio/` (30 MP3 clips)

---
Made by **Naz Diyari** 💖 — [back to portfolio](../../README.md)
