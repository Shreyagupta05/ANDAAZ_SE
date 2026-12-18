import json
import streamlit.components.v1 as components


def render_cook_along_widget(dish_name, instructions, language="Hinglish"):
    """Browser Web Speech API se Hindi + English dono awaaz aur Cook-Along Timer dikhayega."""

    # 3 Languages (English, Hindi, Hinglish) ke UI labels aur timer steps
    labels_map = {
        "English": {
            "voice_title": "🔊 Listen in Grandma's Voice (Local Engine Ready)",
            "play_hi": "🇮🇳 Speak in Hindi",
            "play_en": "🇬🇧 Speak in English",
            "stop": "⏹️ Stop",
            "timer_title": "⏱️ Cook-Along Step Timer",
            "start": "▶️ Start",
            "pause": "⏸️ Pause",
            "reset": "🔄 Reset",
            "done_alert": "Time is up! Please check your kadhai.",
            "default_lang": "en-IN",
            "steps": [
                {"label": "Roast Suji - 3 min", "sec": 180},
                {"label": "Prepare Tadka - 2 min", "sec": 120},
                {"label": "Simmer Covered - 5 min", "sec": 300},
            ],
        },
        "Hindi": {
            "voice_title": "🔊 दादी की आवाज़ में सुनें (Local Engine Ready)",
            "play_hi": "🇮🇳 हिंदी में सुनें",
            "play_en": "🇬🇧 अंग्रेज़ी में सुनें",
            "stop": "⏹️ रोकें",
            "timer_title": "⏱️ कुक-अलॉन्ग टाइमर",
            "start": "▶️ शुरू करें",
            "pause": "⏸️ रोकें",
            "reset": "🔄 रीसेट",
            "done_alert": "समय पूरा हो गया है! कृपया कड़ाही चेक करें।",
            "default_lang": "hi-IN",
            "steps": [
                {"label": "सूजी भूनो - 3 min", "sec": 180},
                {"label": "तड़का लगाओ - 2 min", "sec": 120},
                {"label": "ढक कर पकाओ - 5 min", "sec": 300},
            ],
        },
        "Hinglish": {
            "voice_title": "🔊 Dadi ki Awaaz me Suno — Hindi & English (Local Engine Ready)",
            "play_hi": "🇮🇳 Hindi me Suno",
            "play_en": "🇬🇧 English me Suno",
            "stop": "⏹️ Roko",
            "timer_title": "⏱️ Cook-Along Kitchen Timer",
            "start": "▶️ Start",
            "pause": "⏸️ Pause",
            "reset": "🔄 Reset",
            "done_alert": "Samay poora ho gaya beta! Kadhai check kar lo.",
            "default_lang": "hi-IN",
            "steps": [
                {"label": "Suji Bhuno - 3 min", "sec": 180},
                {"label": "Tadka Lagao - 2 min", "sec": 120},
                {"label": "Dhak Kar Pakao - 5 min", "sec": 300},
            ],
        },
    }

    ui = labels_map.get(language, labels_map["Hinglish"])

    # JS me safely bhejne ke liye JSON conversion
    speech_text = json.dumps(f"{dish_name}. {instructions}")
    done_alert_js = json.dumps(ui["done_alert"])
    default_lang_js = json.dumps(ui["default_lang"])
    steps_js = json.dumps(ui["steps"])

    # Warm Indian Theme (#FFF8F0 + #8B4513) Voice + Timer Widget
    html_code = f"""
    <div style="background:#FFF8F0; border:2px solid #8B4513; border-radius:12px; padding:16px; font-family:sans-serif; color:#3E2723;">
        <div style="margin-bottom:14px;">
            <h4 style="margin:0 0 10px 0; color:#8B4513;">{ui['voice_title']}</h4>
            <button onclick="speakRecipe('hi-IN')" style="background:#8B4513; color:#FFF8F0; border:none; padding:9px 14px; border-radius:8px; cursor:pointer; font-weight:600; margin:0 8px 6px 0;">
                {ui['play_hi']}
            </button>
            <button onclick="speakRecipe('en-IN')" style="background:#A0522D; color:#FFF8F0; border:none; padding:9px 14px; border-radius:8px; cursor:pointer; font-weight:600; margin:0 8px 6px 0;">
                {ui['play_en']}
            </button>
            <button onclick="stopRecipe()" style="background:#D7CCC8; color:#3E2723; border:none; padding:9px 14px; border-radius:8px; cursor:pointer; font-weight:600; margin-bottom:6px;">
                {ui['stop']}
            </button>
            <span id="voiceStatus" style="margin-left:8px; font-size:0.9rem; color:#5D4037;"></span>
        </div>

        <hr style="border:0; border-top:1px solid #DFC2A6; margin:12px 0;">

        <div>
            <h4 style="margin:0 0 10px 0; color:#8B4513;">{ui['timer_title']}</h4>
            <div id="stepButtons" style="margin-bottom:10px;"></div>
            <div style="display:flex; align-items:center; gap:14px; flex-wrap:wrap;">
                <div id="timerDisplay" style="font-size:2rem; font-weight:800; color:#8B4513; background:#FFFFFF; padding:6px 18px; border-radius:10px; border:1px solid #DFC2A6;">
                    03:00
                </div>
                <div>
                    <div id="activeStepLabel" style="font-weight:700; margin-bottom:6px;">{ui['steps'][0]['label']}</div>
                    <button onclick="startTimer()" style="background:#2E7D32; color:#FFF; border:none; padding:7px 14px; border-radius:8px; cursor:pointer; font-weight:600; margin-right:6px;">{ui['start']}</button>
                    <button onclick="pauseTimer()" style="background:#EF6C00; color:#FFF; border:none; padding:7px 14px; border-radius:8px; cursor:pointer; font-weight:600; margin-right:6px;">{ui['pause']}</button>
                    <button onclick="resetTimer()" style="background:#8D6E63; color:#FFF; border:none; padding:7px 14px; border-radius:8px; cursor:pointer; font-weight:600;">{ui['reset']}</button>
                </div>
            </div>
        </div>
    </div>

    <script>
        const recipeText = {speech_text};
        const doneAlert = {done_alert_js};
        const defaultLang = {default_lang_js};
        const steps = {steps_js};

        let selectedSeconds = steps[0].sec;
        let remaining = selectedSeconds;
        let timerInterval = null;

        // Browser me available best Hindi ya English voice choose karo
        function pickBestVoice(langCode) {{
            const voices = window.speechSynthesis.getVoices() || [];
            const prefix = langCode.slice(0, 2).toLowerCase();
            return (
                voices.find(v => v.lang && v.lang.toLowerCase() === langCode.toLowerCase()) ||
                voices.find(v => v.lang && v.lang.toLowerCase().startsWith(prefix)) ||
                null
            );
        }}

        // Selected language (Hindi ya English) me recipe bolkar sunao
        function speakText(text, langCode) {{
            if (!('speechSynthesis' in window)) {{
                document.getElementById('voiceStatus').innerText = 'Browser voice not supported.';
                return;
            }}
            window.speechSynthesis.cancel();
            const utter = new SpeechSynthesisUtterance(text);
            utter.lang = langCode;
            const chosenVoice = pickBestVoice(langCode);
            if (chosenVoice) utter.voice = chosenVoice;
            utter.rate = 0.95;
            utter.onend = () => {{
                document.getElementById('voiceStatus').innerText = '';
            }};
            window.speechSynthesis.speak(utter);
        }}

        function speakRecipe(langCode) {{
            const tag = langCode === 'hi-IN' ? '🎙️ Speaking Hindi...' : '🎙️ Speaking English...';
            document.getElementById('voiceStatus').innerText = tag;
            speakText(recipeText, langCode);
        }}

        function stopRecipe() {{
            if ('speechSynthesis' in window) window.speechSynthesis.cancel();
            document.getElementById('voiceStatus').innerText = '';
        }}

        // Step buttons render karo (jaise Suji Bhuno - 3 min)
        const btnWrap = document.getElementById('stepButtons');
        steps.forEach((s) => {{
            const b = document.createElement('button');
            b.innerText = '🍲 ' + s.label;
            b.style.cssText = 'background:#FFF; color:#8B4513; border:1px solid #8B4513; padding:6px 12px; border-radius:16px; cursor:pointer; margin:0 8px 6px 0; font-weight:600;';
            b.onclick = () => {{
                pauseTimer();
                selectedSeconds = s.sec;
                remaining = s.sec;
                document.getElementById('activeStepLabel').innerText = s.label;
                updateDisplay();
            }};
            btnWrap.appendChild(b);
        }});

        function updateDisplay() {{
            const mins = String(Math.floor(remaining / 60)).padStart(2, '0');
            const secs = String(remaining % 60).padStart(2, '0');
            document.getElementById('timerDisplay').innerText = mins + ':' + secs;
        }}

        function startTimer() {{
            if (timerInterval) return;
            timerInterval = setInterval(() => {{
                if (remaining > 0) {{
                    remaining--;
                    updateDisplay();
                }} else {{
                    pauseTimer();
                    speakText(doneAlert, defaultLang);
                }}
            }}, 1000);
        }}

        function pauseTimer() {{
            clearInterval(timerInterval);
            timerInterval = null;
        }}

        function resetTimer() {{
            pauseTimer();
            remaining = selectedSeconds;
            updateDisplay();
        }}

        updateDisplay();
    </script>
    """

    components.html(html_code, height=280)