"""
chats/constants/glossary.py
Hospitality industry standard phrases and translation dictionaries (EN/RU/DE <-> TR).

Notes:
- No web research was conducted when preparing these translations; native speaker review is recommended.
- Data is declared as groups: one Turkish sentence + many source variants (formal, informal,
  without punctuation, short forms, typical guest chat style).
- All keys are normalized at import time with normalize_text(): lowercase, accents folded,
  punctuation removed, whitespace collapsed. So variants do NOT need "?" / "." duplicates.
- Room numbers / other numbers: use the T() template groups with "{n}" in the Turkish text.
- Public API:
    lookup_to_tr(text)              -> Optional[str]   (guest -> staff, any of EN/RU/DE -> TR)
    lookup_from_tr(text, lang)      -> Optional[str]   (staff -> guest, lang in en/ru/de)
    prepare_for_mt(text)            -> str             (clean text before sending to LibreTranslate)
    normalize_text(text)            -> str
  EXACT_MATCHES_TO_TR / EXACT_MATCHES_FROM_TR are still exported (keys are normalized).
"""

import re
import unicodedata
from difflib import get_close_matches
from typing import Dict, List, Optional, Tuple

# =====================================================================
# NORMALIZATION
# =====================================================================

_TR_MAP = str.maketrans({"ı": "i", "İ": "i", "ß": "ss", "ø": "o", "æ": "ae"})
_PUNCT_RE = re.compile(r"[^\w\s]", re.UNICODE)
_SPACE_RE = re.compile(r"\s+")
_REPEAT_RE = re.compile(r"(.)\1{2,}")
_NUM_RE = re.compile(r"\d+")


def _fold(text: str) -> str:
    """Lowercase + strip accents (ü->u, ş->s, é->e, й->и ...) consistently for keys and queries."""
    text = text.replace("İ", "i").replace("I", "i").translate(_TR_MAP).lower()
    text = unicodedata.normalize("NFKD", text)
    return "".join(ch for ch in text if not unicodedata.combining(ch))


def normalize_text(text: str, mask_numbers: bool = False) -> str:
    """Normalize a message for dictionary matching."""
    if not text:
        return ""
    text = _fold(text)
    text = text.replace("’", "").replace("'", "").replace("`", "")
    text = _PUNCT_RE.sub(" ", text.replace("_", " "))
    if mask_numbers:
        text = _NUM_RE.sub(" num ", text)
    return _SPACE_RE.sub(" ", text).strip()


# Politeness / filler words ignored in the second matching pass.
_FILLERS = {
    _fold(w) for w in (
        "please", "pls", "plz", "plss", "kindly", "hello", "hi", "hey", "dear", "sir", "madam", "excuse me",
        "bitte", "hallo", "guten tag", "entschuldigung",
        "пожалуйста", "здравствуйте", "привет", "извините", "будьте добры",
    )
}


def _strip_fillers(norm: str) -> str:
    tokens = [t for t in norm.split() if t not in _FILLERS]
    # remove two-word fillers
    joined = " ".join(tokens)
    for f in ("excuse me", "guten tag", "будьте добры"):
        joined = joined.replace(_fold(f), " ")
    return _SPACE_RE.sub(" ", joined).strip()


# Common guest chat abbreviations / typos -> standard word (applied on normalized tokens).
_ABBREVIATIONS = {
    "pls": "please", "plz": "please", "plss": "please", "pleas": "please", "plese": "please", "pliz": "please",
    "thx": "thanks", "tnx": "thanks", "thanx": "thanks", "ty": "thank you", "thankyou": "thank you",
    "rm": "room", "rooom": "room", "romm": "room",
    "u": "you", "ur": "your", "r": "are", "ya": "you",
    "wifi": "wi fi", "wi-fi": "wi fi", "wfi": "wi fi", "wify": "wi fi", "internet": "internet",
    "tmrw": "tomorrow", "tomorow": "tomorrow", "tommorow": "tomorrow",
    "towell": "towel", "towells": "towels", "toweles": "towels", "towl": "towel", "towls": "towels",
    "clen": "clean", "cleen": "clean", "cleaning": "cleaning",
    "resturant": "restaurant", "restarant": "restaurant", "restaurent": "restaurant",
    "brekfast": "breakfast", "breakfst": "breakfast", "breackfast": "breakfast", "bfast": "breakfast",
    "chekout": "check out", "checkout": "check out", "checkin": "check in", "chek": "check",
    "tv": "tv", "ac": "air conditioning", "a c": "air conditioning", "aircon": "air conditioning",
    "dont": "do not", "doesnt": "does not", "cant": "can not", "wont": "will not", "isnt": "is not",
    "im": "i am", "ive": "i have", "id": "i would", "whats": "what is", "wheres": "where is",
    "hav": "have", "wanna": "want to", "gonna": "going to", "gimme": "give me",
    "mnimbar": "minibar", "mini bar": "minibar",
    "taksi": "taxi", "taxy": "taxi",
    "blancket": "blanket", "pilow": "pillow", "pillo": "pillow",
    "tolet": "toilet", "toilette": "toilet", "shawer": "shower", "shower": "shower",
    "airconditioner": "air conditioner", "conditioner": "air conditioner",
    "hotwater": "hot water", "hot watter": "hot water",
}


def _expand_abbreviations(norm: str) -> str:
    norm = _REPEAT_RE.sub(r"\1", norm)  # "pleaseee" -> "please", "heeelp" -> "help"
    tokens = [_ABBREVIATIONS.get(t, t) for t in norm.split()]
    return _SPACE_RE.sub(" ", " ".join(tokens)).strip()


# =====================================================================
# DATA DECLARATION HELPERS
# =====================================================================

Group = Tuple[str, Tuple[str, ...]]


def G(tr: str, *variants: str) -> Group:
    """Exact group: Turkish sentence + source variants (EN/RU/DE, formal or informal)."""
    return (tr, variants)


def T(tr: str, *variants: str) -> Group:
    """Template group: Turkish text contains {n}; variants contain a literal number (e.g. 101)."""
    return (tr, variants)


# =====================================================================
# GUEST -> STAFF  (EN / RU / DE  ->  TR)
# =====================================================================

_GROUPS_TO_TR: List[Group] = [
    # ---------------------------------------------------------
    # 1. KARŞILAMA & PERSONEL / MİSAFİR TANITIMI
    # ---------------------------------------------------------
    G("Merhaba, hoş geldiniz. Ben Misafir İlişkileri departmanındanım. Size yardımcı olmaktan memnuniyet duyarım.",
      "hello, welcome. i am from guest relations, i would be happy to assist you.",
      "здравствуйте, добро пожаловать. я из отдела по связям с гостями, буду рад вам помочь.",
      "hallo, herzlich willkommen. ich bin von der gästebetreuung, ich helfe ihnen gerne weiter."),
    G("Merhaba, hoş geldiniz. Ben Misafir İlişkileri departmanından Adam. Size yardımcı olmaktan memnuniyet duyarım.",
      "hello, welcome. i am adam from guest relations, i would be happy to assist you."),
    G("Merhaba, ben 101 numaralı odadan Adam.",
      "hello its adam from room 101.", "hello it is adam from room 101."),
    G("Merhaba, ben belirtilen odanın misafiriyim.",
      "hello! i am a guest from room", "здравствуйте! я гость из номера", "hallo! ich bin ein gast aus zimmer"),
    G("Ben belirtilen odada kalıyorum.",
      "i am staying in a room", "i am staying in room", "я проживаю в номере", "ich wohne im zimmer"),
    T("Merhaba, ben {n} numaralı odadan.",
      "hello i am from room 101", "hi i am from room 101", "hello from room 101", "hi from room 101",
      "hi room 101", "hello room 101", "hi i am in room 101", "hello i am staying in room 101",
      "hello guest from room 101", "здравствуйте я из номера 101", "привет я из номера 101",
      "hallo ich bin aus zimmer 101", "hallo zimmer 101"),
    T("{n} numaralı odadayım.",
      "i am in room 101", "i am in the room 101", "my room is 101", "my room number is 101",
      "my room no is 101", "i stay in room 101", "я в номере 101", "мой номер 101",
      "ich bin in zimmer 101", "mein zimmer ist 101", "meine zimmernummer ist 101"),
    T("{n} numaralı oda.", "room 101", "rm 101", "room no 101", "room number 101", "номер 101", "zimmer 101"),
    G("Merhaba, adıma yapılmış bir rezervasyonum var.",
      "hello, i have a reservation under my name.",
      "здравствуйте, у меня забронирован номер на моё имя.",
      "hallo, ich habe eine reservierung auf meinen namen.",
      "i have a reservation", "i have booking", "i have a booking", "i booked a room",
      "у меня бронь", "у меня забронирован номер", "ich habe eine reservierung", "ich habe gebucht"),
    G("Merhaba, check-in yapmak istiyorum, lütfen.",
      "hello, i would like to check in, please.",
      "здравствуйте, я хотел бы зарегистрироваться на заселение, пожалуйста.",
      "hallo, ich möchte bitte einchecken.",
      "i want to check in", "i would like to check in", "check in please", "can i check in",
      "can we check in", "we want to check in", "we would like to check in", "i need to check in",
      "хочу заселиться", "мы хотим заселиться", "можно заселиться", "ich möchte einchecken",
      "wir möchten einchecken", "können wir einchecken"),
    G("İngilizce konuşuyor musunuz?",
      "do you speak english?", "вы говорите по-английски?", "sprechen sie englisch?",
      "english?", "you speak english", "anyone speak english", "does anyone speak english",
      "говорите по английски", "sprechen sie englisch"),
    G("Lütfen biraz yavaş konuşabilir misiniz?",
      "can you speak slowly, please?", "не могли бы вы говорить медленнее, пожалуйста?",
      "könnten sie bitte langsamer sprechen?",
      "speak slowly", "slowly please", "please speak slowly", "can you speak slower",
      "говорите медленнее", "langsamer bitte"),
    G("Anlamadım, lütfen tekrar eder misiniz?",
      "i do not understand, can you repeat please?", "я не понимаю, не могли бы вы повторить?",
      "ich verstehe nicht, könnten sie das bitte wiederholen?",
      "i dont understand", "i do not understand", "sorry i dont understand", "can you repeat",
      "pardon", "sorry what", "what did you say", "repeat please", "не понимаю", "повторите",
      "ich verstehe nicht", "wie bitte", "noch einmal bitte"),
    G("Merhaba.", "hello", "hi", "hey", "hello there", "hi there", "здравствуйте", "привет", "hallo", "guten tag"),
    G("Merhaba, biri var mı?", "hello is anyone there", "hi anyone there", "anybody there", "is someone there",
      "есть кто нибудь", "есть тут кто", "ist da jemand"),
    G("Merhaba, yardıma ihtiyacım var.",
      "hello i need help", "hi i need help", "i need help", "need help", "help please", "can you help me",
      "can someone help me", "could you help me", "hello can someone help", "i need assistance",
      "i need some help", "помогите", "мне нужна помощь", "можете помочь", "мне нужна ваша помощь",
      "ich brauche hilfe", "können sie mir helfen", "hilfe bitte"),
    G("Tünaydın.", "good afternoon", "добрый день", "guten tag"),
    G("İyi akşamlar.", "good evening", "добрый вечер", "guten abend"),

    # ---------------------------------------------------------
    # 2. HOUSEKEEPING (TEMİZLİK & ODA İHTİYAÇLARI)
    # ---------------------------------------------------------
    G("Odayı temizleyebilir misiniz lütfen?",
      "can you please clean the room", "не могли бы вы убрать номер, пожалуйста?",
      "können sie bitte das zimmer reinigen?",
      "clean the room please", "please clean my room", "can you clean my room", "can you clean the room",
      "could you clean the room", "room cleaning please", "i need room cleaning", "need cleaning",
      "clean room", "please clean room", "can we get the room cleaned", "can housekeeping come",
      "housekeeping please", "send housekeeping", "room service clean", "make up room please",
      "make up the room", "can you make up my room", "уберите номер", "уберите в номере",
      "можно уборку", "нужна уборка", "уборку в номер", "bitte zimmer reinigen", "zimmer reinigen bitte",
      "zimmerreinigung bitte", "ich brauche zimmerreinigung"),
    G("Havlu alabilir miyim lütfen?",
      "can i get some towels please", "можно мне полотенца, пожалуйста?",
      "kann ich bitte einige handtücher haben?",
      "i need towels", "need towels", "towels please", "towel please", "can i have towels",
      "can we have towels", "can we get more towels", "i need more towels", "more towels please",
      "extra towels please", "extra towel", "bring towels", "bring me towels", "send towels",
      "can you bring towels", "we need towels", "no towels", "i want towels", "i want a towel",
      "принесите полотенца", "нужны полотенца", "можно ещё полотенец", "нужно полотенце",
      "ich brauche handtücher", "handtücher bitte", "noch handtücher bitte", "wir brauchen handtücher"),
    G("Minibarı doldurabilir misiniz lütfen?",
      "can you fill the minibar please", "не могли бы вы пополнить мини-бар, пожалуйста?",
      "können sie bitte die minibar auffüllen?",
      "refill minibar", "minibar refill please", "minibar is empty", "the minibar is empty",
      "please fill minibar", "fill the minibar", "can you refill the minibar", "minibar please",
      "пополните минибар", "мини бар пустой", "минибар пустой", "minibar ist leer", "minibar auffüllen bitte"),
    G("Odaya tuvalet kağıdı getirebilir misiniz?",
      "could you bring some toilet paper to the room?", "можно принести в номер туалетную бумагу?",
      "könnten sie bitte toilettenpapier aufs zimmer bringen?",
      "i need toilet paper", "toilet paper please", "no toilet paper", "we need toilet paper",
      "can i get toilet paper", "bring toilet paper", "out of toilet paper", "toilet paper finished",
      "нужна туалетная бумага", "закончилась туалетная бумага", "ich brauche toilettenpapier",
      "toilettenpapier bitte", "kein toilettenpapier"),
    G("Lütfen odaya iki havlu daha getirebilir misiniz?",
      "could you please bring two more towels?", "bring two more towels", "two more towels please",
      "we need two more towels", "2 more towels please"),
    G("Odaya su getirebilir misiniz?",
      "could you bring some water to the room?", "water please", "i need water", "bring water please",
      "can i get water", "can i have water", "bottled water please", "need water in the room",
      "принесите воды", "нужна вода", "можно воды", "wasser bitte", "ich brauche wasser"),
    G("Ekstra bir battaniye isteyebilir miyim?",
      "can i ask for an extra blanket?", "i need a blanket", "extra blanket please", "blanket please",
      "can i get a blanket", "can we have another blanket", "more blankets please", "i am cold need blanket",
      "нужно одеяло", "можно ещё одеяло", "дополнительное одеяло", "ich brauche eine decke",
      "noch eine decke bitte", "zusätzliche decke"),
    G("Lütfen ekstra bir yastık getirebilir misiniz?",
      "could you bring an extra pillow, please?", "можно ещё одну подушку, пожалуйста?",
      "könnten sie bitte ein zusätzliches kissen bringen?",
      "extra pillow please", "i need a pillow", "i need another pillow", "can i get more pillows",
      "more pillows please", "pillow please", "another pillow", "two more pillows", "bring pillows",
      "нужна подушка", "ещё подушку", "ещё подушки", "ich brauche ein kissen", "noch ein kissen bitte"),
    G("Oda çok soğuk, ısıtmayı kontrol edebilir misiniz?",
      "the room is very cold, can you check the heating?", "в номере очень холодно, можете проверить отопление?",
      "im zimmer ist es sehr kalt, können sie die heizung überprüfen?",
      "room is cold", "my room is cold", "the room is too cold", "its cold in the room", "it is cold in my room",
      "heating not working", "heater not working", "the heating is not working", "no heating", "heater broken",
      "в номере холодно", "холодно в номере", "не работает отопление", "батарея холодная",
      "zimmer ist kalt", "heizung funktioniert nicht", "es ist kalt im zimmer"),
    G("Oda çok sıcak, klimayı kontrol edebilir misiniz?",
      "the room is too hot, can you check the air conditioning?",
      "в номере очень жарко, можете проверить кондиционер?",
      "im zimmer ist es sehr warm, können sie die klimaanlage überprüfen?",
      "room is hot", "my room is hot", "the room is too hot", "its hot in the room", "it is hot in my room",
      "ac not cooling", "air conditioning not cooling", "the ac is not cooling", "ac too hot",
      "в номере жарко", "жарко в номере", "кондиционер не охлаждает", "zimmer ist heiß", "zimmer ist zu warm",
      "klimaanlage kühlt nicht"),
    G("Banyoda sıcak su yok.",
      "there is no hot water in the bathroom.", "в ванной нет горячей воды.",
      "im badezimmer gibt es kein warmes wasser.",
      "no hot water", "there is no hot water", "hot water not working", "no warm water", "the water is cold",
      "water is not hot", "shower is cold", "cold water only", "нет горячей воды", "горячей воды нет",
      "вода холодная", "kein warmes wasser", "kein heißes wasser", "das wasser ist kalt"),
    G("Televizyon çalışmıyor, yardımcı olabilir misiniz?",
      "the tv is not working, can you help?", "телевизор не работает, можете помочь?",
      "der fernseher funktioniert nicht, können sie helfen?",
      "tv not working", "tv does not work", "the tv doesnt work", "my tv is not working", "tv broken",
      "no signal on tv", "tv has no signal", "tv problem", "tv remote not working", "remote not working",
      "телевизор не работает", "не работает телевизор", "нет сигнала на телевизоре", "fernseher geht nicht",
      "fernseher funktioniert nicht", "kein signal am fernseher"),
    G("Odamda internet bağlantısı yok.",
      "there is no internet connection in my room.", "в моем номере нет интернета.",
      "in meinem zimmer gibt es keine internetverbindung.",
      "no internet", "no wifi", "no wi fi", "wifi not working", "wi fi not working", "internet not working",
      "the internet is not working", "wifi is not working in my room", "wifi problem", "internet problem",
      "cant connect to wifi", "can not connect to wifi", "wifi does not work", "wifi is slow", "internet is slow",
      "нет интернета", "не работает интернет", "не работает wi fi", "не работает вайфай", "нет вайфая",
      "kein internet", "kein wlan", "wlan funktioniert nicht", "internet funktioniert nicht"),
    G("Lütfen yarın sabaha kadar odayı rahatsız etmeyin.",
      "please do not disturb the room until tomorrow morning.",
      "пожалуйста, не беспокойте номер до завтрашнего утра.",
      "bitte stören sie das zimmer bis morgen früh nicht.",
      "do not disturb", "dont disturb", "please do not disturb", "do not disturb until tomorrow",
      "no disturb please", "не беспокоить", "не беспокойте пожалуйста", "bitte nicht stören", "nicht stören"),
    G("Bugün oda temizliğine ihtiyacımız yok, teşekkürler.",
      "we do not need housekeeping today, thank you.", "сегодня уборка не нужна, спасибо.",
      "wir benötigen heute keine zimmerreinigung, danke.",
      "no cleaning today", "no housekeeping today", "no need to clean today", "dont clean today",
      "do not clean the room today", "we dont need cleaning", "i dont need cleaning today", "skip cleaning today",
      "no room cleaning please", "сегодня не убирайте", "уборка не нужна", "не нужно убирать",
      "heute keine reinigung", "keine reinigung heute", "bitte heute nicht reinigen"),
    G("Çarşafları değiştirebilir misiniz, lütfen?",
      "can you change the bed sheets, please?", "можете поменять постельное белье, пожалуйста?",
      "könnten sie bitte die bettwäsche wechseln?",
      "change the sheets", "change sheets please", "change bed linen", "new bed sheets please",
      "i need clean sheets", "change the bedding", "поменяйте постельное бельё", "смените бельё",
      "bettwäsche wechseln bitte", "frische bettwäsche bitte"),
    G("Odada bir böcek var.",
      "there is an insect in the room.", "в номере насекомое.", "im zimmer ist ein insekt.",
      "there is a bug in my room", "bug in the room", "insect in room", "there is a cockroach", "cockroach in the room",
      "there are ants in the room", "ants in the room", "mosquito in the room", "there are mosquitoes",
      "a spider in my room", "there is a fly", "в номере жук", "в номере тараканы", "в номере муравьи",
      "в номере комары", "ein käfer im zimmer", "ameisen im zimmer", "mücken im zimmer"),
    G("Odada kötü bir koku var.",
      "there is a bad smell in the room", "bad smell in the room", "the room smells bad", "my room smells",
      "smells bad in my room", "the room stinks", "bad odor in room", "в номере плохо пахнет",
      "неприятный запах в номере", "zimmer riecht schlecht", "schlechter geruch im zimmer"),
    G("Bir saç kurutma makinesi alabilir miyim?",
      "can i get a hairdryer", "hair dryer please", "i need a hair dryer", "no hair dryer in the room",
      "hairdryer is not working", "hair dryer not working", "нужен фен", "принесите фен", "фен не работает",
      "ich brauche einen föhn", "föhn bitte", "kein föhn im zimmer"),
    G("Bir ütü ve ütü masası alabilir miyim?",
      "can i get an iron", "i need an iron", "iron please", "iron and ironing board please",
      "can i borrow an iron", "нужен утюг", "принесите утюг", "ich brauche ein bügeleisen", "bügeleisen bitte"),
    G("Terlik alabilir miyim?",
      "can i get slippers", "slippers please", "i need slippers", "нужны тапочки", "принесите тапочки",
      "ich brauche hausschuhe", "hausschuhe bitte"),
    G("Diş fırçası ve diş macunu alabilir miyim?",
      "i need a toothbrush", "toothbrush and toothpaste please", "can i get a toothbrush", "toothpaste please",
      "нужна зубная щётка", "нужна зубная щетка", "зубная паста пожалуйста", "ich brauche eine zahnbürste",
      "zahnbürste und zahnpasta bitte"),
    G("Şampuan ve duş jeli alabilir miyim?",
      "i need shampoo", "shampoo please", "no shampoo", "shower gel please", "we need shampoo and shower gel",
      "нужен шампунь", "закончился шампунь", "ich brauche shampoo", "shampoo bitte", "duschgel bitte"),
    G("Ekstra yatak alabilir miyim?",
      "can i get an extra bed", "extra bed please", "we need an extra bed", "we need one more bed",
      "can you add a bed to the room", "нужна дополнительная кровать", "дополнительную кровать пожалуйста",
      "wir brauchen ein zusätzliches bett", "extrabett bitte", "zustellbett bitte"),
    G("Bebek yatağı alabilir miyim?",
      "can i get a baby cot", "baby cot please", "i need a crib", "crib please", "we need a baby bed",
      "baby bed please", "нужна детская кроватка", "детскую кроватку пожалуйста",
      "wir brauchen ein babybett", "babybett bitte", "kinderbett bitte"),
    G("Priz adaptörü / şarj aleti alabilir miyim?",
      "i need a power adapter", "do you have an adapter", "do you have a charger", "can i borrow a charger",
      "i need a phone charger", "adapter please", "нужен переходник", "есть зарядка", "нужна зарядка для телефона",
      "ich brauche einen adapter", "haben sie ein ladegerät", "steckdosenadapter bitte"),
    G("Duştaki su akmıyor / duş çalışmıyor.",
      "the shower is not working", "shower not working", "no water in the shower", "shower is broken",
      "the shower does not work", "душ не работает", "нет воды в душе", "dusche funktioniert nicht",
      "kein wasser in der dusche"),
    G("Tuvalet tıkandı, yardımcı olabilir misiniz?",
      "the toilet is blocked", "toilet is clogged", "toilet blocked", "the toilet does not flush",
      "toilet not flushing", "toilet is broken", "toilet problem", "унитаз засорился", "засор в туалете",
      "унитаз не смывает", "toilette ist verstopft", "toilette spült nicht"),
    G("Lavabo / banyo gideri tıkalı.",
      "the sink is blocked", "sink is clogged", "the drain is blocked", "water is not draining",
      "bathroom drain blocked", "раковина засорилась", "вода не уходит", "waschbecken ist verstopft",
      "wasser läuft nicht ab"),
    G("Odadaki ışık çalışmıyor.",
      "the light is not working", "light not working", "lamp is not working", "no light in the room",
      "lights are not working", "the bulb is broken", "light bulb is broken", "no electricity in the room",
      "no power in the room", "нет света в номере", "не работает свет", "лампочка перегорела",
      "kein licht im zimmer", "licht funktioniert nicht", "kein strom im zimmer"),
    G("Oda kapı kartı çalışmıyor.",
      "my key card is not working", "key card not working", "the key card does not work", "keycard not working",
      "card does not open the door", "i can not open the door", "i cant open my door", "cant open the room",
      "door wont open", "the door is locked", "i am locked out", "locked out of my room",
      "карта не работает", "ключ не работает", "не могу открыть дверь", "не открывается дверь",
      "schlüsselkarte funktioniert nicht", "ich komme nicht ins zimmer", "tür geht nicht auf"),
    G("Balkon kapısı açılmıyor / kilitli.",
      "the balcony door is stuck", "balcony door does not open", "i cant open the balcony door",
      "балконная дверь не открывается", "balkontür geht nicht auf"),
    G("Odadaki sesi / gürültüyü duyuyorum, yardımcı olabilir misiniz?",
      "there is a lot of noise", "it is very noisy", "too much noise", "very loud outside", "noise from outside",
      "very loud music", "the music is too loud", "очень шумно", "слишком шумно", "громкая музыка",
      "es ist sehr laut", "zu laut", "laute musik"),
    G("Su kaçağı var.",
      "there is a water leak", "water is leaking", "leak in the bathroom", "the ceiling is leaking",
      "water on the floor", "the pipe is leaking", "протечка воды", "течёт вода", "течет вода", "вода на полу",
      "wasser läuft aus", "wasserleck im bad", "wasser auf dem boden"),
    G("Klima çalışmıyor, kontrol edebilir misiniz?",
      "the air conditioner is not working", "ac not working", "air conditioning not working", "ac is broken",
      "the ac does not work", "air conditioner is making noise", "ac is noisy", "ac is leaking",
      "кондиционер не работает", "кондиционер сломан", "кондиционер шумит", "klimaanlage funktioniert nicht",
      "klimaanlage ist kaputt", "klimaanlage ist laut"),
    G("Minibar çalışmıyor / soğutmuyor.",
      "the minibar is not cold", "minibar not cooling", "the fridge is not working", "fridge not cold",
      "минибар не холодный", "холодильник не работает", "minibar kühlt nicht", "kühlschrank funktioniert nicht"),
    G("Su ısıtıcısı / çay kahve seti alabilir miyim?",
      "can i get a kettle", "i need a kettle", "kettle please", "tea and coffee please", "coffee and tea set",
      "нужен чайник", "принесите чайник", "ich brauche einen wasserkocher", "wasserkocher bitte"),

    # ---------------------------------------------------------
    # 3. F&B VE RESTORAN (YEME İÇME)
    # ---------------------------------------------------------
    G("Alakart restoran için rezervasyon yapabilir miyiz, lütfen?",
      "can we book the alacarte please?", "can we book the a la carte please?",
      "можем ли мы забронировать а ля карт, пожалуйста?",
      "können wir bitte das à-la-carte-restaurant reservieren?",
      "i want to book alacarte", "book a la carte", "alacarte reservation", "a la carte reservation please",
      "i would like to reserve the a la carte restaurant", "can i reserve alacarte", "can i book a la carte",
      "book a table at the a la carte", "reservation for a la carte", "alacarte booking",
      "хочу забронировать а ля карт", "забронируйте а ля карт", "резервация а ля карт",
      "à la carte reservieren", "alacarte reservieren", "ich möchte das a la carte reservieren"),
    G("Kahvaltı saat kaçta?",
      "what time is breakfast?", "во сколько завтрак?", "um wie viel uhr ist das frühstück?",
      "breakfast time", "breakfast time?", "when is breakfast", "when does breakfast start",
      "what time is the breakfast", "what time breakfast", "breakfast hours", "when breakfast",
      "what time does breakfast open", "what time does breakfast start", "до скольки завтрак",
      "когда завтрак", "время завтрака", "когда начинается завтрак", "wann ist frühstück",
      "wann gibt es frühstück", "frühstückszeit", "wann beginnt das frühstück"),
    G("Öğle yemeği saat kaçta?",
      "what time is lunch", "lunch time", "when is lunch", "lunch hours", "when does lunch start",
      "во сколько обед", "когда обед", "время обеда", "wann ist mittagessen", "mittagessen zeit"),
    G("Akşam yemeği saat kaçta?",
      "what time is dinner", "dinner time", "when is dinner", "dinner hours", "when does dinner start",
      "what time is the dinner", "во сколько ужин", "когда ужин", "время ужина", "wann ist abendessen",
      "abendessen zeit", "wann gibt es abendessen"),
    G("Restoran nerede?",
      "where is the restaurant?", "где ресторан?", "wo ist das restaurant?",
      "where is restaurant", "restaurant where", "where can i eat", "where is the main restaurant",
      "where is the dining room", "как пройти в ресторан", "где можно поесть", "wo kann ich essen",
      "wo ist das hauptrestaurant"),
    G("Saat 20.00'de iki kişilik bir masa alabilir miyim?",
      "can i have a table for two at 8 pm?", "можно столик на двоих в 20:00?",
      "kann ich um 20 uhr einen tisch für zwei personen haben?",
      "table for two at 8", "table for 2 at 8 pm", "table for two at 8pm", "a table for two at 8 please",
      "столик на двоих на 8 вечера", "tisch für zwei um 20 uhr"),
    G("Bir masa rezervasyonu yapmak istiyorum.",
      "i want to book a table", "i would like to book a table", "can i reserve a table", "table reservation please",
      "can we reserve a table", "i need a table reservation", "reserve a table", "хочу забронировать столик",
      "можно забронировать столик", "забронируйте столик", "ich möchte einen tisch reservieren",
      "tisch reservieren bitte", "können wir einen tisch reservieren"),
    G("Kahvaltı oda fiyatına dahil mi?",
      "is the breakfast included in my room price?", "входит ли завтрак в стоимость номера?",
      "ist das frühstück im zimmerpreis inbegriffen?",
      "is breakfast included", "breakfast included", "is breakfast free", "is breakfast included in the price",
      "do we get breakfast", "включён ли завтрак", "завтрак включен", "завтрак входит в стоимость",
      "ist frühstück inklusive", "frühstück inklusive"),
    G("Her şey dahil mi?",
      "is it all inclusive", "is this all inclusive", "all inclusive?", "is everything included",
      "is this included", "is it included", "is it free", "is it free of charge", "do we have to pay",
      "do i have to pay", "is it extra", "is it an extra charge", "всё включено", "это включено",
      "это бесплатно", "нужно платить", "ist das inklusive", "ist das kostenlos", "muss ich bezahlen",
      "kostet das extra"),
    G("Vejetaryen menünüz var mı?",
      "do you have a vegetarian menu?", "у вас есть вегетарианское меню?", "haben sie ein vegetarisches menü?",
      "vegetarian food", "vegetarian options", "do you have vegetarian food", "any vegetarian options",
      "i am vegetarian", "vegan options", "do you have vegan food", "i am vegan", "вегетарианская еда",
      "я вегетарианец", "есть веганское меню", "vegetarisches essen", "ich bin vegetarier", "veganes essen"),
    G("Gluten alerjim var, ne yiyebilirim?",
      "i have a gluten allergy, what can i eat?", "у меня аллергия на глютен, что я могу есть?",
      "ich habe eine glutenallergie, was kann ich essen?",
      "gluten free food", "gluten free options", "i am gluten intolerant", "i can not eat gluten", "celiac",
      "i have celiac disease", "без глютена", "безглютеновое меню", "glutenfrei", "glutenfreies essen",
      "ich vertrage kein gluten"),
    G("Alerjim var, yemeklerde hangi içerikler var?",
      "i have an allergy", "i am allergic to nuts", "nut allergy", "allergic to peanuts", "i have a food allergy",
      "lactose free", "i am lactose intolerant", "milk allergy", "egg allergy", "seafood allergy",
      "у меня аллергия", "аллергия на орехи", "аллергия на лактозу", "ich habe eine allergie",
      "ich bin allergisch gegen nüsse", "laktoseintoleranz", "laktosefrei"),
    G("Oda servisi sipariş etmek istiyorum, lütfen.",
      "i would like to order room service, please.", "я хотел бы заказать обслуживание в номер, пожалуйста.",
      "ich möchte bitte room service bestellen.",
      "room service", "room service please", "i want room service", "i want to order room service",
      "can i order room service", "can i order food to the room", "can i get food in my room",
      "food to the room please", "i want to order food", "order food", "menu please", "room service menu",
      "do you have room service", "is there room service", "рум сервис", "заказать еду в номер",
      "обслуживание в номер", "хочу заказать еду", "можно меню", "roomservice", "essen aufs zimmer",
      "ich möchte essen bestellen", "haben sie zimmerservice"),
    G("Oda hesabımı alabilir miyim, lütfen?",
      "can i get the bill for my room, please?", "можно счет за номер, пожалуйста?",
      "kann ich bitte die rechnung für mein zimmer haben?",
      "my bill please", "the bill please", "bill please", "can i see my bill", "can i have my bill",
      "i want to see my bill", "i need my invoice", "invoice please", "счёт пожалуйста", "мой счёт",
      "можно счёт", "die rechnung bitte", "meine rechnung bitte"),
    G("Yüzme havuzu şu an açık mı?",
      "is the swimming pool open now?", "открыт ли сейчас бассейн?", "ist das schwimmbad jetzt geöffnet?",
      "is the pool open", "pool open?", "is pool open now", "pool hours", "when does the pool open",
      "when does the pool close", "what time is the pool open", "pool opening hours", "when is the pool open",
      "бассейн открыт", "когда открывается бассейн", "до скольки бассейн", "время работы бассейна",
      "ist der pool offen", "wann öffnet der pool", "wann schließt der pool", "poolzeiten"),
    G("Bar saat kaçta kapanıyor?",
      "when does the bar close?", "во сколько закрывается бар?", "wann schließt die bar?",
      "bar closing time", "what time does the bar close", "what time is the bar open", "bar opening hours",
      "is the bar open", "bar open?", "when does the bar open", "до скольки работает бар", "бар открыт",
      "wann öffnet die bar", "ist die bar offen"),
    G("Plaj havlusu alabilir miyim?",
      "can i get a beach towel", "beach towels", "where can i get beach towels", "pool towel please",
      "pool towels", "i need a pool towel", "where do i get towels for the pool", "towel card",
      "пляжное полотенце", "где взять полотенце для бассейна", "полотенце для бассейна",
      "strandtuch bitte", "poolhandtuch", "wo bekomme ich strandhandtücher"),
    G("Plaj nerede / plaja nasıl giderim?",
      "where is the beach", "how do i get to the beach", "how to get to the beach", "beach where",
      "is there a private beach", "где пляж", "как пройти на пляж", "wo ist der strand",
      "wie komme ich zum strand"),
    G("Spa ve masaj için randevu almak istiyorum.",
      "i want to book a massage", "can i book a massage", "massage please", "spa reservation",
      "spa booking", "i would like a massage", "how much is a massage", "spa price list",
      "хочу записаться на массаж", "запись на массаж", "забронировать спа", "сколько стоит массаж",
      "ich möchte eine massage buchen", "massage buchen", "spa reservierung", "was kostet eine massage"),
    G("Spa / hamam / sauna saat kaçta açılıyor?",
      "what time does the spa open", "spa opening hours", "is the spa open", "when does the spa open",
      "sauna hours", "turkish bath hours", "hammam hours", "is the sauna open", "когда открывается спа",
      "время работы спа", "спа открыто", "wann öffnet das spa", "ist die sauna geöffnet"),
    G("Doğum günü pastası / süsleme ayarlayabilir misiniz?",
      "can you arrange a birthday cake", "birthday cake please", "it is my birthday", "its my wifes birthday",
      "its my husbands birthday", "can you decorate the room", "room decoration please", "honeymoon decoration",
      "we are on honeymoon", "anniversary decoration", "торт на день рождения", "у меня день рождения",
      "украшение номера", "мы в свадебном путешествии", "geburtstagstorte bitte", "ich habe geburtstag",
      "zimmerdekoration", "wir sind in den flitterwochen"),

    # ---------------------------------------------------------
    # 4. ÖNBÜRO, ÇIKIŞ & KAYIP EŞYA
    # ---------------------------------------------------------
    G("Merhaba, bugün 101 numaralı odadan çıkış yaptım. Odada eşyalarımı unuttum. Kontrol edebilir misiniz, lütfen?",
      "hello, today i checked out from room 101, i forgot my stuff in the room. can you please check?",
      "hello, today i checked out from room 101, i forgot my things in the room. can you please check?",
      "здравствуйте, сегодня я выехал из номера 101 и забыл свои вещи. не могли бы вы проверить, пожалуйста?",
      "hallo, ich habe heute aus zimmer 101 ausgecheckt und meine sachen vergessen. könnten sie bitte nachsehen?"),
    T("Merhaba, {n} numaralı odadan çıkış yaptım. Odada eşyalarımı unuttum. Kontrol edebilir misiniz, lütfen?",
      "i checked out from room 101 and forgot my things", "i forgot my stuff in room 101",
      "i left my things in room 101", "hello i left something in room 101 please check",
      "i forgot something in room 101", "i was in room 101 and forgot my stuff",
      "я забыл вещи в номере 101", "я забыла вещи в номере 101", "забыл вещи в номере 101",
      "ich habe sachen in zimmer 101 vergessen", "ich habe etwas in zimmer 101 vergessen"),
    G("Eşyamı odada unuttum, kontrol edebilir misiniz?",
      "i forgot my stuff in the room", "i forgot something in the room", "i left my things in the room",
      "i left something in my room", "i lost my phone", "i lost my wallet", "i lost my bag", "i lost my ring",
      "i lost my glasses", "i think i lost my phone", "lost and found", "where is lost and found",
      "did you find my phone", "did you find my wallet", "i forgot my phone in the room", "i forgot my charger",
      "я забыл вещи в номере", "я забыла вещи в номере", "я потерял телефон", "я потеряла телефон",
      "я потерял кошелёк", "потеряла сумку", "бюро находок", "ich habe sachen im zimmer vergessen",
      "ich habe mein handy verloren", "ich habe meine geldbörse verloren", "fundbüro"),
    G("Bagajlarımızı resepsiyona bırakabilir miyiz?",
      "can we leave our luggage at the reception?", "можем ли мы оставить наш багаж на ресепшене?",
      "können wir unser gepäck an der rezeption lassen?",
      "can i leave my luggage", "can i leave my bags", "can we leave our bags", "luggage storage",
      "can you keep our luggage", "store luggage please", "left luggage", "luggage room",
      "can i leave my suitcase", "где оставить багаж", "камера хранения", "можно оставить чемодан",
      "gepäckaufbewahrung", "können wir das gepäck lassen", "kann ich meinen koffer lassen"),
    G("Bagajlarımı odadan alabilir misiniz?",
      "can you pick up my luggage", "can someone take my luggage", "luggage pick up from room",
      "i need help with my luggage", "i need help with my bags", "can you send a porter", "porter please",
      "bellboy please", "send someone for the luggage", "помогите с багажом", "нужен носильщик",
      "заберите багаж из номера", "gepäckträger bitte", "können sie mein gepäck abholen"),
    G("Geç çıkış için odamın süresini uzatabilir miyim?",
      "can i extend my room for a late check-out?",
      "late check out", "late checkout please", "can i have late check out", "can we have a late check out",
      "i want late check out", "can i check out later", "can i stay longer", "can we stay until 3 pm",
      "can i extend my stay", "i want to extend my stay", "позднее выселение", "поздний выезд пожалуйста",
      "можно выехать позже", "хочу продлить проживание", "später check out", "spätes check out",
      "können wir länger bleiben", "aufenthalt verlängern"),
    G("Geç çıkış ücreti ne kadar?",
      "how much is a late check out?", "сколько стоит поздний выезд?", "wie viel kostet ein später check-out?",
      "late check out price", "late checkout fee", "how much for late check out", "price for late checkout",
      "is late checkout free", "цена позднего выезда", "поздний выезд сколько стоит", "preis für späten check out"),
    G("Erken giriş (early check-in) yapabilir miyim?",
      "early check in", "can i check in early", "can we check in early", "early check in possible",
      "is early check in possible", "is the room ready", "is my room ready", "when will my room be ready",
      "can i get my room now", "ранний заезд", "можно заселиться раньше", "номер готов",
      "когда будет готов номер", "früher check in", "ist das zimmer fertig", "wann ist mein zimmer fertig"),
    G("Giriş (check-in) saati kaçta?",
      "what time is check in", "check in time", "when can i check in", "check in time?", "when is check in",
      "во сколько заселение", "время заселения", "когда можно заселиться", "wann ist check in",
      "check in zeit", "ab wann kann ich einchecken"),
    G("Çıkış saati kaçta?",
      "what time is check-out?", "во сколько выезд из номера?", "um wie viel uhr ist der check-out?",
      "check out time", "checkout time", "when is check out", "when do we need to leave",
      "what time do we have to leave the room", "what time is checkout", "время выезда", "во сколько выселение",
      "до скольки выезд", "wann ist check out", "check out zeit", "bis wann muss ich auschecken"),
    G("Check-out yapmak istiyorum.",
      "i want to check out", "i would like to check out", "check out please", "we want to check out",
      "i am leaving today", "we are leaving", "can i check out now", "i am checking out",
      "хочу выехать", "мы выезжаем", "хотим выселиться", "оформите выезд", "ich möchte auschecken",
      "wir reisen ab", "wir möchten auschecken"),
    G("Lütfen bir fiş alabilir miyim?",
      "can i get a receipt, please?", "можно чек, пожалуйста?", "kann ich bitte eine quittung bekommen?",
      "receipt please", "i need a receipt", "i need an invoice", "can i have the receipt", "give me receipt",
      "чек пожалуйста", "нужен чек", "нужен счёт фактура", "quittung bitte", "ich brauche eine quittung"),
    G("Kredi kartıyla ödeme yapabilir miyim?",
      "can i pay by credit card?", "можно оплатить картой?", "kann ich mit kreditkarte bezahlen?",
      "do you accept credit card", "can i pay with card", "card payment", "do you take cards",
      "can i pay by card", "pay by card", "can i pay cash", "can i pay in cash", "do you accept euro",
      "can i pay in euros", "do you accept dollars", "можно картой", "принимаете карты", "можно наличными",
      "можно оплатить в евро", "kann ich mit karte zahlen", "kartenzahlung", "kann ich bar zahlen",
      "nehmen sie euro"),
    G("Hesabımda bir hata olduğunu düşünüyorum.",
      "i think there is a mistake on my bill.", "я думаю, в счёте есть ошибка.",
      "ich glaube, auf meiner rechnung ist ein fehler.",
      "mistake in my bill", "there is a mistake in the bill", "wrong charge on my bill", "i was charged twice",
      "i did not order this", "i did not use the minibar", "i didnt take anything from the minibar",
      "the bill is wrong", "wrong amount", "ошибка в счёте", "неправильный счёт", "я этого не заказывал",
      "с меня списали дважды", "ich habe das nicht bestellt", "rechnung ist falsch", "doppelt berechnet"),
    G("Sabah saat 06.00'da havalimanına bir taksi çağırabilir misiniz?",
      "can you call me a taxi to the airport at 6 am?", "можете вызвать такси в аэропорт на 6 утра?",
      "können sie mir um 6 uhr morgens ein taxi zum flughafen rufen?",
      "taxi to the airport at 6", "taxi to airport at 6 am", "taxi at 6 am please", "taxi tomorrow at 6 am"),
    G("Havalimanı transferi istiyorum.",
      "i need an airport transfer", "airport transfer please", "i want a transfer to the airport",
      "how much is the airport transfer", "airport shuttle", "is there a shuttle to the airport",
      "do you have airport transfer", "transfer to airport", "how can i get to the airport",
      "нужен трансфер в аэропорт", "трансфер в аэропорт", "сколько стоит трансфер", "есть шаттл в аэропорт",
      "flughafentransfer", "ich brauche einen transfer zum flughafen", "gibt es einen shuttle zum flughafen"),
    G("Pasaportumu odada unuttum.",
      "i left my passport in the room.", "я оставил паспорт в номере.", "ich habe meinen reisepass im zimmer vergessen.",
      "i forgot my passport", "my passport is in the room", "passport left in room", "забыл паспорт в номере",
      "забыла паспорт", "reisepass vergessen"),
    G("Oda anahtarımı kaybettim.",
      "i lost my room key.", "я потерял ключ от номера.", "ich habe meinen zimmerschlüssel verloren.",
      "lost my key", "i lost my key card", "lost my room card", "i need a new key", "i need a new key card",
      "need new card", "потерял ключ", "потеряла ключ", "потерял карту от номера", "нужна новая карта",
      "schlüssel verloren", "ich brauche eine neue schlüsselkarte", "zimmerkarte verloren"),
    G("Bir kasa kutusu alabilir miyim?",
      "can i have a safe deposit box?", "можно ли арендовать сейф?", "kann ich ein schließfach haben?",
      "safe deposit box", "do you have a safe", "is there a safe", "is there a safe in the room",
      "where is the safe", "i need a safe", "есть сейф", "где сейф", "нужен сейф", "gibt es einen safe",
      "wo ist der safe", "ich brauche ein schließfach"),
    G("Daha uzun kalmak istiyorum, ek geceleme yapabilir miyim?",
      "i want to stay one more night", "can i add one more night", "extra night please", "can we stay another night",
      "can i stay for two more nights", "extend by one night", "хочу остаться ещё на одну ночь",
      "можно продлить на сутки", "ещё одну ночь", "ich möchte eine nacht länger bleiben",
      "noch eine nacht bitte"),
    G("Oda değiştirmek istiyorum.",
      "i want to change my room", "i would like to change rooms", "can we change the room", "change room please",
      "can i get another room", "i need a different room", "can i have a different room", "room change please",
      "can i move to another room", "i want a room with sea view", "can i get a sea view room",
      "can i get a room on a higher floor", "can i get a quieter room", "хочу поменять номер",
      "можно другой номер", "хочу номер с видом на море", "можно номер на верхнем этаже",
      "ich möchte das zimmer wechseln", "ich brauche ein anderes zimmer", "zimmer mit meerblick",
      "ein ruhigeres zimmer bitte"),
    G("Bitişik oda / yan yana oda alabilir miyiz?",
      "can we have connecting rooms", "adjacent rooms please", "rooms next to each other", "family room please",
      "can we get rooms close to each other", "смежные номера", "номера рядом", "семейный номер",
      "verbindungszimmer bitte", "zimmer nebeneinander"),
    G("Sigara içilebilir bir oda mevcut mu?",
      "can i smoke in the room", "is smoking allowed", "where can i smoke", "smoking area", "do you have smoking rooms",
      "non smoking room please", "можно курить в номере", "где можно курить", "зона для курения",
      "darf ich im zimmer rauchen", "wo kann ich rauchen", "raucherbereich"),
    G("Asansör nerede?",
      "where is the elevator", "where is the lift", "lift where", "elevator not working", "the lift is broken",
      "где лифт", "лифт не работает", "wo ist der aufzug", "aufzug funktioniert nicht"),

    # ---------------------------------------------------------
    # 5. TEKNİK SERVİS & GENEL HİZMETLER
    # ---------------------------------------------------------
    G("Wi-Fi şifresi nedir?",
      "what is the wifi password?", "какой пароль от wi-fi?", "wie lautet das wlan-passwort?",
      "wifi password", "wifi password please", "wi fi password", "password for wifi", "whats the wifi password",
      "what is the wifi code", "wifi code", "wifi pass", "what is the wi fi password", "how do i connect to wifi",
      "how to connect to wifi", "wifi name and password", "пароль от вайфая", "пароль от wifi", "пароль wifi",
      "какой пароль от вайфая", "как подключиться к wifi", "wlan passwort", "wifi passwort", "wlan passwort bitte",
      "wie verbinde ich mich mit dem wlan"),
    G("Benim için taksi çağırabilir misiniz?",
      "can you call a taxi for me?", "вы не могли бы вызвать мне такси?", "können sie bitte ein taxi für mich rufen?",
      "call a taxi", "taxi please", "i need a taxi", "need a taxi", "can you order a taxi", "order me a taxi",
      "can i get a taxi", "can you book a taxi", "taxi to city center", "call me a taxi",
      "вызовите такси", "нужно такси", "можно такси", "закажите такси", "taxi bitte", "ich brauche ein taxi",
      "bitte ein taxi rufen"),
    G("Benim için taksi çağırabilir misiniz, lütfen?",
      "can you call a taxi for me please?"),
    G("Odamızda klima çalışmıyor, bakabilir misiniz?",
      "the air conditioner in our room is not working, could you take a look?"),
    G("Odamızdaki kasa kilitlendi, açılması için yardımcı olabilir misiniz?",
      "the safe in our room is locked, could you help open it?",
      "the safe is locked", "safe is locked", "i cant open the safe", "i forgot the safe code",
      "safe not working", "safe does not open", "the safe is not working", "сейф заблокирован",
      "не могу открыть сейф", "забыл код от сейфа", "сейф не работает", "safe ist gesperrt",
      "ich kann den safe nicht öffnen", "safe funktioniert nicht", "code vom safe vergessen"),
    G("Doktora nereden ulaşabilirim?",
      "where can i get a doctor?", "где можно найти врача?", "wo finde ich einen arzt?",
      "i need a doctor", "doctor please", "call a doctor", "is there a doctor", "is there a doctor in the hotel",
      "we need a doctor", "my child is sick need doctor", "нужен врач", "вызовите врача", "есть ли врач в отеле",
      "ich brauche einen arzt", "rufen sie einen arzt", "gibt es einen arzt im hotel"),
    G("Eczaneye ihtiyacım var, en yakın eczane nerede?",
      "i need a pharmacy, where is the nearest one?", "мне нужна аптека, где ближайшая?",
      "ich brauche eine apotheke, wo ist die nächste?",
      "pharmacy", "where is the pharmacy", "nearest pharmacy", "is there a pharmacy nearby", "where can i buy medicine",
      "i need medicine", "i need painkillers", "do you have painkillers", "headache pills", "i need aspirin",
      "аптека", "где аптека", "ближайшая аптека", "нужны лекарства", "нужно обезболивающее",
      "apotheke", "wo ist die apotheke", "ich brauche medikamente", "schmerztabletten"),
    G("Kendimi iyi hissetmiyorum, lütfen resepsiyonu arayın.",
      "i feel unwell, please call the reception.", "мне плохо, пожалуйста, позвоните на ресепшен.",
      "es geht mir nicht gut, bitte rufen sie die rezeption an.",
      "i am sick", "i feel sick", "i am not feeling well", "i dont feel well", "im not feeling good",
      "i have a fever", "i have stomach pain", "i have a headache", "my stomach hurts", "i am ill",
      "i need medical help", "medical emergency", "мне плохо", "я заболел", "я заболела", "у меня температура",
      "болит живот", "болит голова", "мне нужна медицинская помощь", "mir ist schlecht", "ich bin krank",
      "ich habe fieber", "ich habe bauchschmerzen", "ich brauche medizinische hilfe"),
    G("Acil durum! Lütfen hemen yardım edin.",
      "emergency", "this is an emergency", "help emergency", "urgent please", "its urgent", "it is urgent",
      "please hurry", "call an ambulance", "call ambulance", "ambulance please", "call the police",
      "call 112", "i need help now", "someone is hurt", "помогите срочно", "срочно", "экстренная ситуация",
      "вызовите скорую", "вызовите полицию", "notfall", "dringend", "rufen sie einen krankenwagen",
      "rufen sie die polizei", "sofort hilfe"),
    G("Koridorda güçlü bir gaz kokusu var.",
      "there is a strong smell of gas in the corridor.", "в коридоре сильный запах газа.",
      "im flur riecht es stark nach gas.",
      "i smell gas", "smell of gas", "gas smell", "there is a gas smell", "smell of smoke", "i smell smoke",
      "there is smoke", "there is a smell of burning", "burning smell", "пахнет газом", "запах газа",
      "пахнет гарью", "дым", "es riecht nach gas", "gasgeruch", "es riecht verbrannt", "rauch"),
    G("Yangın alarmı çalıyor.",
      "the fire alarm is ringing.", "звонит пожарная сигнализация.", "der feueralarm klingelt.",
      "fire alarm", "fire alarm is on", "fire", "there is a fire", "fire in the hotel", "is this a fire drill",
      "what is the alarm", "why is the alarm ringing", "пожарная тревога", "пожар", "что за сигнализация",
      "feueralarm", "feuer", "es brennt", "warum klingelt der alarm"),
    G("Yarın sabah saat 07.00'de beni uyandırabilir misiniz?",
      "can you wake me up at 7 am tomorrow?", "можете разбудить меня завтра в 7 утра?",
      "können sie mich morgen um 7 uhr wecken?",
      "wake up call", "wake up call at 7", "wake up call at 7 am", "wake me up at 7", "wake up call please",
      "i need a wake up call", "wake up call tomorrow", "подъём завтра в 7", "разбудите меня в 7",
      "услуга будильника", "weckruf", "weckruf um 7 uhr", "wecken sie mich um 7"),
    G("Çamaşırhane hizmeti var mı?",
      "is there a laundry service?", "есть ли услуга прачечной?", "gibt es einen wäscheservice?",
      "laundry", "laundry service", "do you have laundry", "i need laundry", "i want to wash my clothes",
      "where can i wash clothes", "dry cleaning", "do you do dry cleaning", "laundry price list",
      "how much is laundry", "laundry bag", "i need ironing", "iron my clothes", "прачечная", "стирка",
      "хочу постирать вещи", "химчистка", "сколько стоит стирка", "wäscherei", "wäscheservice",
      "ich möchte wäsche waschen", "reinigung", "was kostet die wäsche"),
    G("Arabamı nereye park edebilirim?",
      "where can i park my car?", "где я могу припарковать машину?", "wo kann ich mein auto parken?",
      "parking", "is there parking", "parking lot", "is parking free", "where is the parking",
      "do you have parking", "do you have a car park", "парковка", "где парковка", "есть парковка",
      "парковка бесплатная", "parkplatz", "gibt es einen parkplatz", "wo ist der parkplatz", "parken kostenlos"),
    G("Rent a car / araç kiralama hizmeti var mı?",
      "can i rent a car", "rent a car", "car rental", "do you have car rental", "i want to rent a car",
      "where can i rent a car", "scooter rental", "bike rental", "аренда машины", "хочу арендовать машину",
      "прокат автомобилей", "прокат велосипедов", "autovermietung", "ich möchte ein auto mieten",
      "fahrradverleih"),
    G("Gezi / tur / ekskürsiyon hakkında bilgi alabilir miyim?",
      "i want to book an excursion", "do you have tours", "excursions", "any tours available", "city tour",
      "boat trip", "i want to go on a trip", "what can we do here", "what to do nearby", "tour information",
      "where can i buy a tour", "экскурсии", "хочу экскурсию", "какие есть туры", "морская прогулка",
      "что посмотреть рядом", "ausflüge", "ich möchte einen ausflug buchen", "welche touren gibt es",
      "bootsausflug"),
    G("Para bozdurabilir miyim / en yakın ATM nerede?",
      "where is the atm", "atm", "nearest atm", "is there an atm", "currency exchange", "where can i exchange money",
      "can i change money", "can i exchange euro", "exchange office", "где банкомат", "банкомат",
      "обмен валюты", "где обменять деньги", "geldautomat", "wo ist der geldautomat", "geld wechseln",
      "wechselstube"),
    G("Merkeze / şehre nasıl gidebilirim?",
      "how can i get to the city center", "how do i get to the city", "is there a bus to the city",
      "bus to center", "where is the bus stop", "is there a shuttle", "shuttle to city", "how far is the city",
      "how far is the center", "как добраться до центра", "где остановка", "есть ли автобус в город",
      "wie komme ich ins zentrum", "wo ist die bushaltestelle", "gibt es einen shuttle"),
    G("Yakında alışveriş yapabileceğim bir yer var mı?",
      "where can i buy something", "is there a supermarket nearby", "where is the supermarket", "nearest market",
      "where can i go shopping", "is there a shop nearby", "где магазин", "где супермаркет",
      "где можно купить", "wo ist der supermarkt", "gibt es einen laden in der nähe"),
    G("Bir şey önerir misiniz?",
      "can you recommend a restaurant", "any recommendations", "what do you recommend", "recommend something",
      "can you recommend something", "best restaurant nearby", "where should we eat", "посоветуйте ресторан",
      "что посоветуете", "где лучше поесть", "können sie ein restaurant empfehlen", "was empfehlen sie"),
    G("Dahili telefon / resepsiyon numarası nedir?",
      "what is the reception number", "how do i call the reception", "how to call reception",
      "phone number of reception", "how can i call you", "what is your phone number", "how do i call outside",
      "how to make a phone call", "номер ресепшена", "как позвонить на ресепшен", "как позвонить из номера",
      "nummer der rezeption", "wie rufe ich die rezeption an", "wie telefoniere ich"),
    G("Resepsiyon ile görüşmek istiyorum.",
      "i want to speak to reception", "can i speak to the reception", "i want to talk to someone",
      "i want to speak to a manager", "can i speak with the manager", "manager please", "i want to see the manager",
      "get me the manager", "хочу поговорить с менеджером", "позовите менеджера", "соедините с ресепшеном",
      "ich möchte mit dem manager sprechen", "manager bitte", "ich möchte die rezeption sprechen"),
    G("Çocuk kulübü / mini kulüp var mı?",
      "do you have a kids club", "kids club", "mini club", "is there a kids club", "what time does the kids club open",
      "animation for kids", "children activities", "is there a playground", "детский клуб", "мини клуб",
      "есть детский клуб", "анимация для детей", "детская площадка", "kinderclub", "miniclub",
      "gibt es einen kinderclub", "spielplatz"),
    G("Bu akşam animasyon / gösteri var mı?",
      "what is the entertainment tonight", "is there a show tonight", "what time is the show", "evening show",
      "entertainment program", "is there live music", "is there a disco", "what time is the animation",
      "вечернее шоу", "что сегодня вечером", "есть ли шоу", "когда анимация", "дискотека",
      "abendprogramm", "gibt es heute eine show", "animation", "wann beginnt die show"),
    G("Spor salonu / fitness nerede ve kaçta açılıyor?",
      "where is the gym", "gym opening hours", "is there a gym", "fitness center", "what time does the gym open",
      "tennis court", "where can i play tennis", "where is the fitness room", "где тренажёрный зал",
      "где спортзал", "время работы спортзала", "теннисный корт", "wo ist das fitnessstudio",
      "fitnessraum", "wann öffnet der fitnessraum", "tennisplatz"),
    G("Sahil / havuz şezlongu bulamıyorum, yardımcı olabilir misiniz?",
      "there are no sunbeds", "no sunbeds available", "i cant find a sunbed", "where can i get a sunbed",
      "sunbeds are all taken", "can i reserve a sunbed", "нет шезлонгов", "все шезлонги заняты",
      "где взять шезлонг", "keine liegen frei", "alle liegen sind besetzt", "wo bekomme ich eine liege"),
    G("Posta / paket / fatura belgesi bırakabilir miyim?",
      "i am expecting a package", "did i get a package", "is there a package for me", "is there any mail for me",
      "can you send a letter", "can i send a package", "can you print a document", "can you print my boarding pass",
      "print boarding pass", "can you print something", "ждём посылку", "есть ли для меня посылка",
      "распечатайте пожалуйста", "можно распечатать посадочный талон", "ich erwarte ein paket",
      "können sie etwas ausdrucken", "bordkarte drucken"),

    # ---------------------------------------------------------
    # 6. GÜRÜLTÜ, ŞİKAYET & MEMNUNİYETSİZLİK
    # ---------------------------------------------------------
    G("Yan odamız çok gürültülü, yardımcı olabilir misiniz?",
      "the room next to us is very noisy, can you help?", "соседний номер очень шумный, можете помочь?",
      "das zimmer neben uns ist sehr laut, können sie helfen?",
      "neighbors are noisy", "noisy neighbors", "the neighbours are too loud", "people are shouting next door",
      "next room is loud", "loud noise from next room", "very noisy at night", "i cant sleep because of the noise",
      "i can not sleep because of noise", "too noisy to sleep", "party in the next room",
      "соседи шумят", "шумные соседи", "не могу спать из за шума", "шумно ночью", "вечеринка в соседнем номере",
      "nachbarn sind laut", "laute nachbarn", "ich kann wegen des lärms nicht schlafen", "lärm in der nacht"),
    G("Odamdan memnun değilim, oda değiştirebilir miyim?",
      "i am not satisfied with my room, can i change it?", "я недоволен своим номером, могу ли я его поменять?",
      "ich bin mit meinem zimmer nicht zufrieden, kann ich wechseln?",
      "i dont like my room", "i do not like the room", "i am not happy with my room", "my room is bad",
      "the room is old", "the room is small", "the room is dirty and i want to change", "i want another room",
      "мне не нравится номер", "я недоволен номером", "номер маленький", "хочу другой номер",
      "mir gefällt das zimmer nicht", "das zimmer ist zu klein", "ich möchte ein anderes zimmer"),
    G("Bir şikayette bulunmak istiyorum.",
      "i would like to make a complaint.", "я хотел бы подать жалобу.", "ich möchte mich beschweren.",
      "i have a complaint", "i want to complain", "complaint", "i am not happy", "i am unhappy", "this is unacceptable",
      "this is not acceptable", "i am very disappointed", "i am disappointed", "this is terrible", "this is bad",
      "very bad service", "bad service", "worst hotel", "i want to speak about a problem",
      "у меня жалоба", "хочу пожаловаться", "это неприемлемо", "я разочарован", "я разочарована",
      "ужасный сервис", "плохой сервис", "ich habe eine beschwerde", "das ist inakzeptabel",
      "ich bin enttäuscht", "schlechter service"),
    G("Restorandaki servis çok yavaştı.",
      "the service in the restaurant was very slow.", "обслуживание в ресторане было очень медленным.",
      "der service im restaurant war sehr langsam.",
      "slow service", "service is slow", "the service is too slow", "we waited too long", "we waited for an hour",
      "waiting for a long time", "no one came to our table", "nobody serves us", "waiter is not coming",
      "медленное обслуживание", "очень долго ждём", "никто не подходит", "официант не подходит",
      "langsamer service", "wir warten schon lange", "niemand bedient uns"),
    G("Yemek geldiğinde soğuktu.",
      "the food was cold when it arrived.", "когда принесли еду, она была холодной.",
      "als das essen kam, war es kalt.",
      "food is cold", "the food is cold", "cold food", "my food is cold", "the food was not good",
      "the food is bad", "food was bad", "the food was not fresh", "food tastes bad", "the food is tasteless",
      "the food is not tasty", "there is a hair in my food", "my food is raw", "my food is not cooked",
      "еда холодная", "холодная еда", "невкусно", "еда несвежая", "волос в еде", "еда сырая",
      "essen ist kalt", "kaltes essen", "essen schmeckt nicht", "essen ist nicht frisch", "haar im essen"),
    G("Oda temiz değil, lütfen kontrol etmek için birini gönderin.",
      "the room is not clean, please send someone to check.",
      "номер не убран, пожалуйста, пришлите кого-нибудь проверить.",
      "das zimmer ist nicht sauber, bitte schicken sie jemanden zur kontrolle.",
      "room is dirty", "my room is dirty", "the room is dirty", "room not clean", "the bathroom is dirty",
      "the bed is dirty", "the sheets are dirty", "dirty towels", "the towels are dirty", "dirty room",
      "the floor is dirty", "there is hair in the bed", "the room was not cleaned", "you didnt clean my room",
      "room was not cleaned today", "still not cleaned", "no one cleaned the room",
      "номер грязный", "в номере грязно", "в ванной грязно", "грязные полотенца", "постель грязная",
      "номер не убрали", "сегодня не убрали", "zimmer ist schmutzig", "das zimmer ist nicht sauber",
      "das bad ist schmutzig", "schmutzige handtücher", "zimmer wurde nicht gereinigt"),
    G("Odamız hâlâ hazır değil, ne zaman hazır olacak?",
      "when will the room be cleaned", "when will housekeeping come", "when is the room going to be cleaned",
      "what time is cleaning", "when do you clean the room", "когда уберут номер", "когда будет уборка",
      "wann wird das zimmer gereinigt", "wann kommt die zimmerreinigung"),
    G("Havuz / plaj / ortak alanlar kirli.",
      "the pool is dirty", "the beach is dirty", "the pool is not clean", "pool water is cold", "the pool is too cold",
      "the toilet is dirty", "бассейн грязный", "пляж грязный", "вода в бассейне холодная", "туалет грязный",
      "der pool ist schmutzig", "der strand ist schmutzig", "das poolwasser ist kalt"),
    G("Yanlış sipariş geldi / siparişim eksik geldi.",
      "this is not what i ordered", "wrong order", "you brought the wrong food", "my order is wrong",
      "my order is not complete", "something is missing from my order", "i did not order this food",
      "это не то что я заказывал", "неправильный заказ", "в заказе не хватает", "das habe ich nicht bestellt",
      "falsche bestellung", "es fehlt etwas in meiner bestellung"),
    G("Siparişim hâlâ gelmedi.",
      "where is my order", "my order has not arrived", "i am still waiting for my order", "my food has not come",
      "where is my food", "how long will it take", "it has been an hour", "i ordered one hour ago",
      "где мой заказ", "заказ ещё не пришёл", "я всё ещё жду заказ", "сколько ещё ждать",
      "wo ist meine bestellung", "meine bestellung ist noch nicht da", "wie lange dauert es noch"),
    G("Personelin davranışından memnun kalmadım.",
      "the staff was rude", "the waiter was rude", "the staff is not polite", "the receptionist was rude",
      "i did not like the attitude of the staff", "bad attitude", "rude staff", "грубый персонал",
      "официант был груб", "грубое отношение", "unfreundliches personal", "der kellner war unhöflich"),
    G("Param iade edilsin / bu konuda telafi istiyorum.",
      "i want a refund", "refund please", "can i get my money back", "i want my money back", "i want compensation",
      "i want a discount", "please compensate", "верните деньги", "хочу возврат", "хочу компенсацию",
      "ich möchte eine rückerstattung", "ich will mein geld zurück", "ich möchte eine entschädigung"),
    G("Hızlı bir çözüm bekliyorum.",
      "i am waiting for a solution", "i need a solution", "please solve this problem", "fix it please",
      "when will you fix it", "when will it be fixed", "how long will it take to fix", "still not fixed",
      "it is still not working", "nobody came", "no one came yet", "i called but no one came",
      "when will someone come", "жду решения", "когда исправят", "до сих пор не исправили",
      "никто не пришёл", "я звонил но никто не пришёл", "ich warte auf eine lösung", "wann wird es repariert",
      "es ist immer noch kaputt", "niemand ist gekommen"),
    G("Teknik servis gönderebilir misiniz?",
      "send technical service", "can you send a technician", "i need a technician", "i need maintenance",
      "send maintenance please", "can maintenance come", "someone to fix it please", "can someone fix it",
      "please send someone to my room", "send someone to the room", "can someone come to my room",
      "can you send someone", "нужен мастер", "пришлите техника", "пришлите кого-нибудь в номер",
      "может кто-нибудь прийти в номер", "техническая служба", "schicken sie einen techniker",
      "ich brauche einen techniker", "kann jemand aufs zimmer kommen", "wartung bitte"),

    # ---------------------------------------------------------
    # 7. TEŞEKKÜR, VEDA & GENEL NEZAKET
    # ---------------------------------------------------------
    G("Yardımınız için çok teşekkür ederim.",
      "thank you very much for your help.", "спасибо большое за помощь.", "vielen dank für ihre hilfe.",
      "thanks for your help", "thank you for your help", "thanks a lot for the help", "thanks for helping",
      "thank you so much for helping", "many thanks for your help", "thanks for the help",
      "спасибо за помощь", "благодарю за помощь", "danke für ihre hilfe", "danke für die hilfe"),
    G("Teşekkür ederim.",
      "thank you", "thanks", "thank u", "thanks a lot", "thank you so much", "many thanks", "thx", "ty",
      "cheers", "thanks very much", "thank you very much", "thanks so much", "thanks!", "appreciate it",
      "спасибо", "благодарю", "большое спасибо", "спасибо большое", "danke", "danke schön", "vielen dank",
      "dankeschön", "besten dank"),
    G("Tamam, teşekkür ederim.",
      "ok thank you", "ok thanks", "okay thank you", "okay thanks", "ok thx", "alright thank you",
      "alright thanks", "great thank you", "great thanks", "perfect thank you", "perfect thanks",
      "good thank you", "good thanks", "fine thanks", "ok great thanks", "хорошо спасибо", "ок спасибо",
      "отлично спасибо", "хорошо благодарю", "ok danke", "gut danke", "okay danke schön", "perfekt danke"),
    G("Tamam.", "ok", "okay", "alright", "all right", "fine", "sure", "got it", "i see", "understood", "k",
      "хорошо", "ок", "окей", "ладно", "понятно", "понял", "поняла", "in ordnung", "alles klar", "gut",
      "verstanden"),
    G("Evet.", "yes", "yeah", "yep", "yes please", "yes thank you", "of course", "да", "да пожалуйста", "ja", "ja bitte", "klar"),
    G("Hayır.", "no", "nope", "no thanks", "no thank you", "not now", "нет", "нет спасибо", "nein", "nein danke"),
    G("Rica ederim.", "you are welcome", "youre welcome", "no problem", "my pleasure", "not at all", "пожалуйста", "не за что",
      "bitte schön", "gern geschehen", "kein problem"),
    G("Özür dilerim.",
      "sorry", "i am sorry", "i apologize", "my apologies", "excuse me", "pardon me", "извините", "простите",
      "прошу прощения", "entschuldigung", "es tut mir leid", "verzeihung"),
    G("Günaydın.", "good morning", "morning", "доброе утро", "guten morgen"),
    G("İyi geceler.", "good night", "night", "gn", "спокойной ночи", "gute nacht"),
    G("Hoşça kalın, iyi günler.",
      "goodbye, have a nice day.", "до свидания, хорошего дня.", "auf wiedersehen, schönen tag noch.",
      "bye", "goodbye", "see you", "see you later", "see you tomorrow", "have a nice day", "bye bye",
      "до свидания", "пока", "до встречи", "всего доброго", "auf wiedersehen", "tschüss", "bis später",
      "bis morgen", "schönen tag"),
    G("Üzgünüm, şu an vaktim yok.",
      "sorry, i do not have time right now.", "извините, сейчас у меня нет времени.",
      "entschuldigung, ich habe gerade keine zeit.",
      "i dont have time now", "i am busy now", "not now i am busy", "later please", "i will call you later",
      "я сейчас занят", "позже пожалуйста", "я позвоню позже", "ich habe jetzt keine zeit", "später bitte"),
    G("Biraz bekleyebilir misiniz?",
      "can you wait a moment", "one moment please", "just a moment", "wait a minute", "just a second",
      "give me a minute", "one second", "wait please", "wait a bit", "минутку", "одну минуту", "подождите пожалуйста",
      "секундочку", "einen moment bitte", "moment mal", "warten sie bitte"),
    G("Ne kadar sürer?",
      "how long will it take", "how much time", "how long", "how long does it take", "what is the waiting time",
      "when will it be ready", "how soon", "сколько это займёт", "как долго", "когда будет готово",
      "wie lange dauert das", "wann ist es fertig", "wie lange noch"),
    G("Ne kadar tutar / fiyatı nedir?",
      "how much is it", "how much", "how much does it cost", "what is the price", "price please", "what is the cost",
      "how much is this", "what does it cost", "how much do i pay", "сколько стоит", "какая цена",
      "сколько это стоит", "сколько с меня", "was kostet das", "wie viel kostet das", "wie viel", "preis bitte"),
    G("Nerede?", "where is it", "where", "where can i find it", "where is that", "где это", "где", "wo ist das", "wo"),
    G("Müsait misiniz? / Bir sorum var.",
      "i have a question", "can i ask you something", "can i ask a question", "i have a quick question",
      "one question", "a question please", "могу задать вопрос", "у меня вопрос", "можно спросить",
      "ich habe eine frage", "darf ich etwas fragen", "eine frage bitte"),
    G("Lütfen beni arayın.",
      "please call me", "call me please", "can you call my room", "please call my room", "call me back",
      "can someone call me", "please call me back", "перезвоните мне", "позвоните мне пожалуйста",
      "позвоните в номер", "rufen sie mich bitte an", "bitte rufen sie mich zurück", "rufen sie mein zimmer an"),
    G("Gelmenizi bekliyorum.",
      "i am waiting", "i am waiting for you", "i am waiting in the room", "i am at the reception",
      "i am in the lobby", "i am downstairs", "i am at the restaurant", "i am at the pool",
      "я жду", "я жду вас в номере", "я на ресепшене", "я в лобби", "я у бассейна", "я в ресторане",
      "ich warte", "ich warte im zimmer", "ich bin an der rezeption", "ich bin in der lobby", "ich bin am pool"),
]

# =====================================================================
# STAFF -> GUEST  (TR -> EN / RU / DE)
# Each entry: (list of Turkish variants, English, Russian, German)
# =====================================================================

FromTR = Tuple[Tuple[str, ...], str, str, str]


def F(tr_variants, en: str, ru: str, de: str) -> FromTR:
    if isinstance(tr_variants, str):
        tr_variants = (tr_variants,)
    return (tuple(tr_variants), en, ru, de)


_GROUPS_FROM_TR: List[FromTR] = [
    F(("Merhaba, hoş geldiniz. Ben Misafir İlişkileri departmanındanım. Size yardımcı olmaktan memnuniyet duyarım.",),
      "Hello, welcome. I am from the Guest Relations department. I would be happy to assist you.",
      "Здравствуйте, добро пожаловать. Я из отдела по связям с гостями. Буду рад вам помочь.",
      "Hallo, herzlich willkommen. Ich bin von der Gästebetreuung. Ich helfe Ihnen gerne weiter."),
    F(("Merhaba, hoş geldiniz. Ben Misafir İlişkileri departmanından Adam. Size yardımcı olmaktan memnuniyet duyarım.",),
      "Hello, welcome. I am Adam from the Guest Relations department. I would be happy to assist you.",
      "Здравствуйте, добро пожаловать. Я Адам из отдела по связям с гостями. Буду рад вам помочь.",
      "Hallo, herzlich willkommen. Ich bin Adam von der Gästebetreuung. Ich helfe Ihnen gerne weiter."),
    F(("Alakart restoran için rezervasyon yapabilir miyiz, lütfen?",),
      "Can we book the à la carte restaurant, please?",
      "Можем ли мы забронировать ресторан а ля карт, пожалуйста?",
      "Können wir bitte das À-la-carte-Restaurant reservieren?"),
    F(("Odayı temizleyebilir misiniz lütfen?",),
      "Can you please clean the room?",
      "Не могли бы вы убрать номер, пожалуйста?",
      "Können Sie bitte das Zimmer reinigen?"),
    F(("Minibarı doldurabilir misiniz lütfen?",),
      "Can you fill the minibar, please?",
      "Не могли бы вы пополнить мини-бар, пожалуйста?",
      "Können Sie bitte die Minibar auffüllen?"),
    F(("Havlu alabilir miyim lütfen?",),
      "Can I get some towels, please?",
      "Можно мне полотенца, пожалуйста?",
      "Kann ich bitte einige Handtücher haben?"),
    F(("Merhaba, bugün 101 numaralı odadan çıkış yaptım. Odada eşyalarımı unuttum. Kontrol edebilir misiniz, lütfen?",),
      "Hello, today I checked out from room 101. I forgot my stuff in the room. Can you please check?",
      "Здравствуйте, сегодня я выехал из номера 101 и забыл свои вещи. Не могли бы вы проверить, пожалуйста?",
      "Hallo, ich habe heute aus Zimmer 101 ausgecheckt und meine Sachen vergessen. Könnten Sie bitte nachsehen?"),
    F(("Odada 'rahatsız etmeyin' uyarısı olduğu için oda temizliği yapılamadı.",
       "Rahatsız etmeyin yazısı olduğu için odayı temizleyemedik.",
       "Rahatsız etmeyin tabelası olduğu için oda temizlenemedi."),
      "The room could not be cleaned because the 'Do Not Disturb' sign was on.",
      "Уборку в номере не удалось провести, потому что у вас была включена табличка «Не беспокоить».",
      "Das Zimmer konnte nicht gereinigt werden, da das 'Bitte nicht stören'-Schild angebracht war."),
    F(("Wi-Fi şifresi nedir?",),
      "What is the Wi-Fi password?", "Какой пароль от Wi-Fi?", "Wie lautet das WLAN-Passwort?"),
    F(("Benim için taksi çağırabilir misiniz?",),
      "Can you call a taxi for me?", "Вы не могли бы вызвать мне такси?", "Können Sie bitte ein Taxi für mich rufen?"),
    F(("Hoş geldiniz, size nasıl yardımcı olabilirim?",
       "Hoş geldiniz, nasıl yardımcı olabilirim?", "Nasıl yardımcı olabilirim?", "Size nasıl yardımcı olabilirim?",
       "Buyurun, nasıl yardımcı olabilirim?"),
      "Welcome, how can I help you?", "Добро пожаловать, чем могу помочь?", "Willkommen, wie kann ich Ihnen helfen?"),
    F(("Check-in işleminiz tamamlandı, iyi konaklamalar dileriz.",
       "Check-in işleminiz tamamlandı.", "Check in işleminiz tamamlanmıştır, iyi tatiller dileriz."),
      "Your check-in is complete. We wish you a pleasant stay.",
      "Ваше заселение завершено. Желаем приятного пребывания.",
      "Ihr Check-in ist abgeschlossen. Wir wünschen Ihnen einen angenehmen Aufenthalt."),
    F(("Check-out saatiniz öğlen 12.00'dir.", "Çıkış saati 12.00'dir.", "Çıkış saatimiz 12:00.",
       "Check out saati 12.00.", "Check-out saati öğlen 12.00."),
      "Your check-out time is 12:00 noon.", "Время выезда из номера — 12:00.",
      "Ihre Check-out-Zeit ist 12:00 Uhr mittags."),
    F(("Geç çıkış talebiniz için saat 14.00'e kadar uzatma yapabiliriz.",
       "Geç çıkış için saat 14.00'e kadar uzatabiliriz.", "14.00'e kadar geç çıkış yapabilirsiniz."),
      "We can extend your check-out until 2:00 PM for a late check-out request.",
      "По вашему запросу мы можем продлить выезд до 14:00.",
      "Für Ihren späten Check-out können wir die Zeit bis 14:00 Uhr verlängern."),
    F(("Kahvaltı salonumuz 07.00 ile 10.30 saatleri arasında açıktır.",
       "Kahvaltı 07.00 ile 10.30 arasındadır.", "Kahvaltı saati 07.00 - 10.30.", "Kahvaltı 07.00-10.30 arası."),
      "Our breakfast restaurant is open from 7:00 to 10:30 AM.",
      "Наш ресторан для завтрака открыт с 7:00 до 10:30.",
      "Unser Frühstücksraum ist von 7:00 bis 10:30 Uhr geöffnet."),
    F(("Odanıza en kısa sürede bir ekip göndereceğiz.",
       "Odanıza hemen bir ekip gönderiyoruz.", "En kısa sürede odanıza ekip gönderiyoruz.",
       "Hemen ekip gönderiyorum.", "Ekibimizi hemen odanıza yönlendiriyoruz."),
      "We will send a team to your room as soon as possible.",
      "Мы отправим к вам в номер бригаду как можно скорее.",
      "Wir schicken so schnell wie möglich ein Team zu Ihrem Zimmer."),
    F(("Sorununuz için özür dileriz, konuyu hemen ilgilendiriyoruz.",
       "Yaşadığınız sorun için özür dileriz, hemen ilgileniyoruz.", "Rahatsızlık için özür dileriz.",
       "Özür dileriz, hemen ilgileniyoruz."),
      "We apologize for the inconvenience, we are looking into it right away.",
      "Приносим извинения за неудобства, мы сразу займёмся этим вопросом.",
      "Wir entschuldigen uns für die Unannehmlichkeiten, wir kümmern uns sofort darum."),
    F(("Yardımcı olabileceğim başka bir konu var mı?", "Başka bir isteğiniz var mı?",
       "Başka yardımcı olabileceğim bir şey var mı?"),
      "Is there anything else I can help you with?", "Могу ли я помочь вам с чем-нибудь ещё?",
      "Kann ich Ihnen noch bei etwas anderem helfen?"),
    F(("Havalimanı transferiniz sabah 06.00'da hazır olacak.", "Transferiniz sabah 06.00'da hazır olacak."),
      "Your airport transfer will be ready at 6:00 AM.", "Ваш трансфер в аэропорт будет готов в 6:00.",
      "Ihr Flughafentransfer wird um 6:00 Uhr morgens bereitstehen."),
    F(("Wi-Fi bağlantı bilgileriniz oda kartınızın arkasındadır.", "Wi-Fi şifresi oda kartınızın arkasında yazıyor.",
       "Wifi bilgileri oda kartının arkasında."),
      "Your Wi-Fi details are on the back of your room card.",
      "Данные для подключения Wi-Fi указаны на обратной стороне вашей карты от номера.",
      "Ihre WLAN-Zugangsdaten finden Sie auf der Rückseite Ihrer Zimmerkarte."),
    F(("Minibar kullanımınız hesabınıza işlenecektir.", "Minibar hesabınıza yansıtılacaktır."),
      "Your minibar usage will be charged to your account.",
      "Использование мини-бара будет добавлено в ваш счёт.",
      "Ihre Minibar-Nutzung wird Ihrem Konto belastet."),
    F(("Lütfen hesabınızı kontrol etmek için resepsiyona uğrayın.", "Hesabınızı kontrol etmek için resepsiyona uğrayabilir misiniz?"),
      "Please stop by the reception to check your bill.",
      "Пожалуйста, зайдите на ресепшен, чтобы проверить ваш счёт.",
      "Bitte kommen Sie an der Rezeption vorbei, um Ihre Rechnung zu prüfen."),
    F(("Havuz ve spa alanı saat 09.00 ile 21.00 arasında hizmetinizdedir.", "Havuz ve spa 09.00 - 21.00 arası açıktır."),
      "The pool and spa area are open for you from 9:00 AM to 9:00 PM.",
      "Бассейн и зона спа работают для вас с 9:00 до 21:00.",
      "Pool und Spa-Bereich stehen Ihnen von 9:00 bis 21:00 Uhr zur Verfügung."),
    F(("Kayıp eşyanızı bulduk, resepsiyondan teslim alabilirsiniz.", "Eşyanızı bulduk, resepsiyondan alabilirsiniz.",
       "Kayıp eşyanız bulundu, resepsiyondan alabilirsiniz."),
      "We found your lost item. You can collect it from the reception.",
      "Мы нашли вашу потерянную вещь, вы можете забрать её на ресепшене.",
      "Wir haben Ihren verlorenen Gegenstand gefunden. Sie können ihn an der Rezeption abholen."),
    F(("Oda değişikliği talebiniz alınmıştır, kısa süre içinde bilgilendirileceksiniz.",
       "Oda değişikliği talebinizi aldık, kısa süre içinde size döneceğiz."),
      "Your room change request has been received. You will be informed shortly.",
      "Ваш запрос на смену номера принят, вскоре мы вас проинформируем.",
      "Ihre Anfrage zur Zimmeränderung ist eingegangen. Sie werden in Kürze informiert."),
    F(("Rezervasyonunuz onaylanmıştır.", "Rezervasyonunuz onaylandı.", "Rezervasyonunuzu onayladık.",
       "Rezervasyonunuz yapıldı.", "Rezervasyonunuzu yaptık."),
      "Your reservation has been confirmed.", "Ваше бронирование подтверждено.", "Ihre Reservierung wurde bestätigt."),
    F(("Bir dakika lütfen, konuyu kontrol ediyorum.", "Bir dakika lütfen.", "Bir dakika, kontrol ediyorum.",
       "Lütfen bekleyin, kontrol ediyorum.", "Kontrol ediyorum, lütfen bekleyin."),
      "One moment please, I am checking on this.", "Одну минуту, пожалуйста, я уточняю этот вопрос.",
      "Einen Moment bitte, ich prüfe das gerade."),
    F(("Bu hizmet ücretlidir, fiyat bilgisini size iletebilirim.", "Bu hizmet ücretlidir."),
      "This service is chargeable. I can share the price details with you.",
      "Эта услуга платная, я могу сообщить вам стоимость.",
      "Dieser Service ist kostenpflichtig. Ich kann Ihnen gerne die Preisinformationen mitteilen."),
    F(("Eczane ve doktor ihtiyacınız olursa resepsiyon size yardımcı olacaktır.",
       "Doktor veya eczane ihtiyacınızda resepsiyon yardımcı olur."),
      "If you need a pharmacy or a doctor, the reception will assist you.",
      "Если вам понадобится аптека или врач, ресепшен поможет вам.",
      "Falls Sie eine Apotheke oder einen Arzt benötigen, hilft Ihnen die Rezeption gerne weiter."),
    F(("Acil bir durumda lütfen dahili 0 numarayı arayın.", "Acil durumda dahili 0'ı arayın."),
      "In case of an emergency, please dial extension 0.", "В экстренной ситуации, пожалуйста, наберите внутренний номер 0.",
      "Im Notfall wählen Sie bitte die interne Nummer 0."),
    F(("İyi geceler, iyi uykular dileriz.", "İyi geceler.", "İyi geceler dileriz."),
      "Good night, we wish you a pleasant sleep.", "Спокойной ночи, приятных снов.",
      "Gute Nacht, wir wünschen Ihnen einen angenehmen Schlaf."),
    F(("İyi günler dileriz.", "İyi günler.", "İyi günler dilerim.", "Hoşça kalın."),
      "Have a nice day.", "Хорошего дня.", "Wir wünschen Ihnen einen schönen Tag."),
    # --- new staff messages ---
    F(("Merhaba.",), "Hello.", "Здравствуйте.", "Hallo."),
    F(("Günaydın.", "Günaydın, hoş geldiniz."), "Good morning.", "Доброе утро.", "Guten Morgen."),
    F(("İyi akşamlar.", "İyi akşamlar dileriz."), "Good evening.", "Добрый вечер.", "Guten Abend."),
    F(("Tamam.", "Tabii.", "Tabii ki.", "Elbette."), "Of course.", "Конечно.", "Selbstverständlich."),
    F(("Evet.",), "Yes.", "Да.", "Ja."),
    F(("Hayır.",), "No.", "Нет.", "Nein."),
    F(("Teşekkür ederim.", "Teşekkürler.", "Çok teşekkürler.", "Teşekkür ederiz."),
      "Thank you.", "Спасибо.", "Vielen Dank."),
    F(("Rica ederim.", "Rica ederiz.", "Bir şey değil.", "Ne demek."),
      "You are welcome.", "Пожалуйста.", "Gern geschehen."),
    F(("Lütfen bekleyin, hemen dönüş yapacağım.", "Size en kısa sürede dönüş yapacağız.",
       "Size en kısa sürede döneceğiz.", "Size hemen döneceğim."),
      "Please wait, I will get back to you shortly.",
      "Пожалуйста, подождите, я скоро вам отвечу.",
      "Bitte warten Sie einen Moment, ich melde mich gleich bei Ihnen."),
    F(("Odanız hazır, resepsiyondan anahtarınızı alabilirsiniz.", "Odanız hazır.", "Odanız hazırdır."),
      "Your room is ready. You can pick up your key at the reception.",
      "Ваш номер готов. Вы можете забрать ключ на ресепшене.",
      "Ihr Zimmer ist bereit. Sie können Ihren Schlüssel an der Rezeption abholen."),
    F(("Odanız henüz hazır değil, hazır olunca size haber vereceğiz.", "Odanız henüz hazır değil."),
      "Your room is not ready yet. We will let you know as soon as it is ready.",
      "Ваш номер ещё не готов. Мы сообщим вам, как только он будет готов.",
      "Ihr Zimmer ist noch nicht fertig. Wir informieren Sie, sobald es bereit ist."),
    F(("Havlularınızı hemen gönderiyoruz.", "Havlularınız yolda.", "Havlu gönderiyoruz."),
      "We are sending your towels right away.", "Мы сейчас же отправим вам полотенца.",
      "Wir schicken Ihnen sofort Handtücher."),
    F(("Teknik ekibimizi odanıza gönderiyoruz.", "Teknik servisi gönderiyoruz.", "Teknik ekip yolda."),
      "We are sending our technical team to your room.", "Мы направляем техническую службу в ваш номер.",
      "Wir schicken unser technisches Team zu Ihrem Zimmer."),
    F(("Oda temizliği için ekibimizi gönderiyoruz.", "Temizlik ekibi yolda.", "Oda temizliği için ekip gönderiyoruz."),
      "We are sending our housekeeping team to your room.", "Мы направляем горничную в ваш номер.",
      "Wir schicken unser Housekeeping-Team zu Ihrem Zimmer."),
    F(("Akşam yemeği 19.00 ile 21.30 arasındadır.", "Akşam yemeği saati 19.00 - 21.30.", "Akşam yemeği 19.00-21.30."),
      "Dinner is served from 7:00 PM to 9:30 PM.", "Ужин подаётся с 19:00 до 21:30.",
      "Das Abendessen wird von 19:00 bis 21:30 Uhr serviert."),
    F(("Öğle yemeği 12.30 ile 14.30 arasındadır.", "Öğle yemeği saati 12.30 - 14.30."),
      "Lunch is served from 12:30 PM to 2:30 PM.", "Обед подаётся с 12:30 до 14:30.",
      "Das Mittagessen wird von 12:30 bis 14:30 Uhr serviert."),
    F(("Bu hizmet ücretsizdir.", "Ücretsizdir.", "Bu ücretsiz.", "Ek ücret yoktur."),
      "This service is free of charge.", "Эта услуга бесплатная.", "Dieser Service ist kostenlos."),
    F(("Bu hizmet her şey dahil kapsamındadır.", "Her şey dahil kapsamındadır."),
      "This is included in your all-inclusive package.", "Это входит в ваш пакет «всё включено».",
      "Das ist in Ihrem All-Inclusive-Paket enthalten."),
    F(("Anlayamadım, tekrar eder misiniz?", "Anlayamadım, tekrar edebilir misiniz lütfen?", "Tekrar eder misiniz?"),
      "I did not understand, could you please repeat?", "Я не понял, не могли бы вы повторить?",
      "Ich habe es nicht verstanden, könnten Sie das bitte wiederholen?"),
    F(("Oda numaranızı öğrenebilir miyim?", "Oda numaranız nedir?", "Oda numaranızı alabilir miyim?"),
      "May I have your room number, please?", "Могу я узнать номер вашего номера, пожалуйста?",
      "Darf ich bitte Ihre Zimmernummer erfahren?"),
    F(("Adınızı öğrenebilir miyim?", "Adınız nedir?", "Adınızı alabilir miyim?"),
      "May I have your name, please?", "Могу я узнать ваше имя, пожалуйста?", "Darf ich bitte Ihren Namen erfahren?"),
    F(("Plaj ve havuz havlularını resepsiyondan alabilirsiniz.", "Havuz havlusunu resepsiyondan alabilirsiniz."),
      "You can get beach and pool towels from the reception.",
      "Пляжные и бассейные полотенца можно получить на ресепшене.",
      "Strand- und Poolhandtücher erhalten Sie an der Rezeption."),
    F(("Doktorumuzu çağırıyoruz, lütfen odanızda bekleyin.", "Doktor çağırıyoruz, lütfen odanızda kalın."),
      "We are calling our doctor. Please stay in your room.", "Мы вызываем врача. Пожалуйста, оставайтесь в номере.",
      "Wir rufen unseren Arzt. Bitte bleiben Sie in Ihrem Zimmer."),
    F(("Eşyanızı bulamadık, bulursak size haber vereceğiz.", "Eşyanız bulunamadı, bulursak haber veririz."),
      "We could not find your item. We will let you know if we find it.",
      "Мы не нашли вашу вещь. Если найдём, обязательно сообщим.",
      "Wir konnten Ihren Gegenstand nicht finden. Wir informieren Sie, falls wir ihn finden."),
    F(("Bagajlarınızı resepsiyona bırakabilirsiniz.", "Bagajınızı resepsiyona bırakabilirsiniz.", "Bagajınızı bırakabilirsiniz."),
      "You can leave your luggage at the reception.", "Вы можете оставить багаж на ресепшене.",
      "Sie können Ihr Gepäck an der Rezeption lassen."),
    F(("Taksiniz çağrıldı, kısa süre içinde gelecektir.", "Taksi çağırdım, birkaç dakikaya gelir.", "Taksi çağırdık."),
      "Your taxi has been called and will arrive shortly.", "Такси вызвано и скоро приедет.",
      "Ihr Taxi wurde gerufen und wird in Kürze eintreffen."),
    F(("Masa rezervasyonunuz yapılmıştır.", "Masanızı ayırttık.", "Masa rezervasyonunuzu yaptık."),
      "Your table has been reserved.", "Ваш столик забронирован.", "Ihr Tisch wurde reserviert."),
    F(("Üzgünüm, o saat için yerimiz kalmadı.", "O saat için maalesef müsait yer yok.", "Maalesef o saat dolu."),
      "I am sorry, we are fully booked for that time.", "К сожалению, на это время мест нет.",
      "Es tut mir leid, für diese Zeit sind wir ausgebucht."),
    F(("Hesabınız hazır, resepsiyondan ödeme yapabilirsiniz.", "Hesabınız hazır."),
      "Your bill is ready. You can pay at the reception.", "Ваш счёт готов. Вы можете оплатить его на ресепшене.",
      "Ihre Rechnung ist fertig. Sie können an der Rezeption bezahlen."),
    F(("Kredi kartı ile ödeme kabul ediyoruz.", "Kredi kartı geçerlidir.", "Kartla ödeyebilirsiniz."),
      "We accept credit card payments.", "Мы принимаем оплату кредитной картой.", "Wir akzeptieren Kreditkartenzahlung."),
    F(("Hesabınızı kontrol ettik, hata düzeltildi.", "Hata düzeltildi.", "Hesabınızdaki hatayı düzelttik."),
      "We checked your bill and the mistake has been corrected.",
      "Мы проверили ваш счёт, ошибка исправлена.",
      "Wir haben Ihre Rechnung überprüft und den Fehler korrigiert."),
    F(("Yan odayı uyardık, rahatsızlık için özür dileriz.", "Yan odayı uyardık."),
      "We have warned the neighboring room. We apologize for the disturbance.",
      "Мы сделали замечание соседнему номеру. Приносим извинения за беспокойство.",
      "Wir haben das Nachbarzimmer verwarnt. Wir entschuldigen uns für die Störung."),
    F(("Yarın sabah sizi aramak için not aldım.", "Uyandırma servisini ayarladım.", "Uyandırma servisi ayarlandı."),
      "Your wake-up call has been set.", "Услуга будильника установлена.", "Ihr Weckruf wurde eingerichtet."),
    F(("Çamaşırlarınızı odanızdan alacağız.", "Çamaşırhane hizmeti ücretlidir."),
      "We will collect your laundry from your room. The laundry service is chargeable.",
      "Мы заберём ваше бельё из номера. Услуга прачечной платная.",
      "Wir holen Ihre Wäsche aus Ihrem Zimmer ab. Der Wäscheservice ist kostenpflichtig."),
    F(("Kasa şifresini sıfırlamak için teknik ekip gelecek.", "Kasanızı açmak için ekip gönderiyoruz."),
      "Our team will come to open your safe.", "Наша команда придёт, чтобы открыть ваш сейф.",
      "Unser Team kommt, um Ihren Safe zu öffnen."),
    F(("Keyifli bir konaklama geçirmenizi dileriz.", "İyi konaklamalar.", "İyi tatiller.", "İyi tatiller dileriz."),
      "We wish you an enjoyable stay.", "Желаем вам приятного отдыха.", "Wir wünschen Ihnen einen angenehmen Aufenthalt."),
    F(("Güle güle, tekrar bekleriz.", "Güle güle.", "Tekrar görüşmek üzere.", "Yine bekleriz."),
      "Goodbye, we look forward to welcoming you again.", "До свидания, будем рады видеть вас снова.",
      "Auf Wiedersehen, wir freuen uns, Sie wieder begrüßen zu dürfen."),
]

# Templates staff -> guest ({n} is replaced by the first number found in the staff message).
_TEMPLATES_FROM_TR: List[FromTR] = [
    F(("{n} numaralı odanıza ekip gönderiyoruz.", "101 numaralı odanıza ekip gönderiyoruz.",
       "101 numaralı odaya ekip gönderiyoruz."),
      "We are sending a team to room {n}.", "Мы направляем бригаду в номер {n}.",
      "Wir schicken ein Team zu Zimmer {n}."),
    F(("Oda numaranız {n}.", "Odanız 101.", "Oda numaranız 101."),
      "Your room number is {n}.", "Номер вашей комнаты — {n}.", "Ihre Zimmernummer ist {n}."),
    F(("{n} numaralı odanın temizliği yapıldı.", "101 numaralı odanın temizliği yapıldı."),
      "Room {n} has been cleaned.", "Уборка в номере {n} выполнена.", "Zimmer {n} wurde gereinigt."),
]

# Templates guest -> staff are declared in _GROUPS_TO_TR with T(...).

# =====================================================================
# INDEX BUILDING
# =====================================================================

_LANGS = ("en", "ru", "de")


def _is_template(tr: str) -> bool:
    return "{n}" in tr


def _build_to_tr():
    exact: Dict[str, str] = {}
    templates: Dict[str, str] = {}
    for tr, variants in _GROUPS_TO_TR:
        target = templates if _is_template(tr) else exact
        for v in variants:
            key = normalize_text(v, mask_numbers=_is_template(tr))
            if key and key not in target:
                target[key] = tr
        if _is_template(tr):
            # templates also act as exact matches for the literal 101 style text
            for v in variants:
                key = normalize_text(v)
                if key and key not in exact:
                    exact[key] = tr.replace("{n}", (_NUM_RE.search(v) or re.match(r"", "")).group(0)
                                            if _NUM_RE.search(v) else "")
    return exact, templates


def _build_from_tr():
    exact: Dict[str, Dict[str, str]] = {lang: {} for lang in _LANGS}
    templates: Dict[str, Dict[str, str]] = {lang: {} for lang in _LANGS}
    for variants, en, ru, de in _GROUPS_FROM_TR:
        for lang, text in zip(_LANGS, (en, ru, de)):
            for v in variants:
                key = normalize_text(v)
                if key and key not in exact[lang]:
                    exact[lang][key] = text
    for variants, en, ru, de in _TEMPLATES_FROM_TR:
        for lang, text in zip(_LANGS, (en, ru, de)):
            for v in variants:
                key = normalize_text(v, mask_numbers=True)
                if key and key not in templates[lang]:
                    templates[lang][key] = text
    return exact, templates


EXACT_MATCHES_TO_TR: Dict[str, str]
_TEMPLATES_TO_TR: Dict[str, str]
EXACT_MATCHES_TO_TR, _TEMPLATES_TO_TR = _build_to_tr()

EXACT_MATCHES_FROM_TR: Dict[str, Dict[str, str]]
_TEMPLATES_FROM_TR_INDEX: Dict[str, Dict[str, str]]
EXACT_MATCHES_FROM_TR, _TEMPLATES_FROM_TR_INDEX = _build_from_tr()


def _build_stripped(exact: Dict[str, str]) -> Dict[str, str]:
    """Index where politeness/filler words are removed from keys (second matching pass)."""
    out: Dict[str, str] = {}
    for k, v in exact.items():
        sk = _strip_fillers(k)
        if sk and sk not in out:
            out[sk] = v
    return out


_STRIPPED_TO_TR = _build_stripped(EXACT_MATCHES_TO_TR)
_STRIPPED_FROM_TR = {lang: _build_stripped(d) for lang, d in EXACT_MATCHES_FROM_TR.items()}
# Same filler-free index for masked template keys, so "hello i am from room 101" also covers "i am from room 305".
_TEMPLATES_STRIPPED_TO_TR = _build_stripped(_TEMPLATES_TO_TR)
_TEMPLATES_STRIPPED_FROM_TR = {lang: _build_stripped(d) for lang, d in _TEMPLATES_FROM_TR_INDEX.items()}

# =====================================================================
# LOOKUP
# =====================================================================

_FUZZY_CUTOFF = 0.90
_FUZZY_MIN_LEN = 10


def _digits(s: str) -> List[str]:
    return _NUM_RE.findall(s)


def _fuzzy(query: str, index: Dict[str, str]) -> Optional[str]:
    """Typo-tolerant match. Conservative: long enough strings, same numbers, high similarity."""
    if len(query) < _FUZZY_MIN_LEN:
        return None
    for cand in get_close_matches(query, index.keys(), n=3, cutoff=_FUZZY_CUTOFF):
        if _digits(cand) == _digits(query):
            return index[cand]
    return None


def _lookup(text: str, exact: Dict[str, str], templates: Dict[str, str],
            stripped: Dict[str, str], templates_stripped: Dict[str, str]) -> Optional[str]:
    if not text or not text.strip():
        return None

    norm = normalize_text(text)

    # 1) exact (normalized)
    hit = exact.get(norm)
    if hit is not None and "{n}" not in hit:
        return hit

    # 2) templates with numbers (room numbers etc.)
    m = _NUM_RE.search(text)
    if m:
        masked = normalize_text(text, mask_numbers=True)
        t = templates.get(masked)
        if t is None:
            t = templates_stripped.get(_strip_fillers(masked))
        if t is not None:
            return t.replace("{n}", m.group(0))

    # 3) without politeness words
    s_norm = _strip_fillers(norm)
    hit = stripped.get(s_norm)
    if hit is not None and "{n}" not in hit:
        return hit

    # 4) abbreviation / typo expansion, then repeat 1-3
    expanded = _expand_abbreviations(norm)
    if expanded != norm:
        hit = exact.get(expanded) or stripped.get(_strip_fillers(expanded))
        if hit is not None and "{n}" not in hit:
            return hit
        if m:
            masked = _expand_abbreviations(normalize_text(text, mask_numbers=True))
            t = templates.get(masked)
            if t is not None:
                return t.replace("{n}", m.group(0))

    # 5) conservative fuzzy match
    hit = _fuzzy(_strip_fillers(expanded), stripped)
    if hit is not None and "{n}" not in hit:
        return hit
    return None


def lookup_to_tr(text: str) -> Optional[str]:
    """Guest message (EN/RU/DE) -> Turkish from glossary, or None if not found."""
    return _lookup(text, EXACT_MATCHES_TO_TR, _TEMPLATES_TO_TR, _STRIPPED_TO_TR, _TEMPLATES_STRIPPED_TO_TR)


def lookup_from_tr(text: str, lang: str) -> Optional[str]:
    """Staff message (TR) -> en/ru/de from glossary, or None if not found."""
    lang = (lang or "").lower()[:2]
    if lang not in EXACT_MATCHES_FROM_TR:
        return None
    return _lookup(text, EXACT_MATCHES_FROM_TR[lang], _TEMPLATES_FROM_TR_INDEX[lang],
                   _STRIPPED_FROM_TR[lang], _TEMPLATES_STRIPPED_FROM_TR[lang])


# =====================================================================
# PRE-PROCESSING BEFORE SENDING TO LIBRETRANSLATE (when glossary misses)
# =====================================================================

_QUESTION_START = re.compile(
    r"^(can|could|would|will|do|does|did|is|are|am|where|what|when|how|why|who|which|may|"
    r"kann|können|könnten|wo|was|wann|wie|warum|ist|sind|gibt|haben|"
    r"можно|можете|могу|где|что|когда|как|почему|есть|сколько|ли)\b",
    re.IGNORECASE,
)
_LATIN_ABBR = {
    "pls": "please", "plz": "please", "plss": "please", "thx": "thanks", "tnx": "thanks", "rm": "room",
    "u": "you", "ur": "your", "tmrw": "tomorrow", "wifi": "Wi-Fi", "dont": "don't", "cant": "can't",
    "wont": "won't", "im": "I'm", "ive": "I've", "ac": "air conditioning",
}


def prepare_for_mt(text: str) -> str:
    """
    Light clean-up that usually improves LibreTranslate output on chat-style text:
    - collapse repeated letters/punctuation ("pleaseee!!!" -> "please!")
    - expand common chat abbreviations
    - capitalize the first letter, add a final "?" or "." if there is no end punctuation
    Does NOT change meaning; safe for any of the supported languages.
    """
    if not text:
        return text
    t = text.strip()
    t = re.sub(r"([!?.,])\1+", r"\1", t)
    t = re.sub(r"(\w)\1{3,}", r"\1", t)  # 4+ repeats -> 1 (keeps normal double letters)
    t = re.sub(r"\s+", " ", t)
    words = []
    for w in t.split(" "):
        bare = re.sub(r"[^\w]", "", w).lower()
        words.append(_LATIN_ABBR.get(bare, w) if bare in _LATIN_ABBR else w)
    t = " ".join(words)
    if t and t[0].islower():
        t = t[0].upper() + t[1:]
    if t and t[-1] not in ".!?…":
        t += "?" if _QUESTION_START.match(t) else "."
    return t
