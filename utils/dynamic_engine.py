import re
import json
import urllib.parse
import urllib.request

# Hindi (Devanagari) + English dono ke liye safe word boundary
_WB_L = r"(?<![A-Za-z0-9\u0900-\u097F])"
_WB_R = r"(?![A-Za-z0-9\u0900-\u097F])"

# Fast rerun ke liye in-memory translation cache (slider chalane par lag nahi hoga)
_TRANSLATE_CACHE = {}


def _make_ing(
    ing_id, keywords, en, hi, hing, base_g, unit, cal100, prot100, price100,
    min_price, pantry=False, store_type="kirana", skip_grocery=False,
):
    """Compact helper jo 60+ ingredients ko clean 3-language format me banayega."""
    store_map = {
        "sabzi": {"English": "Blinkit / Sabzi Mandi", "Hindi": "Blinkit / सब्ज़ी मंडी", "Hinglish": "Blinkit / Sabzi Mandi"},
        "dairy": {"English": "Blinkit / Dairy", "Hindi": "Blinkit / डेयरी", "Hinglish": "Blinkit / Dairy"},
        "quick": {"English": "Blinkit / Zepto", "Hindi": "Blinkit / Zepto", "Hinglish": "Blinkit / Zepto"},
        "kirana": {"English": "Local Kirana / Blinkit", "Hindi": "किराना / Blinkit", "Hinglish": "Local Kirana / Blinkit"},
        "kitchen": {"English": "Kitchen", "Hindi": "किचन", "Hinglish": "Kitchen"},
    }
    return {
        "id": ing_id,
        "keywords": keywords,
        "names": {"English": en, "Hindi": hi, "Hinglish": hing},
        "base_grams": base_g,
        "unit": unit,
        "cal_per_100": cal100,
        "protein_per_100": prot100,
        "price_per_100": price100,
        "min_price": min_price,
        "pantry_basic": pantry,
        "skip_grocery": skip_grocery,
        "store": store_map.get(store_type, store_map["kirana"]),
    }


# ==========================================
# 1. EXPANDED INDIAN KITCHEN DATABASE (60+ INGREDIENTS)
# (Grams, nutrition & Rs prices approximate Indian kitchen/market estimates hain)
# ==========================================
INGREDIENT_DB = [
    # --- Sweets, Halwa, Kheer & Dairy ---
    _make_ing("gajar", ["गाजर", "gajar", "gaajar", "carrot", "carrots"], "Red Carrots (Gajar)", "लाल गाजर", "Gajar (Carrots)", 160, "g", 41, 0.9, 8, 20, False, "sabzi"),
    _make_ing("milk", ["दूध", "doodh", "dudh", "milk"], "Full Cream Milk", "फुल क्रीम दूध", "Doodh (Milk)", 250, "ml", 62, 3.2, 7, 20, False, "dairy"),
    _make_ing("khoya", ["खोया", "मावा", "khoya", "mava", "mawa"], "Khoya (Mawa)", "खोया (मावा)", "Khoya (Mawa)", 80, "g", 421, 14.6, 45, 40, False, "dairy"),
    _make_ing("malai", ["मलाई", "क्रीम", "malai", "cream"], "Fresh Malai / Cream", "ताज़ा मलाई", "Malai / Cream", 30, "g", 340, 2.5, 40, 20, False, "dairy"),
    _make_ing("curd", ["दही", "dahi", "curd", "yogurt"], "Fresh Curd (Dahi)", "ताज़ा दही", "Dahi (Curd)", 80, "g", 60, 3.5, 12, 15, False, "dairy"),
    _make_ing("paneer", ["पनीर", "paneer", "cottage cheese"], "Fresh Paneer", "ताज़ा पनीर", "Fresh Paneer", 150, "g", 265, 18.3, 48, 70, False, "dairy"),
    _make_ing("ghee", ["घी", "मक्खन", "ghee", "butter"], "Desi Ghee", "देसी घी", "Desi Ghee", 10, "g", 900, 0.0, 75, 15, True, "dairy"),
    _make_ing("sugar", ["चीनी", "शक्कर", "cheeni", "chini", "shakkar", "sugar"], "Sugar", "चीनी", "Cheeni (Sugar)", 40, "g", 387, 0.0, 6, 10, True, "kirana"),
    _make_ing("jaggery", ["गुड़", "gud", "gur", "jaggery"], "Jaggery (Gud)", "गुड़", "Gud (Jaggery)", 40, "g", 383, 0.4, 10, 15, True, "kirana"),
    _make_ing("dry_fruits", ["काजू", "बादाम", "किशमिश", "पिस्ता", "ड्राई फ्रूट", "ड्राई फ्रूट्स", "मेवे", "kaju", "badam", "kishmish", "pista", "dry fruit", "dry fruits", "almond", "cashew"], "Mixed Dry Fruits", "सूखे मेवे (काजू/बादाम)", "Dry Fruits (Kaju/Badam)", 15, "g", 580, 18.0, 95, 25, False, "kirana"),
    _make_ing("coconut", ["नारियल", "खोपरा", "nariyal", "khopra", "coconut"], "Coconut (Nariyal)", "नारियल", "Nariyal (Coconut)", 25, "g", 354, 3.3, 25, 15, False, "kirana"),
    _make_ing("sevaiyan", ["सेवई", "सेवइयां", "सेवईयां", "sevai", "sevaiyan", "vermicelli"], "Vermicelli (Sevaiyan)", "सेवइयां", "Sevaiyan", 80, "g", 352, 11.0, 14, 20, False, "quick"),

    # --- Grains, Flours, Pulses & Breakfast ---
    _make_ing("suji", ["सूजी", "रवा", "suji", "sooji", "rava", "semolina"], "Semolina (Suji)", "सूजी (रवा)", "Suji (Rava)", 80, "g", 360, 12.0, 10, 18, False, "quick"),
    _make_ing("poha", ["पोहा", "चिवड़ा", "poha", "chivda", "flattened rice"], "Flattened Rice (Poha)", "पोहा", "Poha", 80, "g", 350, 7.0, 12, 20, False, "quick"),
    _make_ing("sabudana", ["साबूदाना", "sabudana", "sago", "tapioca"], "Sabudana (Sago)", "साबूदाना", "Sabudana", 80, "g", 358, 0.2, 14, 20, False, "quick"),
    _make_ing("rice", ["चावल", "बासमती", "chawal", "rice", "basmati"], "Basmati Rice", "चावल", "Chawal (Rice)", 80, "g", 356, 7.0, 14, 20, False, "kirana"),
    _make_ing("atta", ["आटा", "गेहूं", "atta", "aata", "wheat flour"], "Wheat Flour (Atta)", "गेहूं का आटा", "Atta (Wheat Flour)", 80, "g", 340, 12.0, 6, 15, False, "kirana"),
    _make_ing("maida", ["मैदा", "maida", "all purpose flour"], "Refined Flour (Maida)", "मैदा", "Maida", 80, "g", 364, 10.0, 7, 15, False, "kirana"),
    _make_ing("besan", ["बेसन", "besan", "gram flour"], "Gram Flour (Besan)", "बेसन", "Besan", 80, "g", 387, 22.0, 12, 18, False, "kirana"),
    _make_ing("daliya", ["दलिया", "daliya", "dalia", "broken wheat"], "Broken Wheat (Daliya)", "दलिया", "Daliya", 80, "g", 342, 12.0, 10, 18, False, "kirana"),
    _make_ing("oats", ["ओट्स", "oats"], "Rolled Oats", "ओट्स", "Oats", 60, "g", 389, 16.9, 22, 25, False, "quick"),
    _make_ing("bread", ["ब्रेड", "पाव", "bread", "pav", "bun"], "Bread / Pav", "ब्रेड / पाव", "Bread / Pav", 100, "g", 265, 9.0, 15, 25, False, "quick"),
    _make_ing("noodles", ["मैगी", "नूडल्स", "maggi", "noodles"], "Noodles / Maggi", "नूडल्स / मैगी", "Noodles / Maggi", 70, "g", 420, 8.5, 20, 15, False, "quick"),
    _make_ing("dal", ["दाल", "तुअर", "अरहर", "मूंग", "मसूर", "उड़द", "चना दाल", "dal", "daal", "toor", "arhar", "moong", "masoor", "urad", "lentil"], "Dal (Lentils)", "दाल", "Dal", 80, "g", 343, 22.0, 18, 20, False, "kirana"),
    _make_ing("rajma", ["राजमा", "rajma", "kidney beans"], "Rajma (Kidney Beans)", "राजमा", "Rajma", 80, "g", 333, 22.5, 18, 25, False, "kirana"),
    _make_ing("chole", ["छोले", "काबुली चना", "चना", "chole", "chhole", "chana", "chickpeas"], "Chickpeas (Chole)", "छोले (चना)", "Chole / Chana", 80, "g", 364, 19.0, 18, 25, False, "kirana"),
    _make_ing("peanuts", ["मूंगफली", "सींगदाना", "mungfali", "moongfali", "peanut", "peanuts", "singdana"], "Peanuts", "मूंगफली", "Moongfali (Peanuts)", 20, "g", 567, 25.8, 22, 15, False, "kirana"),
    _make_ing("soyabean", ["सोयाबीन", "सोया", "soya", "soyabean", "soya chunks"], "Soya Chunks", "सोयाबीन बरी", "Soya Chunks", 50, "g", 345, 52.0, 20, 20, False, "quick"),
    _make_ing("egg", ["अंडा", "अंडे", "anda", "ande", "egg", "eggs"], "Eggs", "अंडे", "Eggs (Ande)", 100, "g", 155, 13.0, 16, 16, False, "quick"),

    # --- Everyday Indian Vegetables ---
    _make_ing("onion", ["प्याज", "प्याज़", "कांदा", "pyaz", "pyaaz", "onion", "onions", "kanda"], "Onion", "प्याज़", "Pyaz (Onion)", 80, "g", 40, 1.1, 6, 10, False, "sabzi"),
    _make_ing("tomato", ["टमाटर", "tamatar", "tomato", "tomatoes"], "Tomato", "टमाटर", "Tamatar (Tomato)", 90, "g", 18, 0.9, 7, 10, False, "sabzi"),
    _make_ing("potato", ["आलू", "aloo", "aaloo", "potato", "potatoes"], "Potato", "आलू", "Aloo (Potato)", 100, "g", 77, 2.0, 5, 10, False, "sabzi"),
    _make_ing("peas", ["मटर", "matar", "peas"], "Green Peas", "हरी मटर", "Hari Matar", 40, "g", 81, 5.4, 14, 15, False, "sabzi"),
    _make_ing("palak", ["पालक", "palak", "spinach"], "Spinach (Palak)", "पालक", "Palak (Spinach)", 150, "g", 23, 2.9, 10, 20, False, "sabzi"),
    _make_ing("bhindi", ["भिंडी", "भिन्डी", "bhindi", "okra", "ladyfinger"], "Okra (Bhindi)", "भिंडी", "Bhindi", 150, "g", 33, 1.9, 10, 20, False, "sabzi"),
    _make_ing("gobhi", ["गोभी", "फूलगोभी", "पत्तागोभी", "gobhi", "gobi", "cauliflower", "cabbage"], "Cauliflower / Cabbage", "गोभी", "Gobhi", 150, "g", 25, 1.9, 8, 20, False, "sabzi"),
    _make_ing("capsicum", ["शिमला मिर्च", "शिमला", "shimla mirch", "shimla", "capsicum", "bell pepper"], "Capsicum (Shimla Mirch)", "शिमला मिर्च", "Shimla Mirch", 80, "g", 20, 0.9, 12, 15, False, "sabzi"),
    _make_ing("lauki", ["लौकी", "घिया", "कद्दू", "lauki", "ghiya", "bottle gourd", "kaddu"], "Bottle Gourd (Lauki)", "लौकी / घिया", "Lauki (Ghiya)", 180, "g", 15, 0.6, 6, 15, False, "sabzi"),
    _make_ing("baingan", ["बैंगन", "बैगन", "baingan", "baigan", "brinjal", "eggplant"], "Brinjal (Baingan)", "बैंगन", "Baingan", 150, "g", 25, 1.0, 8, 15, False, "sabzi"),
    _make_ing("methi", ["मेथी", "methi", "fenugreek"], "Fenugreek (Methi)", "मेथी", "Methi", 50, "g", 49, 4.4, 12, 15, False, "sabzi"),
    _make_ing("beans", ["बीन्स", "फली", "beans", "french beans"], "Green Beans", "हरी बीन्स", "Beans", 80, "g", 31, 1.8, 12, 15, False, "sabzi"),
    _make_ing("corn", ["भुट्टा", "कॉर्न", "मक्का", "corn", "sweet corn", "makka"], "Sweet Corn", "स्वीट कॉर्न", "Sweet Corn", 60, "g", 86, 3.2, 18, 20, False, "quick"),
    _make_ing("mushroom", ["मशरूम", "mushroom", "mushrooms"], "Mushrooms", "मशरूम", "Mushroom", 100, "g", 22, 3.1, 35, 45, False, "quick"),
    _make_ing("ginger", ["अदरक", "adrak", "ginger"], "Ginger", "अदरक", "Adrak (Ginger)", 10, "g", 80, 1.8, 25, 10, False, "sabzi"),
    _make_ing("garlic", ["लहसुन", "lahsun", "lehsun", "garlic"], "Garlic", "लहसुन", "Lahsun (Garlic)", 10, "g", 149, 6.4, 35, 10, False, "sabzi"),
    _make_ing("chilli", ["हरी मिर्च", "लाल मिर्च", "मिर्च", "मिर्ची", "mirch", "mirchi", "chilli", "chili"], "Green/Red Chilli", "हरी / लाल मिर्च", "Hari / Lal Mirch", 5, "g", 40, 2.0, 20, 5, True, "sabzi"),
    _make_ing("coriander", ["हरा धनिया", "धनिया पत्ता", "धनिया", "dhaniya", "dhania", "coriander"], "Coriander (Dhaniya)", "धनिया", "Dhaniya", 15, "g", 23, 2.1, 25, 10, False, "sabzi"),
    _make_ing("curry_leaves", ["कड़ी पत्ता", "कढ़ी पत्ता", "मीठा नीम", "kari patta", "kadi patta", "curry leaves"], "Curry Leaves", "कड़ी पत्ता", "Kari Patta", 5, "g", 108, 6.0, 40, 5, False, "sabzi"),
    _make_ing("mint", ["पुदीना", "pudina", "mint"], "Fresh Mint (Pudina)", "पुदीना", "Pudina (Mint)", 15, "g", 44, 3.3, 25, 10, False, "sabzi"),
    _make_ing("lemon", ["नींबू", "nimbu", "neembu", "lemon"], "Lemon", "नींबू", "Nimbu (Lemon)", 15, "g", 29, 1.1, 20, 5, False, "sabzi"),

    # --- Oils, Spices, Beverages & Basics ---
    _make_ing("oil", ["तेल", "रिफाइंड", "सरसों का तेल", "oil", "tel", "refined", "mustard oil"], "Cooking Oil", "कुकिंग तेल", "Cooking Oil", 10, "ml", 884, 0.0, 18, 10, True, "kirana"),
    _make_ing("salt", ["नमक", "सेंधा नमक", "काला नमक", "namak", "salt"], "Salt", "नमक", "Namak (Salt)", 5, "g", 0, 0.0, 3, 5, True, "kirana"),
    _make_ing("haldi", ["हल्दी", "haldi", "turmeric"], "Turmeric (Haldi)", "हल्दी पाउडर", "Haldi (Turmeric)", 2.5, "g", 312, 9.0, 35, 5, True, "kirana"),
    _make_ing("jeera", ["जीरा", "jeera", "jira", "cumin"], "Cumin Seeds (Jeera)", "जीरा", "Jeera (Cumin)", 2.5, "g", 375, 18.0, 55, 5, True, "kirana"),
    _make_ing("mustard", ["राई", "सरसों", "rai", "mustard seeds", "mustard"], "Mustard Seeds (Rai)", "राई", "Rai (Mustard)", 2.5, "g", 508, 26.0, 20, 5, True, "kirana"),
    _make_ing("hing", ["हींग", "हिंग", "hing", "heeng", "asafoetida"], "Asafoetida (Hing)", "हींग", "Hing", 1, "g", 297, 4.0, 150, 5, True, "kirana"),
    _make_ing("ajwain", ["अजवाइन", "अजवायन", "ajwain", "carom"], "Carom Seeds (Ajwain)", "अजवाइन", "Ajwain", 2.5, "g", 305, 16.0, 45, 5, True, "kirana"),
    _make_ing("saunf", ["सौंफ", "saunf", "fennel"], "Fennel Seeds (Saunf)", "सौंफ", "Saunf", 5, "g", 345, 15.8, 45, 5, True, "kirana"),
    _make_ing("garam_masala", ["गरम मसाला", "पाव भाजी मसाला", "चाट मसाला", "मसाला", "garam masala", "chaat masala", "masala"], "Garam Masala / Spices", "गरम मसाला", "Garam Masala", 5, "g", 379, 15.0, 80, 5, True, "kirana"),
    _make_ing("amchur", ["अमचूर", "खटाई", "amchur", "amchoor", "dry mango"], "Dry Mango Powder (Amchur)", "अमचूर पाउडर", "Amchur Powder", 2.5, "g", 320, 3.0, 60, 5, True, "kirana"),
    _make_ing("kasuri_methi", ["कसूरी मेथी", "kasuri methi", "kasoori methi"], "Kasuri Methi", "कसूरी मेथी", "Kasuri Methi", 5, "g", 323, 23.0, 90, 10, True, "kirana"),
    _make_ing("elaichi", ["इलायची", "elaichi", "ilaychi", "cardamom"], "Cardamom (Elaichi)", "इलायची", "Elaichi", 2, "g", 311, 10.8, 250, 10, True, "kirana"),
    _make_ing("kesar", ["केसर", "kesar", "saffron"], "Saffron (Kesar)", "केसर", "Kesar (Saffron)", 1, "g", 310, 11.0, 300, 25, False, "kirana"),
    _make_ing("tea", ["चाय पत्ती", "चायपत्ती", "चाय", "chai patti", "tea leaves", "tea"], "Tea Leaves (Chai Patti)", "चाय पत्ती", "Chai Patti", 10, "g", 10, 0.0, 55, 10, True, "kirana"),
    _make_ing("sev", ["रतलामी सेव", "आलू भुजिया", "भुजिया", "नमकीन", "ratlami sev", "bhujia", "namkeen"], "Sev / Namkeen", "सेव / नमकीन", "Ratlami Sev / Namkeen", 25, "g", 520, 12.0, 30, 15, False, "quick"),
    _make_ing("water", ["पानी", "paani", "pani", "water"], "Water", "पानी", "Paani (Water)", 250, "ml", 0, 0.0, 0, 0, True, "kitchen", skip_grocery=True),
]


# ==========================================
# 2. SMART UNIVERSAL DISH DETECTION (22+ INDIAN DISHES)
# ==========================================
COMBO_DISH_RULES = [
    ("Gajar Halwa", ["gajar", "gaajar", "गाजर", "carrot"], ["doodh", "दूध", "milk", "cheeni", "चीनी", "sugar", "khoya", "खोया", "mawa", "halwa", "हलवा", "ghee", "घी"]),
    ("Palak Paneer", ["palak", "पालक", "spinach"], ["paneer", "पनीर"]),
    ("Matar Paneer", ["matar", "मटर", "peas"], ["paneer", "पनीर"]),
    ("Aloo Gobhi", ["aloo", "आलू", "potato"], ["gobhi", "गोभी", "cauliflower"]),
    ("Aloo Matar", ["aloo", "आलू", "potato"], ["matar", "मटर", "peas"]),
    ("Rice Kheer", ["chawal", "चावल", "rice"], ["doodh", "दूध", "milk", "cheeni", "चीनी", "kheer", "खीर"]),
    ("Sevaiyan Kheer", ["sevai", "sevaiyan", "सेवई", "सेवइयां", "vermicelli"], ["doodh", "दूध", "milk", "cheeni", "चीनी"]),
    ("Suji Halwa", ["suji", "sooji", "rava", "सूजी", "रवा"], ["cheeni", "चीनी", "sugar", "halwa", "हलवा", "gud", "गुड़"]),
    ("Suji Upma", ["suji", "sooji", "rava", "सूजी", "रवा"], ["rai", "राई", "kari patta", "कड़ी पत्ता", "pyaz", "प्याज़", "namak", "नमक", "upma", "उपमा"]),
    ("Sabudana Khichdi", ["sabudana", "साबूदाना", "sago"], ["moongfali", "mungfali", "मूंगफली", "aloo", "आलू", "jeera", "जीरा", "khichdi", "खिचड़ी"]),
    ("Dal Khichdi", ["dal", "दाल"], ["chawal", "चावल", "rice", "khichdi", "खिचड़ी"]),
    ("Besan Chilla", ["besan", "बेसन"], ["pyaz", "प्याज़", "tamatar", "टमाटर", "chilla", "चीला", "cheela"]),
    ("Kadhi Pakoda", ["besan", "बेसन"], ["dahi", "दही", "curd", "kadhi", "कढ़ी"]),
    ("Aloo Paratha", ["atta", "आटा", "paratha", "पराठा"], ["aloo", "आलू", "potato"]),
]

SINGLE_DISH_SIGNATURES = [
    ("Gajar Halwa", ["gajar halwa", "गाजर का हलवा", "गाजर हलवा", "halwa", "हलवा"]),
    ("Indori Poha", ["poha", "पोहा", "chivda", "चिवड़ा"]),
    ("Suji Upma", ["upma", "उपमा", "suji", "सूजी", "rava", "रवा"]),
    ("Kadhai Paneer", ["paneer", "पनीर"]),
    ("Chole Masala", ["chole", "chhole", "छोले", "काबुली चना"]),
    ("Rajma Chawal", ["rajma", "राजमा"]),
    ("Bhindi Masala", ["bhindi", "भिंडी", "okra"]),
    ("Lauki ki Sabzi", ["lauki", "लौकी", "ghiya", "घिया"]),
    ("Baingan Bharta", ["baingan", "बैंगन", "brinjal"]),
    ("Pav Bhaji", ["pav bhaji", "पाव भाजी"]),
    ("Veg Pulao / Biryani", ["biryani", "बिरयानी", "pulao", "पुलाव"]),
    ("Dal Tadka", ["dal", "daal", "दाल", "toor", "moong", "तुअर", "मूंग"]),
    ("Masala Maggi / Noodles", ["maggi", "मैगी", "noodles", "नूडल्स"]),
    ("Egg Bhurji / Omelette", ["omelette", "bhurji", "अंडा", "अंडे", "egg"]),
    ("Masala Chai", ["chai", "चाय", "tea"]),
]


def _has_word(text, kw):
    """Exact word boundary ke saath keyword check (taaki 'ड्राई' me 'राई' na mile)."""
    return re.search(rf"{_WB_L}{re.escape(kw)}{_WB_R}", text) is not None


def detect_dish_from_text(transcript_text, fallback_dish="Home Recipe"):
    """Kisi bhi Indian recipe ke text se accurately dish pehchanega."""
    text = (transcript_text or "").lower()
    if not text.strip():
        return fallback_dish

    # Step 1: Multi-ingredient combo rules (high accuracy)
    for dish_name, group_a, group_b in COMBO_DISH_RULES:
        if any(_has_word(text, a) for a in group_a) and any(_has_word(text, b) for b in group_b):
            return dish_name

    # Step 2: Single signature scoring
    best_dish = None
    best_score = 0
    for dish_name, keywords in SINGLE_DISH_SIGNATURES:
        score = sum(1 for kw in keywords if _has_word(text, kw))
        if score > best_score:
            best_score = score
            best_dish = dish_name

    return best_dish if best_dish else fallback_dish


# ==========================================
# 3. ANDAAZ -> EXACT GRAMS CONVERTER (HINDI + HINGLISH + ENGLISH SAFE)
# ==========================================
DEVANAGARI_DIGITS = str.maketrans("०१२३४५६७८९", "0123456789")

WORD_TO_NUM = {
    "aadha": 0.5, "aadhi": 0.5, "half": 0.5, "आधा": 0.5, "आधी": 0.5,
    "ek": 1.0, "one": 1.0, "a": 1.0, "एक": 1.0,
    "dedh": 1.5, "डेढ़": 1.5,
    "do": 2.0, "two": 2.0, "दो": 2.0,
    "teen": 3.0, "three": 3.0, "तीन": 3.0,
    "char": 4.0, "chaar": 4.0, "four": 4.0, "चार": 4.0,
    "paanch": 5.0, "panch": 5.0, "five": 5.0, "पांच": 5.0, "पाँच": 5.0,
    "chhe": 6.0, "six": 6.0, "छह": 6.0,
}

_QTY_ALT = (
    r"\d+(?:\.\d+)?|aadha|aadhi|half|ek|one|dedh|do|two|teen|three|"
    r"char|chaar|four|paanch|panch|five|chhe|six|"
    r"आधा|आधी|एक|डेढ़|दो|तीन|चार|पांच|पाँच|छह"
)


def _fmt_num(val):
    val = round(float(val), 1)
    return str(int(val)) if val.is_integer() else str(val)


def _parse_qty_token(token):
    if not token:
        return 1.0
    tok = token.translate(DEVANAGARI_DIGITS).strip().lower()
    if tok in WORD_TO_NUM:
        return WORD_TO_NUM[tok]
    try:
        return float(tok)
    except ValueError:
        return 1.0


def convert_andaaz_in_instructions(text, servings=1, language="Hinglish"):
    """
    Instructions ke andar har 'thoda sa', 'thode', 'ek katori', 'ek mutthi',
    'ek chammach', 'chutki bhar', 'swad anusar' ko exact gram/ml me convert karega.
    """
    if not text or not text.strip():
        return ""

    out = text.translate(DEVANAGARI_DIGITS)

    unit_rules = [
        (
            rf"{_WB_L}(?:thoda\s*sa|thodi\s*si|thode\s*se|thoda|thodi|thode|a\s+little|little\s+bit|थोड़ा\s*सा|थोड़ी\s*सी|थोड़े\s*से|थोड़ा|थोड़ी|थोड़े){_WB_R}",
            2.5,
            {"English": "{v} g (1/2 tsp)", "Hindi": "{v} ग्राम (1/2 चम्मच)", "Hinglish": "{v} g (1/2 tsp)"},
            False,
        ),
        (
            rf"{_WB_L}(?:chutki\s*bhar|ek\s+chutki|a\s+pinch\s+of|pinch\s+of|chutki|चुटकी\s*भर|एक\s+चुटकी|चुटकी){_WB_R}",
            1.0,
            {"English": "{v} g (1 pinch)", "Hindi": "{v} ग्राम (1 चुटकी)", "Hinglish": "{v} g (1 chutki)"},
            False,
        ),
        (
            rf"{_WB_L}(?:swad\s*anusar|swadanusar|to\s+taste|स्वादानुसार|स्वाद\s*अनुसार){_WB_R}",
            5.0,
            {"English": "{v} g (1 tsp, to taste)", "Hindi": "{v} ग्राम (1 चम्मच, स्वादानुसार)", "Hinglish": "{v} g (1 tsp, swad anusar)"},
            False,
        ),
        (
            rf"{_WB_L}(?:({_QTY_ALT})\s+)?(?:katori|bowl|bowls|कटोरी){_WB_R}",
            80.0,
            {"English": "{v} g", "Hindi": "{v} ग्राम", "Hinglish": "{v} g"},
            True,
        ),
        (
            rf"{_WB_L}(?:({_QTY_ALT})\s+)?(?:mutthi|handful|मुट्ठी){_WB_R}",
            15.0,
            {"English": "{v} g", "Hindi": "{v} ग्राम", "Hinglish": "{v} g"},
            True,
        ),
        (
            rf"{_WB_L}(?:({_QTY_ALT})\s+)?(?:chammach|chamach|spoon|spoons|tsp|tbsp|चम्मच){_WB_R}",
            5.0,
            {"English": "{v} g", "Hindi": "{v} ग्राम", "Hinglish": "{v} g"},
            True,
        ),
        (
            rf"{_WB_L}(?:({_QTY_ALT})\s+)?(?:cup|cups|कप){_WB_R}",
            120.0,
            {"English": "{v} g", "Hindi": "{v} ग्राम", "Hinglish": "{v} g"},
            True,
        ),
        (
            rf"{_WB_L}(?:({_QTY_ALT})\s+)?(?:glass|गिलास){_WB_R}",
            250.0,
            {"English": "{v} ml", "Hindi": "{v} मिली", "Hinglish": "{v} ml"},
            True,
        ),
    ]

    for pattern, base_val, tpl_map, has_qty_group in unit_rules:
        tpl = tpl_map.get(language, tpl_map["Hinglish"])

        def _repl(match, _base=base_val, _tpl=tpl, _has_q=has_qty_group):
            qty = _parse_qty_token(match.group(1)) if _has_q else 1.0
            scaled_val = _fmt_num(_base * qty * servings)
            return _tpl.format(v=scaled_val)

        out = re.sub(pattern, _repl, out, flags=re.IGNORECASE)

    return out


# ==========================================
# 4. UNKNOWN-INGREDIENT AUTO CATCHER (ANY DISH SUPPORT!)
# ==========================================
NON_INGREDIENT_WORDS = {
    "aur", "or", "and", "ya", "daal", "daalo", "dalo", "dal", "dale", "daalein",
    "pakao", "pakayein", "bhuno", "milao", "karo", "kar", "ke", "ki", "ka", "ko",
    "me", "mein", "par", "pe", "se", "tak", "lo", "lein", "le", "add", "cook",
    "mix", "roast", "fry", "boil", "put", "with", "in", "on", "to", "for", "of",
    "the", "a", "an", "into", "then", "phir", "fir", "baad", "usme", "isme",
    "garam", "dheemi", "aanch", "minute", "min", "mins", "kadhai", "cooker",
    "bhar", "sa", "si", "bhi", "hi", "hai", "hain", "hoga", "dena", "rakh",
    "और", "या", "डालो", "डालें", "पकाओ", "पकाएं", "भूनो", "मिलाओ", "करो",
    "के", "की", "का", "को", "में", "पर", "से", "तक", "लो", "लें", "फिर",
    "बाद", "उसमें", "गरम", "धीमी", "आंच", "मिनट", "कड़ाही", "भर", "सा", "सी",
    "मिक्स", "अच्छे", "हो", "जाए", "लिए", "लेंगे", "देंगे", "देना",
}

UNKNOWN_UNIT_GRAMS = {
    "katori": (80.0, "g"), "bowl": (80.0, "g"), "कटोरी": (80.0, "g"),
    "cup": (120.0, "g"), "cups": (120.0, "g"), "कप": (120.0, "g"),
    "mutthi": (15.0, "g"), "handful": (15.0, "g"), "मुट्ठी": (15.0, "g"),
    "chammach": (5.0, "g"), "chamach": (5.0, "g"), "spoon": (5.0, "g"),
    "spoons": (5.0, "g"), "tsp": (5.0, "g"), "tbsp": (10.0, "g"), "चम्मच": (5.0, "g"),
    "glass": (250.0, "ml"), "गिलास": (250.0, "ml"),
    "packet": (100.0, "g"), "pack": (100.0, "g"), "पैकेट": (100.0, "g"),
    "chutki": (1.0, "g"), "pinch": (1.0, "g"), "चुटकी": (1.0, "g"),
}


def _catch_unknown_ingredients(text, already_matched_keywords, servings=1):
    """
    Agar user koi aisa ingredient bole jo 60+ DB me nahi hai (jaise '1 katori makhana'
    ya '2 chammach til'), to use automatically Grams + Grocery me catch karega.
    """
    if not text or not text.strip():
        return [], []

    clean_txt = text.translate(DEVANAGARI_DIGITS)
    unit_alts = "|".join(re.escape(u) for u in UNKNOWN_UNIT_GRAMS.keys())
    pattern = (
        rf"{_WB_L}(?:({_QTY_ALT})\s+)?({unit_alts})(?:\s+of|\s+भर|\s+bhar)?\s+"
        rf"([A-Za-z\u0900-\u097F]{{3,22}})"
    )

    extra_conversions = []
    extra_grocery = []
    seen_unknown = set()

    for m in re.finditer(pattern, clean_txt, flags=re.IGNORECASE):
        qty = _parse_qty_token(m.group(1))
        unit_word = m.group(2).lower()
        cand_raw = m.group(3).strip()
        cand_low = cand_raw.lower()

        if cand_low in NON_INGREDIENT_WORDS or cand_low in seen_unknown:
            continue
        if any(cand_low == kw for kw in already_matched_keywords):
            continue
        if match_ingredient_info(cand_raw) is not None:
            continue

        seen_unknown.add(cand_low)
        base_g, unit_str = UNKNOWN_UNIT_GRAMS.get(unit_word, (50.0, "g"))
        scaled_g = round(base_g * qty * servings, 1)
        grams_str = f"{_fmt_num(scaled_g)} {unit_str}"

        est_cals = int(round((scaled_g / 100.0) * 180))
        est_price = int(max(15, round((scaled_g / 100.0) * 18)))

        display_name = cand_raw.title() if cand_raw.isascii() else cand_raw
        andaaz_label = f"{_fmt_num(qty)} {unit_word} {display_name}"

        extra_conversions.append({
            "andaaz": andaaz_label,
            "grams": grams_str,
            "calories": est_cals,
        })
        extra_grocery.append({
            "Item": display_name,
            "Quantity": grams_str,
            "Price": est_price,
            "Store": "Blinkit / Kirana",
            "pantry_basic": False,
        })

    return extra_conversions, extra_grocery


# ==========================================
# 5. 3-LANGUAGE SCRIPT + VOICE + STEPS GENERATOR
# ==========================================
DEVANAGARI_WORD_HINTS = {
    "गाजर": "gajar", "हलवा": "halwa", "दूध": "doodh", "घी": "ghee", "चीनी": "cheeni",
    "शक्कर": "shakkar", "खोया": "khoya", "मावा": "mawa", "इलायची": "elaichi",
    "मलाई": "malai", "केसर": "kesar", "काजू": "kaju", "बादाम": "badam", "किशमिश": "kishmish",
    "सूजी": "suji", "पोहा": "poha", "तेल": "tel", "प्याज़": "pyaz", "प्याज": "pyaz",
    "टमाटर": "tamatar", "आलू": "aloo", "मटर": "matar", "मूंगफली": "moongfali",
    "पनीर": "paneer", "पालक": "palak", "भिंडी": "bhindi", "गोभी": "gobhi", "लौकी": "lauki",
    "छोले": "chole", "साबूदाना": "sabudana", "बेसन": "besan", "दही": "dahi",
    "राजमा": "rajma", "चावल": "chawal", "दाल": "dal", "आटा": "atta", "नमक": "namak",
    "हल्दी": "haldi", "जीरा": "jeera", "राई": "rai", "हींग": "hing", "मिर्च": "mirch",
    "धनिया": "dhaniya", "अदरक": "adrak", "लहसुन": "lahsun", "नींबू": "nimbu",
    "पानी": "paani", "कड़ाही": "kadhai", "कढ़ाई": "kadhai", "कुकर": "cooker",
    "प्रेशर": "pressure", "ढक्कन": "dhakkan", "सिटी": "seeti", "सीटी": "seeti",
    "किलो": "kilo", "चम्मच": "chammach", "कटोरी": "katori", "गिलास": "glass",
    "मुट्ठी": "mutthi", "चुटकी": "chutki", "ग्राम": "gram", "मिली": "ml",
    "थोड़ा": "thoda", "थोड़ी": "thodi", "थोड़े": "thode", "डालो": "daalo",
    "डालें": "daalein", "डालकर": "daal kar", "पकाओ": "pakao", "पकाएं": "pakayein",
    "भूनो": "bhuno", "मिलाओ": "milao", "गरम": "garam", "धीमी": "dheemi",
    "आंच": "aanch", "पर": "par", "में": "me", "और": "aur", "लो": "lo",
    "तैयार": "taiyaar", "स्वादानुसार": "swad anusar", "कद्दूकस": "kaddukas",
}

DEV_CHAR_MAP = {
    "अ": "a", "आ": "aa", "इ": "i", "ई": "ee", "उ": "u", "ऊ": "oo", "ए": "e", "ऐ": "ai", "ओ": "o", "औ": "au",
    "क": "k", "ख": "kh", "ग": "g", "घ": "gh", "च": "ch", "छ": "chh", "ज": "j", "झ": "jh",
    "ट": "t", "ठ": "th", "ड": "d", "ढ": "dh", "ण": "n", "त": "t", "थ": "th", "द": "d", "ध": "dh", "न": "n",
    "प": "p", "फ": "ph", "ब": "b", "भ": "bh", "म": "m", "य": "y", "र": "r", "ल": "l", "व": "v",
    "श": "sh", "ष": "sh", "स": "s", "ह": "h", "ड़": "r", "ढ़": "rh", "़": "",
    "ा": "a", "ि": "i", "ी": "ee", "ु": "u", "ू": "oo", "े": "e", "ै": "ai", "ो": "o", "ौ": "au",
    "ं": "n", "ँ": "n", "्": "", "।": ".",
}


def _devanagari_to_hinglish(text):
    if not text or not re.search(r"[\u0900-\u097F]", text):
        return text
    out = text
    for hi_word, rom_word in DEVANAGARI_WORD_HINTS.items():
        out = out.replace(hi_word, rom_word)
    return "".join(DEV_CHAR_MAP.get(ch, ch) for ch in out)


def _split_for_translation(text, max_len=450):
    """Lambe recipe text ko safe 450-char chunks me todta hai taaki API fail na ho."""
    sentences = re.split(r"(?<=[.।\n!?])\s+", text.strip())
    chunks, current = [], ""
    for sent in sentences:
        if not sent:
            continue
        if len(current) + len(sent) + 1 <= max_len:
            current = f"{current} {sent}".strip()
        else:
            if current:
                chunks.append(current)
            # Agar ek hi sentence bahut lamba ho (jaise speech bina full-stop ke)
            if len(sent) > max_len:
                words = sent.split()
                temp = ""
                for w in words:
                    if len(temp) + len(w) + 1 <= max_len:
                        temp = f"{temp} {w}".strip()
                    else:
                        if temp:
                            chunks.append(temp)
                        temp = w
                current = temp
            else:
                current = sent
    if current:
        chunks.append(current)
    return chunks or [text[:max_len]]


def _translate_via_gtx(chunk, target_lang):
    """Layer 1: Direct Google gtx endpoint (built-in urllib, zyada stable)."""
    params = urllib.parse.urlencode({
        "client": "gtx",
        "sl": "auto",
        "tl": target_lang,
        "dt": "t",
        "q": chunk,
    })
    url = f"https://translate.googleapis.com/translate_a/single?{params}"
    req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"})
    with urllib.request.urlopen(req, timeout=6) as resp:
        data = json.loads(resp.read().decode("utf-8"))
    translated = "".join(seg[0] for seg in data[0] if seg and seg[0])
    return translated.strip()


def _translate_via_mymemory(chunk, target_lang):
    """Layer 2: Free MyMemoryTranslator backup (agar Google rate-limit ho)."""
    from deep_translator import MyMemoryTranslator

    has_dev = bool(re.search(r"[\u0900-\u097F]", chunk))
    if target_lang == "en":
        src, dst = ("hi-IN", "en-GB") if has_dev else ("hi-IN", "en-GB")
    else:
        src, dst = ("en-GB", "hi-IN")
    return MyMemoryTranslator(source=src, target=dst).translate(chunk)


def _offline_english_fallback(text):
    """Layer 3: Offline fallback — agar dono API blocked hon to bhi readable English de."""
    hi_to_en = {
        "गाजर": "carrots", "हलवा": "halwa", "दूध": "milk", "मलाई": "cream",
        "घी": "ghee", "चीनी": "sugar", "शक्कर": "sugar", "खोया": "khoya",
        "मावा": "mawa", "केसर": "saffron", "इलायची": "cardamom", "काजू": "cashews",
        "बादाम": "almonds", "किशमिश": "raisins", "सूजी": "semolina", "पोहा": "poha",
        "तेल": "oil", "नमक": "salt", "हल्दी": "turmeric", "जीरा": "cumin",
        "राई": "mustard seeds", "प्याज": "onion", "प्याज़": "onion", "टमाटर": "tomato",
        "आलू": "potato", "मटर": "peas", "पनीर": "paneer", "पानी": "water",
        "प्रेशर कुकर": "pressure cooker", "कुकर": "cooker", "कड़ाही": "kadhai",
        "ढक्कन": "lid", "सिटी": "whistle", "सीटी": "whistle", "किलो": "kg",
        "ग्राम": "g", "मिली": "ml", "चम्मच": "tsp", "कटोरी": "bowl",
        "काट लेना है": "chop into pieces", "डाल दीजिए": "add", "डालेंगे": "add",
        "डालकर": "add and", "डालें": "add", "डालो": "add", "पकाएं": "cook",
        "पकाओ": "cook", "भूनो": "roast", "मिलाएं": "mix", "मिलाओ": "mix",
        "मिक्स कर लीजिए": "mix well", "धीमी आंच पर": "on low flame",
        "लो फ्लेम पर": "on low flame", "पिघलने पर": "once melted",
        "सॉफ्ट हो चुके हैं": "have become soft", "और": "and", "में": "in",
        "पर": "on", "अब": "Now", "फिर": "then",
    }
    out = text
    for hi_k in sorted(hi_to_en.keys(), key=len, reverse=True):
        out = out.replace(hi_k, hi_to_en[hi_k])
    return _devanagari_to_hinglish(out)


def _safe_translate(text, target_lang):
    """3-Layer cached translator: gtx API -> MyMemory -> Offline Kitchen Fallback."""
    if not text or not text.strip():
        return ""

    # Smart skip: text pehle se Devanagari Hindi me hai to Hindi->Hindi API call mat karo
    has_devanagari = bool(re.search(r"[\u0900-\u097F]", text))
    if target_lang == "hi" and has_devanagari:
        return text.strip()

    cache_key = (target_lang, text)
    if cache_key in _TRANSLATE_CACHE:
        return _TRANSLATE_CACHE[cache_key]

    chunks = _split_for_translation(text, max_len=450)
    translated_parts = []

    for chunk in chunks:
        part_out = None
        # Layer 1: Direct gtx endpoint
        try:
            res = _translate_via_gtx(chunk, target_lang)
            if res:
                part_out = res
        except Exception:
            pass

        # Layer 2: MyMemory fallback
        if not part_out:
            try:
                res = _translate_via_mymemory(chunk, target_lang)
                if res and "MYMEMORY WARNING" not in res.upper():
                    part_out = res.strip()
            except Exception:
                pass

        # Layer 3: Offline readable fallback (taaki English mode me pure Hindi na atke)
        if not part_out:
            part_out = _offline_english_fallback(chunk) if target_lang == "en" else chunk

        translated_parts.append(part_out)

    result = " ".join(translated_parts).strip()
    _TRANSLATE_CACHE[cache_key] = result
    return result

def _clean_for_voice(text, language="Hinglish"):
    """Written text ko natural bolne layak banao ('g' -> 'gram', symbols remove)."""
    v = re.sub(r"[*`#🍲⚖️🔥💪⏱️•→\-]+", " ", str(text or ""))
    if language == "Hindi":
        v = re.sub(r"\b(\d+(?:\.\d+)?)\s*g\b", r"\1 ग्राम", v)
        v = re.sub(r"\b(\d+(?:\.\d+)?)\s*ml\b", r"\1 मिलीलीटर", v)
        v = v.replace("tsp", "छोटा चम्मच").replace("kcal", "कैलोरी")
    elif language == "English":
        v = re.sub(r"\b(\d+(?:\.\d+)?)\s*g\b", r"\1 grams", v)
        v = re.sub(r"\b(\d+(?:\.\d+)?)\s*ml\b", r"\1 milliliters", v)
        v = v.replace("tsp", "teaspoon").replace("kcal", "calories")
    else:
        v = re.sub(r"\b(\d+(?:\.\d+)?)\s*g\b", r"\1 gram", v)
        v = re.sub(r"\b(\d+(?:\.\d+)?)\s*ml\b", r"\1 ml", v)
        v = v.replace("tsp", "chhota chammach").replace("kcal", "calories")
    return re.sub(r"\s+", " ", v).strip()


def _split_into_steps(text):
    """Recipe text ko clean numbered steps me todega (Chatbot & PDF ke liye)."""
    if not text or not text.strip():
        return []
    parts = [p.strip() for p in re.split(r"[.।\n!?]+", text) if len(p.strip()) > 3]
    return parts if parts else [text.strip()]


def generate_3lang_recipe_scripts(raw_text, dish_name, conversions, servings=1):
    """Teeno languages me exact-gram written script, voice script, aur numbered steps banayega."""
    base_hi = convert_andaaz_in_instructions(raw_text, servings=servings, language="Hindi")
    base_en = convert_andaaz_in_instructions(raw_text, servings=servings, language="English")
    base_hing = convert_andaaz_in_instructions(raw_text, servings=servings, language="Hinglish")

    hi_inst = _safe_translate(base_hi, "hi")
    en_inst = _safe_translate(base_en, "en")
    hing_inst = _devanagari_to_hinglish(base_hing) if re.search(r"[\u0900-\u097F]", base_hing) else base_hing

    ing_lines = {"Hindi": [], "English": [], "Hinglish": []}
    for row in conversions:
        ing_obj = match_ingredient_info(row["andaaz"])
        g_txt = row["grams"]
        if ing_obj:
            ing_lines["English"].append(f"{ing_obj['names']['English']} {g_txt}")
            ing_lines["Hindi"].append(f"{ing_obj['names']['Hindi']} {g_txt.replace('g', 'ग्राम').replace('ml', 'मिली')}")
            ing_lines["Hinglish"].append(f"{ing_obj['names']['Hinglish']} {g_txt}")
        else:
            ing_lines["English"].append(f"{row['andaaz']} ({g_txt})")
            ing_lines["Hindi"].append(f"{row['andaaz']} ({g_txt})")
            ing_lines["Hinglish"].append(f"{row['andaaz']} ({g_txt})")

    written_scripts = {"English": en_inst, "Hindi": hi_inst, "Hinglish": hing_inst}
    steps_3lang = {
        "English": _split_into_steps(en_inst),
        "Hindi": _split_into_steps(hi_inst),
        "Hinglish": _split_into_steps(hing_inst),
    }

    voice_scripts = {
        "English": _clean_for_voice(
            f"{dish_name} recipe for {servings} servings. Ingredients: {', '.join(ing_lines['English'])}. Steps: {en_inst}",
            language="English",
        ),
        "Hindi": _clean_for_voice(
            f"{dish_name} की रेसिपी, {servings} लोगों के लिए। सटीक सामग्री: {', '.join(ing_lines['Hindi'])}। बनाने की विधि: {hi_inst}",
            language="Hindi",
        ),
        "Hinglish": _clean_for_voice(
            f"{dish_name} ki recipe, {servings} logon ke liye. Exact samagri: {', '.join(ing_lines['Hinglish'])}. Banane ka tarika: {hing_inst}",
            language="Hinglish",
        ),
    }

    return written_scripts, voice_scripts, steps_3lang


# ==========================================
# 6. MAIN UNIVERSAL ENGINE (HAR DISH KE LIYE)
# ==========================================
def match_ingredient_info(text):
    """Exact word-boundary ke saath INGREDIENT_DB entry dhoondo."""
    lowered = (text or "").lower()
    for item in INGREDIENT_DB:
        if any(_has_word(lowered, kw) for kw in item["keywords"]):
            return item
    return None


def _extract_quantity_before(context_before, ing, language="Hinglish"):
    """
    Ingredient ke pehle likhi metric (1 किलो, 500 ग्राम, 1 लीटर) ya
    andaaz quantity (thoda sa, 2 katori, ek mutthi) ko exact grams me badlega.
    """
    ctx = context_before.translate(DEVANAGARI_DIGITS).lower()

    lbl = {
        "thoda": {"English": "a little (1/2 tsp)", "Hindi": "थोड़ा सा (1/2 चम्मच)", "Hinglish": "thoda sa (1/2 tsp)"},
        "chutki": {"English": "1 pinch", "Hindi": "1 चुटकी", "Hinglish": "1 chutki"},
        "swad": {"English": "to taste (1 tsp)", "Hindi": "स्वादानुसार (1 चम्मच)", "Hinglish": "swad anusar (1 tsp)"},
        "kg": {"English": "kg", "Hindi": "किलो", "Hinglish": "kg"},
        "gram": {"English": "g", "Hindi": "ग्राम", "Hinglish": "g"},
        "liter": {"English": "L", "Hindi": "लीटर", "Hinglish": "L"},
        "katori": {"English": "bowl", "Hindi": "कटोरी", "Hinglish": "katori"},
        "mutthi": {"English": "handful", "Hindi": "मुट्ठी", "Hinglish": "mutthi"},
        "chammach": {"English": "tsp", "Hindi": "चम्मच", "Hinglish": "chammach"},
        "cup": {"English": "cup", "Hindi": "कप", "Hinglish": "cup"},
        "glass": {"English": "glass", "Hindi": "गिलास", "Hinglish": "glass"},
    }
    lang = language if language in ("English", "Hindi", "Hinglish") else "Hinglish"

    mult = 1.0
    nums = re.findall(r"(\d+(?:\.\d+)?)", ctx)
    if nums:
        val = float(nums[-1])
        if 0.1 <= val <= 1000:
            mult = val
    else:
        for word, val in WORD_TO_NUM.items():
            if re.search(rf"{_WB_L}{re.escape(word)}{_WB_R}", ctx):
                mult = val
                break

    # Metric weights pehle check karo (1 किलो -> 1000 g, 500 ग्राम -> 500 g, 1 लीटर -> 1000 ml)
    if re.search(rf"{_WB_L}(?:किलो|किलोग्राम|kg|kilo|kilogram){_WB_R}", ctx):
        return round(1000.0 * mult, 1), f"{_fmt_num(mult)} {lbl['kg'][lang]}"
    if re.search(rf"{_WB_L}(?:पाव|paav){_WB_R}", ctx):
        return round(250.0 * mult, 1), f"{_fmt_num(mult)} pav"
    if re.search(rf"{_WB_L}(?:ग्राम|gm|gms|gram|grams){_WB_R}", ctx):
        return round(mult, 1), f"{_fmt_num(mult)} {lbl['gram'][lang]}"
    if re.search(rf"{_WB_L}(?:लीटर|लिटर|ltr|liter|litre){_WB_R}", ctx):
        return round(1000.0 * mult, 1), f"{_fmt_num(mult)} {lbl['liter'][lang]}"

    # Traditional andaaz units
    if re.search(rf"{_WB_L}(?:thoda|thodi|thode|little|थोड़ा|थोड़ी|थोड़े){_WB_R}", ctx):
        return 2.5, lbl["thoda"][lang]
    if re.search(rf"{_WB_L}(?:chutki|pinch|चुटकी){_WB_R}", ctx):
        return 1.0, lbl["chutki"][lang]
    if re.search(rf"{_WB_L}(?:swad|taste|स्वाद){_WB_R}", ctx):
        return 5.0, lbl["swad"][lang]

    if re.search(rf"{_WB_L}(?:katori|bowl|bowls|कटोरी){_WB_R}", ctx):
        return round(80.0 * mult, 1), f"{_fmt_num(mult)} {lbl['katori'][lang]}"
    if re.search(rf"{_WB_L}(?:mutthi|handful|मुट्ठी){_WB_R}", ctx):
        return round(15.0 * mult, 1), f"{_fmt_num(mult)} {lbl['mutthi'][lang]}"
    if re.search(rf"{_WB_L}(?:chammach|chamach|spoon|spoons|tsp|tbsp|चम्मच){_WB_R}", ctx):
        return round(5.0 * mult, 1), f"{_fmt_num(mult)} {lbl['chammach'][lang]}"
    if re.search(rf"{_WB_L}(?:cup|cups|कप){_WB_R}", ctx):
        return round(120.0 * mult, 1), f"{_fmt_num(mult)} {lbl['cup'][lang]}"
    if re.search(rf"{_WB_L}(?:glass|गिलास){_WB_R}", ctx):
        return round(250.0 * mult, 1), f"{_fmt_num(mult)} {lbl['glass'][lang]}"

    return round(ing["base_grams"] * mult, 1), None


def build_dynamic_recipe(transcript_text, dish="Home Recipe", language="Hinglish", servings=1, fallback_fn=None):
    """
    UNIVERSAL MASTER ENGINE:
    - 60+ DB ingredients + Unknown-Ingredient Auto-Catcher (kisi bhi dish ke liye)
    - 22+ smart dish combos detection
    - Multiple mentions check (e.g. 'गाजर' + '1 किलो गाजर' -> 1000 g pick karega)
    - Live servings scaling (grams, calories, protein, approx Rs prices)
    - 3-Language written scripts (inline exact grams), voice scripts, & numbered steps
    """
    text = (transcript_text or "").strip()
    lowered = text.lower()
    detected_dish = detect_dish_from_text(text, fallback_dish=dish)

    conversions = []
    grocery_items = []
    matched_keywords = set()
    total_calories = 0
    total_protein = 0.0

    if text:
        for ing in INGREDIENT_DB:
            # Ingredient ke saare occurrences check karo aur quantity wala mention prefer karo
            all_positions = []
            for kw in ing["keywords"]:
                for m_kw in re.finditer(rf"{_WB_L}{re.escape(kw)}{_WB_R}", lowered):
                    all_positions.append(m_kw.start())

            if not all_positions:
                continue

            all_positions.sort()
            matched_keywords.update(ing["keywords"])

            chosen_base_g = None
            chosen_phrase = None
            for pos in all_positions:
                before_ctx = text[max(0, pos - 34):pos]
                cand_g, cand_phrase = _extract_quantity_before(before_ctx, ing, language=language)
                if cand_phrase is not None:
                    chosen_base_g = cand_g
                    chosen_phrase = cand_phrase
                    break

            # Agar kisi bhi mention par explicit quantity na ho to default base_grams lo
            if chosen_base_g is None:
                chosen_base_g = float(ing["base_grams"])

            scaled_g = round(chosen_base_g * servings, 1)
            cals = round((scaled_g / 100.0) * ing["cal_per_100"])
            prot = (scaled_g / 100.0) * ing["protein_per_100"]

            ing_name = ing["names"].get(language, ing["names"]["Hinglish"])
            andaaz_label = f"{chosen_phrase} {ing_name}" if chosen_phrase else ing_name
            grams_str = f"{_fmt_num(scaled_g)} {ing['unit']}"

            conversions.append({
                "andaaz": andaaz_label,
                "grams": grams_str,
                "calories": int(cals),
            })

            if not ing.get("skip_grocery"):
                est_price = max(ing["min_price"], round((scaled_g / 100.0) * ing["price_per_100"]))
                grocery_items.append({
                    "Item": ing_name,
                    "Quantity": grams_str,
                    "Price": int(est_price),
                    "Store": ing["store"].get(language, ing["store"]["Hinglish"]),
                    "pantry_basic": ing.get("pantry_basic", False),
                })

            total_calories += cals
            total_protein += prot

        # Koi bilkul naya ingredient ho (jaise makhana, til) to auto-catch karo
        extra_conv, extra_groc = _catch_unknown_ingredients(text, matched_keywords, servings=servings)
        conversions.extend(extra_conv)
        grocery_items.extend(extra_groc)
        total_calories += sum(c["calories"] for c in extra_conv)

    if not conversions and fallback_fn is not None and not text:
        fb = fallback_fn(text, dish=detected_dish)
        conversions = fb.get("conversions", [])
        total_calories = fb.get("total_calories", 0)
        cook_time = fb.get("cook_time", "15 mins")
        protein_str = fb.get("protein", "0 g")
    else:
        cook_mins = min(45, max(10, 10 + len(conversions) * 3))
        if detected_dish in ("Gajar Halwa", "Rice Kheer", "Rajma Chawal", "Chole Masala"):
            cook_mins = 35
        cook_time = f"{cook_mins} mins"
        protein_str = f"{round(total_protein, 1)} g"

    scripts_3lang, voice_scripts_3lang, steps_3lang = generate_3lang_recipe_scripts(
        raw_text=text,
        dish_name=detected_dish,
        conversions=conversions,
        servings=servings,
    )

    return {
        "detected_dish": detected_dish,
        "total_calories": int(total_calories),
        "protein": protein_str,
        "cook_time": cook_time,
        "conversions": conversions,
        "grocery_items": grocery_items,
        "scripts_3lang": scripts_3lang,
        "voice_scripts_3lang": voice_scripts_3lang,
        "steps_3lang": steps_3lang,
        "is_dynamic": bool(conversions),
    }