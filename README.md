# 🍲 ANDAAZ SE
### *"Dadi ke haath ka swaad, ab exact grams mein!"*
> **Not just a recipe, a memory of home.**

## 💔 The Problem
In every Indian household, Dadi and Nani cook purely by generational instinct — *"thoda sa haldi daal do, ek mutthi dhaniya, chutki bhar namak"*. Nobody writes these recipes down, and nobody knows how many exact grams *"thoda sa"* really is. When hostel students move away or when elders are no longer around, priceless family recipes vanish forever.

## 💡 The Solution
**ANDAAZ SE** turns short, privacy-first cooking videos (**Hands + Kadhai Only — No Face**) into structured, repeatable recipes:
1. Captures Dadi's spoken Hindi instructions.
2. Converts traditional *"andaaz"* measurements into **exact grams, ml, calories, and protein**.
3. Generates a downloadable **Family Recipe Card** and saves it in a permanent **Family Vault**.
4. Unlocks **Hostel Mode Smart Grocery Shopping** — showing exact student quantities, total ₹ budget, buying sources (Blinkit / Zepto / Instamart / Local Kirana), and budget-saving Hostel Hacks.

---

## ✨ Features (Phase 1 – Phase 6)
- **Phase 1 — Home & Preferences:** Warm Indian kitchen palette (`#FFF8F0` & `#8B4513`), **Hinglish / Hindi / English** toggle, preset dishes + **Custom Dish** input, and **Ghar Mode / Hostel Mode** switch.
- **Phase 2 — Privacy-First Video Upload:** `.mp4` / `.mov` upload, dish-matched sample clips, **Family Privacy Guard** (*Hands + Kadhai Only, No Face*), and Audio Preview ON/OFF toggle.
- **Phase 3 — Voice Transcribe Engine:** Real video voice extraction + guided fallback with automatic detection of traditional *andaaz* phrases.
- **Phase 4 — LocalStack AWS Layer + Andaaz-to-Grams & Nutrition:** Live **AWS Cloud Status** badges (`LocalStack Connected` / `Real AWS Connected` / `Demo Mode`), exact grams conversion table, plus Total Calories, Protein, and Cooking Time.
- **Phase 5 — Final Recipe Card, Polly & Family Vault:** Bordered recipe card, `.txt` download, **AWS Polly** Hindi voice playback, and persistent **Family Vault** archive.
- **Phase 6 — Hostel Mode Smart Grocery Shopping:** Appears exclusively in **Hostel Mode** — item-wise INR budget table, total cost highlight, **Hostel Hack Box**, and 1-click Blinkit/Zepto copyable shopping list in 3 languages.

---

## ☁️ AWS Cloud Architecture (LocalStack + Real AWS)
```text
User (Browser / Mobile)
  -> Streamlit App (app.py)
  -> LocalStack S3 / Amazon S3 (andaaz-se-videos)
  -> AWS Lambda (Event Trigger)
  -> Amazon Transcribe (Hindi hi-IN Voice to Text)
  -> Amazon Bedrock / AWS Strands AI Agent (Andaaz -> Exact Grams + Nutrition)
  -> LocalStack DynamoDB / Amazon DynamoDB (Family Vault Table)
  -> Amazon Polly (Hindi Voice 'Aditi' MP3 Playback)