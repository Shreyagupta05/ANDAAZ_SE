import datetime
import html
import json
import re
import urllib.parse
import streamlit as st
import streamlit.components.v1 as components


# ==========================================
# 1. 3-LANGUAGE EXPORT LABELS (HINGLISH, HINDI, ENGLISH)
# ==========================================
EXPORT_LABELS = {
    "English": {
        "section_title": "📦 Instant Decorated Recipe Book Export & Share",
        "no_master_warn": "⚠️ Currently showing demo recipe. Upload your video, use Live Mic, or type in Tab 1 to export your own family recipe!",
        "voice_title": "1) 🔊 Listen in Voice (hi-IN / en-IN)",
        "btn_hi_voice": "🇮🇳 Listen in Hindi (hi-IN)",
        "btn_en_voice": "🇬🇧 Listen in English (en-IN)",
        "btn_stop_voice": "⏹️ Stop",
        "book_btn": "2) 📖 Download Decorated Recipe Book (3-Lang)",
        "pdf_btn": "3) 📄 Download 2-Page Designer PDF Book",
        "book_hint": "💡 Open the downloaded Decorated Book in Chrome/Edge — it has a full Cover Page, Hindi+English+Hinglish steps, and a 1-click Print/PDF button inside!",
        "wa_title": "📲 Share Recipe on WhatsApp",
        "wa_btn": "💬 Send on WhatsApp",
        "wa_copy_lbl": "Or copy & paste this WhatsApp message:",
        "wa_header": "Mom's {dish} Recipe - made with ANDAAZ SE! 🍲",
        "wa_footer": "Exact grams, nutrition & steps preserved with ANDAAZ SE ❤️",
    },
    "Hindi": {
        "section_title": "📦 सजावटी रेसिपी बुक एक्सपोर्ट और शेयर",
        "no_master_warn": "⚠️ अभी डेमो रेसिपी दिख रही है। अपनी असली पारिवारिक रेसिपी एक्सपोर्ट करने के लिए टैब 1 में वीडियो अपलोड करें या लाइव माइक इस्तेमाल करें!",
        "voice_title": "1) 🔊 आवाज़ में सुनें (hi-IN / en-IN)",
        "btn_hi_voice": "🇮🇳 हिंदी में सुनें (hi-IN)",
        "btn_en_voice": "🇬🇧 अंग्रेज़ी में सुनें (en-IN)",
        "btn_stop_voice": "⏹️ रोकें",
        "book_btn": "2) 📖 सजावटी रेसिपी बुक डाउनलोड करें (हिंदी+English)",
        "pdf_btn": "3) 📄 2-पेज डिज़ाइनर PDF बुक डाउनलोड करें",
        "book_hint": "💡 डाउनलोड की गई बुक को ब्राउज़र में खोलें — इसमें बुक कवर, हिंदी+अंग्रेज़ी+हिंग्लिश स्टेप्स और अंदर ही Print/PDF बटन है!",
        "wa_title": "📲 WhatsApp पर रेसिपी शेयर करें",
        "wa_btn": "💬 WhatsApp पर भेजें",
        "wa_copy_lbl": "या यह WhatsApp मैसेज कॉपी करके भेजें:",
        "wa_header": "मम्मी की {dish} रेसिपी - ANDAAZ SE से बनी! 🍲",
        "wa_footer": "सटीक ग्राम, पोषण और विधि - ANDAAZ SE के साथ संजोई गई ❤️",
    },
    "Hinglish": {
        "section_title": "📦 Instant Decorated Recipe Book Export & Share",
        "no_master_warn": "⚠️ Abhi demo recipe chal rahi hai. Apni asli recipe export karne ke liye Tab 1 me video upload karo ya Live Mic use karo!",
        "voice_title": "1) 🔊 Voice me Suno (hi-IN / en-IN)",
        "btn_hi_voice": "🇮🇳 Hindi me Suno (hi-IN)",
        "btn_en_voice": "🇬🇧 English me Suno (en-IN)",
        "btn_stop_voice": "⏹️ Stop",
        "book_btn": "2) 📖 Download Decorated Recipe Book (3-Lang)",
        "pdf_btn": "3) 📄 Download 2-Page Designer PDF Book",
        "book_hint": "💡 Downloaded Decorated Book ko Chrome/Edge me kholo — Cover Page, Hindi+English+Hinglish steps aur andar hi Print/Save PDF button milega!",
        "wa_title": "📲 WhatsApp par Recipe Share Karo",
        "wa_btn": "💬 WhatsApp par Bhejo",
        "wa_copy_lbl": "Ya ye WhatsApp text copy karke bhejo:",
        "wa_header": "Mummy ki {dish} Recipe - ANDAAZ SE se bani! 🍲",
        "wa_footer": "Exact grams, calories & steps preserved with ANDAAZ SE ❤️",
    },
}


def _split_clean_steps(text):
    """Lambe paragraph ko clean numbered cooking steps me todega."""
    raw = str(text or "").strip()
    if not raw:
        return []
    parts = [p.strip() for p in re.split(r"[.।\n!?]+", raw) if len(p.strip()) > 3]
    if len(parts) > 1:
        return parts
    # Agar speech me full-stop nahi hai to commas ya har ~18 words par clean break karo
    words = raw.split()
    if len(words) <= 22:
        return [raw]
    chunks = [" ".join(words[i : i + 18]) for i in range(0, len(words), 18)]
    return chunks


# ==========================================
# 2. DECORATED HERITAGE RECIPE BOOK (HTML — FULL HINDI + ENGLISH + HINGLISH)
# ==========================================
def build_decorated_html_book(
    dish_name,
    servings,
    mode,
    calories,
    protein,
    cook_time,
    conversions,
    en_inst,
    hi_inst,
    hing_inst,
    author_name="Family Kitchen",
    city="India",
    family_code="FAMILY",
):
    """
    Standalone decorated vintage Indian Family Cookbook (.html) banayega.
    Cover Page + Exact Grams Table + 3-Language Step Cards + Print/PDF button.
    """
    today = datetime.datetime.now().strftime("%d %B %Y")
    esc = html.escape

    ing_rows_html = ""
    for row in (conversions or []):
        ing_rows_html += (
            f"<tr>"
            f"<td>{esc(str(row.get('andaaz', '')))}</td>"
            f"<td class='gram-cell'>{esc(str(row.get('grams', '')))}</td>"
            f"<td class='cal-cell'>{esc(str(row.get('calories', 0)))} kcal</td>"
            f"</tr>"
        )
    if not ing_rows_html:
        ing_rows_html = "<tr><td colspan='3'>See instructions below</td></tr>"

    def _steps_html(text):
        steps = _split_clean_steps(text)
        if not steps:
            return "<p>No instructions provided.</p>"
        items = "".join(
            f"<div class='step-card'><span class='step-num'>{i}</span>"
            f"<span class='step-txt'>{esc(s)}</span></div>"
            for i, s in enumerate(steps, start=1)
        )
        return items

    en_steps_html = _steps_html(en_inst)
    hi_steps_html = _steps_html(hi_inst)
    hing_steps_html = _steps_html(hing_inst)

    return f"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0">
<title>{esc(dish_name)} — ANDAAZ SE Family Cookbook</title>
<style>
  @page {{ size: A4; margin: 12mm; }}
  * {{ box-sizing: border-box; }}
  body {{
    margin: 0;
    padding: 28px 16px 60px;
    background: #EFE4D4;
    font-family: 'Georgia', 'Nirmala UI', 'Segoe UI', serif;
    color: #3E2723;
  }}
  .toolbar {{
    max-width: 820px;
    margin: 0 auto 18px;
    display: flex;
    justify-content: space-between;
    align-items: center;
    background: #8B4513;
    color: #FFF8F0;
    padding: 12px 20px;
    border-radius: 12px;
    box-shadow: 0 6px 18px rgba(62,39,35,0.2);
  }}
  .print-btn {{
    background: #D4AF37;
    color: #3E2723;
    border: none;
    padding: 10px 18px;
    border-radius: 8px;
    font-weight: 700;
    font-size: 0.95rem;
    cursor: pointer;
  }}
  .book-page {{
    max-width: 820px;
    margin: 0 auto 28px;
    background: #FFF8F0;
    border: 3px solid #8B4513;
    border-radius: 10px;
    padding: 18px;
    box-shadow: 0 14px 36px rgba(62,39,35,0.22);
    page-break-after: always;
  }}
  .inner-frame {{
    border: 1.5px solid #C89B3C;
    border-radius: 6px;
    padding: 34px 36px;
    position: relative;
  }}
  .corner {{
    position: absolute;
    color: #C89B3C;
    font-size: 20px;
    line-height: 1;
  }}
  .tl {{ top: 10px; left: 12px; }}
  .tr {{ top: 10px; right: 12px; }}
  .bl {{ bottom: 10px; left: 12px; }}
  .br {{ bottom: 10px; right: 12px; }}

  /* Cover Page */
  .cover-wrap {{
    text-align: center;
    padding: 44px 16px;
  }}
  .crest {{
    display: inline-block;
    border: 2px solid #C89B3C;
    background: #8B4513;
    color: #FFF8F0;
    padding: 6px 20px;
    border-radius: 30px;
    letter-spacing: 2px;
    font-size: 0.82rem;
    font-family: 'Segoe UI', sans-serif;
    font-weight: 700;
    text-transform: uppercase;
  }}
  .brand-title {{
    margin: 22px 0 6px;
    font-size: 2.8rem;
    color: #8B4513;
    letter-spacing: 3px;
  }}
  .tagline {{
    font-style: italic;
    color: #795548;
    font-size: 1.08rem;
    margin-bottom: 28px;
  }}
  .ornament {{
    color: #C89B3C;
    font-size: 1.5rem;
    letter-spacing: 8px;
    margin: 18px 0;
  }}
  .dish-ribbon {{
    background: linear-gradient(135deg, #8B4513, #A0522D);
    color: #FFF8F0;
    padding: 20px 28px;
    border-radius: 12px;
    border: 2px solid #D4AF37;
    margin: 24px auto;
    max-width: 560px;
  }}
  .dish-ribbon h1 {{
    margin: 0;
    font-size: 2.1rem;
  }}
  .dish-ribbon p {{
    margin: 8px 0 0;
    font-family: 'Segoe UI', sans-serif;
    font-size: 0.95rem;
    color: #FFE8C8;
  }}
  .meta-grid {{
    display: grid;
    grid-template-columns: repeat(4, 1fr);
    gap: 12px;
    max-width: 620px;
    margin: 28px auto;
  }}
  .meta-box {{
    background: #FFFDF9;
    border: 1px solid #DFC5A4;
    border-radius: 10px;
    padding: 12px 8px;
    font-family: 'Segoe UI', sans-serif;
  }}
  .meta-box .lbl {{ font-size: 0.75rem; color: #8D6E63; text-transform: uppercase; }}
  .meta-box .val {{ font-size: 1.05rem; font-weight: 700; color: #8B4513; margin-top: 4px; }}
  .dedication {{
    margin-top: 34px;
    padding-top: 18px;
    border-top: 1px dashed #C89B3C;
    color: #5D4037;
    font-size: 0.96rem;
    line-height: 1.7;
  }}

  /* Inside Pages */
  .page-header {{
    display: flex;
    justify-content: space-between;
    border-bottom: 2px solid #8B4513;
    padding-bottom: 8px;
    margin-bottom: 20px;
    font-family: 'Segoe UI', sans-serif;
    font-size: 0.85rem;
    color: #8B4513;
    font-weight: 700;
  }}
  h2.sec-title {{
    color: #8B4513;
    border-left: 5px solid #C89B3C;
    padding-left: 12px;
    margin: 22px 0 12px;
    font-size: 1.3rem;
  }}
  table.ing-table {{
    width: 100%;
    border-collapse: collapse;
    margin-bottom: 18px;
    font-family: 'Segoe UI', 'Nirmala UI', sans-serif;
  }}
  table.ing-table th {{
    background: #8B4513;
    color: #FFF8F0;
    text-align: left;
    padding: 10px 12px;
    font-size: 0.92rem;
  }}
  table.ing-table td {{
    padding: 9px 12px;
    border-bottom: 1px solid #EBDAC6;
    font-size: 0.94rem;
  }}
  table.ing-table tr:nth-child(even) {{ background: #FAF0E2; }}
  .gram-cell {{ font-weight: 700; color: #8B4513; }}
  .cal-cell {{ color: #6D4C41; }}

  .step-card {{
    display: flex;
    align-items: flex-start;
    gap: 12px;
    background: #FFFDF9;
    border: 1px solid #E5CFAF;
    border-left: 4px solid #8B4513;
    border-radius: 8px;
    padding: 10px 14px;
    margin-bottom: 10px;
    font-family: 'Segoe UI', 'Nirmala UI', sans-serif;
    line-height: 1.6;
  }}
  .step-num {{
    min-width: 26px;
    height: 26px;
    border-radius: 50%;
    background: #8B4513;
    color: #FFF8F0;
    font-weight: 700;
    font-size: 0.85rem;
    display: inline-flex;
    align-items: center;
    justify-content: center;
  }}
  .memory-note {{
    margin-top: 22px;
    background: #FFF3E0;
    border: 1.5px dashed #C89B3C;
    border-radius: 10px;
    padding: 14px 18px;
    font-style: italic;
    color: #5D4037;
  }}
  .page-footer {{
    margin-top: 22px;
    text-align: center;
    font-size: 0.82rem;
    color: #8D6E63;
    font-family: 'Segoe UI', sans-serif;
  }}

  @media print {{
    body {{ background: #FFF; padding: 0; }}
    .toolbar {{ display: none !important; }}
    .book-page {{ box-shadow: none; margin: 0; border-radius: 0; }}
  }}
</style>
</head>
<body>

<div class="toolbar">
  <span>🍲 <strong>ANDAAZ SE</strong> — Family Heritage Cookbook</span>
  <button class="print-btn" onclick="window.print()">🖨️ Print / Save Full Book as PDF</button>
</div>

<!-- PAGE 1: DECORATED BOOK COVER -->
<section class="book-page">
  <div class="inner-frame cover-wrap">
    <span class="corner tl">✦</span><span class="corner tr">✦</span>
    <span class="corner bl">✦</span><span class="corner br">✦</span>

    <div class="crest">Family Heritage Cookbook</div>
    <div class="brand-title">🍲 ANDAAZ SE</div>
    <div class="tagline">“Dadi ke haath ka swaad, ab exact grams mein!”</div>

    <div class="ornament">❖ ─── ❖ ─── ❖</div>

    <div class="dish-ribbon">
      <h1>{esc(dish_name)}</h1>
      <p>Exact Measurements • Hindi, English &amp; Hinglish Edition</p>
    </div>

    <div class="meta-grid">
      <div class="meta-box"><div class="lbl">Servings</div><div class="val">🍽️ {esc(str(servings))}</div></div>
      <div class="meta-box"><div class="lbl">Calories</div><div class="val">🔥 {esc(str(calories))} kcal</div></div>
      <div class="meta-box"><div class="lbl">Protein</div><div class="val">💪 {esc(str(protein))}</div></div>
      <div class="meta-box"><div class="lbl">Cook Time</div><div class="val">⏱️ {esc(str(cook_time))}</div></div>
    </div>

    <div class="dedication">
      <strong>From the Kitchen of:</strong> {esc(author_name)} ({esc(city)})<br>
      <strong>Cooking Mode:</strong> {esc(mode)} &nbsp;|&nbsp; <strong>Family Code:</strong> {esc(family_code)}<br>
      <strong>Preserved On:</strong> {esc(today)}
    </div>
  </div>
</section>

<!-- PAGE 2: INGREDIENTS + ENGLISH & HINDI STEPS -->
<section class="book-page">
  <div class="inner-frame">
    <span class="corner tl">✦</span><span class="corner tr">✦</span>
    <span class="corner bl">✦</span><span class="corner br">✦</span>

    <div class="page-header">
      <span>🍲 ANDAAZ SE — {esc(dish_name)}</span>
      <span>Page 2 • Exact Grams &amp; Method</span>
    </div>

    <h2 class="sec-title">⚖️ Exact Ingredients (Andaaz → Grams)</h2>
    <table class="ing-table">
      <thead>
        <tr><th>Grandma's Measure</th><th>Exact Grams</th><th>Calories</th></tr>
      </thead>
      <tbody>{ing_rows_html}</tbody>
    </table>

    <h2 class="sec-title">🇬🇧 English Cooking Steps (Exact Grams)</h2>
    {en_steps_html}

    <h2 class="sec-title">🇮🇳 हिंदी बनाने की विधि (सटीक ग्राम)</h2>
    {hi_steps_html}

    <h2 class="sec-title">🗣️ Hinglish Quick Steps</h2>
    {hing_steps_html}

    <div class="memory-note">
      👵 <strong>Dadi's Note:</strong> Always cook on low flame with patience — exact grams give consistency, and love gives the real taste of home.
    </div>

    <div class="page-footer">
      ❤️ Preserving Memories, One Recipe at a Time — ANDAAZ SE Family Cookbook
    </div>
  </div>
</section>

</body>
</html>
"""


# Backward-compatible plain text helper (agar kahin import ho)
def build_txt_recipe_book(
    dish_name, servings, mode, calories, protein, cook_time,
    conversions, en_inst, hi_inst, hing_inst, author_name="Family Kitchen",
):
    ing_lines = "\n".join(
        f"  - {row['andaaz']} -> {row['grams']} ({row['calories']} kcal)"
        for row in (conversions or [])
    )
    return (
        f"ANDAAZ SE - FAMILY RECIPE BOOK\nDish: {dish_name} ({servings} servings)\n"
        f"Calories: {calories} kcal | Protein: {protein} | Time: {cook_time}\n"
        f"By: {author_name} ({mode})\n\nINGREDIENTS:\n{ing_lines}\n\n"
        f"ENGLISH:\n{en_inst}\n\nHINDI:\n{hi_inst}\n\nHINGLISH:\n{hing_inst}\n"
    )


def build_whatsapp_share(
    dish_name, servings, calories, cook_time, conversions,
    en_inst, hi_inst, hing_inst, language="Hinglish",
):
    """WhatsApp share message + direct wa.me link banayega (3 languages me)."""
    lbl = EXPORT_LABELS.get(language, EXPORT_LABELS["Hinglish"])
    header = lbl["wa_header"].format(dish=dish_name)

    ing_preview = "\n".join(
        f"• {row['andaaz']} -> {row['grams']}"
        for row in (conversions or [])[:8]
    )

    chosen_inst = (
        en_inst if language == "English"
        else (hi_inst if language == "Hindi" else hing_inst)
    )
    short_inst = (chosen_inst or "").strip()
    if len(short_inst) > 420:
        short_inst = short_inst[:417].rstrip() + "..."

    msg = (
        f"{header}\n\n"
        f"🍽️ Servings: {servings} | 🔥 {calories} kcal | ⏱️ {cook_time}\n\n"
        f"⚖️ Exact Ingredients:\n{ing_preview}\n\n"
        f"👵 Steps:\n{short_inst}\n\n"
        f"{lbl['wa_footer']}"
    )
    wa_url = f"https://wa.me/?text={urllib.parse.quote(msg)}"
    return msg, wa_url


# ==========================================
# 3. 2-PAGE DECORATED DESIGNER PDF COOKBOOK
# ==========================================
def _pdf_safe(text):
    """Standard PDF font (Helvetica) ke liye clean Latin-1 text banayega."""
    s = str(text or "")
    for k, v in {"₹": "Rs ", "→": "->", "•": "-", "—": "-", "–": "-", "‘": "'", "’": "'", "“": '"', "”": '"'}.items():
        s = s.replace(k, v)
    s = re.sub(r"\s+", " ", s).strip()
    return s.encode("latin-1", "ignore").decode("latin-1")


def _draw_decorative_page_frame(pdf):
    """Har PDF page par warm cream parchment + double brown/gold decorative book border."""
    # Cream page background
    pdf.set_fill_color(255, 248, 240)
    pdf.rect(0, 0, 210, 297, "F")

    # Outer Saddle Brown border
    pdf.set_draw_color(139, 69, 19)
    pdf.set_line_width(1.2)
    pdf.rect(8, 8, 194, 281)

    # Inner Antique Gold decorative border
    pdf.set_draw_color(200, 155, 60)
    pdf.set_line_width(0.5)
    pdf.rect(11.5, 11.5, 187, 274)

    # Corner ornamental gold squares
    pdf.set_fill_color(200, 155, 60)
    for cx, cy in [(10, 10), (197, 10), (10, 284), (197, 284)]:
        pdf.rect(cx, cy, 3, 3, "F")


def generate_designer_pdf_bytes(
    dish_name,
    servings,
    mode,
    calories,
    protein,
    cook_time,
    conversions,
    en_inst,
    hing_inst,
    author_name="Family Kitchen",
    city="India",
    family_code="FAMILY",
):
    """
    2-Page Decorated Heritage Cookbook PDF:
    - Page 1: Ornate Vintage Book Cover (Borders, Crest, Dish Ribbon, Nutrition Grid, Dedication)
    - Page 2: Styled Ingredients Table + Numbered Steps + Dadi's Note + Book Footer
    """
    today = datetime.datetime.now().strftime("%d %B %Y")

    try:
        from fpdf import FPDF

        pdf = FPDF(orientation="P", unit="mm", format="A4")
        pdf.set_auto_page_break(auto=True, margin=18)

        # -------- PAGE 1: DECORATED BOOK COVER --------
        pdf.add_page()
        _draw_decorative_page_frame(pdf)

        # Top Crest Pill
        pdf.set_xy(55, 36)
        pdf.set_fill_color(139, 69, 19)
        pdf.set_text_color(255, 248, 240)
        pdf.set_font("Helvetica", "B", 10)
        pdf.cell(100, 9, "FAMILY HERITAGE COOKBOOK", align="C", fill=True)

        # Brand Title
        pdf.set_xy(18, 58)
        pdf.set_text_color(139, 69, 19)
        pdf.set_font("Helvetica", "B", 30)
        pdf.cell(174, 14, "ANDAAZ SE", align="C")

        pdf.set_xy(18, 74)
        pdf.set_text_color(121, 85, 72)
        pdf.set_font("Helvetica", "I", 12)
        pdf.cell(174, 8, _pdf_safe("Dadi ke haath ka swaad, ab exact grams mein!"), align="C")

        # Gold ornamental divider
        pdf.set_draw_color(200, 155, 60)
        pdf.set_line_width(0.8)
        pdf.line(55, 92, 155, 92)

        # Center Dish Ribbon Box
        pdf.set_fill_color(139, 69, 19)
        pdf.set_draw_color(200, 155, 60)
        pdf.set_line_width(1.0)
        pdf.rect(28, 108, 154, 38, "DF")

        pdf.set_xy(30, 115)
        pdf.set_text_color(255, 248, 240)
        pdf.set_font("Helvetica", "B", 22)
        pdf.cell(150, 12, _pdf_safe(dish_name), align="C")

        pdf.set_xy(30, 130)
        pdf.set_text_color(255, 232, 200)
        pdf.set_font("Helvetica", "I", 10)
        pdf.cell(150, 8, _pdf_safe("Exact Grams Recipe Edition  |  English & Hinglish"), align="C")

        # 4 Nutrition / Serving Cards
        cards = [
            ("SERVINGS", str(servings)),
            ("CALORIES", f"{calories} kcal"),
            ("PROTEIN", str(protein)),
            ("COOK TIME", str(cook_time)),
        ]
        start_x = 24
        for idx, (c_lbl, c_val) in enumerate(cards):
            bx = start_x + idx * 41
            pdf.set_fill_color(255, 253, 249)
            pdf.set_draw_color(200, 155, 60)
            pdf.set_line_width(0.4)
            pdf.rect(bx, 162, 38, 22, "DF")

            pdf.set_xy(bx, 165)
            pdf.set_text_color(141, 110, 99)
            pdf.set_font("Helvetica", "B", 8)
            pdf.cell(38, 5, c_lbl, align="C")

            pdf.set_xy(bx, 172)
            pdf.set_text_color(139, 69, 19)
            pdf.set_font("Helvetica", "B", 11)
            pdf.cell(38, 7, _pdf_safe(c_val), align="C")

        # Family Dedication Box at bottom of Cover
        pdf.set_draw_color(200, 155, 60)
        pdf.line(45, 212, 165, 212)

        pdf.set_xy(24, 220)
        pdf.set_text_color(62, 39, 35)
        pdf.set_font("Helvetica", "B", 11)
        pdf.cell(162, 7, _pdf_safe(f"From the Kitchen of: {author_name} ({city})"), align="C")

        pdf.set_xy(24, 229)
        pdf.set_font("Helvetica", "", 10)
        pdf.set_text_color(93, 64, 55)
        pdf.cell(162, 7, _pdf_safe(f"Mode: {mode}   |   Family Code: {family_code}   |   Date: {today}"), align="C")

        pdf.set_xy(24, 265)
        pdf.set_font("Helvetica", "I", 9)
        pdf.set_text_color(139, 69, 19)
        pdf.cell(162, 6, "Preserving Memories, One Recipe at a Time  |  Page 1 of 2", align="C")

        # -------- PAGE 2: INGREDIENTS + NUMBERED STEPS --------
        pdf.add_page()
        _draw_decorative_page_frame(pdf)

        # Running Header
        pdf.set_xy(18, 17)
        pdf.set_text_color(139, 69, 19)
        pdf.set_font("Helvetica", "B", 10)
        pdf.cell(110, 6, _pdf_safe(f"ANDAAZ SE  |  {dish_name}"))
        pdf.set_font("Helvetica", "I", 9)
        pdf.cell(64, 6, "Exact Grams & Cooking Steps", align="R")

        pdf.set_draw_color(139, 69, 19)
        pdf.set_line_width(0.5)
        pdf.line(18, 25, 192, 25)

        # Ingredients Section Title
        pdf.set_xy(18, 30)
        pdf.set_text_color(139, 69, 19)
        pdf.set_font("Helvetica", "B", 13)
        pdf.cell(0, 8, "1. Exact Ingredients (Andaaz -> Grams)")
        pdf.ln(9)

        # Table Header
        pdf.set_x(18)
        pdf.set_fill_color(139, 69, 19)
        pdf.set_text_color(255, 248, 240)
        pdf.set_font("Helvetica", "B", 10)
        pdf.cell(96, 8, "  Grandma's Measure", fill=True)
        pdf.cell(42, 8, "Exact Grams", fill=True)
        pdf.cell(36, 8, "Calories", fill=True)
        pdf.ln(8)

        # Table Rows
        pdf.set_font("Helvetica", "", 9.5)
        pdf.set_text_color(62, 39, 35)
        for idx, row in enumerate(conversions or []):
            if idx % 2 == 0:
                pdf.set_fill_color(255, 255, 255)
            else:
                pdf.set_fill_color(250, 240, 226)
            pdf.set_x(18)
            pdf.cell(96, 7, _pdf_safe(f"  {row['andaaz']}")[:48], fill=True)
            pdf.cell(42, 7, _pdf_safe(row["grams"]), fill=True)
            pdf.cell(36, 7, _pdf_safe(f"{row['calories']} kcal"), fill=True)
            pdf.ln(7)

        pdf.ln(6)

        # English Numbered Steps
        pdf.set_x(18)
        pdf.set_text_color(139, 69, 19)
        pdf.set_font("Helvetica", "B", 12)
        pdf.cell(0, 7, "2. English Cooking Steps (Exact Grams)")
        pdf.ln(8)

        pdf.set_text_color(62, 39, 35)
        pdf.set_font("Helvetica", "", 9.5)
        for i, step in enumerate(_split_clean_steps(en_inst)[:8], start=1):
            pdf.set_x(18)
            pdf.multi_cell(174, 5.5, _pdf_safe(f"Step {i}: {step}"))
            pdf.ln(1.5)

        pdf.ln(3)

        # Hinglish Numbered Steps
        pdf.set_x(18)
        pdf.set_text_color(139, 69, 19)
        pdf.set_font("Helvetica", "B", 12)
        pdf.cell(0, 7, "3. Hinglish Cooking Steps (Exact Grams)")
        pdf.ln(8)

        pdf.set_text_color(62, 39, 35)
        pdf.set_font("Helvetica", "", 9.5)
        for i, step in enumerate(_split_clean_steps(hing_inst)[:8], start=1):
            pdf.set_x(18)
            pdf.multi_cell(174, 5.5, _pdf_safe(f"Step {i}: {step}"))
            pdf.ln(1.5)

        # Dadi's Note Box (agar page par jagah ho)
        if pdf.get_y() < 252:
            pdf.ln(4)
            pdf.set_x(18)
            pdf.set_fill_color(255, 243, 224)
            pdf.set_draw_color(200, 155, 60)
            pdf.set_text_color(93, 64, 55)
            pdf.set_font("Helvetica", "I", 9.5)
            pdf.multi_cell(
                174, 6,
                _pdf_safe("Dadi's Note: Cook slowly on low flame and taste before serving. Preserved with love on ANDAAZ SE."),
                border=1, fill=True,
            )

        raw_out = pdf.output()
        return raw_out.encode("latin-1") if isinstance(raw_out, str) else bytes(raw_out)

    except Exception:
        # Agar fpdf2 missing ho to safe minimal PDF bytes
        return b"%PDF-1.4\n%% Install fpdf2: pip install fpdf2\n%%EOF"


# ==========================================
# 4. INSTANT BROWSER VOICE BUTTONS (hi-IN + en-IN)
# ==========================================
def _render_instant_voice_bar(voice_hi, voice_en, lbl):
    """Chrome/Edge smooth chunked Browser SpeechSynthesis buttons (hi-IN + en-IN + Stop)."""
    hi_js = json.dumps(voice_hi or "")
    en_js = json.dumps(voice_en or "")

    html_code = f"""
    <div style="
        background-color: #FFF8F0;
        border: 1.5px solid #8B4513;
        border-radius: 10px;
        padding: 10px 12px;
        font-family: 'Segoe UI', sans-serif;
    ">
        <div style="font-weight:700; color:#8B4513; margin-bottom:8px; font-size:0.95rem;">
            {lbl['voice_title']}
        </div>
        <div style="display:flex; gap:8px; flex-wrap:wrap; align-items:center;">
            <button onclick="andaazSpeak({hi_js}, 'hi-IN')" style="
                background:#8B4513; color:#FFF8F0; border:none; padding:8px 14px;
                border-radius:8px; font-weight:600; cursor:pointer; font-size:0.88rem;
            ">{lbl['btn_hi_voice']}</button>

            <button onclick="andaazSpeak({en_js}, 'en-IN')" style="
                background:#A0522D; color:#FFF8F0; border:none; padding:8px 14px;
                border-radius:8px; font-weight:600; cursor:pointer; font-size:0.88rem;
            ">{lbl['btn_en_voice']}</button>

            <button onclick="andaazStop()" style="
                background:#5D4037; color:#FFF8F0; border:none; padding:8px 12px;
                border-radius:8px; font-weight:600; cursor:pointer; font-size:0.88rem;
            ">{lbl['btn_stop_voice']}</button>

            <span id="expVoiceStatus" style="color:#8B4513; font-size:0.85rem; font-weight:600;"></span>
        </div>
    </div>

    <script>
        function pickVoice(langCode) {{
            const voices = window.speechSynthesis.getVoices() || [];
            const exact = voices.find(v => v.lang.toLowerCase() === langCode.toLowerCase());
            if (exact) return exact;
            const prefix = langCode.split('-')[0].toLowerCase();
            return voices.find(v => v.lang.toLowerCase().startsWith(prefix)) || null;
        }}

        function andaazSpeak(text, langCode) {{
            if (!('speechSynthesis' in window)) {{
                document.getElementById('expVoiceStatus').innerText = 'Voice not supported in this browser.';
                return;
            }}
            window.speechSynthesis.cancel();
            document.getElementById('expVoiceStatus').innerText = '🔊 Speaking (' + langCode + ')...';

            const parts = String(text)
                .split(/(?<=[.।!?,\\n])\\s+/)
                .filter(p => p.trim().length > 0);
            const chunks = parts.length ? parts : [String(text)];

            setTimeout(() => {{
                const chosen = pickVoice(langCode);
                chunks.forEach((chunk, idx) => {{
                    const u = new SpeechSynthesisUtterance(chunk.trim());
                    u.lang = langCode;
                    if (chosen) u.voice = chosen;
                    u.rate = 0.95;
                    if (idx === chunks.length - 1) {{
                        u.onend = () => {{
                            document.getElementById('expVoiceStatus').innerText = '✅ Done';
                        }};
                    }}
                    window.speechSynthesis.speak(u);
                }});
            }}, 120);
        }}

        function andaazStop() {{
            if ('speechSynthesis' in window) {{
                window.speechSynthesis.cancel();
                document.getElementById('expVoiceStatus').innerText = '⏹️ Stopped';
            }}
        }}
    </script>
    """
    components.html(html_code, height=96)


# ==========================================
# 5. MAIN EXPORT SECTION RENDERER (TAB 2)
# ==========================================
def render_recipe_export_section(
    dish_name,
    servings,
    mode,
    calories,
    protein,
    cook_time,
    conversions,
    en_inst,
    hi_inst,
    hing_inst,
    voice_hi,
    voice_en,
    language="Hinglish",
    is_master_recipe=False,
    user=None,
):
    """
    Tab 2 Instant Decorated Recipe Book Export:
    1) Voice me Suno (hi-IN / en-IN)
    2) Decorated Vintage Cookbook (.html — Full Hindi + English + Hinglish + Print/PDF)
    3) 2-Page Designer PDF Cookbook (.pdf — Cover Page + Styled Recipe Page)
    + WhatsApp Share Card
    """
    lbl = EXPORT_LABELS.get(language, EXPORT_LABELS["Hinglish"])
    author_name = (user or {}).get("name", "Family Kitchen")
    city = (user or {}).get("city", "India")
    family_code = (user or {}).get("family_code", "FAMILY")
    slug = re.sub(r"[^a-z0-9]+", "_", str(dish_name or "recipe").lower()).strip("_") or "recipe"

    st.markdown(
        f"""
        <div style="
            background-color: #FFF8F0;
            border-left: 6px solid #8B4513;
            padding: 10px 16px;
            border-radius: 10px;
            margin: 12px 0;
        ">
            <h3 style="margin: 0; color: #8B4513;">{lbl['section_title']}</h3>
        </div>
        """,
        unsafe_allow_html=True,
    )

    if not is_master_recipe:
        st.caption(lbl["no_master_warn"])

    # 1) Voice Bar (hi-IN & en-IN)
    _render_instant_voice_bar(voice_hi=voice_hi, voice_en=voice_en, lbl=lbl)

    # 2) Decorated Illustrated HTML Cookbook + 3) 2-Page Designer PDF Book
    html_book = build_decorated_html_book(
        dish_name=dish_name,
        servings=servings,
        mode=mode,
        calories=calories,
        protein=protein,
        cook_time=cook_time,
        conversions=conversions,
        en_inst=en_inst,
        hi_inst=hi_inst,
        hing_inst=hing_inst,
        author_name=author_name,
        city=city,
        family_code=family_code,
    )
    pdf_bytes = generate_designer_pdf_bytes(
        dish_name=dish_name,
        servings=servings,
        mode=mode,
        calories=calories,
        protein=protein,
        cook_time=cook_time,
        conversions=conversions,
        en_inst=en_inst,
        hing_inst=hing_inst,
        author_name=author_name,
        city=city,
        family_code=family_code,
    )

    col_book, col_pdf = st.columns(2)
    with col_book:
        st.download_button(
            label=lbl["book_btn"],
            data=html_book,
            file_name=f"andaaz_se_{slug}_{servings}servings_cookbook.html",
            mime="text/html",
            type="primary",
            use_container_width=True,
            key="export_decorated_book_btn",
        )
    with col_pdf:
        st.download_button(
            label=lbl["pdf_btn"],
            data=pdf_bytes,
            file_name=f"andaaz_se_{slug}_{servings}servings_book.pdf",
            mime="application/pdf",
            use_container_width=True,
            key="export_pdf_book_btn",
        )

    st.caption(lbl["book_hint"])

    # WhatsApp Share Card
    wa_text, wa_url = build_whatsapp_share(
        dish_name=dish_name,
        servings=servings,
        calories=calories,
        cook_time=cook_time,
        conversions=conversions,
        en_inst=en_inst,
        hi_inst=hi_inst,
        hing_inst=hing_inst,
        language=language,
    )

    with st.container(border=True):
        st.markdown(f"**{lbl['wa_title']}**")
        wc1, wc2 = st.columns([1, 2.2])
        with wc1:
            st.link_button(lbl["wa_btn"], wa_url, type="primary", use_container_width=True)
        with wc2:
            st.caption(lbl["wa_copy_lbl"])
            st.code(wa_text, language="text")