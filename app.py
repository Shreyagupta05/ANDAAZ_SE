import os
import datetime
import streamlit as st
# Real Hindi + English Voice aur Cook-Along Timer ke liye
from utils.cook_along import render_cook_along_widget
# Servings ke hisaab se grams, calories aur grocery scale karne ke liye
from utils.scaler import scale_recipe_data, scale_grocery_plan
from utils.transcribe import get_transcript, transcribe_in_chunks, transcribe_live_mic
from utils.aws_services import (
    get_grams_from_bedrock,
    speak_recipe_polly,
    upload_to_s3,
    save_to_family_vault,
)
from utils.grocery import get_grocery_plan


# ==========================================
# 1. PAGE CONFIG & GLOBAL CSS (Hamesha sabse upar)
# ==========================================
st.set_page_config(
    page_title="ANDAAZ SE | Taste of Home",
    page_icon="🍲",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Vertical video fix (360px compact + centered) + 4 Tabs warm theme + Deploy menu hide
st.markdown(
    """
    <style>
    /* Video container ko center me laane ke liye */
    [data-testid="stVideo"] {
        display: flex;
        justify-content: center;
        align-items: center;
    }

    /* Vertical video ki height max 360px aur corners round karne ke liye */
    [data-testid="stVideo"] video, video {
        max-height: 360px !important;
        width: auto !important;
        max-width: 100% !important;
        margin: 0 auto !important;
        border-radius: 12px;
        box-shadow: 0 4px 12px rgba(0, 0, 0, 0.15);
    }

    /* 4 Tabs ke liye warm Indian theme (#FFF8F0 + #8B4513) */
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

    /* Deploy button aur 3-dot menu chhupane ke liye */
    header[data-testid="stHeader"] {visibility: hidden;}
    div[data-testid="stToolbar"] {visibility: hidden;}
    div[data-testid="stDecoration"] {visibility: hidden;}
    #MainMenu {visibility: hidden;}
    footer {visibility: hidden;}
    </style>
    """,
    unsafe_allow_html=True
)


# ==========================================
# 2. SESSION STATE INITIALIZATION
# ==========================================
if "cooking_preferences" not in st.session_state:
    st.session_state["cooking_preferences"] = None

if "family_vault" not in st.session_state:
    st.session_state["family_vault"] = []

if "show_blinkit_list" not in st.session_state:
    st.session_state["show_blinkit_list"] = False

if "video_uploaded" not in st.session_state:
    st.session_state["video_uploaded"] = False

if "sample_clip_active" not in st.session_state:
    st.session_state["sample_clip_active"] = False

if "video_path" not in st.session_state:
    st.session_state["video_path"] = None

if "video_name" not in st.session_state:
    st.session_state["video_name"] = None

if "last_uploaded_name" not in st.session_state:
    st.session_state["last_uploaded_name"] = None

if "mic_on" not in st.session_state:
    st.session_state["mic_on"] = True

if "transcript_ready" not in st.session_state:
    st.session_state["transcript_ready"] = False

if "transcript_data" not in st.session_state:
    st.session_state["transcript_data"] = None

# Family Community ke liye default Dadi recipes
if "community_recipes" not in st.session_state:
    st.session_state["community_recipes"] = [
        {
            "dadi": "Kamla Dadi (Indore)",
            "dish": "Indori Poha",
            "tip": "Poha dhokar 5 minute chhod do aur thodi si cheeni zaroor daalna!",
            "likes": 42,
        },
        {
            "dadi": "Savita Nani (Jaipur)",
            "dish": "Gajar Halwa",
            "tip": "Doodh kam aanch par kadhne do aur aakhir me 1 chammach desi ghee daalo.",
            "likes": 36,
        },
        {
            "dadi": "Meera Dadi (Lucknow)",
            "dish": "Suji Upma",
            "tip": "Suji ko halka khushboo aane tak dheemi aanch par bhuno, rang dark mat karna.",
            "likes": 29,
        },
    ]


# ==========================================
# 3. LANGUAGE TRANSLATIONS (3 Languages)
# ==========================================
translations = {
    "English": {
        "tagline": "Grandma's taste, now in measurable quantities!",
        "intro": "Preserving family recipes, one memory at a time.",
        "story": "Every Indian family has special recipes that are never properly documented.",
        "problem": "A little turmeric, a handful of coriander, or simply add it by intuition!",
        "solution": "ANDAAZ SE transforms traditional cooking knowledge into easy-to-follow exact recipes.",
        "dish": "Choose Your Dish",
        "custom_dish_label": "Or type any custom dish (Optional)",
        "custom_dish_ph": "e.g. Upma, Aloo Paratha, Dal Tadka, Chai",
        "mode": "Choose Cooking Mode",
        "start": "Start Cooking Journey",
        "ready": "Your cooking preferences are ready!",
        "next": "Let's preserve your family's special recipe!",
        "ghar": "Traditional family-style cooking",
        "hostel": "Simple cooking for hostel students",
    },
    "Hindi": {
        "tagline": "दादी के हाथ का स्वाद, अब नाप-तौल के साथ!",
        "intro": "परिवार की रेसिपी और यादों को संजोएं।",
        "story": "हर भारतीय परिवार में कुछ खास रेसिपी होती हैं जो कभी ठीक से लिखी नहीं जातीं।",
        "problem": "थोड़ी हल्दी, एक मुट्ठी धनिया, या बस अंदाज़ से डाल दो!",
        "solution": "अंदाज़ से पारंपरिक खाना बनाने के ज्ञान को आसान और सटीक रेसिपी में बदलता है।",
        "dish": "अपनी डिश चुनें",
        "custom_dish_label": "या कोई भी अपनी डिश लिखें (वैकल्पिक)",
        "custom_dish_ph": "जैसे: उपमा, आलू पराठा, दाल तड़का, चाय",
        "mode": "कुकिंग मोड चुनें",
        "start": "खाना बनाना शुरू करें",
        "ready": "आपकी कुकिंग सेटिंग्स तैयार हैं!",
        "next": "आइए परिवार की खास रेसिपी संजोएं!",
        "ghar": "पारंपरिक घर जैसा खाना",
        "hostel": "हॉस्टल के छात्रों के लिए आसान खाना",
    },
    "Hinglish": {
        "tagline": "Dadi ke haath ka swaad, ab exact grams mein!",
        "intro": "Ghar ki recipes aur memories ko preserve karo.",
        "story": "Har Indian family mein kuch special recipes hoti hain jo kabhi properly likhi nahi jaati.",
        "problem": "Thodi si haldi, ek mutthi dhaniya, ya bas andaaz se daal do!",
        "solution": "ANDAAZ SE traditional cooking knowledge ko simple aur exact recipes mein convert karta hai.",
        "dish": "Apni Favourite Dish Choose Karo",
        "custom_dish_label": "Ya koi bhi custom dish likho (Optional)",
        "custom_dish_ph": "e.g. Upma, Aloo Paratha, Dal Tadka, Chai",
        "mode": "Cooking Mode Select Karo",
        "start": "Chalo Cooking Shuru Karein",
        "ready": "Tumhari cooking preferences ready hain!",
        "next": "Chalo ghar ki special recipe preserve karein!",
        "ghar": "Bilkul ghar jaisa traditional cooking",
        "hostel": "Hostel students ke liye easy cooking",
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
        "expander": "👵 Grandma's Cooking Instructions",
        "detected": "✨ Detected Traditional Measurements:",
        "dish_label": "Dish:",
        "ready_status": "✅ Instructions extracted! Now open '📜 Recipe Card & Cook-Along' tab.",
    },
    "Hindi": {
        "header": "🎙️ दादी की आवाज़ का ट्रांसक्रिप्ट",
        "need_video": "👆 शुरू करने के लिए ऊपर कुकिंग वीडियो अपलोड करें या 'सैंपल किचन वीडियो' चुनें।",
        "btn": "✨ दादी के निर्देश निकालें",
        "mic_note": "🔇 प्रीव्यू ऑडियो म्यूट है — वॉइस ट्रांसक्रिप्ट सक्रिय है।",
        "expander": "👵 दादी के कुकिंग निर्देश",
        "detected": "✨ पहचाने गए पारंपरिक 'अंदाज़' माप:",
        "dish_label": "डिश:",
        "ready_status": "✅ निर्देश तैयार हैं! अब '📜 Recipe Card & Cook-Along' टैब खोलें।",
    },
    "Hinglish": {
        "header": "🎙️ Dadi ki Awaaz ka Transcript",
        "need_video": "👆 Shuru karne ke liye upar cooking video upload karo ya 'Sample Kitchen Video' select karo.",
        "btn": "✨ Dadi ke Instructions Nikalo",
        "mic_note": "🔇 Preview audio muted hai — voice transcript abhi bhi active hai.",
        "expander": "👵 Dadi ke Cooking Instructions",
        "detected": "✨ Detected Traditional 'Andaaz' Measurements:",
        "dish_label": "Dish:",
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
# 4. SIDEBAR & MAIN HEADER
# ==========================================
with st.sidebar:
    st.title("🍲 ANDAAZ SE")
    st.caption("❤️ Preserving Memories, One Recipe at a Time")
    st.divider()
    language = st.selectbox(
        "🌐 Choose Language",
        ["Hinglish", "Hindi", "English"],
        key="selected_language",
    )
    # 3 Languages (English, Hindi, Hinglish) ke liye Serving Scaler labels
    scaler_translations = {
        "English": {
            "slider": "🍽️ Servings (For how many people?)",
            "tab2": "🍽️ **Serving Scaler:** Grams & calories live updated for {s} servings!",
            "tab3": "🍽️ **Serving Scaler:** Grocery quantity & budget live updated for {s} servings!",
        },
        "Hindi": {
            "slider": "🍽️ सर्विंग्स (कितने लोगों के लिए?)",
            "tab2": "🍽️ **सर्विंग स्केलर:** {s} लोगों के हिसाब से ग्राम और कैलोरी अपडेट हैं!",
            "tab3": "🍽️ **सर्विंग स्केलर:** {s} लोगों के हिसाब से राशन और बजट अपडेट है!",
        },
        "Hinglish": {
            "slider": "🍽️ Servings (Kitne logon ke liye?)",
            "tab2": "🍽️ **Serving Scaler:** {s} servings ke hisaab se grams aur calories live updated hain!",
            "tab3": "🍽️ **Serving Scaler:** {s} servings ke hisaab se grocery quantity aur price live updated hai!",
        },
    }
    ts = scaler_translations[language]

    st.divider()
    # 1 se 10 servings ka live slider
    servings = st.slider(
        ts["slider"],
        min_value=1,
        max_value=10,
        value=1,
        key="servings_slider",
    )
    st.divider()
    st.subheader("👵 Our Mission")
    st.write("Preserve traditional Indian recipes for future generations.")
    st.divider()
    st.success("⚡ Local Engine Ready")
    st.caption("Made with ❤️ in India")

t = translations[language]
t2 = phase2_translations[language]
t3 = phase3_translations[language]

st.title("🍲 ANDAAZ SE")
st.subheader(t["tagline"])
st.write(t["intro"])
st.success("❤️ Not just a recipe. A memory of home.")
st.divider()


# ==========================================
# 5. APP KE 4 CLEAN USER-FRIENDLY TABS
# ==========================================
tab1, tab2, tab3, tab4 = st.tabs([
    "🎬 Create Recipe",
    "📜 Recipe Card & Cook-Along",
    "🛒 Hostel Grocery",
    "👵 Family Community",
])


# ==========================================
# TAB 1: CREATE RECIPE (Setup + Video Upload + 30s Chunk Transcribe)
# ==========================================
with tab1:
    # Emotional Story Box
    with st.container(border=True):
        st.header("👵 The Story Behind ANDAAZ SE")
        st.write(t["story"])
        st.warning(t["problem"])
        st.write(t["solution"])

    st.divider()
    st.header("✨ Why ANDAAZ SE?")
    col1, col2, col3 = st.columns(3)
    with col1:
        with st.container(border=True):
            st.subheader("🎥 Video to Recipe")
            st.write("Turn traditional cooking videos into structured recipes.")
    with col2:
        with st.container(border=True):
            st.subheader("⚖️ Andaaz to Grams")
            st.write("Convert traditional measurements into practical estimates.")
    with col3:
        with st.container(border=True):
            st.subheader("🎒 Hostel Mode")
            st.write("Adapt family recipes for hostel cooking.")

    # Cooking Preferences Form
    st.divider()
    st.header("👩‍🍳 Let's Cook Something Special!")

    with st.form("cooking_setup"):
        f_col1, f_col2 = st.columns(2)
        with f_col1:
            st.subheader("🍛 " + t["dish"])
            dish_choice = st.selectbox(
                "Select Recipe",
                [
                    "Gajar Halwa",
                    "Rajma Chawal",
                    "Poha",
                    "Kadhai Paneer",
                    "Other (Type any dish)",
                ],
            )
            custom_dish = st.text_input(
                t["custom_dish_label"],
                placeholder=t["custom_dish_ph"],
            )
        with f_col2:
            st.subheader("🏠 " + t["mode"])
            mode = st.radio("Cooking Style", ["Ghar Mode", "Hostel Mode"])

        submitted = st.form_submit_button(
            "✨ " + t["start"],
            type="primary",
            use_container_width=True,
        )

    if submitted:
        if custom_dish.strip():
            final_dish = custom_dish.strip()
        elif dish_choice == "Other (Type any dish)":
            final_dish = "Home Special Dish"
        else:
            final_dish = dish_choice

        st.session_state["cooking_preferences"] = {
            "dish": final_dish,
            "mode": mode,
            "language": language,
        }
        st.session_state["transcript_ready"] = False
        st.session_state["transcript_data"] = None
        st.session_state["show_blinkit_list"] = False

    # Current dish aur mode safely nikalo (baaki tabs me bhi yahi use hoga)
    if st.session_state.get("cooking_preferences"):
        preferences = st.session_state["cooking_preferences"]
        current_dish = preferences["dish"]
        current_mode = preferences["mode"]

        st.success("✅ " + t["ready"])
        with st.container(border=True):
            st.subheader("🍲 Your Cooking Setup")
            st.write("**Selected Dish:**", current_dish)
            st.write("**Cooking Mode:**", current_mode)
            st.write("**Language:**", preferences["language"])
            if current_mode == "Ghar Mode":
                st.info("🏠 " + t["ghar"])
            else:
                st.info("🎒 " + t["hostel"])
            st.warning("🎥 " + t["next"])
    else:
        current_dish = "Poha"
        current_mode = "Ghar Mode"

    # Privacy Note
    st.divider()
    st.info(
        "🔒 Privacy First: Record only hands, ingredients and cooking utensils. "
        "Faces are not required."
    )

    # --- PHASE 2: Video Upload Section ---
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
            if mic_on:
                st.caption(t2["mic_on_msg"])
            else:
                st.caption(t2["mic_off_msg"])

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
            if (not st.session_state["sample_clip_active"]) or (
                st.session_state["last_uploaded_name"] != uploaded_video.name
            ):
                os.makedirs("uploads", exist_ok=True)
                save_path = os.path.join("uploads", uploaded_video.name)

                with open(save_path, "wb") as f:
                    f.write(uploaded_video.getbuffer())

                if st.session_state["last_uploaded_name"] != uploaded_video.name:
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

        # Video Preview (CSS isko 360px compact aur center me rakhega)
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
        # --- FEATURE 1: Live Mic Recorder (10 sec Hindi bolo -> Grams nikle) ---
    st.divider()
    st.markdown(
        """
        <div style="
            background-color: #FFF8F0;
            border-left: 6px solid #8B4513;
            padding: 12px 18px;
            border-radius: 10px;
            margin-bottom: 12px;
        ">
            <h2 style="margin: 0; color: #8B4513;">🎤 Live Mic: 10 Sec Hindi Bolo → Exact Grams</h2>
        </div>
        """,
        unsafe_allow_html=True,
    )

    if hasattr(st, "audio_input"):
        # Mic se seedha Dadi ki awaaz record karo
        mic_audio = st.audio_input(
            "🎙️ Mic par click karo aur Hindi me recipe bolo (jaise: '1 katori suji me thoda ghee daalo'):",
            key="live_mic_recorder",
        )

        if mic_audio is not None:
            if st.button(
                "✨ Live Awaaz se Exact Grams Nikalo",
                type="primary",
                use_container_width=True,
                key="btn_live_mic_grams",
            ):
                with st.spinner("Dadi ki live awaaz samajh rahe hain..."):
                    live_text, mic_status = transcribe_live_mic(mic_audio.getvalue())

                    # Base template le kar live text save karo
                    try:
                        mic_data = get_transcript(
                            dish_name=current_dish,
                            language=language,
                            video_path=None,
                            use_real_audio=False,
                        )
                    except TypeError:
                        mic_data = get_transcript(dish_name=current_dish, language=language)

                    mic_data["text"] = live_text
                    mic_data["source"] = "live_voice"
                    mic_data["engine_status"] = mic_status

                    st.session_state["transcript_data"] = mic_data
                    st.session_state["transcript_ready"] = True
                    st.session_state["live_mic_text"] = live_text
                    st.success(f"✅ Live voice capture ho gayi! (⚡ {mic_status})")

        # Agar live mic se text aa gaya hai to yahin quick preview + grams dikhao
        if st.session_state.get("live_mic_text"):
            edited_mic_text = st.text_area(
                "📝 Aapne Ye Bola (Zaroorat ho to edit karo):",
                value=st.session_state["live_mic_text"],
                height=100,
                key="live_mic_edit_box",
            )
            st.session_state["live_mic_text"] = edited_mic_text
            if st.session_state.get("transcript_data"):
                st.session_state["transcript_data"]["text"] = edited_mic_text

            # Live grams preview yahin dikha do (Tab 2 me bhi auto update ho gaya hai!)
            quick_grams = get_grams_from_bedrock(edited_mic_text, dish=current_dish)
            st.markdown("**⚖️ Instant Grams Preview (Poora Card Tab 2 me tayyar hai):**")
            for row in quick_grams["conversions"]:
                st.write(f"• **{row['andaaz']}** → `{row['grams']}` ({row['calories']} kcal)")
    else:
        st.info("🎙️ Live Mic ke liye terminal me `pip install --upgrade streamlit` chalao.")

    # --- PHASE 3: 30-Sec Chunk Transcribe + Editable Box ---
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
            with st.spinner("30-30 sec chunks me Dadi ki awaaz padh rahe hain... app hang nahi hoga!"):
                # Safe storage sync (local fallback ready)
                s3_res = upload_to_s3(st.session_state.get("video_path"))
                st.session_state["last_s3_uri"] = s3_res.get("s3_uri")

                video_path = st.session_state.get("video_path")
                use_real = not st.session_state.get("sample_clip_active", False)

                # Base template (dish info aur andaaz phrases ke liye)
                try:
                    base_data = get_transcript(
                        dish_name=current_dish,
                        language=language,
                        video_path=None,
                        use_real_audio=False,
                    )
                except TypeError:
                    base_data = get_transcript(dish_name=current_dish, language=language)

                # Real video hai to 30-sec chunks me safely transcribe karo
                if use_real and video_path and os.path.exists(video_path):
                    chunk_text, engine_status = transcribe_in_chunks(video_path)
                    base_data["text"] = chunk_text
                    base_data["source"] = "live_voice"
                    base_data["engine_status"] = engine_status
                else:
                    base_data["engine_status"] = "Local Engine Ready"

                st.session_state["transcript_data"] = base_data
                st.session_state["transcript_ready"] = True

        if st.session_state["transcript_ready"] and st.session_state["transcript_data"]:
            transcript_info = st.session_state["transcript_data"]

            with st.expander(t3["expander"], expanded=True):
                engine_label = transcript_info.get("engine_status", "Local Engine Ready")
                st.caption(f"🍛 **{t3['dish_label']}** {transcript_info['dish']}  |  ⚡ {engine_label}")

                # Editable text box - kabhi blank nahi hoga aur user edit kar sakta hai
                edited_text = st.text_area(
                    "📝 Dadi ki Recipe Transcript (Zaroorat ho to yahan edit karo):",
                    value=transcript_info.get("text", ""),
                    height=140,
                    key="phase3_editable_transcript",
                )
                # Edited text ko save rakho taaki Tab 2 me yahi use ho
                st.session_state["transcript_data"]["text"] = edited_text

                st.markdown(f"**{t3['detected']}**")
                badges_html = "".join(
                    f'<span style="background-color:#8B4513; color:#FFF8F0; padding:4px 10px; '
                    f'border-radius:14px; margin-right:8px; font-size:0.88rem; display:inline-block; margin-bottom:6px;">'
                    f'⚖️ {word}</span>'
                    for word in transcript_info["andaaz_phrases"]
                )
                st.markdown(badges_html, unsafe_allow_html=True)

            st.success(t3["ready_status"])


# ==========================================
# TAB 2: RECIPE CARD & COOK-ALONG (Grams + Nutrition + Card + Vault)
# ==========================================
with tab2:
    st.markdown(
        """
        <div style="
            background-color: #FFF8F0;
            border-left: 6px solid #8B4513;
            padding: 12px 18px;
            border-radius: 10px;
            margin-bottom: 14px;
        ">
            <h2 style="margin: 0; color: #8B4513;">⚖️ Andaaz to Exact Grams & Nutrition</h2>
        </div>
        """,
        unsafe_allow_html=True,
    )

    active_transcript_text = (
        st.session_state["transcript_data"]["text"]
        if st.session_state.get("transcript_data")
        else ""
    )
# Grams aur calories ko servings ke hisaab se live multiply karo
    raw_bedrock_result = get_grams_from_bedrock(active_transcript_text, dish=current_dish)
    bedrock_result = scale_recipe_data(raw_bedrock_result, servings)
    st.caption(ts["tab2"].format(s=servings))
    # Metrics: Calories + Protein + Cooking Time
    m1, m2, m3 = st.columns(3)
    with m1:
        st.metric("🔥 Total Calories", f"{bedrock_result['total_calories']} kcal")
    with m2:
        st.metric("💪 Protein", bedrock_result["protein"])
    with m3:
        st.metric("⏱️ Cooking Time", bedrock_result["cook_time"])

    # Exact Grams Table
    grams_table = [
        {
            "Dadi ne kaha": row["andaaz"],
            "Exact Grams": row["grams"],
            "Calories": f"{row['calories']} kcal",
        }
        for row in bedrock_result["conversions"]
    ]
    st.table(grams_table)

    # Final Recipe Card Section
    st.divider()
    st.markdown(
        """
        <div style="
            background-color: #FFF8F0;
            border-left: 6px solid #8B4513;
            padding: 12px 18px;
            border-radius: 10px;
            margin-bottom: 16px;
        ">
            <h2 style="margin: 0; color: #8B4513;">📜 Final Recipe Card & Family Vault</h2>
        </div>
        """,
        unsafe_allow_html=True,
    )

    if active_transcript_text:
        recipe_instructions = active_transcript_text
    else:
        try:
            recipe_instructions = get_transcript(
                dish_name=current_dish, language=language, use_real_audio=False
            )["text"]
        except TypeError:
            recipe_instructions = get_transcript(
                dish_name=current_dish, language=language
            )["text"]

    with st.container(border=True):
        card_left, card_right = st.columns([1.2, 1], gap="large")

        with card_left:
            st.subheader(f"🍲 {current_dish}")
            st.caption(
                f"Mode: **{current_mode}**  |  🔥 **{bedrock_result['total_calories']} kcal**  |  "
                f"💪 **{bedrock_result['protein']}**  |  ⏱️ **{bedrock_result['cook_time']}**"
            )
            st.markdown("**👵 Dadi ke Instructions:**")
            st.markdown(
                f"""
                <div style="
                    background-color: #FFF8F0;
                    border-left: 5px solid #8B4513;
                    padding: 14px 16px;
                    border-radius: 8px;
                    color: #3E2723;
                    line-height: 1.6;
                ">
                    {recipe_instructions}
                </div>
                """,
                unsafe_allow_html=True,
            )

        with card_right:
            st.markdown("**⚖️ Exact Ingredients (Andaaz -> Grams):**")
            for row in bedrock_result["conversions"]:
                st.write(f"• **{row['andaaz']}** → `{row['grams']}` ({row['calories']} kcal)")

    # Downloadable TXT content tayyar karo
    ingredients_txt = "\n".join(
        f"- {row['andaaz']} -> {row['grams']} ({row['calories']} kcal)"
        for row in bedrock_result["conversions"]
    )
    recipe_txt_content = (
        f"ANDAAZ SE - FAMILY RECIPE CARD\n"
        f"Tagline: Dadi ke haath ka swaad, ab exact grams mein!\n"
        f"==========================================\n"
        f"Dish: {current_dish}\n"
        f"Mode: {current_mode}\n"
        f"Calories: {bedrock_result['total_calories']} kcal | Protein: {bedrock_result['protein']} | Time: {bedrock_result['cook_time']}\n\n"
        f"EXACT INGREDIENTS:\n{ingredients_txt}\n\n"
        f"DADI KE INSTRUCTIONS:\n{recipe_instructions}\n"
    )

    btn_col1, btn_col2, btn_col3 = st.columns(3)

    with btn_col1:
        st.download_button(
            label="📥 Download Recipe (.txt)",
            data=recipe_txt_content,
            file_name=f"andaaz_se_{current_dish.lower().replace(' ', '_')}.txt",
            mime="text/plain",
            use_container_width=True,
            key="phase5_download_btn",
        )

    with btn_col2:
        polly_clicked = st.button(
            "🔊 Dadi ki Awaaz me Suno",
            use_container_width=True,
            key="phase5_polly_btn",
        )

    with btn_col3:
        vault_clicked = st.button(
            "☁️ Family Vault me Save Karo",
            type="primary",
            use_container_width=True,
            key="phase5_vault_btn",
        )

    # Voice Playback (Local Engine Ready fallback)
    if polly_clicked:
        polly_res = speak_recipe_polly(
            f"{current_dish} banane ka tarika. {recipe_instructions}"
        )
        if polly_res["success"] and polly_res["audio_path"] and os.path.exists(polly_res["audio_path"]):
            st.success(f"🔊 {polly_res['message']}")
            st.audio(polly_res["audio_path"], format="audio/mp3")
        else:
            st.info("🔊 Local Engine Ready! (Hindi voice engine active hote hi Dadi ki awaaz play hogi.)")
    # --- FEATURE 3: Real Hindi + English Voice & Cook-Along Timer ---
    st.divider()
    render_cook_along_widget(
        dish_name=current_dish,
        instructions=recipe_instructions,
        language=language,
    )
    # Family Vault me save karo
    if vault_clicked:
        record = {
            "dish": current_dish,
            "mode": current_mode,
            "calories": bedrock_result["total_calories"],
            "protein": bedrock_result["protein"],
            "cook_time": bedrock_result["cook_time"],
            "ingredients": bedrock_result["conversions"],
            "instructions": recipe_instructions,
            "saved_at": datetime.datetime.now().strftime("%d %b %Y, %I:%M %p"),
        }
        vault_res = save_to_family_vault(record)
        st.session_state["family_vault"].append(record)
        st.success(f"✅ {vault_res['message']}")

    # Family Vault Saved Recipes list
    st.write("")
    st.subheader("📚 Family Vault (Saved Family Recipes)")

    if not st.session_state["family_vault"]:
        st.caption("Abhi Family Vault khali hai — upar '☁️ Family Vault me Save Karo' par click karke Dadi ki pehli recipe save karo!")
    else:
        for idx, saved in enumerate(reversed(st.session_state["family_vault"]), start=1):
            with st.expander(
                f"🍲 {saved['dish']} ({saved['mode']}) — 🔥 {saved['calories']} kcal  |  🕒 {saved['saved_at']}",
                expanded=(idx == 1),
            ):
                st.write(f"**💪 Protein:** {saved['protein']}  |  **⏱️ Time:** {saved['cook_time']}")
                st.write(f"**👵 Dadi ke Instructions:** {saved['instructions']}")
                st.markdown("**⚖️ Saved Exact Grams:**")
                for ing in saved["ingredients"]:
                    st.write(f"• {ing['andaaz']} → `{ing['grams']}` ({ing['calories']} kcal)")


# ==========================================
# TAB 3: HOSTEL GROCERY (Smart Shopping List & Budget)
# ==========================================
with tab3:
    phase6_translations = {
        "Hinglish": {
            "header": "🛒 Hostel Mode: Smart Grocery Shopping",
            "subtitle": "Hostel students ke liye exact quantity, budget aur 10-min delivery list!",
            "col_item": "Item",
            "col_qty": "Quantity",
            "col_price": "Price",
            "col_store": "Kaha Se Kharide?",
            "budget_prefix": "Is recipe ka total kharcha: Rs",
            "hack_title": "💡 Hostel Hack Box",
            "blinkit_btn": "⚡ Blinkit pe Shopping List Dekho",
            "blinkit_info": "Blinkit/Zepto App me ye list copy karke paste karo, 10 min me delivery!",
        },
        "Hindi": {
            "header": "🛒 हॉस्टल मोड: स्मार्ट ग्रोसरी शॉपिंग",
            "subtitle": "हॉस्टल छात्रों के लिए सटीक मात्रा, कुल बजट और 10 मिनट डिलीवरी लिस्ट!",
            "col_item": "सामान (Item)",
            "col_qty": "मात्रा (Quantity)",
            "col_price": "कीमत (Price)",
            "col_store": "कहां से खरीदें?",
            "budget_prefix": "इस रेसिपी का कुल खर्च: Rs",
            "hack_title": "💡 हॉस्टल हैक बॉक्स",
            "blinkit_btn": "⚡ Blinkit पर शॉपिंग लिस्ट देखें",
            "blinkit_info": "Blinkit/Zepto ऐप में यह लिस्ट कॉपी करके पेस्ट करें, 10 मिनट में डिलीवरी!",
        },
        "English": {
            "header": "🛒 Hostel Mode: Smart Grocery Shopping",
            "subtitle": "Exact student quantities, budget breakdown, and 10-minute delivery shopping list!",
            "col_item": "Item",
            "col_qty": "Quantity",
            "col_price": "Price",
            "col_store": "Where to Buy?",
            "budget_prefix": "Total cost for this recipe: Rs",
            "hack_title": "💡 Hostel Hack Box",
            "blinkit_btn": "⚡ View Shopping List on Blinkit",
            "blinkit_info": "Copy and paste this list in the Blinkit/Zepto app for 10-minute delivery!",
        },
    }

    t6 = phase6_translations[language]
    # Hostel grocery quantity aur budget ko servings ke hisaab se live multiply karo
    raw_grocery_plan = get_grocery_plan(current_dish, language=language)
    grocery_plan = scale_grocery_plan(raw_grocery_plan, servings)
    st.caption(ts["tab3"].format(s=servings))
    st.markdown(
        f"""
        <div style="
            background-color: #FFF8F0;
            border-left: 6px solid #8B4513;
            padding: 12px 18px;
            border-radius: 10px;
            margin-bottom: 12px;
        ">
            <h2 style="margin: 0; color: #8B4513;">{t6['header']} — {current_dish}</h2>
            <p style="margin: 4px 0 0 0; color: #5D4037; font-size: 0.95rem;">{t6['subtitle']}</p>
        </div>
        """,
        unsafe_allow_html=True,
    )

    if current_mode != "Hostel Mode":
        st.info("💡 Aap abhi **Ghar Mode** me ho, phir bhi humne aapki dish ka Hostel Grocery budget ready rakha hai!")

    grocery_table = [
        {
            t6["col_item"]: row["Item"],
            t6["col_qty"]: row["Quantity"],
            t6["col_price"]: f"Rs {row['Price']}",
            t6["col_store"]: row["Store"],
        }
        for row in grocery_plan["items"]
    ]
    st.table(grocery_table)

    st.markdown(
        f"""
        <div style="
            background-color: #8B4513;
            color: #FFF8F0;
            padding: 14px 20px;
            border-radius: 10px;
            font-size: 1.15rem;
            font-weight: 700;
            margin: 10px 0 14px 0;
        ">
            💰 {t6['budget_prefix']} {grocery_plan['total_budget']}
        </div>
        """,
        unsafe_allow_html=True,
    )

    st.markdown(
        f"""
        <div style="
            background-color: #FFF3E0;
            border-left: 6px solid #E65100;
            padding: 14px 18px;
            border-radius: 10px;
            color: #4E342E;
            margin-bottom: 14px;
        ">
            <strong>{t6['hack_title']}</strong><br>
            {grocery_plan['hack']}
        </div>
        """,
        unsafe_allow_html=True,
    )

    if st.button(
        t6["blinkit_btn"],
        type="primary",
        use_container_width=True,
        key="phase6_blinkit_btn",
    ):
        st.session_state["show_blinkit_list"] = True

    if st.session_state["show_blinkit_list"]:
        st.info(t6["blinkit_info"])
        st.code(grocery_plan["copy_text"], language="text")


# ==========================================
# TAB 4: FAMILY COMMUNITY & DADI TIPS
# ==========================================
with tab4:
    st.markdown(
        """
        <div style="
            background-color: #FFF8F0;
            border-left: 6px solid #8B4513;
            padding: 12px 18px;
            border-radius: 10px;
            margin-bottom: 16px;
        ">
            <h2 style="margin: 0; color: #8B4513;">👵 Family Recipe Community & Dadi Tips</h2>
        </div>
        """,
        unsafe_allow_html=True,
    )

    # Community Feed Cards
    for idx, item in enumerate(st.session_state["community_recipes"]):
        with st.container(border=True):
            c_left, c_right = st.columns([4, 1])
            with c_left:
                st.subheader(f"🍲 {item['dish']} — by {item['dadi']}")
                st.write(f"💬 *\"{item['tip']}\"*")
            with c_right:
                if st.button(f"❤️ {item['likes']}", key=f"community_like_{idx}", use_container_width=True):
                    st.session_state["community_recipes"][idx]["likes"] += 1
                    st.rerun()

    # Nayi Dadi recipe share karne ka chhota form
    st.divider()
    st.subheader("✨ Apni Dadi ki Secret Tip Share Karo")
    with st.form("community_share_form", clear_on_submit=True):
        dadi_name = st.text_input("👵 Dadi / Nani ka Naam & Shehar", placeholder="e.g. Shanta Dadi (Indore)")
        dish_name_in = st.text_input("🍲 Dish ka Naam", value=current_dish)
        tip_in = st.text_area("💬 Dadi ka Secret Tip", placeholder="e.g. Tadke me chutki bhar hing zaroor daalo!")
        share_submitted = st.form_submit_button("❤️ Community me Share Karo", type="primary")

        if share_submitted and dadi_name.strip() and tip_in.strip():
            st.session_state["community_recipes"].insert(
                0,
                {
                    "dadi": dadi_name.strip(),
                    "dish": dish_name_in.strip() or current_dish,
                    "tip": tip_in.strip(),
                    "likes": 1,
                },
            )
            st.success("🎉 Dadi ki recipe community me add ho gayi!")
            st.rerun()


# ==========================================
# 6. FOOTER
# ==========================================
st.divider()
st.caption("❤️ ANDAAZ SE | Preserving Memories, One Recipe at a Time")
st.caption("🍲 Made with Love, Inspired by Indian Kitchens ❤️ | Local Engine Ready")