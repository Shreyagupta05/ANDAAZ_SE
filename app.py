import os
import datetime
import streamlit as st
from utils.auth import render_login_screen, render_sidebar_user_badge, render_profile_card
from utils.community import render_community_tab, get_user_community_stats
from utils.transcribe import get_transcript, transcribe_in_chunks, transcribe_live_mic
from utils.exporter import render_recipe_export_section
from utils.aws_services import (
    get_grams_from_bedrock,
    upload_to_s3,
    save_to_family_vault,
)
from utils.dynamic_engine import build_dynamic_recipe
from utils.scaler import scale_recipe_data
from utils.grocery import render_dynamic_grocery_tab
from utils.cook_along import render_cook_along_widget
from utils.dadi_helper import get_dadi_ui, get_dadi_reply


# ==========================================
# 1. PAGE CONFIG & GLOBAL CSS
# ==========================================
st.set_page_config(
    page_title="ANDAAZ SE | Taste of Home",
    page_icon="🍲",
    layout="wide",
    initial_sidebar_state="expanded",
)

# Vertical video (360px centered) + 4 Warm Theme Tabs + Clean UI CSS
st.markdown(
    """
    <style>
    [data-testid="stVideo"] {
        display: flex;
        justify-content: center;
        align-items: center;
    }

    [data-testid="stVideo"] video, video {
        max-height: 360px !important;
        width: auto !important;
        max-width: 100% !important;
        margin: 0 auto !important;
        border-radius: 12px;
        box-shadow: 0 4px 12px rgba(0, 0, 0, 0.15);
    }

    button[data-baseweb="tab"] {
        background-color: #FFF8F0;
        color: #8B4513;
        border-radius: 8px 8px 0 0;
        padding: 8px 16px;
        font-weight: 600;
    }
    button[data-baseweb="tab"][aria-selected="true"] {
        background-color: #8B4513 !important;
        color: #FFF8F0 !important;
    }

    header[data-testid="stHeader"] {visibility: hidden;}
    div[data-testid="stToolbar"] {visibility: hidden;}
    div[data-testid="stDecoration"] {visibility: hidden;}
    #MainMenu {visibility: hidden;}
    footer {visibility: hidden;}
    </style>
    """,
    unsafe_allow_html=True,
)


# ==========================================
# ==========================================
# 2. SESSION STATE INITIALIZATION
# ==========================================
defaults = {
    "cooking_preferences": None,
    "family_vault": [],
    "video_uploaded": False,
    "sample_clip_active": False,
    "video_path": None,
    "video_name": None,
    "last_uploaded_name": None,
    "mic_on": True,
    "transcript_ready": False,
    "transcript_data": None,
    "dadi_chat": [],
    "custom_grocery_items": [],
    "master_recipe_text": "",
    "master_recipe_box": "",
    "master_source": "none",
    "current_user": None,
    "dish_dropdown": "Gajar Halwa",
    "custom_dish_input": "",
    "mode_radio": "Ghar Mode",
}
for k, v in defaults.items():
    if k not in st.session_state:
        st.session_state[k] = v

def _sync_dish_state(new_dish, new_mode, new_lang, is_custom=False):
    """Dish badalte hi purana transcript/master text clear karke nayi dish lock karta hai."""
    old_dish = (st.session_state.get("cooking_preferences") or {}).get("dish")
    st.session_state["cooking_preferences"] = {
        "dish": new_dish,
        "mode": new_mode,
        "language": new_lang,
        "is_custom": is_custom,
    }
    if old_dish != new_dish:
        st.session_state["transcript_ready"] = False
        st.session_state["transcript_data"] = None
        st.session_state["custom_grocery_items"] = []
        st.session_state["master_recipe_text"] = ""
        st.session_state["master_recipe_box"] = ""
        st.session_state["master_source"] = "none"


def _on_dish_dropdown_change():
    picked = st.session_state.get("dish_dropdown", "Gajar Halwa")
    if picked != "Other (Type any dish)":
        st.session_state["custom_dish_input"] = ""
        _sync_dish_state(
            picked,
            st.session_state.get("mode_radio", "Ghar Mode"),
            st.session_state.get("selected_language", "Hinglish"),
            is_custom=False,
        )


def _on_custom_dish_change():
    typed = st.session_state.get("custom_dish_input", "").strip()
    if typed:
        st.session_state["dish_dropdown"] = "Other (Type any dish)"
        _sync_dish_state(
            typed,
            st.session_state.get("mode_radio", "Ghar Mode"),
            st.session_state.get("selected_language", "Hinglish"),
            is_custom=True,
        )


def _on_mode_change():
    prefs = st.session_state.get("cooking_preferences") or {}
    dish_now = (
        st.session_state.get("custom_dish_input", "").strip()
        or prefs.get("dish")
        or st.session_state.get("dish_dropdown", "Gajar Halwa")
    )
    st.session_state["cooking_preferences"] = {
        "dish": dish_now,
        "mode": st.session_state.get("mode_radio", "Ghar Mode"),
        "language": st.session_state.get("selected_language", "Hinglish"),
        "is_custom": bool(st.session_state.get("custom_dish_input", "").strip()) or prefs.get("is_custom", False),
    }
# ==========================================
# 3. COMPLETE 3-LANGUAGE TRANSLATIONS
# ==========================================
ui_translations = {
    "English": {
        "sidebar_caption": "❤️ Preserving Memories, One Recipe at a Time",
        "mission_title": "👵 Our Mission",
        "mission_desc": "Preserve traditional Indian family recipes for future generations.",
        "engine_ready": "⚡ Local Engine Ready",
        "made_in_india": "Made with ❤️ in India",
        "tagline": "Grandma's taste, now in measurable quantities!",
        "intro": "Preserving family recipes, one memory at a time.",
        "hero_banner": "❤️ Not just a recipe. A memory of home.",
        "tabs": [
            "🎬 Create Recipe",
            "📜 Recipe Card & Cook-Along",
            "🛒 Hostel Grocery",
            "👵 Ask Dadi & Community",
        ],
        "story_title": "👵 The Story Behind ANDAAZ SE",
        "story": "Every Indian family has special recipes that are never properly documented.",
        "problem": "A little turmeric, a handful of coriander, or simply add it by intuition!",
        "solution": "ANDAAZ SE transforms traditional cooking knowledge into easy-to-follow exact recipes.",
        "why_title": "✨ Why ANDAAZ SE?",
        "f1_title": "🎥 Video & Voice to Recipe",
        "f1_desc": "Turn family cooking videos or live Hindi speech into structured recipes.",
        "f2_title": "⚖️ Andaaz to Exact Grams",
        "f2_desc": "Convert traditional intuition into exact grams, calories, and scalable servings.",
        "f3_title": "🎒 Hostel Mode Ready",
        "f3_desc": "Adapt family recipes with exact student budgets and instant kitchen hacks.",
        "cook_header": "👩‍🍳 Let's Cook Something Special!",
        "dish": "Choose Your Dish",
        "select_recipe_label": "Select Recipe",
        "custom_dish_label": "Or type any custom dish (Optional)",
        "custom_dish_ph": "e.g. Upma, Aloo Paratha, Dal Tadka, Chai",
        "mode": "Choose Cooking Mode",
        "cooking_style_label": "Cooking Style",
        "start": "Start Cooking Journey",
        "ready": "Your cooking preferences are ready!",
        "setup_title": "🍲 Your Cooking Setup",
        "selected_dish_lbl": "Selected Dish:",
        "cooking_mode_lbl": "Cooking Mode:",
        "language_lbl": "Language:",
        "next": "Now upload a cooking video or use Live Mic below!",
        "ghar": "Traditional family-style cooking",
        "hostel": "Simple, budget-friendly cooking for hostel students",
        "privacy_banner": "🔒 Privacy First: Record only hands, ingredients, and utensils. Faces are not required.",
        "mic_header": "🎤 Live Mic: Speak Recipe → Instant Exact Grams",
        "mic_prompt": "🎙️ Click the mic and speak your recipe (e.g. 'Add 1 bowl suji, a little ghee, and salt to taste'):",
        "mic_btn": "✨ Convert Live Voice to Exact Grams",
        "mic_spinner": "Listening to Grandma's live voice...",
        "mic_success": "✅ Live voice captured successfully!",
        "mic_upgrade_info": "🎙️ For Live Mic, run `pip install --upgrade streamlit` in your terminal.",
        "chunk_spinner": "Listening in 15-second smart chunks so the app stays fast...",
        "edit_transcript_lbl": "📝 Master Recipe Text (Synced from Video / Live Mic — Edit or Type anytime):",
        "grams_header": "⚖️ Andaaz to Exact Grams & Nutrition",
        "cal_lbl": "🔥 Total Calories",
        "protein_lbl": "💪 Protein",
        "time_lbl": "⏱️ Cooking Time",
        "col_dadi_said": "Grandma Said",
        "col_exact_grams": "Exact Grams",
        "col_calories": "Calories",
        "card_header": "📜 Final Recipe Card & Family Vault",
        "dadi_inst_lbl": "👵 Grandma's Instructions:",
        "exact_ing_lbl": "⚖️ Exact Ingredients (Andaaz → Grams):",
        "vault_btn": "☁️ Save to Family Vault",
        "vault_title": "📚 Family Vault (Saved Family Recipes)",
        "vault_empty": "Your Family Vault is empty — click '☁️ Save to Family Vault' above to preserve your first recipe!",
        "vault_saved_grams": "⚖️ Saved Exact Grams:",
        "footer_1": "❤️ ANDAAZ SE | Preserving Memories, One Recipe at a Time",
        "footer_2": "🍲 Made with Love, Inspired by Indian Kitchens ❤️ | Local Engine Ready",
    },
    "Hindi": {
        "sidebar_caption": "❤️ यादों को संजोएं, एक-एक रेसिपी के साथ",
        "mission_title": "👵 हमारा मिशन",
        "mission_desc": "आने वाली पीढ़ियों के लिए पारंपरिक भारतीय पारिवारिक रेसिपी संजोना।",
        "engine_ready": "⚡ लोकल इंजन तैयार",
        "made_in_india": "भारत में ❤️ से निर्मित",
        "tagline": "दादी के हाथ का स्वाद, अब नाप-तौल के साथ!",
        "intro": "परिवार की रेसिपी और यादों को संजोएं।",
        "hero_banner": "❤️ सिर्फ एक रेसिपी नहीं, घर की यादें।",
        "tabs": [
            "🎬 रेसिपी बनाएं",
            "📜 रेसिपी कार्ड और कुक-अलॉन्ग",
            "🛒 हॉस्टल ग्रोसरी",
            "👵 दादी से पूछें और कम्युनिटी",
        ],
        "story_title": "👵 'अंदाज़ से' के पीछे की कहानी",
        "story": "हर भारतीय परिवार में कुछ खास रेसिपी होती हैं जो कभी ठीक से लिखी नहीं जातीं।",
        "problem": "थोड़ी हल्दी, एक मुट्ठी धनिया, या बस अंदाज़ से डाल दो!",
        "solution": "अंदाज़ से पारंपरिक खाना बनाने के ज्ञान को आसान और सटीक रेसिपी में बदलता है।",
        "why_title": "✨ 'अंदाज़ से' ही क्यों?",
        "f1_title": "🎥 वीडियो और आवाज़ से रेसिपी",
        "f1_desc": "कुकिंग वीडियो या लाइव आवाज़ को व्यवस्थित रेसिपी में बदलें।",
        "f2_title": "⚖️ अंदाज़ से सटीक ग्राम",
        "f2_desc": "पारंपरिक माप को सटीक ग्राम, कैलोरी और सर्विंग के हिसाब से बदलें।",
        "f3_title": "🎒 हॉस्टल मोड तैयार",
        "f3_desc": "छात्रों के बजट और आसान किचन हैक्स के साथ घर जैसा खाना।",
        "cook_header": "👩‍🍳 आइए कुछ खास बनाएं!",
        "dish": "अपनी डिश चुनें",
        "select_recipe_label": "रेसिपी चुनें",
        "custom_dish_label": "या कोई भी अपनी डिश लिखें (वैकल्पिक)",
        "custom_dish_ph": "जैसे: उपमा, आलू पराठा, दाल तड़का, चाय",
        "mode": "कुकिंग मोड चुनें",
        "cooking_style_label": "खाना बनाने का तरीका",
        "start": "खाना बनाना शुरू करें",
        "ready": "आपकी कुकिंग सेटिंग्स तैयार हैं!",
        "setup_title": "🍲 आपका कुकिंग सेटअप",
        "selected_dish_lbl": "चुनी गई डिश:",
        "cooking_mode_lbl": "कुकिंग मोड:",
        "language_lbl": "भाषा:",
        "next": "अब नीचे कुकिंग वीडियो अपलोड करें या लाइव माइक इस्तेमाल करें!",
        "ghar": "पारंपरिक घर जैसा खाना",
        "hostel": "हॉस्टल के छात्रों के लिए आसान और बजट वाला खाना",
        "privacy_banner": "🔒 प्राइवेसी सबसे पहले: सिर्फ हाथ, सामग्री और बर्तन रिकॉर्ड करें। चेहरा दिखाने की ज़रूरत नहीं।",
        "mic_header": "🎤 लाइव माइक: हिंदी बोलें → तुरंत सटीक ग्राम",
        "mic_prompt": "🎙️ माइक पर क्लिक करें और रेसिपी बोलें (जैसे: '1 कटोरी सूजी में थोड़ा घी और नमक डालो'):",
        "mic_btn": "✨ लाइव आवाज़ से सटीक ग्राम निकालें",
        "mic_spinner": "दादी की लाइव आवाज़ समझी जा रही है...",
        "mic_success": "✅ लाइव आवाज़ सफलतापूर्वक रिकॉर्ड हो गई!",
        "mic_upgrade_info": "🎙️ लाइव माइक के लिए टर्मिनल में `pip install --upgrade streamlit` चलाएं।",
        "chunk_spinner": "15-15 सेकंड के स्मार्ट हिस्सों में आवाज़ पढ़ी जा रही है...",
        "edit_transcript_lbl": "📝 मास्टर रेसिपी टेक्स्ट (वीडियो / माइक से सिंक — कभी भी एडिट या टाइप करें):",
        "grams_header": "⚖️ अंदाज़ से सटीक ग्राम और पोषण",
        "cal_lbl": "🔥 कुल कैलोरी",
        "protein_lbl": "💪 प्रोटीन",
        "time_lbl": "⏱️ पकाने का समय",
        "col_dadi_said": "दादी ने कहा",
        "col_exact_grams": "सटीक ग्राम",
        "col_calories": "कैलोरी",
        "card_header": "📜 फाइनल रेसिपी कार्ड और फैमिली वॉल्ट",
        "dadi_inst_lbl": "👵 दादी के निर्देश:",
        "exact_ing_lbl": "⚖️ सटीक सामग्री (अंदाज़ → ग्राम):",
        "vault_btn": "☁️ फैमिली वॉल्ट में सेव करें",
        "vault_title": "📚 फैमिली वॉल्ट (सेव की गई पारिवारिक रेसिपी)",
        "vault_empty": "अभी फैमिली वॉल्ट खाली है — ऊपर '☁️ फैमिली वॉल्ट में सेव करें' पर क्लिक करके पहली रेसिपी सेव करें!",
        "vault_saved_grams": "⚖️ सेव किए गए सटीक ग्राम:",
        "footer_1": "❤️ अंदाज़ से | यादों को संजोएं, एक-एक रेसिपी के साथ",
        "footer_2": "🍲 भारतीय रसोई से प्रेरित, प्यार से निर्मित ❤️ | लोकल इंजन तैयार",
    },
    "Hinglish": {
        "sidebar_caption": "❤️ Preserving Memories, One Recipe at a Time",
        "mission_title": "👵 Humara Mission",
        "mission_desc": "Aane wali generations ke liye ghar ki traditional recipes preserve karna.",
        "engine_ready": "⚡ Local Engine Ready",
        "made_in_india": "Made with ❤️ in India",
        "tagline": "Dadi ke haath ka swaad, ab exact grams mein!",
        "intro": "Ghar ki recipes aur memories ko preserve karo.",
        "hero_banner": "❤️ Sirf ek recipe nahi, ghar ki yaadein.",
        "tabs": [
            "🎬 Create Recipe",
            "📜 Recipe Card & Cook-Along",
            "🛒 Hostel Grocery",
            "👵 Ask Dadi & Community",
        ],
        "story_title": "👵 ANDAAZ SE ke Peeche ki Kahani",
        "story": "Har Indian family mein kuch special recipes hoti hain jo kabhi properly likhi nahi jaati.",
        "problem": "Thodi si haldi, ek mutthi dhaniya, ya bas andaaz se daal do!",
        "solution": "ANDAAZ SE traditional cooking knowledge ko simple aur exact recipes mein convert karta hai.",
        "why_title": "✨ ANDAAZ SE Hi Kyun?",
        "f1_title": "🎥 Video & Voice to Recipe",
        "f1_desc": "Family cooking video ya live Hindi voice ko structured recipe me badlo.",
        "f2_title": "⚖️ Andaaz to Exact Grams",
        "f2_desc": "Traditional andaaz ko exact grams, calories aur scalable servings me badlo.",
        "f3_title": "🎒 Hostel Mode Ready",
        "f3_desc": "Hostel budget, exact quantities aur instant Dadi kitchen hacks ke saath.",
        "cook_header": "👩‍🍳 Chalo Kuch Special Banayein!",
        "dish": "Apni Favourite Dish Choose Karo",
        "select_recipe_label": "Recipe Select Karo",
        "custom_dish_label": "Ya koi bhi custom dish likho (Optional)",
        "custom_dish_ph": "e.g. Upma, Aloo Paratha, Dal Tadka, Chai",
        "mode": "Cooking Mode Select Karo",
        "cooking_style_label": "Cooking Style",
        "start": "Chalo Cooking Shuru Karein",
        "ready": "Tumhari cooking preferences ready hain!",
        "setup_title": "🍲 Tumhara Cooking Setup",
        "selected_dish_lbl": "Selected Dish:",
        "cooking_mode_lbl": "Cooking Mode:",
        "language_lbl": "Language:",
        "next": "Ab neeche cooking video upload karo ya Live Mic use karo!",
        "ghar": "Bilkul ghar jaisa traditional cooking",
        "hostel": "Hostel students ke liye easy aur budget-friendly cooking",
        "privacy_banner": "🔒 Privacy First: Sirf haath, ingredients aur kadhai record karo. Face dikhane ki zaroorat nahi.",
        "mic_header": "🎤 Live Mic: Hindi Bolo → Instant Exact Grams",
        "mic_prompt": "🎙️ Mic par click karo aur Hindi me recipe bolo (jaise: '1 katori suji me thoda ghee daalo'):",
        "mic_btn": "✨ Live Awaaz se Exact Grams Nikalo",
        "mic_spinner": "Dadi ki live awaaz samajh rahe hain...",
        "mic_success": "✅ Live voice capture ho gayi!",
        "mic_upgrade_info": "🎙️ Live Mic ke liye terminal me `pip install --upgrade streamlit` chalao.",
        "chunk_spinner": "15-15 sec smart chunks me Dadi ki awaaz padh rahe hain...",
        "edit_transcript_lbl": "📝 Master Recipe Text (Video / Live Mic se synced — kabhi bhi edit ya type karo):",
        "grams_header": "⚖️ Andaaz to Exact Grams & Nutrition",
        "cal_lbl": "🔥 Total Calories",
        "protein_lbl": "💪 Protein",
        "time_lbl": "⏱️ Cooking Time",
        "col_dadi_said": "Dadi ne kaha",
        "col_exact_grams": "Exact Grams",
        "col_calories": "Calories",
        "card_header": "📜 Final Recipe Card & Family Vault",
        "dadi_inst_lbl": "👵 Dadi ke Instructions:",
        "exact_ing_lbl": "⚖️ Exact Ingredients (Andaaz → Grams):",
        "vault_btn": "☁️ Family Vault me Save Karo",
        "vault_title": "📚 Family Vault (Saved Family Recipes)",
        "vault_empty": "Abhi Family Vault khali hai — upar '☁️ Family Vault me Save Karo' par click karke Dadi ki pehli recipe save karo!",
        "vault_saved_grams": "⚖️ Saved Exact Grams:",
        "footer_1": "❤️ ANDAAZ SE | Preserving Memories, One Recipe at a Time",
        "footer_2": "🍲 Made with Love, Inspired by Indian Kitchens ❤️ | Local Engine Ready",
    },
}

scaler_translations = {
    "English": {
        "slider": "🍽️ Servings (For how many people?)",
        "tab2": "🍽️ **Serving Scaler:** Grams & calories live updated for {s} servings!",
    },
    "Hindi": {
        "slider": "🍽️ सर्विंग्स (कितने लोगों के लिए?)",
        "tab2": "🍽️ **सर्विंग स्केलर:** {s} लोगों के हिसाब से ग्राम और कैलोरी अपडेट हैं!",
    },
    "Hinglish": {
        "slider": "🍽️ Servings (Kitne logon ke liye?)",
        "tab2": "🍽️ **Serving Scaler:** {s} servings ke hisaab se grams aur calories live updated hain!",
    },
}

phase2_translations = {
    "English": {
        "header": "🎥 Upload Grandma's Cooking Video",
        "privacy_title": "🔒 Family Privacy Guard",
        "privacy_line1": "✅ Hands + Kadhai Only",
        "privacy_line2": "• No Face Required",
        "privacy_line3": "• Mute Audio Anytime",
        "mic_toggle": "🎙️ Audio Preview (ON / OFF)",
        "mic_on_msg": "🎙️ Audio ON: Capturing Grandma's voice instructions.",
        "mic_off_msg": "🔇 Audio Muted: Only hands and kadhai preview will play.",
        "uploader": "📤 Upload cooking video (.mp4 or .mov)",
        "sample_btn": "🎬 Try Sample Kitchen Video",
        "upload_success": "✅ Video uploaded:",
        "preview": "▶️ Video Preview:",
        "sample_success": "Sample Kitchen Clip Loaded — Ready to analyze Grandma's recipe!",
        "sample_info": "📹 Active Clip: Traditional Kitchen Recording (Hands + Kadhai Only)",
        "ready_status": "✅ Video ready for recipe extraction.",
    },
    "Hindi": {
        "header": "🎥 दादी का कुकिंग वीडियो अपलोड करें",
        "privacy_title": "🔒 फैमिली प्राइवेसी गार्ड",
        "privacy_line1": "✅ सिर्फ हाथ + कड़ाही",
        "privacy_line2": "• चेहरा दिखाने की ज़रूरत नहीं",
        "privacy_line3": "• ऑडियो कभी भी म्यूट करें",
        "mic_toggle": "🎙️ ऑडियो प्रीव्यू (चालू / बंद)",
        "mic_on_msg": "🎙️ ऑडियो चालू: दादी के कुकिंग निर्देश सुने जा रहे हैं।",
        "mic_off_msg": "🔇 ऑडियो म्यूट: सिर्फ हाथ और कड़ाही का वीडियो चलेगा।",
        "uploader": "📤 कुकिंग वीडियो अपलोड करें (.mp4 या .mov)",
        "sample_btn": "🎬 सैंपल किचन वीडियो आज़माएं",
        "upload_success": "✅ वीडियो अपलोड हो गया:",
        "preview": "▶️ वीडियो प्रीव्यू:",
        "sample_success": "सैंपल किचन क्लिप लोड हो गई — दादी की रेसिपी निकालने के लिए तैयार!",
        "sample_info": "📹 सक्रिय क्लिप: पारंपरिक किचन रिकॉर्डिंग (सिर्फ हाथ + कड़ाही)",
        "ready_status": "✅ वीडियो रेसिपी निकालने के लिए तैयार है।",
    },
    "Hinglish": {
        "header": "🎥 Dadi ka Cooking Video Upload Karo",
        "privacy_title": "🔒 Family Privacy Guard",
        "privacy_line1": "✅ Sirf Haath + Kadhai",
        "privacy_line2": "• Face Dikhane ki Zaroorat Nahi",
        "privacy_line3": "• Audio Kabhi Bhi Mute Karo",
        "mic_toggle": "🎙️ Audio Preview (ON / OFF)",
        "mic_on_msg": "🎙️ Audio ON: Dadi ke cooking instructions capture ho rahe hain.",
        "mic_off_msg": "🔇 Audio Muted: Sirf haath aur kadhai ka preview chalega.",
        "uploader": "📤 Cooking video upload karo (.mp4 ya .mov)",
        "sample_btn": "🎬 Sample Kitchen Video Try Karo",
        "upload_success": "✅ Video upload ho gaya:",
        "preview": "▶️ Video Preview:",
        "sample_success": "Sample Kitchen Clip Loaded — Dadi ki recipe analyze karne ke liye ready!",
        "sample_info": "📹 Active Clip: Traditional Kitchen Recording (Sirf Haath + Kadhai)",
        "ready_status": "✅ Video recipe extraction ke liye ready hai.",
    },
}

phase3_translations = {
    "English": {
        "header": "🎙️ Grandma's Voice Transcript",
        "need_video": "👆 Upload a cooking video or select 'Try Sample Kitchen Video' above to begin.",
        "btn": "✨ Extract Grandma's Instructions",
        "mic_note": "🔇 Preview audio is muted — voice transcript is still active.",
        "ready_status": "✅ Instructions extracted! Now open '📜 Recipe Card & Cook-Along' tab.",
    },
    "Hindi": {
        "header": "🎙️ दादी की आवाज़ का ट्रांसक्रिप्ट",
        "need_video": "👆 शुरू करने के लिए ऊपर कुकिंग वीडियो अपलोड करें या 'सैंपल किचन वीडियो' चुनें।",
        "btn": "✨ दादी के निर्देश निकालें",
        "mic_note": "🔇 प्रीव्यू ऑडियो म्यूट है — वॉइस ट्रांसक्रिप्ट सक्रिय है।",
        "ready_status": "✅ निर्देश तैयार हैं! अब '📜 रेसिपी कार्ड और कुक-अलॉन्ग' टैब खोलें।",
    },
    "Hinglish": {
        "header": "🎙️ Dadi ki Awaaz ka Transcript",
        "need_video": "👆 Shuru karne ke liye upar cooking video upload karo ya 'Sample Kitchen Video' select karo.",
        "btn": "✨ Dadi ke Instructions Nikalo",
        "mic_note": "🔇 Preview audio muted hai — voice transcript abhi bhi active hai.",
        "ready_status": "✅ Instructions tayyar hain! Ab upar '📜 Recipe Card & Cook-Along' tab kholo.",
    },
}

SAMPLE_VIDEO_MAP = {
    "Poha": os.path.join("demo_videos", "test_poha_dadi.mp4"),
    "Gajar Halwa": os.path.join("demo_videos", "test_gajar_halwa_dadi.mp4"),
    "Rajma Chawal": os.path.join("demo_videos", "test_rajma_chawal_dadi.mp4"),
    "Kadhai Paneer": os.path.join("demo_videos", "test_rajma_chawal_dadi.mp4"),
}


# ==========================================
# 4. SIDEBAR, LOGIN GATE & MAIN HEADER
# ==========================================
with st.sidebar:
    st.title("🍲 ANDAAZ SE")
    language = st.selectbox(
        "🌐 Language / भाषा",
        ["Hinglish", "Hindi", "English"],
        key="selected_language",
    )
    t = ui_translations[language]
    ts = scaler_translations[language]
    t2 = phase2_translations[language]
    t3 = phase3_translations[language]

    st.caption(t["sidebar_caption"])

    if st.session_state.get("current_user"):
        render_sidebar_user_badge(st.session_state["current_user"], language=language)

    st.divider()

    servings = st.slider(
        ts["slider"],
        min_value=1,
        max_value=10,
        value=1,
        key="servings_slider",
    )

    st.divider()
    st.subheader(t["mission_title"])
    st.write(t["mission_desc"])
    st.divider()
    st.success(t["engine_ready"])
    st.caption(t["made_in_india"])

# First Screen Login Gate (FIX 4)
if not st.session_state.get("current_user"):
    render_login_screen(language=language)
    st.stop()
prefs = st.session_state.get("cooking_preferences") or {}
typed_now = st.session_state.get("custom_dish_input", "").strip()
dropdown_now = st.session_state.get("dish_dropdown", "Gajar Halwa")

if typed_now:
    current_dish = typed_now
    is_custom_dish = True
elif prefs.get("dish"):
    current_dish = prefs["dish"]
    is_custom_dish = bool(prefs.get("is_custom", False))
else:
    current_dish = dropdown_now if dropdown_now != "Other (Type any dish)" else "Home Special Dish"
    is_custom_dish = False

current_mode = prefs.get("mode") or st.session_state.get("mode_radio", "Ghar Mode")
st.title("🍲 ANDAAZ SE")
st.subheader(t["tagline"])
st.write(t["intro"])
st.success(t["hero_banner"])
st.divider()


# ==========================================
# 5. APP KE 4 CLEAN USER-FRIENDLY TABS (3 LANGUAGES)
# ==========================================
tab1, tab2, tab3, tab4 = st.tabs(t["tabs"])
active_dish = current_dish


# ==========================================
# TAB 1: CREATE RECIPE (Setup + Video Upload + Live Mic + 15s Chunks + Master Sync)
# ==========================================
with tab1:
    with st.container(border=True):
        st.header(t["story_title"])
        st.write(t["story"])
        st.warning(t["problem"])
        st.write(t["solution"])

    st.divider()
    st.header(t["why_title"])
    col1, col2, col3 = st.columns(3)
    with col1:
        with st.container(border=True):
            st.subheader(t["f1_title"])
            st.write(t["f1_desc"])
    with col2:
        with st.container(border=True):
            st.subheader(t["f2_title"])
            st.write(t["f2_desc"])
    with col3:
        with st.container(border=True):
            st.subheader(t["f3_title"])
            st.write(t["f3_desc"])

    # Cooking Preferences Form
    st.divider()
    st.header(t["cook_header"])

    with st.container(border=True):
        f_col1, f_col2 = st.columns(2)
        with f_col1:
            st.subheader("🍛 " + t["dish"])
            dish_choice = st.selectbox(
                t["select_recipe_label"],
                [
                    "Gajar Halwa",
                    "Rajma Chawal",
                    "Poha",
                    "Kadhai Paneer",
                    "Other (Type any dish)",
                ],
                key="dish_dropdown",
                on_change=_on_dish_dropdown_change,
            )
            custom_dish = st.text_input(
                t["custom_dish_label"],
                placeholder=t["custom_dish_ph"],
                key="custom_dish_input",
                on_change=_on_custom_dish_change,
            )
        with f_col2:
            st.subheader("🏠 " + t["mode"])
            mode = st.radio(
                t["cooking_style_label"],
                ["Ghar Mode", "Hostel Mode"],
                key="mode_radio",
                on_change=_on_mode_change,
            )

        submitted = st.button(
            "✨ " + t["start"],
            type="primary",
            use_container_width=True,
            key="cooking_setup_submit",
        )

    if submitted:
        if custom_dish.strip():
            final_dish = custom_dish.strip()
            is_custom = True
        elif dish_choice == "Other (Type any dish)":
            final_dish = "Home Special Dish"
            is_custom = True
        else:
            final_dish = dish_choice
            is_custom = False

        _sync_dish_state(final_dish, mode, language, is_custom=is_custom)
        st.rerun()

    if st.session_state.get("cooking_preferences"):
        st.success("✅ " + t["ready"])
        with st.container(border=True):
            st.subheader(t["setup_title"])
            st.write(f"**{t['selected_dish_lbl']}** {current_dish}")
            st.write(f"**{t['cooking_mode_lbl']}** {current_mode}")
            st.write(f"**{t['language_lbl']}** {language}")
            if current_mode == "Ghar Mode":
                st.info("🏠 " + t["ghar"])
            else:
                st.info("🎒 " + t["hostel"])
            st.warning("🎥 " + t["next"])

    st.divider()
    st.info(t["privacy_banner"])

    # --- Video Upload Section ---
    st.divider()
    st.markdown(
        f"""
        <div style="
            background-color: #FFF8F0;
            border-left: 6px solid #8B4513;
            padding: 12px 18px;
            border-radius: 10px;
            margin-bottom: 16px;
        ">
            <h2 style="margin: 0; color: #8B4513;">{t2['header']}</h2>
        </div>
        """,
        unsafe_allow_html=True,
    )

    upload_col, privacy_col = st.columns([2, 1], gap="large")

    with privacy_col:
        with st.container(border=True):
            st.subheader(t2["privacy_title"])
            st.markdown(
                f"""
                <div style="
                    background-color: #FFF8F0;
                    border-left: 5px solid #8B4513;
                    padding: 12px 14px;
                    border-radius: 8px;
                    color: #3E2723;
                    margin-bottom: 12px;
                ">
                    <strong>{t2['privacy_line1']}</strong><br>
                    {t2['privacy_line2']}<br>
                    {t2['privacy_line3']}
                </div>
                """,
                unsafe_allow_html=True,
            )
            mic_on = st.toggle(t2["mic_toggle"], key="mic_on")
            st.caption(t2["mic_on_msg"] if mic_on else t2["mic_off_msg"])

    with upload_col:
        uploaded_video = st.file_uploader(
            t2["uploader"],
            type=["mp4", "mov"],
            key="phase2_video_uploader",
        )

        sample_clicked = st.button(
            t2["sample_btn"],
            use_container_width=True,
            key="phase2_sample_btn",
        )

        if sample_clicked:
            sample_path = SAMPLE_VIDEO_MAP.get(current_dish, SAMPLE_VIDEO_MAP["Poha"])
            st.session_state["sample_clip_active"] = True
            st.session_state["video_uploaded"] = True
            if sample_path and os.path.exists(sample_path):
                st.session_state["video_path"] = sample_path
                st.session_state["video_name"] = os.path.basename(sample_path)
            else:
                st.session_state["video_path"] = "SAMPLE_CLIP"
                st.session_state["video_name"] = "sample_kitchen_clip.mp4"
            st.session_state["transcript_ready"] = False
            st.session_state["transcript_data"] = None

        elif uploaded_video is not None:
            os.makedirs("uploads", exist_ok=True)
            save_path = os.path.join("uploads", uploaded_video.name)

            # Sirf naya video aane par hi disk par save karo (Windows file-lock bachane ke liye)
            if (st.session_state["last_uploaded_name"] != uploaded_video.name) or (
                not os.path.exists(save_path)
            ):
                with open(save_path, "wb") as f:
                    f.write(uploaded_video.getbuffer())
                st.session_state["transcript_ready"] = False
                st.session_state["transcript_data"] = None

            st.session_state["video_uploaded"] = True
            st.session_state["sample_clip_active"] = False
            st.session_state["video_path"] = save_path
            st.session_state["video_name"] = uploaded_video.name
            st.session_state["last_uploaded_name"] = uploaded_video.name

        elif not st.session_state["sample_clip_active"]:
            st.session_state["video_uploaded"] = False
            st.session_state["video_path"] = None
            st.session_state["video_name"] = None
            st.session_state["last_uploaded_name"] = None

        if st.session_state["sample_clip_active"]:
            st.success(t2["sample_success"])
            sample_path = SAMPLE_VIDEO_MAP.get(current_dish, SAMPLE_VIDEO_MAP["Poha"])
            if sample_path and os.path.exists(sample_path):
                st.markdown(f"**{t2['preview']}**")
                try:
                    st.video(sample_path, muted=not st.session_state["mic_on"])
                except TypeError:
                    st.video(sample_path)
            else:
                st.info(t2["sample_info"])

        elif (
            st.session_state["video_uploaded"]
            and st.session_state["video_path"]
            and os.path.exists(st.session_state["video_path"])
        ):
            st.success(f"{t2['upload_success']} {st.session_state['video_name']}")
            st.markdown(f"**{t2['preview']}**")
            try:
                st.video(
                    st.session_state["video_path"],
                    muted=not st.session_state["mic_on"],
                )
            except TypeError:
                st.video(st.session_state["video_path"])

    if st.session_state["video_uploaded"]:
        st.caption(t2["ready_status"])

    # --- Live Mic Recorder (3 Languages + Master Sync) ---
    st.divider()
    st.markdown(
        f"""
        <div style="
            background-color: #FFF8F0;
            border-left: 6px solid #8B4513;
            padding: 12px 18px;
            border-radius: 10px;
            margin-bottom: 12px;
        ">
            <h2 style="margin: 0; color: #8B4513;">{t['mic_header']}</h2>
        </div>
        """,
        unsafe_allow_html=True,
    )

    if hasattr(st, "audio_input"):
        mic_audio = st.audio_input(t["mic_prompt"], key="live_mic_recorder")

        if mic_audio is not None:
            if st.button(
                t["mic_btn"],
                type="primary",
                use_container_width=True,
                key="btn_live_mic_grams",
            ):
                with st.spinner(t["mic_spinner"]):
                    live_text, mic_status = transcribe_live_mic(
                        mic_audio.getvalue(), language=language
                    )
                    if live_text and live_text.strip():
                        st.session_state["master_recipe_text"] = live_text.strip()
                        st.session_state["master_recipe_box"] = live_text.strip()
                        st.session_state["master_source"] = "live_mic"
                        st.session_state["transcript_data"] = {
                            "text": live_text.strip(),
                            "engine_status": mic_status,
                            "source": "live_mic",
                        }
                        st.session_state["transcript_ready"] = True
                        st.success(f"{t['mic_success']} (⚡ {mic_status})")
                    else:
                        st.warning(f"⚠️ {mic_status}")
    else:
        st.info(t["mic_upgrade_info"])

    # --- 15-Sec Chunk Video Transcribe (Master Sync) ---
    st.divider()
    st.markdown(
        f"""
        <div style="
            background-color: #FFF8F0;
            border-left: 6px solid #8B4513;
            padding: 12px 18px;
            border-radius: 10px;
            margin-bottom: 16px;
        ">
            <h2 style="margin: 0; color: #8B4513;">{t3['header']}</h2>
        </div>
        """,
        unsafe_allow_html=True,
    )

    if not st.session_state.get("video_uploaded", False):
        st.info(t3["need_video"])
    else:
        if not st.session_state.get("mic_on", True):
            st.caption(t3["mic_note"])

        if st.button(
            t3["btn"],
            type="primary",
            use_container_width=True,
            key="phase3_transcribe_btn",
        ):
            with st.spinner(t["chunk_spinner"]):
                s3_res = upload_to_s3(st.session_state.get("video_path"))
                st.session_state["last_s3_uri"] = s3_res.get("s3_uri")

                video_path = st.session_state.get("video_path")
                use_real = not st.session_state.get("sample_clip_active", False)

                if use_real and video_path and os.path.exists(video_path):
                    chunk_text, engine_status = transcribe_in_chunks(
                        video_path, language=language
                    )
                    if chunk_text and chunk_text.strip():
                        st.session_state["master_recipe_text"] = chunk_text.strip()
                        st.session_state["master_recipe_box"] = chunk_text.strip()
                        st.session_state["master_source"] = "real_video"
                    else:
                        # Real video fail hone par kabhi sample recipe leak nahi hogi
                        st.session_state["master_recipe_text"] = ""
                        st.session_state["master_recipe_box"] = ""
                        st.session_state["master_source"] = "manual"
                        st.warning(f"⚠️ {engine_status}")
                    st.session_state["transcript_data"] = {
                        "text": st.session_state["master_recipe_text"],
                        "engine_status": engine_status,
                        "source": st.session_state["master_source"],
                    }
                    st.session_state["transcript_ready"] = True
                else:
                    # Explicitly marked Sample mode
                    sample_data = get_transcript(dish_name=current_dish, language=language)
                    st.session_state["master_recipe_text"] = sample_data["text"]
                    st.session_state["master_recipe_box"] = sample_data["text"]
                    st.session_state["master_source"] = "sample"
                    st.session_state["transcript_data"] = sample_data
                    st.session_state["transcript_ready"] = True

    # --- SINGLE MASTER RECIPE BOX (Video + Live Mic + Manual sab yahan sync honge) ---
    st.divider()
    source_badges = {
        "real_video": "🎬 Source: Real Video Speech",
        "live_mic": "🎤 Source: Live Mic Speech",
        "sample": "🧪 Source: Sample Recipe (Demo Clip)",
        "manual": "✍️ Source: Manual / Edited Recipe",
        "none": "✍️ Type recipe directly or extract from Video / Live Mic above",
    }
    st.caption(source_badges.get(st.session_state.get("master_source", "none"), ""))

    master_edited = st.text_area(
        t["edit_transcript_lbl"],
        height=140,
        key="master_recipe_box",
    )
    if master_edited != st.session_state.get("master_recipe_text", ""):
        st.session_state["master_recipe_text"] = master_edited
        if master_edited.strip() and st.session_state.get("master_source") == "none":
            st.session_state["master_source"] = "manual"

    if st.session_state.get("master_recipe_text", "").strip():
        quick_res = build_dynamic_recipe(
            transcript_text=st.session_state["master_recipe_text"],
            dish=current_dish,
            language=language,
            servings=servings,
        )
        banner_dish = current_dish if is_custom_dish else (quick_res.get("detected_dish") or current_dish)
        st.success(f"{t3['ready_status']}  |  🍲 **{banner_dish}**")


# ==========================================
# MASTER DYNAMIC COMPUTATION (TAB 2, TAB 3, TAB 4 SAB YAHAN SE SYNC HONGE)
# ==========================================
master_text = st.session_state.get("master_recipe_text", "").strip()

if master_text:
    bedrock_result = build_dynamic_recipe(
        transcript_text=master_text,
        dish=current_dish,
        language=language,
        servings=servings,
        fallback_fn=get_grams_from_bedrock,
    )
    # User ne custom dish type ki hai toh wahi naam lock rakho (Poha/Dal Tadka override nahi hoga)
    if is_custom_dish:
        active_dish = current_dish
    elif st.session_state.get("master_source") in ("real_video", "live_mic"):
        active_dish = bedrock_result.get("detected_dish") or current_dish
    else:
        active_dish = current_dish

    scripts_3 = bedrock_result.get("scripts_3lang", {})
    voice_3 = bedrock_result.get("voice_scripts_3lang", {})
    en_instructions = scripts_3.get("English") or master_text
    hi_instructions = scripts_3.get("Hindi") or master_text
    hing_instructions = scripts_3.get("Hinglish") or master_text
    voice_hi = voice_3.get("Hindi") or hi_instructions
    voice_en = voice_3.get("English") or en_instructions
    voice_script = voice_3.get(language) or hi_instructions
else:
    raw_fb = get_grams_from_bedrock("", dish=current_dish)
    bedrock_result = scale_recipe_data(raw_fb, servings)
    active_dish = current_dish
    en_instructions = get_transcript(dish_name=current_dish, language="English")["text"]
    hi_instructions = get_transcript(dish_name=current_dish, language="Hindi")["text"]
    hing_instructions = get_transcript(dish_name=current_dish, language="Hinglish")["text"]
    voice_hi = hi_instructions
    voice_en = en_instructions
    voice_script = en_instructions if language == "English" else hi_instructions

recipe_instructions = (
    en_instructions if language == "English"
    else (hi_instructions if language == "Hindi" else hing_instructions)
)


# ==========================================
# TAB 2: RECIPE CARD, 3-LANG INSTRUCTIONS, DECORATED BOOK & COOK-ALONG
# ==========================================
with tab2:
    st.markdown(
        f"""
        <div style="
            background-color: #FFF8F0;
            border-left: 6px solid #8B4513;
            padding: 12px 18px;
            border-radius: 10px;
            margin-bottom: 14px;
        ">
            <h2 style="margin: 0; color: #8B4513;">{t['grams_header']}</h2>
        </div>
        """,
        unsafe_allow_html=True,
    )

    st.caption(f"🍲 **{active_dish}**  |  {ts['tab2'].format(s=servings)}")

    m1, m2, m3 = st.columns(3)
    with m1:
        st.metric(t["cal_lbl"], f"{bedrock_result['total_calories']} kcal")
    with m2:
        st.metric(t["protein_lbl"], bedrock_result["protein"])
    with m3:
        st.metric(t["time_lbl"], bedrock_result["cook_time"])

    if bedrock_result.get("conversions"):
        grams_table = [
            {
                t["col_dadi_said"]: row["andaaz"],
                t["col_exact_grams"]: row["grams"],
                t["col_calories"]: f"{row['calories']} kcal",
            }
            for row in bedrock_result["conversions"]
        ]
        st.table(grams_table)

    # Final Recipe Card Section (English + Hindi + Hinglish)
    st.divider()
    st.markdown(
        f"""
        <div style="
            background-color: #FFF8F0;
            border-left: 6px solid #8B4513;
            padding: 12px 18px;
            border-radius: 10px;
            margin-bottom: 16px;
        ">
            <h2 style="margin: 0; color: #8B4513;">{t['card_header']}</h2>
        </div>
        """,
        unsafe_allow_html=True,
    )

    with st.container(border=True):
        card_left, card_right = st.columns([1.3, 1], gap="large")

        with card_left:
            st.subheader(f"🍲 {active_dish}")
            st.caption(
                f"Mode: **{current_mode}**  |  🍽️ **{servings}**  |  "
                f"🔥 **{bedrock_result['total_calories']} kcal**  |  "
                f"💪 **{bedrock_result['protein']}**  |  ⏱️ **{bedrock_result['cook_time']}**"
            )

            st.markdown("**🇬🇧 English Instructions (Exact Grams):**")
            st.markdown(
                f"""
                <div style="
                    background-color: #FFF8F0;
                    border-left: 5px solid #8B4513;
                    padding: 12px 14px;
                    border-radius: 8px;
                    color: #3E2723;
                    line-height: 1.6;
                    margin-bottom: 12px;
                ">
                    {en_instructions}
                </div>
                """,
                unsafe_allow_html=True,
            )

            st.markdown("**🇮🇳 हिंदी निर्देश (सटीक ग्राम):**")
            st.markdown(
                f"""
                <div style="
                    background-color: #FFF8F0;
                    border-left: 5px solid #A0522D;
                    padding: 12px 14px;
                    border-radius: 8px;
                    color: #3E2723;
                    line-height: 1.6;
                    margin-bottom: 10px;
                ">
                    {hi_instructions}
                </div>
                """,
                unsafe_allow_html=True,
            )

            with st.expander("🗣️ Hinglish Version (Exact Grams)", expanded=(language == "Hinglish")):
                st.write(hing_instructions)

        with card_right:
            st.markdown(f"**{t['exact_ing_lbl']}**")
            for row in bedrock_result["conversions"]:
                st.write(f"• **{row['andaaz']}** → `{row['grams']}` ({row['calories']} kcal)")

    # Family Vault Save Button
    vault_clicked = st.button(
        t["vault_btn"],
        type="primary",
        use_container_width=True,
        key="phase5_vault_btn",
    )

    if vault_clicked:
        record = {
            "dish": active_dish,
            "mode": current_mode,
            "servings": servings,
            "calories": bedrock_result["total_calories"],
            "protein": bedrock_result["protein"],
            "cook_time": bedrock_result["cook_time"],
            "ingredients": bedrock_result["conversions"],
            "instructions": f"EN: {en_instructions}\n\nHI: {hi_instructions}",
            "saved_at": datetime.datetime.now().strftime("%d %b %Y, %I:%M %p"),
        }
        vault_res = save_to_family_vault(record)
        st.session_state["family_vault"].append(record)
        st.success(f"✅ {vault_res['message']}")

    # Instant Decorated Recipe Book + 2-Page Designer PDF + Voice + WhatsApp Share
    render_recipe_export_section(
        dish_name=active_dish,
        servings=servings,
        mode=current_mode,
        calories=bedrock_result["total_calories"],
        protein=bedrock_result["protein"],
        cook_time=bedrock_result["cook_time"],
        conversions=bedrock_result["conversions"],
        en_inst=en_instructions,
        hi_inst=hi_instructions,
        hing_inst=hing_instructions,
        voice_hi=voice_hi,
        voice_en=voice_en,
        language=language,
        is_master_recipe=bool(master_text),
        user=st.session_state.get("current_user"),
    )

    # Real Hindi + English Voice & Cook-Along Timer
    st.divider()
    render_cook_along_widget(
        dish_name=active_dish,
        instructions=voice_script,
        language=language,
    )

    # Family Vault Saved Recipes
    st.write("")
    st.subheader(t["vault_title"])

    if not st.session_state["family_vault"]:
        st.caption(t["vault_empty"])
    else:
        for idx, saved in enumerate(reversed(st.session_state["family_vault"]), start=1):
            saved_serv = saved.get("servings", 1)
            with st.expander(
                f"🍲 {saved['dish']} ({saved['mode']}, {saved_serv} servings) — 🔥 {saved['calories']} kcal  |  🕒 {saved['saved_at']}",
                expanded=(idx == 1),
            ):
                st.write(f"**{t['protein_lbl']}:** {saved['protein']}  |  **{t['time_lbl']}:** {saved['cook_time']}")
                st.write(f"**{t['dadi_inst_lbl']}** {saved['instructions']}")
                st.markdown(f"**{t['vault_saved_grams']}**")
                for ing in saved["ingredients"]:
                    st.write(f"• {ing['andaaz']} → `{ing['grams']}` ({ing['calories']} kcal)")


# ==========================================
# TAB 3: HOSTEL GROCERY (100% Dynamic & Live Synced)
# ==========================================
with tab3:
    render_dynamic_grocery_tab(
        current_dish=active_dish,
        current_mode=current_mode,
        language=language,
        servings=servings,
        conversions=bedrock_result["conversions"],
    )


# ==========================================
# TAB 4: ASK DADI (INTENT-BASED HELPER) & FAMILY COMMUNITY
# ==========================================
with tab4:
    dadi_ui = get_dadi_ui(language)
    st.markdown(
        f"""
        <div style="
            background-color: #FFF8F0;
            border-left: 6px solid #8B4513;
            padding: 12px 18px;
            border-radius: 10px;
            margin-bottom: 14px;
        ">
            <h2 style="margin: 0; color: #8B4513;">{dadi_ui['header']}</h2>
            <p style="margin: 4px 0 0 0; color: #5D4037; font-size: 0.95rem;">{dadi_ui['subtitle']}</p>
        </div>
        """,
        unsafe_allow_html=True,
    )

    st.markdown(f"**{dadi_ui['quick_label']}**")
    q_list = dadi_ui["quick_questions"]
    row1_cols = st.columns(3)
    for i in range(min(3, len(q_list))):
        with row1_cols[i]:
            if st.button(q_list[i], key=f"dadi_quick_{i}", use_container_width=True):
                reply = get_dadi_reply(
                    q_list[i],
                    dish=active_dish,
                    language=language,
                    recipe_data=bedrock_result,
                    servings=servings,
                )
                st.session_state["dadi_chat"].insert(0, {"q": q_list[i], "a": reply})

    if len(q_list) > 3:
        row2_cols = st.columns(3)
        for idx_offset, i in enumerate(range(3, len(q_list))):
            with row2_cols[idx_offset]:
                if st.button(q_list[i], key=f"dadi_quick_{i}", use_container_width=True):
                    reply = get_dadi_reply(
                        q_list[i],
                        dish=active_dish,
                        language=language,
                        recipe_data=bedrock_result,
                        servings=servings,
                    )
                    st.session_state["dadi_chat"].insert(0, {"q": q_list[i], "a": reply})

    with st.form("dadi_chat_form", clear_on_submit=True):
        user_q = st.text_input(dadi_ui["input_label"], placeholder=dadi_ui["input_ph"])
        ask_submitted = st.form_submit_button(dadi_ui["ask_btn"], type="primary")
        if ask_submitted and user_q.strip():
            reply = get_dadi_reply(
                user_q.strip(),
                dish=active_dish,
                language=language,
                recipe_data=bedrock_result,
                servings=servings,
            )
            st.session_state["dadi_chat"].insert(0, {"q": user_q.strip(), "a": reply})

    if st.session_state["dadi_chat"]:
        for chat in st.session_state["dadi_chat"][:5]:
            st.markdown(
                f"""
                <div style="
                    background-color: #FFF8F0;
                    border-left: 5px solid #8B4513;
                    padding: 12px 16px;
                    border-radius: 8px;
                    margin-bottom: 10px;
                    color: #3E2723;
                ">
                    <div style="font-weight: 700; margin-bottom: 4px;">{dadi_ui['you_prefix']} {chat['q']}</div>
                    <div><strong>{dadi_ui['dadi_prefix']}</strong> {chat['a']}</div>
                </div>
                """,
                unsafe_allow_html=True,
            )
        if st.button(dadi_ui["clear_btn"], key="dadi_clear_btn"):
            st.session_state["dadi_chat"] = []
            st.rerun()

    # --- Family Profile Card & Real Community Feed ---
    st.divider()
    curr_user = st.session_state["current_user"]
    u_recipes, u_rating = get_user_community_stats(curr_user["user_id"])
    render_profile_card(
        user=curr_user,
        recipes_count=u_recipes,
        avg_rating=u_rating,
        language=language,
    )

    st.write("")
    render_community_tab(
        user=curr_user,
        current_dish=active_dish,
        language=language,
    )


# ==========================================
# 6. FOOTER
# ==========================================
st.divider()
st.caption(t["footer_1"])
st.caption(t["footer_2"])