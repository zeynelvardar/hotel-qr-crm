"""
chats/constants/glossary.py
Otelcilik sektörel sabit kalıpları ve exact-match çeviri tabloları.
Tüm anahtarlar küçük harfli ve normalize edilmiştir.
"""
from typing import Dict

EXACT_MATCHES_TO_TR: Dict[str, str] = {
    # ---------------------------------------------------------
    # 1. KARŞILAMA & PERSONEL / MİSAFİR TANITIMI
    # ---------------------------------------------------------
    "hello, welcome. i am from guest relations, i would be happy to assist you.": "Merhaba, hoş geldiniz. Ben Misafir İlişkileri departmanındanım. Size yardımcı olmaktan memnuniyet duyarım.",
    "здравствуйте, добро пожаловать. я из отдела по связям с гостями, буду рад вам помочь.": "Merhaba, hoş geldiniz. Ben Misafir İlişkileri departmanındanım. Size yardımcı olmaktan memnuniyet duyarım.",
    "hallo, herzlich willkommen. ich bin von der gästebetreuung, ich helfe ihnen gerne weiter.": "Merhaba, hoş geldiniz. Ben Misafir İlişkileri departmanındanım. Size yardımcı olmaktan memnuniyet duyarım.",
    
    # İsimli veya Numaralı Karşılamalar
    "hello, welcome. i am adam from guest relations, i would be happy to assist you.": "Merhaba, hoş geldiniz. Ben Misafir İlişkileri departmanından Adam. Size yardımcı olmaktan memnuniyet duyarım.",
    "hello its adam from room 101.": "Merhaba, ben 101 numaralı odadan Adam.",
    "hello it is adam from room 101.": "Merhaba, ben 101 numaralı odadan Adam.",
    "hello! i am a guest from room": "Merhaba, ben belirtilen odanın misafiriyim.",
    "здравствуйте! я гость из номера": "Merhaba, ben belirtilen odanın misafiriyim.",
    "hallo! ich bin ein gast aus zimmer": "Merhaba, ben belirtilen odanın misafiriyim.",
    "i am staying in a room": "Ben belirtilen odada kalıyorum.",
    "i am staying in room": "Ben belirtilen odada kalıyorum.",
    "я проживаю в номере": "Ben belirtilen odada kalıyorum.",
    "ich wohne im zimmer": "Ben belirtilen odada kalıyorum.",

    # ---------------------------------------------------------
    # 2. HOUSEKEEPING (TEMİZLİK & ODA İHTİYAÇLARI)
    # ---------------------------------------------------------
    "can you please clean the room": "Odayı temizleyebilir misiniz lütfen?",
    "can you please clean the room?": "Odayı temizleyebilir misiniz lütfen?",
    "не могли бы вы убрать номер, пожалуйста?": "Odayı temizleyebilir misiniz lütfen?",
    "können sie bitte das zimmer reinigen?": "Odayı temizleyebilir misiniz lütfen?",
    
    "can i get some towels please": "Havlu alabilir miyim lütfen?",
    "can i get some towels please?": "Havlu alabilir miyim lütfen?",
    "можно мне полотенца, пожалуйста?": "Havlu alabilir miyim lütfen?",
    "kann ich bitte einige handtücher haben?": "Havlu alabilir miyim lütfen?",
    
    "can you fill the minibar please": "Minibarı doldurabilir misiniz lütfen?",
    "can you fill the minibar please?": "Minibarı doldurabilir misiniz lütfen?",
    "не могли бы вы пополнить мини-бар, пожалуйста?": "Minibarı doldurabilir misiniz lütfen?",
    "können sie bitte die minibar auffüllen?": "Minibarı doldurabilir misiniz lütfen?",
    
    "could you bring some toilet paper to the room?": "Odaya tuvalet kağıdı getirebilir misiniz?",
    "можно принести в номер туалетную бумагу?": "Odaya tuvalet kağıdı getirebilir misiniz?",
    "könnten sie bitte toilettenpapier aufs zimmer bringen?": "Odaya tuvalet kağıdı getirebilir misiniz?",
    
    "could you please bring two more towels?": "Lütfen odaya iki havlu daha getirebilir misiniz?",
    "could you bring some water to the room?": "Odaya su getirebilir misiniz?",
    "can i ask for an extra blanket?": "Ekstra bir battaniye isteyebilir miyim?",

    # ---------------------------------------------------------
    # 3. F&B VE RESTORAN (YEME İÇME)
    # ---------------------------------------------------------
    "can we book the alacarte please?": "Alakart restoran için rezervasyon yapabilir miyiz, lütfen?",
    "can we book the a la carte please?": "Alakart restoran için rezervasyon yapabilir miyiz, lütfen?",
    "можем ли мы забронировать а ля карт, пожалуйста?": "Alakart restoran için rezervasyon yapabilir miyiz, lütfen?",
    "können wir bitte das à-la-carte-restaurant reservieren?": "Alakart restoran için rezervasyon yapabilir miyiz, lütfen?",
    
    "what time is breakfast?": "Kahvaltı saat kaçta?",
    "во сколько завтрак?": "Kahvaltı saat kaçta?",
    "um wie viel uhr ist das frühstück?": "Kahvaltı saat kaçta?",

    # ---------------------------------------------------------
    # 4. ÖNBÜRO, ÇIKIŞ & KAYIP EŞYA
    # ---------------------------------------------------------
    "hello, today i checked out from room 101, i forgot my stuff in the room. can you please check?": "Merhaba, bugün 101 numaralı odadan çıkış yaptım. Odada eşyalarımı unuttum. Kontrol edebilir misiniz, lütfen?",
    "hello, today i checked out from room 101, i forgot my things in the room. can you please check?": "Merhaba, bugün 101 numaralı odadan çıkış yaptım. Odada eşyalarımı unuttum. Kontrol edebilir misiniz, lütfen?",
    "здравствуйте, сегодня я выехал из номера 101 и забыл свои вещи. не могли бы вы проверить, пожалуйста?": "Merhaba, bugün 101 numaralı odadan çıkış yaptım. Odada eşyalarımı unuttum. Kontrol edebilir misiniz, lütfen?",
    "hallo, ich habe heute aus zimmer 101 ausgecheckt und meine sachen vergessen. könnten sie bitte nachsehen?": "Merhaba, bugün 101 numaralı odadan çıkış yaptım. Odada eşyalarımı unuttum. Kontrol edebilir misiniz, lütfen?",
    
    "can we leave our luggage at the reception?": "Bagajlarımızı resepsiyona bırakabilir miyiz?",
    "можем ли мы оставить наш багаж на ресепшене?": "Bagajlarımızı resepsiyona bırakabilir miyiz?",
    "können wir unser gepäck an der rezeption lassen?": "Bagajlarımızı resepsiyona bırakabilir miyiz?",
    
    "can i extend my room for a late check-out?": "Geç çıkış için odamın süresini uzatabilir miyim?",
    "how much is a late check out?": "Geç çıkış ücreti ne kadar?",
    "сколько стоит поздний выезд?": "Geç çıkış ücreti ne kadar?",
    "wie viel kostet ein später check-out?": "Geç çıkış ücreti ne kadar?",

    # ---------------------------------------------------------
    # 5. TEKNİK SERVİS & GENEL HİZMETLER
    # ---------------------------------------------------------
    "what is the wifi password?": "Wi-Fi şifresi nedir?",
    "какой пароль от wi-fi?": "Wi-Fi şifresi nedir?",
    "wie lautet das wlan-passwort?": "Wi-Fi şifresi nedir?",

    "can you call a taxi for me?": "Benim için taksi çağırabilir misiniz?",
    "can you call a taxi for me please?": "Benim için taksi çağırabilir misiniz, lütfen?",
    "вы не могли бы вызвать мне такси?": "Benim için taksi çağırabilir misiniz?",
    "können sie bitte ein taxi für mich rufen?": "Benim için taksi çağırabilir misiniz?",

    "the air conditioner in our room is not working, could you take a look?": "Odamızda klima çalışmıyor, bakabilir misiniz?",
    "the safe in our room is locked, could you help open it?": "Odamızdaki kasa kilitlendi, açılması için yardımcı olabilir misiniz?",
}

# ---------------------------------------------------------
# PERSONELDEN MİSAFİRE GİDEN MESAJLARIN ÇEVİRİSİ (TR -> EN/RU/DE)
# ---------------------------------------------------------
EXACT_MATCHES_FROM_TR: Dict[str, Dict[str, str]] = {
    "en": {
        "merhaba, hoş geldiniz. ben misafir ilişkileri departmanındanım. size yardımcı olmaktan memnuniyet duyarım.": "Hello, welcome. I am from the Guest Relations department. I would be happy to assist you.",
        "merhaba, hoş geldiniz. ben misafir ilişkileri departmanından adam. size yardımcı olmaktan memnuniyet duyarım.": "Hello, welcome. I am Adam from the Guest Relations department. I would be happy to assist you.",
        "alakart restoran için rezervasyon yapabilir miyiz, lütfen?": "Can we book the à la carte restaurant, please?",
        "odayı temizleyebilir misiniz lütfen?": "Can you please clean the room?",
        "minibarı doldurabilir misiniz lütfen?": "Can you fill the minibar, please?",
        "havlu alabilir miyim lütfen?": "Can I get some towels, please?",
        "merhaba, bugün 101 numaralı odadan çıkış yaptım. odada eşyalarımı unuttum. kontrol edebilir misiniz, lütfen?": "Hello, today I checked out from room 101. I forgot my stuff in the room. Can you please check?",
        "odada 'rahatsız etmeyin' uyarısı olduğu için oda temizliği yapılamadı.": "The room could not be cleaned because the 'Do Not Disturb' sign was on.",
        "wi-fi şifresi nedir?": "What is the Wi-Fi password?",
        "benim için taksi çağırabilir misiniz?": "Can you call a taxi for me?"
    },
    "ru": {
        "merhaba, hoş geldiniz. ben misafir ilişkileri departmanındanım. size yardımcı olmaktan memnuniyet duyarım.": "Здравствуйте, добро пожаловать. Я из отдела по связям с гостями. Буду рад вам помочь.",
        "merhaba, hoş geldiniz. ben misafir ilişkileri departmanından adam. size yardımcı olmaktan memnuniyet duyarım.": "Здравствуйте, добро пожаловать. Я Адам из отдела по связям с гостями. Буду рад вам помочь.",
        "alakart restoran için rezervasyon yapabilir miyiz, lütfen?": "Можем ли мы забронировать ресторан а ля карт, пожалуйста?",
        "odayı temizleyebilir misiniz lütfen?": "Не могли бы вы убрать номер, пожалуйста?",
        "minibarı doldurabilir misiniz lütfen?": "Не могли бы вы пополнить мини-бар, пожалуйста?",
        "havlu alabilir miyim lütfen?": "Можно мне полотенца, пожалуйста?",
        "merhaba, bugün 101 numaralı odadan çıkış yaptım. odada eşyalarımı unuttum. kontrol edebilir misiniz, lütfen?": "Здравствуйте, сегодня я выехал из номера 101 и забыл свои вещи. Не могли бы вы проверить, пожалуйста?",
        "odada 'rahatsız etmeyin' uyarısı olduğu için oda temizliği yapılamadı.": "Уборку в номере не удалось провести, потому что у вас была включена табличка «Не беспокоить».",
        "wi-fi şifresi nedir?": "Какой пароль от Wi-Fi?",
        "benim için taksi çağırabilir misiniz?": "Вы не могли бы вызвать мне такси?"
    },
    "de": {
        "merhaba, hoş geldiniz. ben misafir ilişkileri departmanındanım. size yardımcı olmaktan memnuniyet duyarım.": "Hallo, herzlich willkommen. Ich bin von der Gästebetreuung. Ich helfe Ihnen gerne weiter.",
        "merhaba, hoş geldiniz. ben misafir ilişkileri departmanından adam. size yardımcı olmaktan memnuniyet duyarım.": "Hallo, herzlich willkommen. Ich bin Adam von der Gästebetreuung. Ich helfe Ihnen gerne weiter.",
        "alakart restoran için rezervasyon yapabilir miyiz, lütfen?": "Können wir bitte das À-la-carte-Restaurant reservieren?",
        "odayı temizleyebilir misiniz lütfen?": "Können Sie bitte das Zimmer reinigen?",
        "minibarı doldurabilir misiniz lütfen?": "Können Sie bitte die Minibar auffüllen?",
        "havlu alabilir miyim lütfen?": "Kann ich bitte einige Handtücher haben?",
        "merhaba, bugün 101 numaralı odadan çıkış yaptım. odada eşyalarımı unuttum. kontrol edebilir misiniz, lütfen?": "Hallo, ich habe heute aus Zimmer 101 ausgecheckt und meine Sachen vergessen. Könnten Sie bitte nachsehen?",
        "odada 'rahatsız etmeyin' uyarısı olduğu için oda temizliği yapılamadı.": "Das Zimmer konnte nicht gereinigt werden, da das 'Bitte nicht stören'-Schild angebracht war.",
        "wi-fi şifresi nedir?": "Wie lautet das WLAN-Passwort?",
        "benim için taksi çağırabilir misiniz?": "Können Sie bitte ein Taxi für mich rufen?"
    }
}