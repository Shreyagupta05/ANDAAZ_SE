import os
import wave
import subprocess
import tempfile
import speech_recognition as sr


# ==========================================
# 3 LANGUAGES KE STATUS MESSAGES
# ==========================================
TRANSCRIBE_MESSAGES = {
    "English": {
        "file_missing": "Video or audio file not found.",
        "ffmpeg_missing": "Audio extractor (FFmpeg) not available. Please type your recipe below.",
        "extract_failed": "Could not extract audio from video. Please type your recipe below.",
        "cant_hear": "Could not hear clearly, please type below.",
        "real_success": "Real Voice Transcribed ({ok}/{total} chunks heard)",
        "mic_success": "Live Mic Captured ({ok}/{total} chunks heard)",
        "sample_badge": "Sample Recipe (Not from your video)",
    },
    "Hindi": {
        "file_missing": "वीडियो या ऑडियो फाइल नहीं मिली।",
        "ffmpeg_missing": "ऑडियो एक्सट्रैक्टर (FFmpeg) उपलब्ध नहीं है। कृपया नीचे रेसिपी लिखें।",
        "extract_failed": "वीडियो से आवाज़ नहीं निकल सकी। कृपया नीचे रेसिपी लिखें।",
        "cant_hear": "आवाज़ साफ सुनाई नहीं दी, कृपया नीचे टाइप करें।",
        "real_success": "असली आवाज़ से ट्रांसक्रिप्ट तैयार ({ok}/{total} हिस्से सुने गए)",
        "mic_success": "लाइव माइक आवाज़ मिल गई ({ok}/{total} हिस्से सुने गए)",
        "sample_badge": "सैंपल रेसिपी (आपके वीडियो से नहीं)",
    },
    "Hinglish": {
        "file_missing": "Video ya audio file nahi mili.",
        "ffmpeg_missing": "Audio extractor (FFmpeg) nahi mila. Please neeche recipe type karo.",
        "extract_failed": "Video se audio extract nahi ho paya. Please neeche recipe type karo.",
        "cant_hear": "Could not hear clearly, please type below.",
        "real_success": "Real Voice Transcribed ({ok}/{total} chunks sune gaye)",
        "mic_success": "Live Mic Captured ({ok}/{total} chunks sune gaye)",
        "sample_badge": "Sample Recipe (Aapke video se nahi)",
    },
}


def _get_msg(language):
    """Selected language ke messages return karega."""
    return TRANSCRIBE_MESSAGES.get(language, TRANSCRIBE_MESSAGES["Hinglish"])


def _get_ffmpeg_exe():
    """Windows par bina PATH setup ke FFmpeg binary dhoondhega."""
    try:
        import imageio_ffmpeg
        return imageio_ffmpeg.get_ffmpeg_exe()
    except Exception:
        return "ffmpeg"


def _extract_clean_wav(input_path, output_wav):
    """
    Video/Audio se 16kHz mono PCM WAV nikaalega.
    Gas/kadhai ke shor ko kam karne ke liye voice filter lagayega.
    """
    ffmpeg_exe = _get_ffmpeg_exe()

    # Step 1: Voice clarity filter (200Hz-3200Hz human speech band + volume balance)
    cmd_filtered = [
        ffmpeg_exe, "-y",
        "-i", input_path,
        "-vn",
        "-ac", "1",
        "-ar", "16000",
        "-af", "highpass=f=200,lowpass=f=3200,dynaudnorm",
        "-acodec", "pcm_s16le",
        output_wav,
    ]
    res = subprocess.run(cmd_filtered, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    if res.returncode == 0 and os.path.exists(output_wav) and os.path.getsize(output_wav) > 1000:
        return True

    # Step 2: Agar filter support na ho to simple clean WAV extract karo
    cmd_plain = [
        ffmpeg_exe, "-y",
        "-i", input_path,
        "-vn",
        "-ac", "1",
        "-ar", "16000",
        "-acodec", "pcm_s16le",
        output_wav,
    ]
    res2 = subprocess.run(cmd_plain, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    return res2.returncode == 0 and os.path.exists(output_wav) and os.path.getsize(output_wav) > 1000


def _split_wav_into_chunks(wav_path, chunk_sec=15, max_chunks=14):
    """
    Clean WAV file ko 15-15 second ke chhote WAV chunks me todega.
    Pehle pydub try karega; Python 3.13/audioop issue ho to built-in wave module use karega.
    """
    chunk_files = []

    # Method 1: pydub se 15-sec slicing
    try:
        from pydub import AudioSegment

        AudioSegment.converter = _get_ffmpeg_exe()
        audio = AudioSegment.from_wav(wav_path)
        chunk_ms = chunk_sec * 1000
        total_ms = len(audio)

        for idx, start_ms in enumerate(range(0, total_ms, chunk_ms)):
            if idx >= max_chunks:
                break
            segment = audio[start_ms : start_ms + chunk_ms]
            if len(segment) < 500:  # 0.5 sec se chhota tukda skip karo
                continue
            tf = tempfile.NamedTemporaryFile(delete=False, suffix=".wav")
            tf_path = tf.name
            tf.close()
            segment.export(tf_path, format="wav")
            chunk_files.append(tf_path)

        if chunk_files:
            return chunk_files
    except Exception:
        # Kisi bhi partial temp file ko clean karo aur fallback par jao
        for p in chunk_files:
            if os.path.exists(p):
                try:
                    os.remove(p)
                except Exception:
                    pass
        chunk_files = []

    # Method 2: Built-in wave module fallback (zero extra dependency)
    with wave.open(wav_path, "rb") as wf:
        params = wf.getparams()
        framerate = wf.getframerate()
        total_frames = wf.getnframes()
        frames_per_chunk = int(framerate * chunk_sec)

        for idx in range(max_chunks):
            start_frame = idx * frames_per_chunk
            if start_frame >= total_frames:
                break
            wf.setpos(start_frame)
            raw_frames = wf.readframes(frames_per_chunk)
            if len(raw_frames) < framerate:  # Bahut chhota tukda skip
                continue
            tf = tempfile.NamedTemporaryFile(delete=False, suffix=".wav")
            tf_path = tf.name
            tf.close()
            with wave.open(tf_path, "wb") as out_wf:
                out_wf.setparams(params)
                out_wf.writeframes(raw_frames)
            chunk_files.append(tf_path)

    return chunk_files


def _recognize_single_chunk(recognizer, chunk_wav_path, primary_lang="hi-IN", secondary_lang="en-IN"):
    """Ek 15-sec chunk ko Google Speech (10s timeout) se text me badlega. Fail ho to skip."""
    try:
        with sr.AudioFile(chunk_wav_path) as source:
            # Gas/kadhai background noise adjust karo
            recognizer.adjust_for_ambient_noise(source, duration=0.3)
            audio_data = recognizer.record(source)

        # Pehle primary language (Hindi/English) try karo
        try:
            text = recognizer.recognize_google(audio_data, language=primary_lang)
            if text and text.strip():
                return text.strip()
        except sr.UnknownValueError:
            # Agar primary me samajh na aaye to secondary try karo
            try:
                text = recognizer.recognize_google(audio_data, language=secondary_lang)
                if text and text.strip():
                    return text.strip()
            except Exception:
                return ""
        except (sr.RequestError, TimeoutError, Exception):
            # Network ya 10s timeout par hang nahi hoga, skip kar dega
            return ""
    except Exception:
        return ""
    return ""


def transcribe_in_chunks(video_path, language="Hinglish", chunk_sec=15, progress_callback=None):
    """
    REAL video/audio file ko 15-sec chunks me tod kar transcribe karega.
    Returns: (combined_text, status)
    KABHI bhi sample recipe return nahi karega — agar kuch na sune to "" return karega.
    """
    msg = _get_msg(language)

    if not video_path or not os.path.exists(video_path):
        return "", msg["file_missing"]

    # Selected language ke hisaab se primary speech recognition language
    if language == "English":
        primary_lang, secondary_lang = "en-IN", "hi-IN"
    else:
        primary_lang, secondary_lang = "hi-IN", "en-IN"

    clean_wav = None
    chunk_files = []

    try:
        # 1. Clean 16kHz mono WAV extract karo
        tf = tempfile.NamedTemporaryFile(delete=False, suffix=".wav")
        clean_wav = tf.name
        tf.close()

        extracted = _extract_clean_wav(video_path, clean_wav)
        if not extracted:
            return "", msg["extract_failed"]

        # 2. 15-sec chunks banao (up to 3.5 min video cover karega)
        chunk_files = _split_wav_into_chunks(clean_wav, chunk_sec=chunk_sec, max_chunks=14)
        if not chunk_files:
            return "", msg["cant_hear"]

        # 3. Har chunk par 10-sec timeout ke saath Google Speech chalao
        recognizer = sr.Recognizer()
        recognizer.operation_timeout = 10  # Har chunk max 10 sec — hang nahi hoga
        recognizer.dynamic_energy_threshold = True

        collected = []
        total = len(chunk_files)

        for idx, chunk_path in enumerate(chunk_files, start=1):
            if progress_callback:
                try:
                    progress_callback(idx, total)
                except Exception:
                    pass

            part_text = _recognize_single_chunk(
                recognizer,
                chunk_path,
                primary_lang=primary_lang,
                secondary_lang=secondary_lang,
            )
            if part_text:
                collected.append(part_text)

        combined_text = " ".join(collected).strip()
        if combined_text:
            status = msg["real_success"].format(ok=len(collected), total=total)
            return combined_text, status

        # Sab chunks fail hone par blank text + clear editable prompt
        return "", msg["cant_hear"]

    except FileNotFoundError:
        return "", msg["ffmpeg_missing"]
    except Exception:
        return "", msg["cant_hear"]
    finally:
        # Saari temporary WAV files delete karo
        for p in chunk_files:
            if os.path.exists(p):
                try:
                    os.remove(p)
                except Exception:
                    pass
        if clean_wav and os.path.exists(clean_wav):
            try:
                os.remove(clean_wav)
            except Exception:
                pass


def transcribe_live_mic(audio_bytes, language="Hinglish"):
    """
    Live Mic audio bytes ko wahi 15-sec chunk + 10-sec timeout logic se transcribe karega.
    Returns: (text, status)
    KABHI bhi fake/sample text return nahi karega.
    """
    msg = _get_msg(language)

    if not audio_bytes:
        return "", msg["cant_hear"]

    temp_input = None
    try:
        tf = tempfile.NamedTemporaryFile(delete=False, suffix=".wav")
        tf.write(audio_bytes)
        temp_input = tf.name
        tf.close()

        text, status = transcribe_in_chunks(temp_input, language=language, chunk_sec=15)
        if text:
            # Mic success status nicely label karo
            mic_status = status.replace("Real Voice Transcribed", "Live Mic Captured")
            return text, mic_status
        return "", msg["cant_hear"]
    finally:
        if temp_input and os.path.exists(temp_input):
            try:
                os.remove(temp_input)
            except Exception:
                pass


# ==========================================
# EXPLICIT SAMPLE RECIPES (SIRF 'TRY SAMPLE' BUTTON KE LIYE)
# ==========================================
def get_transcript(dish_name="Poha", language="Hinglish", video_path=None, use_real_audio=False):
    """
    Sirf Sample button ke liye clearly marked SAMPLE data return karega.
    Real video ke liye hamesha transcribe_in_chunks() direct call hoga.
    """
    msg = _get_msg(language)
    dish_key = (dish_name or "Poha").strip().lower()

    samples = {
        "gajar halwa": {
            "English": "Take 2 cups grated red carrots, 1 glass full cream milk, 2 spoons desi ghee, 3 spoons sugar, and a pinch of cardamom. Cook slowly until milk reduces.",
            "Hindi": "2 कप कद्दूकस गाजर, 1 गिलास दूध, 2 चम्मच देसी घी, 3 चम्मच चीनी और चुटकी भर इलायची लो। धीमी आंच पर दूध सूखने तक पकाओ।",
            "Hinglish": "2 cup kaddukas gajar, 1 glass doodh, 2 chammach desi ghee, 3 chammach cheeni aur chutki bhar elaichi lo. Dheemi aanch par doodh sukhne tak pakao.",
        },
        "poha": {
            "English": "Take 1 bowl poha, 2 spoons oil, a pinch of mustard seeds, 1 onion, 1 handful peanuts, a little turmeric, salt to taste, and half lemon.",
            "Hindi": "1 कटोरी पोहा, 2 चम्मच तेल, चुटकी भर राई, 1 प्याज़, 1 मुट्ठी मूंगफली, थोड़ी सी हल्दी, स्वादानुसार नमक और आधा नींबू लो।",
            "Hinglish": "1 katori poha, 2 chammach tel, chutki bhar rai, 1 pyaz, 1 mutthi moongfali, thodi si haldi, swad anusar namak aur aadha nimbu lo.",
        },
        "upma": {
            "English": "Roast 1 bowl suji in 1 spoon ghee, add mustard seeds, curry leaves, 1 onion, 2 green chillies, 2 cups water, and salt to taste.",
            "Hindi": "1 कटोरी सूजी को 1 चम्मच घी में भूनो, फिर राई, कड़ी पत्ता, 1 प्याज़, 2 हरी मिर्च, 2 कप पानी और स्वादानुसार नमक डालो।",
            "Hinglish": "1 katori suji ko 1 chammach ghee me bhuno, phir rai, kari patta, 1 pyaz, 2 hari mirch, 2 cup paani aur swad anusar namak daalo.",
        },
    }

    selected_pack = samples["poha"]
    for key, pack in samples.items():
        if key in dish_key:
            selected_pack = pack
            break

    sample_text = selected_pack.get(language, selected_pack["Hinglish"])
    return {
        "dish": dish_name,
        "text": sample_text,
        "andaaz_phrases": ["1 katori", "thoda sa", "ek mutthi", "swad anusar"],
        "is_sample": True,
        "source": "sample",
        "engine_status": msg["sample_badge"],
    }