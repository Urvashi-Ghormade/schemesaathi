"""SchemeSaathi web app (Hindi / English). Run: streamlit run app.py"""
import html
import os

import streamlit as st
from dotenv import load_dotenv

from eligibility import check_all
from retriever import Retriever

load_dotenv()
st.set_page_config(page_title="SchemeSaathi", page_icon="🇮🇳", layout="centered")

# ---------------------------------------------------------------- texts
T = {
    "hi": {
        "tagline": "सरकारी योजनाओं की जानकारी और पात्रता, हिंदी और English में",
        "chip_schemes": "📚 {n} योजनाएँ", "chip_lang": "🗣️ हिंदी · English", "chip_links": "🔗 आधिकारिक लिंक",
        "tab_chat": "💬 सवाल पूछें", "tab_form": "📝 पात्रता जाँच",
        "examples": ["मेरे पास 2 एकड़ ज़मीन है, मुझे क्या मिलेगा?",
                     "मैं 22 साल की छात्रा हूँ, मेरे लिए कौन सी योजनाएँ हैं?",
                     "बेटी के लिए बचत योजना बताइए",
                     "मुझे छोटा व्यवसाय शुरू करना है"],
        "side_examples": "उदाहरण", "new_chat": "🗑️ नई चैट",
        "ai_on": "✅ चालू", "ai_off": "⚪ बंद (सामान्य खोज)", "ai_mode": "AI मोड", "search_mode": "खोज मोड",
        "no_key": "अभी सामान्य खोज मोड चल रहा है। पूरी AI चैट के लिए `.env` फ़ाइल में ANTHROPIC_API_KEY डालें और ऐप दोबारा चलाएँ।",
        "placeholder": "अपना सवाल लिखें (हिंदी/English)...",
        "thinking": "सोच रहा हूँ...",
        "error": "AI से जवाब नहीं मिला। API key, क्रेडिट और इंटरनेट जाँचें।",
        "basic_intro": "AI key सेट नहीं है, इसलिए मैं **सामान्य खोज मोड** में हूँ। आपके सवाल से मिलती योजनाएँ:\n",
        "basic_outro": "\nअपने लिए पात्र योजनाएँ देखने के लिए **पात्रता जाँच** टैब इस्तेमाल करें।",
        "benefits": "लाभ", "eligibility": "पात्रता", "documents": "दस्तावेज़", "link": "आधिकारिक वेबसाइट ➜",
        "form_title": "अपनी जानकारी भरें",
        "age": "उम्र", "gender": "लिंग", "male": "पुरुष", "female": "महिला",
        "occupation": "काम", "student": "छात्र/छात्रा", "kisan": "किसान", "other": "अन्य",
        "has_land": "खेती की ज़मीन है", "is_poor": "गरीब/BPL परिवार", "has_lpg": "घर में LPG कनेक्शन है",
        "has_bank": "बैंक खाता है", "taxpayer": "आयकर देते हैं", "has_business": "छोटा व्यवसाय है या शुरू करना है",
        "check_btn": "पात्र योजनाएँ देखें", "none_found": "इस डेटा में आपके लिए कोई योजना नहीं मिली।",
        "found": "{n} योजना(एँ) मिलीं", "badge": "आप पात्र हो सकते हैं",
        "search_title": "योजना खोजें", "search_label": "विषय लिखें, जैसे 'पेंशन' या 'फसल बीमा'",
        "notice": "⚠️ <b>ध्यान दें:</b> SchemeSaathi एक छात्र प्रोजेक्ट है, <b>सरकारी वेबसाइट नहीं है</b>। यहाँ दी गई जानकारी "
                  "सैंपल डेटा पर आधारित है और पुरानी हो सकती है। आवेदन से पहले पात्रता और विवरण हमेशा आधिकारिक वेबसाइट पर जाँच लें।",
        "footer": "भारत में बना ❤️ · SchemeSaathi",
    },
    "en": {
        "tagline": "Government scheme information and eligibility, in Hindi and English",
        "chip_schemes": "📚 {n} Schemes", "chip_lang": "🗣️ Hindi · English", "chip_links": "🔗 Official links",
        "tab_chat": "💬 Ask a question", "tab_form": "📝 Check eligibility",
        "examples": ["I have 2 acres of land. What can I get?",
                     "I am a 22-year-old female student. Which schemes fit me?",
                     "Tell me a savings scheme for my daughter",
                     "I want to start a small business"],
        "side_examples": "Examples", "new_chat": "🗑️ New chat",
        "ai_on": "✅ ON", "ai_off": "⚪ OFF (basic search)", "ai_mode": "AI mode", "search_mode": "Search mode",
        "no_key": "Basic search mode is running. For full AI chat, add ANTHROPIC_API_KEY to the `.env` file and restart the app.",
        "placeholder": "Type your question (Hindi/English)...",
        "thinking": "Thinking...",
        "error": "Could not get an answer from the AI. Check the API key, credits and internet.",
        "basic_intro": "No AI key is set, so I am in **basic search mode**. Schemes closest to your question:\n",
        "basic_outro": "\nUse the **Check eligibility** tab to see schemes you qualify for.",
        "benefits": "Benefits", "eligibility": "Eligibility", "documents": "Documents", "link": "Official website ➜",
        "form_title": "Enter your details",
        "age": "Age", "gender": "Gender", "male": "Male", "female": "Female",
        "occupation": "Occupation", "student": "Student", "kisan": "Farmer", "other": "Other",
        "has_land": "Own farmland", "is_poor": "Poor/BPL family", "has_lpg": "LPG connection at home",
        "has_bank": "Have a bank account", "taxpayer": "Pay income tax", "has_business": "Run or plan a small business",
        "check_btn": "Show eligible schemes", "none_found": "No scheme found for you in this data.",
        "found": "{n} scheme(s) found", "badge": "You may be eligible",
        "search_title": "Search schemes", "search_label": "Type a topic, e.g. 'pension' or 'crop insurance'",
        "notice": "⚠️ <b>Please note:</b> SchemeSaathi is a student project and <b>not a government website</b>. The information "
                  "is based on sample data and may be outdated. Always confirm eligibility and details on the official website before applying.",
        "footer": "Made with ❤️ in India · SchemeSaathi",
    },
}

# ---------------------------------------------------------------- style
st.markdown("""
<style>
.block-container {padding-top: 0.5rem; max-width: 900px;}
.tricolor {height: 8px; border-radius: 4px;
  background: linear-gradient(to right, #FF9933 0 33.3%, #FFFFFF 33.3% 66.6%, #138808 66.6% 100%);
  border: 1px solid #d9dde6;}
.hero {background: linear-gradient(135deg, #1B3A8A, #0F2560); color: #fff; padding: 22px 26px;
  border-radius: 10px; margin: 10px 0 14px 0; border-bottom: 5px solid #FF9933;}
.hero h1 {color: #fff; margin: 0; font-size: 2rem; padding: 0;}
.hero p {margin: 6px 0 0 0; color: #dbe4ff; font-size: 1.02rem;}
.chips {display: flex; gap: 10px; flex-wrap: wrap; margin-bottom: 12px;}
.chip {background: #F3F6FB; border: 1px solid #dfe5f0; color: #1B3A8A; border-radius: 16px;
  padding: 4px 14px; font-size: 0.85rem; font-weight: 600;}
.scheme-card {border: 1px solid #dfe5f0; border-left: 6px solid #FF9933; border-radius: 8px;
  padding: 14px 18px; margin: 10px 0; background: #fff; color: #1A1A2E;}
.scheme-card h4 {margin: 0 0 8px 0; color: #1B3A8A;}
.scheme-card p {margin: 4px 0; font-size: 0.95rem;}
.scheme-card a {color: #138808; font-weight: 700; text-decoration: none;}
.badge {display: inline-block; background: #e8f5e9; color: #138808; border-radius: 12px;
  padding: 2px 10px; font-size: 0.78rem; font-weight: 700; margin-bottom: 6px;}
.notice {background: #FFF7EC; border: 1px solid #FFD9A8; border-radius: 8px; padding: 10px 14px;
  font-size: 0.85rem; color: #5a3b00; margin-top: 18px;}
.footer {text-align: center; color: #6b7280; font-size: 0.8rem; margin-top: 18px;}
</style>
""", unsafe_allow_html=True)


@st.cache_resource
def get_retriever():
    return Retriever()


retriever = get_retriever()
SCHEMES = {s["name"]: s for s in retriever.schemes}
has_key = bool(os.getenv("ANTHROPIC_API_KEY"))


def loc(scheme, lang):
    """Localized (name, eligibility, benefits, documents) for a scheme."""
    d = scheme.get("display", {}).get(lang)
    if d:
        return d["name"], d["eligibility"], d["benefits"], d["documents"]
    return scheme["name"], scheme["eligibility"], scheme["benefits"], scheme["documents"]


def scheme_card(scheme, lang, badge=None):
    e, t = html.escape, T[lang]
    name, elig, ben, docs = loc(scheme, lang)
    parts = ['<div class="scheme-card">']
    if badge:
        parts.append(f'<span class="badge">{e(badge)}</span>')
    parts.append(f"<h4>{e(name)}</h4>")
    parts.append(f"<p><b>{t['eligibility']}:</b> {e(elig)}</p>")
    parts.append(f"<p><b>{t['benefits']}:</b> {e(ben)}</p>")
    parts.append(f"<p><b>{t['documents']}:</b> {e(', '.join(docs))}</p>")
    parts.append(f'<p><a href="{e(scheme["official_link"])}" target="_blank">{t["link"]}</a></p>')
    parts.append("</div>")
    st.markdown("".join(parts), unsafe_allow_html=True)


def basic_answer(query, lang):
    """Chat answer without an LLM: list the closest schemes from the database."""
    t = T[lang]
    lines = [t["basic_intro"]]
    for s, _ in retriever.search(query, k=3):
        name, _, ben, docs = loc(s, lang)
        lines.append(f"- **{name}**: {ben}  \n  {t['documents']}: {', '.join(docs)}  \n  [{t['link']}]({s['official_link']})")
    lines.append(t["basic_outro"])
    return "\n".join(lines)


# ---------------------------------------------------------------- header
st.markdown('<div class="tricolor"></div>', unsafe_allow_html=True)
choice = st.radio("भाषा / Language", ["हिन्दी", "English"], horizontal=True, key="lang_choice")
lang = "hi" if choice == "हिन्दी" else "en"
t = T[lang]

st.markdown(f"""
<div class="hero">
  <h1>🇮🇳 SchemeSaathi</h1>
  <p>{t['tagline']}</p>
</div>
<div class="chips">
  <span class="chip">{t['chip_schemes'].format(n=len(retriever.schemes))}</span>
  <span class="chip">{t['chip_lang']}</span>
  <span class="chip">{t['chip_links']}</span>
</div>
""", unsafe_allow_html=True)

# ---------------------------------------------------------------- sidebar
with st.sidebar:
    st.header(t["side_examples"])
    for ex in t["examples"]:
        if st.button(ex, use_container_width=True):
            st.session_state.pending = ex
    if st.button(t["new_chat"], use_container_width=True):
        for k in ("agent", "messages", "display"):
            st.session_state.pop(k, None)
        st.rerun()
    st.divider()
    st.write(f"**{t['ai_mode']}:** " + (t["ai_on"] if has_key else t["ai_off"]))
    st.caption(f"{t['search_mode']}: {retriever.mode}")

tab_chat, tab_form = st.tabs([t["tab_chat"], t["tab_form"]])

# ---------------------------------------------------------------- chat
with tab_chat:
    if not has_key:
        st.info(t["no_key"])
    if "display" not in st.session_state:
        st.session_state.display = []
        st.session_state.messages = []
    if has_key and "agent" not in st.session_state:
        from agent import SchemeAgent
        st.session_state.agent = SchemeAgent(retriever)

    for role, text in st.session_state.display:
        st.chat_message(role).markdown(text)

    prompt = st.chat_input(t["placeholder"]) or st.session_state.pop("pending", None)
    if prompt:
        st.chat_message("user").markdown(prompt)
        st.session_state.display.append(("user", prompt))
        if not has_key:
            reply = basic_answer(prompt, lang)
            st.chat_message("assistant").markdown(reply)
            st.session_state.display.append(("assistant", reply))
        else:
            history_len = len(st.session_state.messages)
            st.session_state.messages.append({"role": "user", "content": prompt})
            try:
                with st.spinner(t["thinking"]):
                    reply, trace = st.session_state.agent.chat(st.session_state.messages, language=lang)
            except Exception as ex:  # keep history valid after any API error
                del st.session_state.messages[history_len:]
                st.session_state.display.pop()
                st.error(f"{t['error']} ({type(ex).__name__}: {ex})")
            else:
                st.chat_message("assistant").markdown(reply)
                st.session_state.display.append(("assistant", reply))
                if trace:
                    with st.expander("Agent"):
                        st.json(trace)

# ---------------------------------------------------------------- eligibility form
with tab_form:
    st.subheader(t["form_title"])
    c1, c2 = st.columns(2)
    age = c1.number_input(t["age"], 0, 120, 21)
    gender = c2.selectbox(t["gender"], ["male", "female"], format_func=lambda x: t[x])
    occupation = c1.selectbox(t["occupation"], ["student", "kisan", "other"], format_func=lambda x: t[x])
    has_land = c2.checkbox(t["has_land"])
    is_poor = c1.checkbox(t["is_poor"])
    has_lpg = c2.checkbox(t["has_lpg"])
    has_bank = c1.checkbox(t["has_bank"])
    taxpayer = c2.checkbox(t["taxpayer"])
    has_business = c1.checkbox(t["has_business"])
    if st.button(t["check_btn"], type="primary"):
        profile = dict(age=age, gender=gender, occupation=occupation, has_land=has_land,
                       is_poor=is_poor, has_lpg=has_lpg, has_bank=has_bank,
                       taxpayer=taxpayer, has_business=has_business)
        found = [r for r in check_all(profile) if r["status"] == "eligible"]
        if not found:
            st.warning(t["none_found"])
        else:
            st.success(t["found"].format(n=len(found)))
        for r in found:
            scheme_card(SCHEMES[r["scheme"]], lang, badge=t["badge"])
    st.divider()
    st.subheader(t["search_title"])
    q = st.text_input(t["search_label"])
    if q:
        for s, _ in retriever.search(q):
            scheme_card(s, lang)

# ---------------------------------------------------------------- footer
st.markdown(f'<div class="notice">{t["notice"]}</div><div class="footer">{t["footer"]}</div>', unsafe_allow_html=True)
