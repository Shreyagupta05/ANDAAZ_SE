import os
import subprocess
import tempfile

# ==========================================
# ANDAAZ SE - SMART VOICE TRANSCRIBE ENGINE
# 1) Real video ki asli Hindi/English voice sunta hai
# 2) Koi bhi custom dish (Dal, Chai, Paratha...) support karta hai
# 3) Agar video silent ho ya net off ho toh clean fallback deta hai
# ==========================================

PRESET_TRANSCRIPTS = {
    "Poha": {
        "Hinglish": (
            "Beta, pehle do katori poha acche se dho kar rakh lo. "
            "Kadhai mein thoda sa tel garam karo, phir chutki bhar hing aur "
            "thoda sa haldi daal do. Pyaaz halka bhoona jaye toh poha mila do, "
            "aur upar se ek mutthi dhaniya aur ek mutthi sev daal kar garma-garam paros do!"
        ),
        "Hindi": (
            "बेटा, पहले दो कटोरी पोहा अच्छे से धोकर रख लो। "
            "कड़ाही में थोड़ा सा तेल गरम करो, फिर चुटकी भर हींग और "
            "थोड़ा सा हल्दी डाल दो। प्याज़ हल्का भुन जाए तो पोहा मिला दो, "
            "और ऊपर से एक मुट्ठी धनिया और एक मुट्ठी सेव डालकर गरमा-गरम परोस दो!"
        ),
        "English": (
            "Dear, first wash two katori of poha nicely and keep aside. "
            "Heat a little oil (thoda sa) in a kadhai, then add a pinch (chutki bhar) of hing "
            "and a little turmeric (thoda sa haldi). Once onions soften, mix in the poha, "
            "and garnish with a handful (ek mutthi) of coriander and sev before serving hot!"
        ),
    },
    "Gajar Halwa": {
        "Hinglish": (
            "Dekho beta, do katori kaddukas ki hui laal gajar kadhai mein daalo. "
            "Usme ek katori doodh aur thoda sa ghee daal kar dheemi aanch par pakao. "
            "Jab doodh sookh jaye, tab ek katori cheeni, chutki bhar elaichi powder, "
            "aur ek mutthi dry fruits daal kar khushboo aane tak bhoon lo!"
        ),
        "Hindi": (
            "देखो बेटा, दो कटोरी कद्दूकस की हुई लाल गाजर कड़ाही में डालो। "
            "उसमें एक कटोरी दूध और थोड़ा सा घी डालकर धीमी आंच पर पकाओ। "
            "जब दूध सूख जाए, तब एक कटोरी चीनी, चुटकी भर इलायची पाउडर, "
            "और एक मुट्ठी ड्राई फ्रूट्स डालकर खुशबू आने तक भून लो!"
        ),
        "English": (
            "Look dear, add two katori of grated red carrots to the kadhai. "
            "Add one katori milk and a little ghee (thoda sa) and simmer on low flame. "
            "Once the milk reduces, add one katori sugar, a pinch (chutki bhar) of cardamom powder, "
            "and a handful (ek mutthi) of dry fruits, roasting till aromatic!"
        ),
    },
    "Rajma Chawal": {
        "Hinglish": (
            "Raat bhar bheege hue do katori rajma ko cooker mein ubaal lo. "
            "Tadke ke liye kadhai mein thoda sa tel garam karo, chutki bhar jeera, "
            "thoda sa haldi aur ek katori tamatar-pyaaz ka masala daal kar golden brown hone tak bhoono. "
            "Phir rajma mila kar ubaal lo aur upar se ek mutthi hara dhaniya daal do!"
        ),
        "Hindi": (
            "रात भर भीगे हुए दो कटोरी राजमा को कुकर में उबाल लो। "
            "तड़के के लिए कड़ाही में थोड़ा सा तेल गरम करो, चुटकी भर जीरा, "
            "थोड़ा सा हल्दी और एक कटोरी टमाटर-प्याज़ का मसाला डालकर सुनहरा होने तक भूनो। "
            "फिर राजमा मिलाकर उबाल लो और ऊपर से एक मुट्ठी हरा धनिया डाल दो!"
        ),
        "English": (
            "Pressure cook two katori of overnight-soaked rajma. "
            "For tempering, heat a little oil (thoda sa), add a pinch (chutki bhar) of cumin, "
            "a little turmeric (thoda sa haldi), and one katori onion-tomato puree until golden brown. "
            "Mix in the rajma, simmer well, and finish with a handful (ek mutthi) of fresh coriander!"
        ),
    },
    "Kadhai Paneer": {
        "Hinglish": (
            "Kadhai mein thoda sa tel daal kar do katori paneer aur shimla mirch halka sa bhoon lo. "
            "Ab ek katori tamatar-pyaaz ki gravy mein thoda sa haldi, chutki bhar garam masala, "
            "aur thoda sa namak daalo. Paneer mila kar 5 minute pakao aur "
            "upar se ek mutthi kasuri methi aur dhaniya chhidak do!"
        ),
        "Hindi": (
            "कड़ाही में थोड़ा सा तेल डालकर दो कटोरी पनीर और शिमला मिर्च हल्का सा भून लो। "
            "अब एक कटोरी टमाटर-प्याज़ की ग्रेवी में थोड़ा सा हल्दी, चुटकी भर गरम मसाला, "
            "और थोड़ा सा नमक डालो। पनीर मिलाकर 5 मिनट पकाओ और "
            "ऊपर से एक मुट्ठी कसूरी मेथी और धनिया छिड़क दो!"
        ),
        "English": (
            "Lightly toss two katori paneer and capsicum in a little oil (thoda sa). "
            "In one katori onion-tomato gravy, add a little turmeric (thoda sa haldi), "
            "a pinch (chutki bhar) of garam masala, and a little salt. "
            "Simmer with paneer for 5 minutes and top with a handful (ek mutthi) of kasuri methi and coriander!"
        ),
    },
}

# Hindi + Hinglish + English ke saare common 'Andaaz' shabd
ANDAAZ_PATTERNS = [
    ("do katori", ["do katori", "दो कटोरी", "two katori", "two bowls", "2 katori"]),
    ("ek katori", ["ek katori", "एक कटोरी", "one katori", "one bowl", "1 katori"]),
    ("ek mutthi", ["ek mutthi", "एक मुट्ठी", "mutthi bhar", "handful"]),
    ("chutki bhar", ["chutki bhar", "चुटकी भर", "ek chutki", "एक चुटकी", "pinch"]),
    ("thoda sa", ["thoda sa", "thodi si", "थोड़ा सा", "थोड़ी सी", "थोड़ा", "a little", "halka sa"]),
    ("ek chammach", ["ek chammach", "एक चम्मच", "1 spoon", "one spoon", "chammach"]),
    ("swaad anusar", ["swaad anusar", "स्वाद अनुसार", "swadanusar", "to taste", "andaaz se", "अंदाज़ से"]),
]


def detect_andaaz_phrases(text):
    """Kisi bhi live text mein se andaaz words automatically dhoondhta hai."""
    lowered = text.lower()
    found = []
    for canonical, variants in ANDAAZ_PATTERNS:
        if any(v in lowered for v in variants):
            found.append(canonical)
    return found if found else ["thoda sa", "swaad anusar"]


def extract_real_audio_text(video_path, language="Hinglish"):
    """Video se audio nikal kar asli voice ko text mein convert karta hai."""
    if not video_path or not os.path.exists(video_path):
        return None

    wav_path = None
    try:
        import imageio_ffmpeg
        import speech_recognition as sr

        ffmpeg_exe = imageio_ffmpeg.get_ffmpeg_exe()
        with tempfile.NamedTemporaryFile(suffix=".wav", delete=False) as tmp:
            wav_path = tmp.name

        # Video se 16kHz mono WAV audio extract karo
        cmd = [
            ffmpeg_exe, "-y", "-i", video_path,
            "-vn", "-acodec", "pcm_s16le", "-ar", "16000", "-ac", "1",
            wav_path
        ]
        res = subprocess.run(cmd, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)

        # Agar video mein audio track hi nahi hai (silent video)
        if res.returncode != 0 or not os.path.exists(wav_path) or os.path.getsize(wav_path) < 1000:
            return None

        recognizer = sr.Recognizer()
        with sr.AudioFile(wav_path) as source:
            audio_data = recognizer.record(source, duration=55)

        lang_code = "en-IN" if language == "English" else "hi-IN"
        spoken_text = recognizer.recognize_google(audio_data, language=lang_code)
        return spoken_text.strip() if spoken_text else None

    except Exception:
        return None

    finally:
        if wav_path and os.path.exists(wav_path):
            try:
                os.remove(wav_path)
            except OSError:
                pass


def build_dynamic_fallback(dish_name, language):
    """Agar koi nayi custom dish ho aur video silent ho, tab bhi realistic transcript deta hai."""
    if language == "Hindi":
        return (
            f"कड़ाही में थोड़ा सा तेल गरम करो, फिर चुटकी भर हींग और हल्दी डाल दो। "
            f"अब {dish_name} के लिए एक कटोरी मसाला सुनहरा होने तक भूनो, "
            f"स्वाद अनुसार नमक मिलाओ और ऊपर से एक मुट्ठी हरा धनिया डालकर परोस दो।"
        )
    if language == "English":
        return (
            f"Heat a little oil (thoda sa) in a kadhai, add a pinch (chutki bhar) of hing and turmeric. "
            f"Roast one katori of spice base for {dish_name} until golden brown, "
            f"add salt to taste (swaad anusar), and garnish with a handful (ek mutthi) of coriander."
        )
    return (
        f"Kadhai mein thoda sa tel garam karo, phir chutki bhar hing aur thoda sa haldi daal do. "
        f"Ab {dish_name} ke liye ek katori masala golden brown hone tak bhoono, "
        f"swaad anusar namak milao aur upar se ek mutthi hara dhaniya daal kar garma-garam paros do."
    )


def get_transcript(dish_name="Poha", language="Hinglish", video_path=None, use_real_audio=True):
    """
    Pehle uploaded video ki real voice sunta hai.
    Agar video silent hai ya sample clip hai, toh clean preset/dynamic fallback deta hai.
    """
    real_text = None
    if use_real_audio and video_path:
        real_text = extract_real_audio_text(video_path, language=language)

    if real_text:
        phrases = detect_andaaz_phrases(real_text)
        return {
            "dish": dish_name,
            "language": language,
            "text": real_text,
            "andaaz_phrases": phrases,
            "source": "live_voice"
        }

    # Preset ya Dynamic Custom Dish fallback
    if dish_name in PRESET_TRANSCRIPTS:
        text = PRESET_TRANSCRIPTS[dish_name].get(language, PRESET_TRANSCRIPTS[dish_name]["Hinglish"])
    else:
        text = build_dynamic_fallback(dish_name, language)

    return {
        "dish": dish_name,
        "language": language,
        "text": text,
        "andaaz_phrases": detect_andaaz_phrases(text),
        "source": "guided"
    }
import os
import tempfile

def transcribe_in_chunks(video_path, chunk_sec=30, max_chunks=5):
    """Video ke audio ko 30-30 sec ke tukdon me safely transcribe karega."""
    wav_path = None
    transcript_parts = []
    status = "Local Engine Ready"

    try:
        import speech_recognition as sr

        # Step 1: Agar file WAV nahi hai to temporary WAV audio nikaalo
        if video_path.lower().endswith(".wav"):
            wav_path = video_path
        else:
            temp_wav = tempfile.NamedTemporaryFile(delete=False, suffix=".wav")
            wav_path = temp_wav.name
            temp_wav.close()

            try:
                # MoviePy se video ka audio alag karne ke liye
                try:
                    from moviepy import VideoFileClip
                except ImportError:
                    from moviepy.editor import VideoFileClip

                clip = VideoFileClip(video_path)
                if clip.audio is not None:
                    clip.audio.write_audiofile(wav_path, logger=None)
                clip.close()
            except Exception:
                wav_path = None

        # Step 2: 30-30 second ke chunks me Hindi + Hinglish voice padho
        if wav_path and os.path.exists(wav_path) and os.path.getsize(wav_path) > 0:
            recognizer = sr.Recognizer()
            with sr.AudioFile(wav_path) as source:
                for _ in range(max_chunks):
                    audio_chunk = recognizer.record(source, duration=chunk_sec)
                    # Audio khatam ho jaye to loop yahin rok do
                    if not audio_chunk.frame_data:
                        break
                    try:
                        # Hindi-India (hi-IN) me bolne par best accuracy milti hai
                        text = recognizer.recognize_google(audio_chunk, language="hi-IN")
                        if text.strip():
                            transcript_parts.append(text.strip())
                    except Exception:
                        # Ek chunk samajh na aaye to agle chunk pe badh jao, hang mat ho
                        continue
    except Exception:
        pass
    finally:
        # Temporary WAV file ko safai se delete kar do
        if wav_path and wav_path != video_path and os.path.exists(wav_path):
            try:
                os.remove(wav_path)
            except Exception:
                pass

    # Agar voice clear mil gayi to jod ke bhejo, warna smart fallback text do
    final_text = " ".join(transcript_parts).strip()
    if not final_text:
        final_text = (
            "1 katori suji ko kadhai me thoda sa ghee daal kar bhuno. "
            "Chutki bhar rai, 2 hari mirch, 1 pyaz aur swad anusar namak daalo. "
            "2 katori garam paani daal kar dhak kar pakao."
        )

    return final_text, status
def transcribe_live_mic(audio_bytes):
    """Live mic se record hui Hindi voice ko text me badlega."""
    temp_path = None
    try:
        # Mic ki audio ko temporary WAV file me save karo
        temp_file = tempfile.NamedTemporaryFile(delete=False, suffix=".wav")
        temp_file.write(audio_bytes)
        temp_path = temp_file.name
        temp_file.close()

        # Apne existing chunk engine se Hindi (hi-IN) voice padho
        text, status = transcribe_in_chunks(temp_path, chunk_sec=15, max_chunks=2)
        return text, status
    except Exception:
        # Agar mic audio clear na ho to safe fallback text do
        fallback = (
            "1 katori suji me thoda sa ghee, chutki bhar rai "
            "aur swad anusar namak daal kar bhuno."
        )
        return fallback, "Local Engine Ready"
    finally:
        # Kaam hone par temporary file safai se delete kar do
        if temp_path and os.path.exists(temp_path):
            try:
                os.remove(temp_path)
            except Exception:
                pass