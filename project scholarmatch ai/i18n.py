LANGS = {"en": "English", "ta": "தமிழ்", "hi": "हिन्दी"}

T = {
 "nav_home": {"en": "Home", "ta": "முகப்பு", "hi": "होम"},
 "nav_about": {"en": "About", "ta": "எங்களைப் பற்றி", "hi": "हमारे बारे में"},
 "nav_how": {"en": "How It Works", "ta": "எப்படி செயல்படுகிறது", "hi": "यह कैसे काम करता है"},
 "nav_features": {"en": "Features", "ta": "சிறப்பம்சங்கள்", "hi": "विशेषताएँ"},
 "nav_login": {"en": "Login", "ta": "உள்நுழை", "hi": "लॉगिन"},
 "nav_signup": {"en": "Sign Up", "ta": "பதிவு செய்", "hi": "साइन अप"},
 "nav_dashboard": {"en": "Dashboard", "ta": "டாஷ்போர்டு", "hi": "डैशबोर्ड"},
 "nav_scholarships": {"en": "Scholarships", "ta": "உதவித்தொகைகள்", "hi": "छात्रवृत्तियाँ"},
 "nav_vault": {"en": "Document Vault", "ta": "ஆவணப் பெட்டகம்", "hi": "डॉक्यूमेंट वॉल्ट"},
 "nav_applications": {"en": "My Applications", "ta": "என் விண்ணப்பங்கள்", "hi": "मेरे आवेदन"},
 "nav_profile": {"en": "Profile", "ta": "சுயவிவரம்", "hi": "प्रोफ़ाइल"},
 "nav_logout": {"en": "Logout", "ta": "வெளியேறு", "hi": "लॉग आउट"},
 "hello": {"en": "Welcome back", "ta": "மீண்டும் வருக", "hi": "वापसी पर स्वागत है"},
 "matched": {"en": "Matched scholarships", "ta": "பொருந்தும் உதவித்தொகைகள்", "hi": "मेल खाती छात्रवृत्तियाँ"},
 "top_matches": {"en": "Your top matches", "ta": "உங்களுக்கு மிகப் பொருத்தமானவை", "hi": "आपके लिए सबसे उपयुक्त"},
 "deadlines": {"en": "Upcoming deadlines", "ta": "நெருங்கும் கடைசி தேதிகள்", "hi": "आगामी अंतिम तिथियाँ"},
 "notifications": {"en": "Notifications", "ta": "அறிவிப்புகள்", "hi": "सूचनाएँ"},
 "view_details": {"en": "View details", "ta": "விவரங்களைப் பார்", "hi": "विवरण देखें"},
 "apply_now": {"en": "Apply now", "ta": "இப்போது விண்ணப்பி", "hi": "अभी आवेदन करें"},
 "save": {"en": "Save", "ta": "சேமி", "hi": "सेव करें"},
 "eligible": {"en": "You are eligible", "ta": "நீங்கள் தகுதியானவர்", "hi": "आप पात्र हैं"},
 "not_eligible": {"en": "Not eligible yet", "ta": "இன்னும் தகுதி இல்லை", "hi": "अभी पात्र नहीं"},
 "checklist": {"en": "Document checklist", "ta": "ஆவணப் பட்டியல்", "hi": "दस्तावेज़ सूची"},
 "steps": {"en": "Step-by-step guidance", "ta": "படிப்படியான வழிகாட்டி", "hi": "चरण-दर-चरण मार्गदर्शन"},
 "ask_ai": {"en": "Ask ScholarMatch Assistant", "ta": "ScholarMatch உதவியாளரிடம் கேளுங்கள்", "hi": "ScholarMatch सहायक से पूछें"},
 "chat_hint": {"en": "Ask about eligibility, documents, deadlines…", "ta": "தகுதி, ஆவணங்கள், கடைசி தேதி பற்றி கேளுங்கள்…", "hi": "पात्रता, दस्तावेज़, अंतिम तिथि के बारे में पूछें…"},
 "send": {"en": "Send", "ta": "அனுப்பு", "hi": "भेजें"},
 "complete_profile": {"en": "Complete your profile", "ta": "உங்கள் சுயவிவரத்தை நிரப்புங்கள்", "hi": "अपनी प्रोफ़ाइल पूरी करें"},
}

def tr(key, lang):
    row = T.get(key)
    if not row:
        return key
    return row.get(lang) or row["en"]
