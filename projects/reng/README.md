# 🪞 Reng — AI color mirror (demo)

**Reng** (ڕەنگ, "color") is a magic mirror for clothing stores, malls and shoppers. It runs **two deep-learning models on the device** to recolor your clothes live and to find your personal **color season**, in **Kurdish (Sorani) or English**.

## What it does
- **Live mirror:** opens the camera and recolors the clothes you're wearing in real time, keeping folds, shadows and highlights
- **Smart "top only" mode:** finds your waistline by watching where the garment color changes, so only your top changes color (sleeve cuffs included)
- **AI vision view:** shows what the model sees: hair, face skin, body skin and clothes, plus the 478-point face mesh and both irises
- **Color analysis:**
  - samples skin (skipping eyes, brows and lips), hair and the iris ring in **CIE Lab** color space
  - **auto white balance** from the whites of the eyes (sclera), so lighting doesn't fool it
  - scores **undertone, depth, contrast and clarity**, then picks **1 of 12 color seasons** with a confidence score
  - notices when hair is covered (for example, by a hijab) and uses skin and eyes only
- **Personal palette:** 12 best colors, best neutrals, colors to avoid and jewelry metal, with a **ΔE match score** for any color you try
- **Best vs. avoid:** your photo shown side by side in your best and worst colors
- **Save your look** as an image
- **Private:** everything runs in the browser, and no photo leaves the device

## Tech
- Google **MediaPipe Tasks Vision** (WebAssembly + GPU): `selfie_multiclass_256x256` image segmenter (6 classes) and **Face Landmarker** (478 landmarks with iris refinement)
- Hand-written color science: sRGB → linear → XYZ (D65) → Lab, ΔE76 matching, robust percentile sampling
- Plain JavaScript and Canvas; the library is self-hosted in `lib/`, and the models load from Google's MediaPipe model storage

The sample photo is **Naz Gull**, my own AI character.

Built by **Naz Diyari** 💖

## Upgrades (Dec 2026)
- **Live camera reads 10 frames, not 1.** Skin, hair and eye colors are combined (median) across frames, so a flicker or a bad frame can't change your season. The result shows how many frames agreed.
- **Only the garment you're wearing gets recolored.** The clothes mask is split into connected pieces, then pieces with a very different color (a bag, a big print) and small islands sitting inside them (flowers on a bag) stay original. For white, black and gray clothes, brightness counts too.
- **Faster loading.** The AI engine and both models download at the same time, with a real MB progress bar, start quietly while you read the start screen, and are saved in the browser, so the second visit opens in about a second.
