def get_dadi_ui(language="Hinglish"):
    """3 Languages (English, Hindi, Hinglish) me Dadi Helper ke UI labels."""
    ui_map = {
        "English": {
            "header": "👵 Ask Dadi: Smart Ingredient Substitutions",
            "subtitle": "Missing an ingredient in your hostel or kitchen? Ask Dadi for an instant home hack!",
            "quick_label": "⚡ Quick Kitchen Questions:",
            "quick_questions": [
                "No ghee available",
                "No curd (dahi)",
                "Too much salt!",
                "No onion or garlic",
                "Cooking in a hostel kettle",
            ],
            "input_label": "💬 Ask Dadi anything about your recipe:",
            "input_ph": "e.g. No mawa for halwa, or no tomatoes...",
            "ask_btn": "✨ Ask Dadi",
            "clear_btn": "🧹 Clear Chat",
            "dadi_prefix": "👵 Dadi says:",
            "you_prefix": "🧑‍🍳 You asked:",
        },
        "Hindi": {
            "header": "👵 दादी से पूछें: स्मार्ट किचन विकल्प",
            "subtitle": "हॉस्टल या किचन में कोई सामान नहीं है? दादी से तुरंत आसान उपाय पूछें!",
            "quick_label": "⚡ आम किचन सवाल:",
            "quick_questions": [
                "घी नहीं है तो क्या डालें?",
                "दही नहीं है",
                "नमक ज़्यादा हो गया!",
                "प्याज़-लहसुन नहीं डालना",
                "हॉस्टल केतली में कैसे बनाएं?",
            ],
            "input_label": "💬 दादी से अपना सवाल पूछें:",
            "input_ph": "जैसे: खोया नहीं है, या टमाटर खत्म हो गए...",
            "ask_btn": "✨ दादी से पूछें",
            "clear_btn": "🧹 चैट साफ करें",
            "dadi_prefix": "👵 दादी की सलाह:",
            "you_prefix": "🧑‍🍳 आपका सवाल:",
        },
        "Hinglish": {
            "header": "👵 Dadi se Pucho: Smart Ingredient Substitutions",
            "subtitle": "Hostel ya kitchen me koi saman khatam ho gaya? Dadi se turant desi hack pucho!",
            "quick_label": "⚡ Quick Kitchen Sawaal:",
            "quick_questions": [
                "Ghee nahi hai",
                "Dahi nahi hai",
                "Namak zyada ho gaya!",
                "Pyaz-lahsun nahi dalna",
                "Hostel kettle me kaise banayein?",
            ],
            "input_label": "💬 Dadi se koi bhi kitchen sawaal pucho:",
            "input_ph": "e.g. Halwe ke liye khoya nahi hai, ya tamatar nahi hai...",
            "ask_btn": "✨ Dadi se Pucho",
            "clear_btn": "🧹 Chat Clear Karo",
            "dadi_prefix": "👵 Dadi ka Jawaab:",
            "you_prefix": "🧑‍🍳 Tumne Pucha:",
        },
    }
    return ui_map.get(language, ui_map["Hinglish"])


def get_dadi_reply(question, dish="Poha", language="Hinglish"):
    """User ke sawaal ko samajh kar selected language me practical Dadi hack dega."""
    q = (question or "").strip().lower()

    # Ingredient / situation ke hisaab se 3-language knowledge base
    rules = [
        (
            ["ghee", "butter", "घी", "मक्खन"],
            {
                "English": "No worries! Use 1 spoon of groundnut oil, sunflower oil, or unsalted butter instead of ghee. Add a pinch of cardamom or roasted jeera to keep the aroma rich.",
                "Hindi": "कोई बात नहीं बेटा! घी की जगह 1 चम्मच मूंगफली या रिफाइंड तेल इस्तेमाल करो। खुशबू के लिए तड़के में थोड़ा जीरा या मीठे में चुटकी भर इलायची डाल देना।",
                "Hinglish": "Koi baat nahi beta! Ghee ki jagah 1 chammach mungfali ya refined oil use kar lo. Swaad aur khushboo banaye rakhne ke liye tadke me jeera ya meethai me chutki bhar elaichi daal dena.",
            },
        ),
        (
            ["dahi", "curd", "yogurt", "दही"],
            {
                "English": "Mix 1 teaspoon of lemon juice with 2 spoons of milk or warm water, or use grated tomato for tanginess. Turn the flame low before adding!",
                "Hindi": "दही नहीं है तो 2 चम्मच दूध या पानी में 1 छोटा चम्मच नींबू का रस मिला लो, या खटास के लिए टमाटर/अमचूर डाल दो। आंच धीमी रखना!",
                "Hinglish": "Dahi nahi hai to 2 chammach doodh ya paani me 1 chhota chammach nimbu ka ras mila lo, ya khataas ke liye tamatar/amchur use karo. Flame dheemi rakhna!",
            },
        ),
        (
            ["namak", "salt", "salty", "नमक", "खारा"],
            {
                "English": "Classic Grandma fix: Drop 2 small dough balls (atta) or 2 peeled raw potato slices into the dish and simmer for 5 minutes—they absorb the extra salt! Remove them before serving.",
                "Hindi": "दादी का पक्का नुस्खा: डिश में आटे की 2 छोटी गोलियां या कच्चे आलू के 2 टुकड़े डालकर 5 मिनट पकाओ—सारा ज़्यादा नमक सोख लेंगे! परोसने से पहले निकाल देना।",
                "Hinglish": "Dadi ka pakka nuskha: Dish me aate ki 2 chhoti goli ya kache aloo ke 2 tukde daal kar 5 min pakao—extra namak sokh lenge! Serve karne se pehle nikaal dena.",
            },
        ),
        (
            ["pyaz", "onion", "lahsun", "garlic", "प्याज", "प्याज़", "लहसुन"],
            {
                "English": "Skip onion and garlic easily! Start with a pinch of hing (asafoetida), cumin seeds, and grated ginger, then use tomato puree or roasted besan for rich gravy thickness.",
                "Hindi": "बिना प्याज़-लहसुन के भी स्वाद गज़ब आएगा! तड़के में चुटकी भर हींग, जीरा और अदरक डालो, और ग्रेवी गाढ़ी करने के लिए टमाटर या 1 चम्मच भुना बेसन मिलाओ।",
                "Hinglish": "Bina pyaz-lahsun ke bhi swaad zabardast aayega! Tadke me chutki bhar hing, jeera aur adrak daalo, aur gravy gaadhi karne ke liye tamatar ya 1 chammach bhuna besan mila do.",
            },
        ),
        (
            ["kettle", "hostel", "induction", "kadhai", "gas", "केतली", "हॉस्टल", "गैस"],
            {
                "English": "Hostel Hack: Keep the kettle lid open while stirring so it doesn't overheat or auto-cut. Pre-soak dry ingredients (like suji/poha/dal) in warm water for 10 mins to cook twice as fast!",
                "Hindi": "हॉस्टल हैक: केतली में बनाते समय ढक्कन खुला रखकर चलाएं ताकि ऑटो-कट न हो। सूजी, पोहा या दाल को पहले 10 मिनट गुनगुने पानी में भिगो दें—खाना दोगुनी तेज़ी से पकेगा!",
                "Hinglish": "Hostel Hack: Electric kettle me banate waqt lid khula rakh kar chalao taaki auto-cut na ho. Dry cheezein (suji/poha/dal) 10 min gungune paani me bhigo do—cooking double fast hogi!",
            },
        ),
        (
            ["khoya", "mawa", "खोया", "मावा", "milkmaid"],
            {
                "English": "Mix 4 spoons of milk powder with 2 spoons of warm milk and 1 spoon of ghee/oil—instant homemade khoya is ready in 2 minutes! Grated paneer also works great.",
                "Hindi": "4 चम्मच मिल्क पाउडर में 2 चम्मच गुनगुना दूध और 1 चम्मच घी मिलाकर 2 मिनट पकाओ—इंस्टेंट खोया तैयार! चाहो तो कद्दूकस किया पनीर भी डाल सकते हो।",
                "Hinglish": "4 chammach milk powder me 2 chammach gunguna doodh aur 1 chammach ghee mila kar 2 min pakao—instant khoya ready! Grated paneer bhi badhiya kaam karta hai.",
            },
        ),
        (
            ["tamatar", "tomato", "टमाटर"],
            {
                "English": "Out of tomatoes? Use 1/2 teaspoon amchur (dry mango powder), 1 spoon lemon juice at the end, or 2 spoons of whisked curd for the same balanced tang.",
                "Hindi": "टमाटर नहीं हैं तो आधा चम्मच अमचूर पाउडर, अंत में 1 चम्मच नींबू का रस, या 2 चम्मच फेंटा हुआ दही डाल दो—स्वाद बिल्कुल वैसा ही आएगा।",
                "Hinglish": "Tamatar nahi hai to 1/2 chammach amchur powder, last me 1 chammach nimbu ka ras, ya 2 chammach phenta hua dahi daal do—bilkul wahi tang aayega.",
            },
        ),
        (
            ["mirch", "spicy", "chilli", "मिर्च", "तीखा"],
            {
                "English": "To tone down spice instantly, add 1 spoon of ghee/butter, a splash of milk or curd, or a tiny pinch of sugar and lemon juice.",
                "Hindi": "तीखापन तुरंत कम करने के लिए 1 चम्मच घी, थोड़ा दूध या दही, या चुटकी भर चीनी और नींबू का रस मिला दो।",
                "Hinglish": "Teekha kam karne ke liye turant 1 chammach ghee, thoda doodh ya dahi, ya chutki bhar cheeni aur nimbu ka ras mila do.",
            },
        ),
        (
            ["dhaniya", "coriander", "kari", "curry", "धनिया", "कड़ी"],
            {
                "English": "No fresh coriander or curry leaves? Crush 1 teaspoon of dried kasuri methi between your palms and sprinkle it at the end—it gives a lovely home-style aroma.",
                "Hindi": "ताज़ा धनिया या कड़ी पत्ता नहीं है तो 1 छोटा चम्मच कसूरी मेथी हथेलियों से मसलकर आखिर में डाल दो—खुशबू लाजवाब आएगी।",
                "Hinglish": "Fresh dhaniya ya kari patta nahi hai to 1 chhota chammach kasuri methi haath se masal kar last me daal do—khushboo lajawab aayegi.",
            },
        ),
    ]

    for keywords, replies in rules:
        if any(word in q for word in keywords):
            return replies.get(language, replies["Hinglish"])

    # Safe smart fallback agar user koi bilkul naya ingredient puche
    fallbacks = {
        "English": f"For {dish}, don't panic if one ingredient is missing! Keep the base tadka (oil + cumin + turmeric + salt) right, cook on low-medium flame, and balance the taste at the end with a dash of lemon juice or roasted jeera powder.",
        "Hindi": f"{dish} बनाते समय एक चीज़ न हो तो घबराना मत बेटा! बस बेसिक तड़का (तेल + जीरा + हल्दी + नमक) सही रखो, धीमी आंच पर पकाओ और आखिर में हल्का नींबू या भुना जीरा डालकर स्वाद बैलेंस कर लो।",
        "Hinglish": f"{dish} banate waqt ek cheez kam ho to ghabrana mat beta! Bas basic tadka (oil + jeera + haldi + namak) sahi rakho, dheemi aanch par pakao, aur last me halka nimbu ya bhuna jeera daal kar swaad balance kar lo.",
    }
    return fallbacks.get(language, fallbacks["Hinglish"])