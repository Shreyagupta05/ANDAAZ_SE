import os
import time
import datetime
import streamlit as st
from utils.transcribe import get_transcript
from utils.aws_services import (
    check_aws_status,
    get_grams_from_bedrock,
    transcribe_with_aws,
    speak_recipe_polly,
    upload_to_s3,
    save_to_family_vault,
)
from utils.grocery import get_grocery_plan


# ==========================================
# ANDAAZ SE - PHASE 1
# Homepage + Cooking Preferences
# ==========================================


# 1. Page Configuration (Hamesha sabse pehla st. command hona chahiye)

st.set_page_config(
    page_title="ANDAAZ SE | Taste of Home",
    page_icon="🍲",
    layout="wide",
    initial_sidebar_state="expanded"
)
# Vertical video ko compact (360px) aur center me rakhne ka CSS
st.markdown("""
<style>
/* Video ke container ko beech me laane ke liye */
[data-testid="stVideo"] {
    display: flex;
    justify-content: center;
    align-items: center;
}

/* Video ki height max 360px fix aur corners round karne ke liye */
[data-testid="stVideo"] video, video {
    max-height: 360px !important;
    width: auto !important;
    max-width: 100% !important;
    margin: 0 auto !important;
    border-radius: 12px;
    box-shadow: 0 4px 12px rgba(0, 0, 0, 0.15);
}
</style>
""", unsafe_allow_html=True)

# Deploy button + 3-dot menu chhupane ke liye
st.markdown(
    """
    <style>
    header[data-testid="stHeader"] {visibility: hidden;}
    div[data-testid="stToolbar"] {visibility: hidden;}
    div[data-testid="stDecoration"] {visibility: hidden;}
    #MainMenu {visibility: hidden;}
    footer {visibility: hidden;}
    </style>
    """,
    unsafe_allow_html=True
)


# 2. Session State
# User ki cooking preferences + Family Vault save rakhenge

if "cooking_preferences" not in st.session_state:
    st.session_state.cooking_preferences = None

if "family_vault" not in st.session_state:
    st.session_state["family_vault"] = []

if "show_blinkit_list" not in st.session_state:
    st.session_state["show_blinkit_list"] = False


# 3. Language Translations

translations = {

    "English": {
        "tagline": "Grandma's taste, now in measurable quantities!",
        "intro": "Preserving family recipes, one memory at a time.",
        "story": "Every Indian family has special recipes that are never properly documented.",
        "problem": "A little turmeric, a handful of coriander, or simply add it by intuition!",
        "solution": "ANDAAZ SE aims to transform traditional cooking knowledge into easy-to-follow recipes.",
        "dish": "Choose Your Dish",
        "custom_dish_label": "Or type any custom dish (Optional)",
        "custom_dish_ph": "e.g. Aloo Paratha, Dal Tadka, Chai",
        "mode": "Choose Cooking Mode",
        "start": "Start Cooking Journey",
        "ready": "Your cooking preferences are ready!",
        "next": "Let's preserve your family's special recipe!",
        "ghar": "Traditional family-style cooking",
        "hostel": "Simple cooking for hostel students"
    },

    "Hindi": {
        "tagline": "दादी के हाथ का स्वाद, अब नाप-तौल के साथ!",
        "intro": "परिवार की रेसिपी और यादों को संजोएं।",
        "story": "हर भारतीय परिवार में कुछ खास रेसिपी होती हैं जो कभी ठीक से लिखी नहीं जातीं।",
        "problem": "थोड़ी हल्दी, एक मुट्ठी धनिया, या बस अंदाज़ से डाल दो!",
        "solution": "अंदाज़ से का उद्देश्य पारंपरिक खाना बनाने के ज्ञान को आसान रेसिपी में बदलना है।",
        "dish": "अपनी डिश चुनें",
        "custom_dish_label": "या कोई भी अपनी डिश लिखें (वैकल्पिक)",
        "custom_dish_ph": "जैसे: आलू पराठा, दाल तड़का, चाय",
        "mode": "कुकिंग मोड चुनें",
        "start": "खाना बनाना शुरू करें",
        "ready": "आपकी कुकिंग सेटिंग्स तैयार हैं!",
        "next": "आइए परिवार की खास रेसिपी संजोएं!",
        "ghar": "पारंपरिक घर जैसा खाना",
        "hostel": "हॉस्टल के छात्रों के लिए आसान खाना"
    },

    "Hinglish": {
        "tagline": "Dadi ke haath ka swaad, ab exact grams mein!",
        "intro": "Ghar ki recipes aur memories ko preserve karo.",
        "story": "Har Indian family mein kuch special recipes hoti hain jo kabhi properly likhi nahi jaati.",
        "problem": "Thodi si haldi, ek mutthi dhaniya, ya bas andaaz se daal do!",
        "solution": "ANDAAZ SE traditional cooking knowledge ko simple recipes mein convert karne ke liye banaya ja raha hai.",
        "dish": "Apni Favourite Dish Choose Karo",
        "custom_dish_label": "Ya koi bhi custom dish likho (Optional)",
        "custom_dish_ph": "e.g. Aloo Paratha, Dal Tadka, Chai",
        "mode": "Cooking Mode Select Karo",
        "start": "Chalo Cooking Shuru Karein",
        "ready": "Tumhari cooking preferences ready hain!",
        "next": "Chalo ghar ki special recipe preserve karein!",
        "ghar": "Bilkul ghar jaisa traditional cooking",
        "hostel": "Hostel students ke liye easy cooking"
    }

}


# 4. Sidebar

with st.sidebar:

    st.title("🍲 ANDAAZ SE")

    st.caption("❤️ Preserving Memories, One Recipe at a Time")

    st.divider()

    language = st.selectbox(
        "🌐 Choose Language",
        ["Hinglish", "Hindi", "English"],
        key="selected_language"
    )

    st.divider()

    st.subheader("👵 Our Mission")

    st.write(
        "Preserve traditional Indian recipes "
        "for future generations."
    )

    st.divider()

    st.caption("Made with ❤️ in India")


# 5. Language Selection

t = translations[language]


# 6. Main Header

st.title("🍲 ANDAAZ SE")

st.subheader(t["tagline"])

st.write(t["intro"])

st.success(
    "❤️ Not just a recipe. A memory of home."
)

st.divider()


# 7. Emotional Introduction

with st.container(border=True):

    st.header("👵 The Story Behind ANDAAZ SE")

    st.write(t["story"])

    st.warning(t["problem"])

    st.write(t["solution"])


# 8. Features Section

st.divider()

st.header("✨ Why ANDAAZ SE?")

col1, col2, col3 = st.columns(3)


with col1:

    with st.container(border=True):

        st.subheader("🎥 Video to Recipe")

        st.write(
            "Turn traditional cooking videos "
            "into structured recipes."
        )


with col2:

    with st.container(border=True):

        st.subheader("⚖️ Andaaz to Grams")

        st.write(
            "Convert traditional measurements "
            "into practical estimates."
        )


with col3:

    with st.container(border=True):

        st.subheader("🎒 Hostel Mode")

        st.write(
            "Adapt family recipes for "
            "hostel cooking."
        )


# 9. Cooking Preferences

st.divider()

st.header("👩‍🍳 Let's Cook Something Special!")


with st.form("cooking_setup"):

    col1, col2 = st.columns(2)

    with col1:

        st.subheader("🍛 " + t["dish"])

        dish_choice = st.selectbox(
            "Select Recipe",
            [
                "Gajar Halwa",
                "Rajma Chawal",
                "Poha",
                "Kadhai Paneer",
                "Other (Type any dish)"
            ]
        )

        custom_dish = st.text_input(
            t["custom_dish_label"],
            placeholder=t["custom_dish_ph"]
        )

    with col2:

        st.subheader("🏠 " + t["mode"])

        mode = st.radio(
            "Cooking Style",
            [
                "Ghar Mode",
                "Hostel Mode"
            ]
        )

    submitted = st.form_submit_button(
        "✨ " + t["start"],
        type="primary",
        use_container_width=True
    )


# 10. Save Cooking Preferences

if submitted:
    if custom_dish.strip():
        final_dish = custom_dish.strip()
    elif dish_choice == "Other (Type any dish)":
        final_dish = "Home Special Dish"
    else:
        final_dish = dish_choice

    st.session_state.cooking_preferences = {
        "dish": final_dish,
        "mode": mode,
        "language": language
    }
    st.session_state["transcript_ready"] = False
    st.session_state["transcript_data"] = None
    st.session_state["show_blinkit_list"] = False


# 11. Display Selection

if st.session_state.cooking_preferences:

    preferences = st.session_state.cooking_preferences

    st.success("✅ " + t["ready"])

    with st.container(border=True):

        st.subheader("🍲 Your Cooking Setup")

        st.write(
            "**Selected Dish:**",
            preferences["dish"]
        )

        st.write(
            "**Cooking Mode:**",
            preferences["mode"]
        )

        st.write(
            "**Language:**",
            preferences["language"]
        )

        if preferences["mode"] == "Ghar Mode":

            st.info("🏠 " + t["ghar"])

        else:

            st.info("🎒 " + t["hostel"])

        st.warning("🎥 " + t["next"])


# 12. Privacy Section

st.divider()

st.info(
    "🔒 Privacy First: Record only hands, "
    "ingredients and cooking utensils. "
    "Faces are not required."
)


# ==========================================
# ANDAAZ SE - PHASE 2
# Video Upload Module (3 Languages + Warm Theme)
# ==========================================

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
        "demo_btn": "🎬 Try Sample Kitchen Video",
        "upload_success": "✅ Video uploaded:",
        "preview": "▶️ Video Preview:",
        "demo_success": "Sample Kitchen Clip Loaded — Ready to analyze Grandma's recipe!",
        "demo_info": "📹 Active Clip: Traditional Kitchen Recording (Hands + Kadhai Only)",
        "ready_status": "✅ Video ready for recipe extraction."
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
        "demo_btn": "🎬 सैंपल किचन वीडियो आज़माएं",
        "upload_success": "✅ वीडियो अपलोड हो गया:",
        "preview": "▶️ वीडियो प्रीव्यू:",
        "demo_success": "सैंपल किचन क्लिप लोड हो गई — दादी की रेसिपी निकालने के लिए तैयार!",
        "demo_info": "📹 सक्रिय क्लिप: पारंपरिक किचन रिकॉर्डिंग (सिर्फ हाथ + कड़ाही)",
        "ready_status": "✅ वीडियो रेसिपी निकालने के लिए तैयार है।"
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
        "demo_btn": "🎬 Sample Kitchen Video Try Karo",
        "upload_success": "✅ Video upload ho gaya:",
        "preview": "▶️ Video Preview:",
        "demo_success": "Sample Kitchen Clip Loaded — Dadi ki recipe analyze karne ke liye ready!",
        "demo_info": "📹 Active Clip: Traditional Kitchen Recording (Sirf Haath + Kadhai)",
        "ready_status": "✅ Video recipe extraction ke liye ready hai."
    }
}

t2 = phase2_translations[language]

SAMPLE_VIDEO_MAP = {
    "Poha": os.path.join("demo_videos", "test_poha_dadi.mp4"),
    "Gajar Halwa": os.path.join("demo_videos", "test_gajar_halwa_dadi.mp4"),
    "Rajma Chawal": os.path.join("demo_videos", "test_rajma_chawal_dadi.mp4"),
    "Kadhai Paneer": os.path.join("demo_videos", "test_rajma_chawal_dadi.mp4"),
}

# Current dish aur mode safely nikalo
if st.session_state.get("cooking_preferences"):
    current_dish = st.session_state.cooking_preferences["dish"]
    current_mode = st.session_state.cooking_preferences["mode"]
else:
    current_dish = "Poha"
    current_mode = "Ghar Mode"

# Phase 2 Session State (existing keys bilkul same hain)
if "video_uploaded" not in st.session_state:
    st.session_state["video_uploaded"] = False

if "demo_mode" not in st.session_state:
    st.session_state["demo_mode"] = False

if "video_path" not in st.session_state:
    st.session_state["video_path"] = None

if "video_name" not in st.session_state:
    st.session_state["video_name"] = None

if "last_uploaded_name" not in st.session_state:
    st.session_state["last_uploaded_name"] = None

if "mic_on" not in st.session_state:
    st.session_state["mic_on"] = True

st.divider()

# Warm Indian Theme Header (#FFF8F0 + #8B4513)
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
    unsafe_allow_html=True
)

upload_col, privacy_col = st.columns([2, 1], gap="large")

# --- RIGHT COLUMN: Privacy Box + Mic ON/OFF Toggle ---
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
            unsafe_allow_html=True
        )

        mic_on = st.toggle(
            t2["mic_toggle"],
            key="mic_on"
        )

        if mic_on:
            st.caption(t2["mic_on_msg"])
        else:
            st.caption(t2["mic_off_msg"])

# --- LEFT COLUMN: File Uploader + Sample Button + Preview ---
with upload_col:
    uploaded_video = st.file_uploader(
        t2["uploader"],
        type=["mp4", "mov"],
        key="phase2_video_uploader"
    )

    demo_clicked = st.button(
        t2["demo_btn"],
        use_container_width=True,
        key="phase2_demo_btn"
    )

    if demo_clicked:
        sample_path = SAMPLE_VIDEO_MAP.get(current_dish, SAMPLE_VIDEO_MAP["Poha"])
        st.session_state["demo_mode"] = True
        st.session_state["video_uploaded"] = True
        if sample_path and os.path.exists(sample_path):
            st.session_state["video_path"] = sample_path
            st.session_state["video_name"] = os.path.basename(sample_path)
        else:
            st.session_state["video_path"] = "DEMO_MODE"
            st.session_state["video_name"] = "sample_kitchen_clip.mp4"
        st.session_state["transcript_ready"] = False
        st.session_state["transcript_data"] = None

    elif uploaded_video is not None:
        if (not st.session_state["demo_mode"]) or (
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
            st.session_state["demo_mode"] = False
            st.session_state["video_path"] = save_path
            st.session_state["video_name"] = uploaded_video.name
            st.session_state["last_uploaded_name"] = uploaded_video.name

    elif not st.session_state["demo_mode"]:
        st.session_state["video_uploaded"] = False
        st.session_state["video_path"] = None
        st.session_state["video_name"] = None
        st.session_state["last_uploaded_name"] = None

    if st.session_state["demo_mode"]:
        st.success(t2["demo_success"])
        sample_path = SAMPLE_VIDEO_MAP.get(current_dish, SAMPLE_VIDEO_MAP["Poha"])
        if sample_path and os.path.exists(sample_path):
            st.markdown(f"**{t2['preview']}**")
            try:
                st.video(sample_path, muted=not st.session_state["mic_on"])
            except TypeError:
                st.video(sample_path)
        else:
            st.info(t2["demo_info"])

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
                muted=not st.session_state["mic_on"]
            )
        except TypeError:
            st.video(st.session_state["video_path"])

if st.session_state["video_uploaded"]:
    st.caption(t2["ready_status"])


# ==========================================
# ANDAAZ SE - PHASE 3
# Transcribe Module (Real Voice + Any Dish)
# ==========================================

phase3_translations = {
    "English": {
        "header": "🎙️ Grandma's Voice Transcript",
        "need_video": "👆 Upload a cooking video or select 'Try Sample Kitchen Video' above to begin.",
        "btn": "✨ Extract Grandma's Instructions",
        "spinner": "Listening to Grandma's kitchen instructions...",
        "mic_note": "🔇 Preview audio is muted — voice transcript is still active.",
        "expander": "👵 Grandma's Cooking Instructions",
        "detected": "✨ Detected Traditional Measurements:",
        "dish_label": "Dish:",
        "ready_status": "✅ Instructions extracted successfully!"
    },
    "Hindi": {
        "header": "🎙️ दादी की आवाज़ का ट्रांसक्रिप्ट",
        "need_video": "👆 शुरू करने के लिए ऊपर कुकिंग वीडियो अपलोड करें या 'सैंपल किचन वीडियो' चुनें।",
        "btn": "✨ दादी के निर्देश निकालें",
        "spinner": "दादी के कुकिंग निर्देश सुने जा रहे हैं...",
        "mic_note": "🔇 प्रीव्यू ऑडियो म्यूट है — वॉइस ट्रांसक्रिप्ट सक्रिय है।",
        "expander": "👵 दादी के कुकिंग निर्देश",
        "detected": "✨ पहचाने गए पारंपरिक 'अंदाज़' माप:",
        "dish_label": "डिश:",
        "ready_status": "✅ दादी के निर्देश सफलतापूर्वक तैयार हैं!"
    },
    "Hinglish": {
        "header": "🎙️ Dadi ki Awaaz ka Transcript",
        "need_video": "👆 Shuru karne ke liye upar cooking video upload karo ya 'Sample Kitchen Video' select karo.",
        "btn": "✨ Dadi ke Instructions Nikalo",
        "spinner": "Dadi ke kitchen instructions sune ja rahe hain...",
        "mic_note": "🔇 Preview audio muted hai — voice transcript abhi bhi active hai.",
        "expander": "👵 Dadi ke Cooking Instructions",
        "detected": "✨ Detected Traditional 'Andaaz' Measurements:",
        "dish_label": "Dish:",
        "ready_status": "✅ Dadi ke instructions successfully extract ho gaye!"
    }
}

t3 = phase3_translations[language]

if "transcript_ready" not in st.session_state:
    st.session_state["transcript_ready"] = False

if "transcript_data" not in st.session_state:
    st.session_state["transcript_data"] = None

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
    unsafe_allow_html=True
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
        key="phase3_transcribe_btn"
    ):
        with st.spinner(t3["spinner"]):
            # Video ko LocalStack S3 / Real S3 mein sync karne ki koshish (safe fallback)
            s3_res = upload_to_s3(st.session_state.get("video_path"))
            st.session_state["last_s3_uri"] = s3_res.get("s3_uri")

            use_real = not st.session_state.get("demo_mode", False)
            try:
                st.session_state["transcript_data"] = get_transcript(
                    dish_name=current_dish,
                    language=language,
                    video_path=st.session_state.get("video_path"),
                    use_real_audio=use_real
                )
            except TypeError:
                time.sleep(0.8)
                st.session_state["transcript_data"] = get_transcript(
                    dish_name=current_dish,
                    language=language
                )
            st.session_state["transcript_ready"] = True

    if st.session_state["transcript_ready"] and st.session_state["transcript_data"]:
        transcript_info = st.session_state["transcript_data"]

        if transcript_info.get("source") != "live_voice" and (
            transcript_info.get("language") != language
            or transcript_info.get("dish") != current_dish
        ):
            try:
                transcript_info = get_transcript(
                    dish_name=current_dish,
                    language=language,
                    video_path=None,
                    use_real_audio=False
                )
            except TypeError:
                transcript_info = get_transcript(
                    dish_name=current_dish,
                    language=language
                )
            st.session_state["transcript_data"] = transcript_info

        with st.expander(t3["expander"], expanded=True):
            source_label = (
                "🎙️ Live Voice Capture"
                if transcript_info.get("source") == "live_voice"
                else "🍲 Andaaz Speech Engine"
            )
            st.caption(f"🍛 **{t3['dish_label']}** {transcript_info['dish']}  |  {source_label}")

            st.markdown(
                f"""
                <div style="
                    background-color: #FFF8F0;
                    border-left: 5px solid #8B4513;
                    padding: 16px 20px;
                    border-radius: 10px;
                    color: #3E2723;
                    font-size: 1.05rem;
                    line-height: 1.6;
                    margin: 10px 0 14px 0;
                ">
                    <em>"{transcript_info['text']}"</em>
                </div>
                """,
                unsafe_allow_html=True
            )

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
# ANDAAZ SE - PHASE 4
# AWS Cloud Status (LocalStack) + Andaaz to Grams + Nutrition
# ==========================================

st.divider()

# 4A. AWS Cloud Status Section
aws_status = check_aws_status()

st.markdown(
    """
    <div style="
        background-color: #FFF8F0;
        border-left: 6px solid #8B4513;
        padding: 12px 18px;
        border-radius: 10px;
        margin-bottom: 14px;
    ">
        <h2 style="margin: 0; color: #8B4513;">☁️ AWS Cloud Status</h2>
    </div>
    """,
    unsafe_allow_html=True
)

aws_cols = st.columns(4)
services_list = [
    ("🎙️ Transcribe", aws_status["Transcribe"]),
    ("🧠 Bedrock (Strands)", aws_status["Bedrock"]),
    ("🔊 Polly", aws_status["Polly"]),
    ("📦 S3", aws_status["S3"]),
]

for col, (svc_name, svc_state) in zip(aws_cols, services_list):
    is_connected = "Connected" in svc_state or "Ready" in svc_state
    badge_bg = "#E8F5E9" if is_connected else "#FFF3E0"
    badge_color = "#2E7D32" if is_connected else "#8B4513"
    icon = "✅" if is_connected else "⚡"
    with col:
        st.markdown(
            f"""
            <div style="
                background-color: {badge_bg};
                border: 1px solid #DFC2A6;
                border-radius: 10px;
                padding: 12px;
                text-align: center;
                min-height: 92px;
            ">
                <div style="font-weight: 700; color: #3E2723;">{svc_name}</div>
                <div style="font-size: 0.82rem; color: {badge_color}; margin-top: 6px;">
                    {icon} {svc_state}
                </div>
            </div>
            """,
            unsafe_allow_html=True
        )

st.caption("Architecture: User -> Streamlit -> LocalStack S3 -> Lambda -> Transcribe -> Bedrock/Strands AI -> DynamoDB -> Polly")

# 4B. Andaaz to Grams + Nutrition Table
st.write("")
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
    unsafe_allow_html=True
)

active_transcript_text = (
    st.session_state["transcript_data"]["text"]
    if st.session_state.get("transcript_data")
    else ""
)

bedrock_result = get_grams_from_bedrock(active_transcript_text, dish=current_dish)

# Metrics: Total Calories + Protein + Cooking Time
m1, m2, m3 = st.columns(3)
with m1:
    st.metric("🔥 Total Calories", f"{bedrock_result['total_calories']} kcal")
with m2:
    st.metric("💪 Protein", bedrock_result["protein"])
with m3:
    st.metric("⏱️ Cooking Time", bedrock_result["cook_time"])

# Phase 4 Table: Dadi ne kaha | Exact Grams | Calories
grams_table = [
    {
        "Dadi ne kaha": row["andaaz"],
        "Exact Grams": row["grams"],
        "Calories": f"{row['calories']} kcal"
    }
    for row in bedrock_result["conversions"]
]
st.table(grams_table)


# ==========================================
# ANDAAZ SE - PHASE 5
# Final Recipe Card + AWS Polly + Family Vault
# ==========================================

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
    unsafe_allow_html=True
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

# Bordered Recipe Card Container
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
            unsafe_allow_html=True
        )

    with card_right:
        st.markdown("**⚖️ Exact Ingredients (Andaaz -> Grams):**")
        for row in bedrock_result["conversions"]:
            st.write(f"• **{row['andaaz']}** → `{row['grams']}` ({row['calories']} kcal)")

# Downloadable TXT content banao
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

# 3 Buttons in 3 Columns
btn_col1, btn_col2, btn_col3 = st.columns(3)

with btn_col1:
    st.download_button(
        label="📥 Download Recipe (.txt)",
        data=recipe_txt_content,
        file_name=f"andaaz_se_{current_dish.lower().replace(' ', '_')}.txt",
        mime="text/plain",
        use_container_width=True,
        key="phase5_download_btn"
    )

with btn_col2:
    polly_clicked = st.button(
        "🔊 Dadi ki Awaaz me Suno",
        use_container_width=True,
        key="phase5_polly_btn"
    )

with btn_col3:
    vault_clicked = st.button(
        "☁️ Family Vault me Save Karo",
        type="primary",
        use_container_width=True,
        key="phase5_vault_btn"
    )

# Button 2: AWS Polly (LocalStack / Real / Demo fallback)
if polly_clicked:
    polly_res = speak_recipe_polly(
        f"{current_dish} banane ka tarika. {recipe_instructions}"
    )
    if polly_res["success"] and polly_res["audio_path"] and os.path.exists(polly_res["audio_path"]):
        st.success(f"🔊 {polly_res['message']}")
        st.audio(polly_res["audio_path"], format="audio/mp3")
    else:
        st.info("🔊 Demo me ready! (LocalStack/Real AWS Polly active hote hi Dadi ki Hindi voice MP3 play hogi.)")

# Button 3: Save to Family Vault (LocalStack DynamoDB + session_state)
if vault_clicked:
    record = {
        "dish": current_dish,
        "mode": current_mode,
        "calories": bedrock_result["total_calories"],
        "protein": bedrock_result["protein"],
        "cook_time": bedrock_result["cook_time"],
        "ingredients": bedrock_result["conversions"],
        "instructions": recipe_instructions,
        "saved_at": datetime.datetime.now().strftime("%d %b %Y, %I:%M %p")
    }
    vault_res = save_to_family_vault(record)
    st.session_state["family_vault"].append(record)
    st.success(f"✅ {vault_res['message']}")

# Family Vault Section (Saved Recipes in st.expander)
st.write("")
st.subheader("📚 Family Vault (Saved Family Recipes)")

if not st.session_state["family_vault"]:
    st.caption("Abhi Family Vault khali hai — upar '☁️ Family Vault me Save Karo' par click karke Dadi ki pehli recipe save karo!")
else:
    for idx, saved in enumerate(reversed(st.session_state["family_vault"]), start=1):
        with st.expander(
            f"🍲 {saved['dish']} ({saved['mode']}) — 🔥 {saved['calories']} kcal  |  🕒 {saved['saved_at']}",
            expanded=(idx == 1)
        ):
            st.write(f"**💪 Protein:** {saved['protein']}  |  **⏱️ Time:** {saved['cook_time']}")
            st.write(f"**👵 Dadi ke Instructions:** {saved['instructions']}")
            st.markdown("**⚖️ Saved Exact Grams:**")
            for ing in saved["ingredients"]:
                st.write(f"• {ing['andaaz']} → `{ing['grams']}` ({ing['calories']} kcal)")


# ==========================================
# ANDAAZ SE - PHASE 6
# HOSTEL MODE GROCERY SMART SHOPPING (ONLY IN HOSTEL MODE)
# ==========================================

if current_mode == "Hostel Mode":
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
            "blinkit_info": "Blinkit/Zepto App me ye list copy karke paste karo, 10 min me delivery!"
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
            "blinkit_info": "Blinkit/Zepto ऐप में यह लिस्ट कॉपी करके पेस्ट करें, 10 मिनट में डिलीवरी!"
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
            "blinkit_info": "Copy and paste this list in the Blinkit/Zepto app for 10-minute delivery!"
        }
    }

    t6 = phase6_translations[language]
    grocery_plan = get_grocery_plan(current_dish, language=language)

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
            <h2 style="margin: 0; color: #8B4513;">{t6['header']}</h2>
            <p style="margin: 4px 0 0 0; color: #5D4037; font-size: 0.95rem;">{t6['subtitle']}</p>
        </div>
        """,
        unsafe_allow_html=True
    )

    # Grocery Table (3 Languages headers)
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

    # Total Budget Highlight Box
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
        unsafe_allow_html=True
    )

    # Hostel Hack Box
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
        unsafe_allow_html=True
    )

    # Blinkit / Zepto Copy List Button
    if st.button(
        t6["blinkit_btn"],
        type="primary",
        use_container_width=True,
        key="phase6_blinkit_btn"
    ):
        st.session_state["show_blinkit_list"] = True

    if st.session_state["show_blinkit_list"]:
        st.info(t6["blinkit_info"])
        st.code(grocery_plan["copy_text"], language="text")


# 13. Footer

st.divider()

st.caption(
    "❤️ ANDAAZ SE | Preserving Memories, "
    "One Recipe at a Time"
)

st.caption(
    "🍲 Made with Love, Inspired by Indian Kitchens ❤️ | Powered by AWS + LocalStack"
)