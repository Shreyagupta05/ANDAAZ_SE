# 🍲 ANDAAZ SE — Taste of Home
**Grandma’s taste, now in measurable quantities.**

**Author:** Shreya Gupta  
**GitHub:** [Shreyagupta05/ANDAAZ_SE](https://github.com/Shreyagupta05/ANDAAZ_SE)

---

## Who It’s Built For
**ANDAAZ SE** is built for two generations in every Indian household:
* **Mothers and Grandmothers** whose signature recipes live only in memory and intuition, often without written measurements.
* **Hostel Students and Young Professionals** cooking away from home who struggle to decode informal instructions like *"thoda sa haldi,"* *"ek mutthi dhaniya,"* or *"swad anusar namak."*

---

## What It Does
**ANDAAZ SE** is a privacy-first, multilingual (**English, Hindi, and Hinglish**) recipe preservation web application built with **Python** and **Streamlit**.

* **Privacy-First Recipe Capture:** Elders can record cooking clips showing only **hands and kadhai** (no face on camera) or speak directly into the **Live Mic**.
* **Andaaz to Exact Measurements:** Converts spoken cooking intuition into exact **grams, milliliters, estimated calories, and protein**, with a **Live Servings Scaler (1–10 servings)** and clean step-by-step instructions across all three languages.
* **Ghar Mode:** Enables hands-free cook-along with voice guidance and timers, printable PDF recipe card exports, and a **Family Vault** to preserve heirloom dishes.
* **Hostel Mode:** Generates an auto-synced **Hostel Grocery** list with approximate INR budgets and store suggestions (Blinkit, Zepto, local kirana), plus **Ask Dadi** for practical hostel utensil/ingredient swaps and a **Family Community** feed.

---

## Where AWS Fits
**ANDAAZ SE** is engineered with a modular, AWS-ready `boto3` service layer designed to scale cleanly to the cloud:
* **Amazon S3:** Durable cloud storage for uploaded kitchen videos.
* **Amazon Transcribe (`hi-IN` / `en-IN`):** Accurate Hindi, Hinglish, and Indian English speech-to-text.
* **Amazon Bedrock:** Context-aware *andaaz*-to-gram conversion, clean 3-language recipe generation, and conversational Dadi AI.
* **Amazon Polly:** Natural Indian neural voice playback for hands-free cook-along.
* **Amazon DynamoDB:** Persistent serverless storage for Family Vault recipes and community posts.

For reliable, zero-cost evaluation during the hackathon, the app runs on a deterministic **Local Engine** with **LocalStack** compatibility, allowing seamless transition to live AWS cloud services through environment credentials without modifying the core application code.