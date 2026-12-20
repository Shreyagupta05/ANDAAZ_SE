# ANDAAZ SE — Taste of Home

A multilingual family recipe preservation and cooking assistant built with **Python** and **Streamlit**. It converts informal Indian cooking speech (such as *"katori"*, *"mutthi"*, or *"chutki"*) into exact grams, calories, scalable servings, hostel grocery lists, voice narration, exportable cookbooks, and family-scoped community posts.

## Key Features

- **Single Master State Sync (`master_recipe_text`):** Video chunks, live mic audio (`st.audio_input`), and manual edits feed one synchronized state across recipe cards, scaling, grocery lists, exports, and chat.
- **3-Language Experience:** Supports **English**, **Hindi**, and **Hinglish** across UI strings, recipe instructions, browser voice (`hi-IN` / `en-IN`), and exports.
- **Dynamic Measurement & Serving Scaling:** Detects dishes, resolves repeated ingredient mentions, converts traditional measures to grams/calories, and scales servings (`1`–`10`) live.
- **Decorated Cookbook & PDF Export:** Generates a styled HTML heritage cookbook (with print-to-PDF support), a 2-page `fpdf2` PDF book, and WhatsApp share text.
- **Hostel Grocery & Ask Dadi:** Computes itemized student-friendly grocery lists from scaled ingredients and answers substitution/calorie/step questions with intent matching.
- **Family Auth & Community Feed:** Provides Family Code login, WhatsApp invite text, and `Public` / `Private` post filtering backed by local JSON files.

## Project Structure

```text
ANDAAZ_SE/
├── app.py                  # Streamlit UI, tabs, sidebar controls, master state sync
├── requirements.txt        # Python dependencies
├── .gitignore              # Ignores venv, uploads, and local JSON test data
└── utils/
    ├── auth.py             # Family Code login, profiles, invites (users_data.json)
    ├── aws_services.py     # AWS service boundaries & LocalStack/fallback helpers
    ├── community.py        # Public/private feed, likes, ratings, comments (community_data.json)
    ├── cook_along.py       # Voice playback & step timer widget
    ├── dadi_helper.py      # Intent-based substitution & live recipe Q&A
    ├── dynamic_engine.py   # Dish detection, andaaz-to-grams math, 3-lang scripts
    ├── exporter.py         # HTML cookbook, 2-page PDF, browser TTS, WhatsApp share
    ├── grocery.py          # Dynamic hostel grocery & budget tab
    ├── scaler.py           # Serving multiplier logic
    └── transcribe.py       # Chunked video transcription & live mic handling
    ## 🎥 Demo Video
Watch the walkthrough of **ANDAAZ SE — Taste of Home**:
👉 [Watch Demo Video on YouTube](https://www.youtube.com/watch?v=EKA1LdO4bf4)