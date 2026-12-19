"""
chats/constants/glossary.py
Otelcilik sektörel sabit kalıpları ve exact-match çeviri tabloları.
Tüm anahtarlar küçük harfli ve normalize edilmiştir.

Notlar:
- Çeviriler hazırlanırken web araştırması yapılmadı; ana dil kontrolü önerilir.
- Anahtarlar normalize edilmiş halde olmalıdır (küçük harf, fazla boşluk yok).
  Noktalama farkı istenirse aynı cümlenin "?" / "." varyantları ayrıca eklenmelidir.
- Oda numarası, isim vb. değişken alanlar için şablon yerine tam eşleşme kullanılır.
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

    "hello, i have a reservation under my name.": "Merhaba, adıma yapılmış bir rezervasyonum var.",
    "здравствуйте, у меня забронирован номер на моё имя.": "Merhaba, adıma yapılmış bir rezervasyonum var.",
    "hallo, ich habe eine reservierung auf meinen namen.": "Merhaba, adıma yapılmış bir rezervasyonum var.",

    "hello, i would like to check in, please.": "Merhaba, check-in yapmak istiyorum, lütfen.",
    "здравствуйте, я хотел бы зарегистрироваться на заселение, пожалуйста.": "Merhaba, check-in yapmak istiyorum, lütfen.",
    "hallo, ich möchte bitte einchecken.": "Merhaba, check-in yapmak istiyorum, lütfen.",

    "do you speak english?": "İngilizce konuşuyor musunuz?",
    "вы говорите по-английски?": "İngilizce konuşuyor musunuz?",
    "sprechen sie englisch?": "İngilizce konuşuyor musunuz?",

    "can you speak slowly, please?": "Lütfen biraz yavaş konuşabilir misiniz?",
    "не могли бы вы говорить медленнее, пожалуйста?": "Lütfen biraz yavaş konuşabilir misiniz?",
    "könnten sie bitte langsamer sprechen?": "Lütfen biraz yavaş konuşabilir misiniz?",

    "i do not understand, can you repeat please?": "Anlamadım, lütfen tekrar eder misiniz?",
    "я не понимаю, не могли бы вы повторить?": "Anlamadım, lütfen tekrar eder misiniz?",
    "ich verstehe nicht, könnten sie das bitte wiederholen?": "Anlamadım, lütfen tekrar eder misiniz?",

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

    "could you bring an extra pillow, please?": "Lütfen ekstra bir yastık getirebilir misiniz?",
    "можно ещё одну подушку, пожалуйста?": "Lütfen ekstra bir yastık getirebilir misiniz?",
    "könnten sie bitte ein zusätzliches kissen bringen?": "Lütfen ekstra bir yastık getirebilir misiniz?",

    "the room is very cold, can you check the heating?": "Oda çok soğuk, ısıtmayı kontrol edebilir misiniz?",
    "в номере очень холодно, можете проверить отопление?": "Oda çok soğuk, ısıtmayı kontrol edebilir misiniz?",
    "im zimmer ist es sehr kalt, können sie die heizung überprüfen?": "Oda çok soğuk, ısıtmayı kontrol edebilir misiniz?",

    "the room is too hot, can you check the air conditioning?": "Oda çok sıcak, klimayı kontrol edebilir misiniz?",
    "в номере очень жарко, можете проверить кондиционер?": "Oda çok sıcak, klimayı kontrol edebilir misiniz?",
    "im zimmer ist es sehr warm, können sie die klimaanlage überprüfen?": "Oda çok sıcak, klimayı kontrol edebilir misiniz?",

    "there is no hot water in the bathroom.": "Banyoda sıcak su yok.",
    "в ванной нет горячей воды.": "Banyoda sıcak su yok.",
    "im badezimmer gibt es kein warmes wasser.": "Banyoda sıcak su yok.",

    "the tv is not working, can you help?": "Televizyon çalışmıyor, yardımcı olabilir misiniz?",
    "телевизор не работает, можете помочь?": "Televizyon çalışmıyor, yardımcı olabilir misiniz?",
    "der fernseher funktioniert nicht, können sie helfen?": "Televizyon çalışmıyor, yardımcı olabilir misiniz?",

    "there is no internet connection in my room.": "Odamda internet bağlantısı yok.",
    "в моем номере нет интернета.": "Odamda internet bağlantısı yok.",
    "in meinem zimmer gibt es keine internetverbindung.": "Odamda internet bağlantısı yok.",

    "please do not disturb the room until tomorrow morning.": "Lütfen yarın sabaha kadar odayı rahatsız etmeyin.",
    "пожалуйста, не беспокойте номер до завтрашнего утра.": "Lütfen yarın sabaha kadar odayı rahatsız etmeyin.",
    "bitte stören sie das zimmer bis morgen früh nicht.": "Lütfen yarın sabaha kadar odayı rahatsız etmeyin.",

    "we do not need housekeeping today, thank you.": "Bugün oda temizliğine ihtiyacımız yok, teşekkürler.",
    "сегодня уборка не нужна, спасибо.": "Bugün oda temizliğine ihtiyacımız yok, teşekkürler.",
    "wir benötigen heute keine zimmerreinigung, danke.": "Bugün oda temizliğine ihtiyacımız yok, teşekkürler.",

    "can you change the bed sheets, please?": "Çarşafları değiştirebilir misiniz, lütfen?",
    "можете поменять постельное белье, пожалуйста?": "Çarşafları değiştirebilir misiniz, lütfen?",
    "könnten sie bitte die bettwäsche wechseln?": "Çarşafları değiştirebilir misiniz, lütfen?",

    "there is an insect in the room.": "Odada bir böcek var.",
    "в номере насекомое.": "Odada bir böcek var.",
    "im zimmer ist ein insekt.": "Odada bir böcek var.",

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

    "where is the restaurant?": "Restoran nerede?",
    "где ресторан?": "Restoran nerede?",
    "wo ist das restaurant?": "Restoran nerede?",

    "can i have a table for two at 8 pm?": "Saat 20.00'de iki kişilik bir masa alabilir miyim?",
    "можно столик на двоих в 20:00?": "Saat 20.00'de iki kişilik bir masa alabilir miyim?",
    "kann ich um 20 uhr einen tisch für zwei personen haben?": "Saat 20.00'de iki kişilik bir masa alabilir miyim?",

    "is the breakfast included in my room price?": "Kahvaltı oda fiyatına dahil mi?",
    "входит ли завтрак в стоимость номера?": "Kahvaltı oda fiyatına dahil mi?",
    "ist das frühstück im zimmerpreis inbegriffen?": "Kahvaltı oda fiyatına dahil mi?",

    "do you have a vegetarian menu?": "Vejetaryen menünüz var mı?",
    "у вас есть вегетарианское меню?": "Vejetaryen menünüz var mı?",
    "haben sie ein vegetarisches menü?": "Vejetaryen menünüz var mı?",

    "i have a gluten allergy, what can i eat?": "Gluten alerjim var, ne yiyebilirim?",
    "у меня аллергия на глютен, что я могу есть?": "Gluten alerjim var, ne yiyebilirim?",
    "ich habe eine glutenallergie, was kann ich essen?": "Gluten alerjim var, ne yiyebilirim?",

    "i would like to order room service, please.": "Oda servisi sipariş etmek istiyorum, lütfen.",
    "я хотел бы заказать обслуживание в номер, пожалуйста.": "Oda servisi sipariş etmek istiyorum, lütfen.",
    "ich möchte bitte room service bestellen.": "Oda servisi sipariş etmek istiyorum, lütfen.",

    "can i get the bill for my room, please?": "Oda hesabımı alabilir miyim, lütfen?",
    "можно счет за номер, пожалуйста?": "Oda hesabımı alabilir miyim, lütfen?",
    "kann ich bitte die rechnung für mein zimmer haben?": "Oda hesabımı alabilir miyim, lütfen?",

    "is the swimming pool open now?": "Yüzme havuzu şu an açık mı?",
    "открыт ли сейчас бассейн?": "Yüzme havuzu şu an açık mı?",
    "ist das schwimmbad jetzt geöffnet?": "Yüzme havuzu şu an açık mı?",

    "when does the bar close?": "Bar saat kaçta kapanıyor?",
    "во сколько закрывается бар?": "Bar saat kaçta kapanıyor?",
    "wann schließt die bar?": "Bar saat kaçta kapanıyor?",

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

    "what time is check-out?": "Çıkış saati kaçta?",
    "во сколько выезд из номера?": "Çıkış saati kaçta?",
    "um wie viel uhr ist der check-out?": "Çıkış saati kaçta?",

    "can i get a receipt, please?": "Lütfen bir fiş alabilir miyim?",
    "можно чек, пожалуйста?": "Lütfen bir fiş alabilir miyim?",
    "kann ich bitte eine quittung bekommen?": "Lütfen bir fiş alabilir miyim?",

    "can i pay by credit card?": "Kredi kartıyla ödeme yapabilir miyim?",
    "можно оплатить картой?": "Kredi kartıyla ödeme yapabilir miyim?",
    "kann ich mit kreditkarte bezahlen?": "Kredi kartıyla ödeme yapabilir miyim?",

    "i think there is a mistake on my bill.": "Hesabımda bir hata olduğunu düşünüyorum.",
    "я думаю, в счёте есть ошибка.": "Hesabımda bir hata olduğunu düşünüyorum.",
    "ich glaube, auf meiner rechnung ist ein fehler.": "Hesabımda bir hata olduğunu düşünüyorum.",

    "can you call me a taxi to the airport at 6 am?": "Sabah saat 06.00'da havalimanına bir taksi çağırabilir misiniz?",
    "можете вызвать такси в аэропорт на 6 утра?": "Sabah saat 06.00'da havalimanına bir taksi çağırabilir misiniz?",
    "können sie mir um 6 uhr morgens ein taxi zum flughafen rufen?": "Sabah saat 06.00'da havalimanına bir taksi çağırabilir misiniz?",

    "i left my passport in the room.": "Pasaportumu odada unuttum.",
    "я оставил паспорт в номере.": "Pasaportumu odada unuttum.",
    "ich habe meinen reisepass im zimmer vergessen.": "Pasaportumu odada unuttum.",

    "i lost my room key.": "Oda anahtarımı kaybettim.",
    "я потерял ключ от номера.": "Oda anahtarımı kaybettim.",
    "ich habe meinen zimmerschlüssel verloren.": "Oda anahtarımı kaybettim.",

    "can i have a safe deposit box?": "Bir kasa kutusu alabilir miyim?",
    "можно ли арендовать сейф?": "Bir kasa kutusu alabilir miyim?",
    "kann ich ein schließfach haben?": "Bir kasa kutusu alabilir miyim?",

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

    "where can i get a doctor?": "Doktora nereden ulaşabilirim?",
    "где можно найти врача?": "Doktora nereden ulaşabilirim?",
    "wo finde ich einen arzt?": "Doktora nereden ulaşabilirim?",

    "i need a pharmacy, where is the nearest one?": "Eczaneye ihtiyacım var, en yakın eczane nerede?",
    "мне нужна аптека, где ближайшая?": "Eczaneye ihtiyacım var, en yakın eczane nerede?",
    "ich brauche eine apotheke, wo ist die nächste?": "Eczaneye ihtiyacım var, en yakın eczane nerede?",

    "i feel unwell, please call the reception.": "Kendimi iyi hissetmiyorum, lütfen resepsiyonu arayın.",
    "мне плохо, пожалуйста, позвоните на ресепшен.": "Kendimi iyi hissetmiyorum, lütfen resepsiyonu arayın.",
    "es geht mir nicht gut, bitte rufen sie die rezeption an.": "Kendimi iyi hissetmiyorum, lütfen resepsiyonu arayın.",

    "there is a strong smell of gas in the corridor.": "Koridorda güçlü bir gaz kokusu var.",
    "в коридоре сильный запах газа.": "Koridorda güçlü bir gaz kokusu var.",
    "im flur riecht es stark nach gas.": "Koridorda güçlü bir gaz kokusu var.",

    "the fire alarm is ringing.": "Yangın alarmı çalıyor.",
    "звонит пожарная сигнализация.": "Yangın alarmı çalıyor.",
    "der feueralarm klingelt.": "Yangın alarmı çalıyor.",

    "can you wake me up at 7 am tomorrow?": "Yarın sabah saat 07.00'de beni uyandırabilir misiniz?",
    "можете разбудить меня завтра в 7 утра?": "Yarın sabah saat 07.00'de beni uyandırabilir misiniz?",
    "können sie mich morgen um 7 uhr wecken?": "Yarın sabah saat 07.00'de beni uyandırabilir misiniz?",

    "is there a laundry service?": "Çamaşırhane hizmeti var mı?",
    "есть ли услуга прачечной?": "Çamaşırhane hizmeti var mı?",
    "gibt es einen wäscheservice?": "Çamaşırhane hizmeti var mı?",

    "where can i park my car?": "Arabamı nereye park edebilirim?",
    "где я могу припарковать машину?": "Arabamı nereye park edebilirim?",
    "wo kann ich mein auto parken?": "Arabamı nereye park edebilirim?",

    # ---------------------------------------------------------
    # 6. GÜRÜLTÜ, ŞİKAYET & MEMNUNİYETSİZLİK
    # ---------------------------------------------------------
    "the room next to us is very noisy, can you help?": "Yan odamız çok gürültülü, yardımcı olabilir misiniz?",
    "соседний номер очень шумный, можете помочь?": "Yan odamız çok gürültülü, yardımcı olabilir misiniz?",
    "das zimmer neben uns ist sehr laut, können sie helfen?": "Yan odamız çok gürültülü, yardımcı olabilir misiniz?",

    "i am not satisfied with my room, can i change it?": "Odamdan memnun değilim, oda değiştirebilir miyim?",
    "я недоволен своим номером, могу ли я его поменять?": "Odamdan memnun değilim, oda değiştirebilir miyim?",
    "ich bin mit meinem zimmer nicht zufrieden, kann ich wechseln?": "Odamdan memnun değilim, oda değiştirebilir miyim?",

    "i would like to make a complaint.": "Bir şikayette bulunmak istiyorum.",
    "я хотел бы подать жалобу.": "Bir şikayette bulunmak istiyorum.",
    "ich möchte mich beschweren.": "Bir şikayette bulunmak istiyorum.",

    "the service in the restaurant was very slow.": "Restorandaki servis çok yavaştı.",
    "обслуживание в ресторане было очень медленным.": "Restorandaki servis çok yavaştı.",
    "der service im restaurant war sehr langsam.": "Restorandaki servis çok yavaştı.",

    "the food was cold when it arrived.": "Yemek geldiğinde soğuktu.",
    "когда принесли еду, она была холодной.": "Yemek geldiğinde soğuktu.",
    "als das essen kam, war es kalt.": "Yemek geldiğinde soğuktu.",

    "the room is not clean, please send someone to check.": "Oda temiz değil, lütfen kontrol etmek için birini gönderin.",
    "номер не убран, пожалуйста, пришлите кого-нибудь проверить.": "Oda temiz değil, lütfen kontrol etmek için birini gönderin.",
    "das zimmer ist nicht sauber, bitte schicken sie jemanden zur kontrolle.": "Oda temiz değil, lütfen kontrol etmek için birini gönderin.",

    # ---------------------------------------------------------
    # 7. TEŞEKKÜR, VEDA & GENEL NEZAKET
    # ---------------------------------------------------------
    "thank you very much for your help.": "Yardımınız için çok teşekkür ederim.",
    "спасибо большое за помощь.": "Yardımınız için çok teşekkür ederim.",
    "vielen dank für ihre hilfe.": "Yardımınız için çok teşekkür ederim.",

    "good morning": "Günaydın.",
    "доброе утро": "Günaydın.",
    "guten morgen": "Günaydın.",

    "good night": "İyi geceler.",
    "спокойной ночи": "İyi geceler.",
    "gute nacht": "İyi geceler.",

    "goodbye, have a nice day.": "Hoşça kalın, iyi günler.",
    "до свидания, хорошего дня.": "Hoşça kalın, iyi günler.",
    "auf wiedersehen, schönen tag noch.": "Hoşça kalın, iyi günler.",

    "sorry, i do not have time right now.": "Üzgünüm, şu an vaktim yok.",
    "извините, сейчас у меня нет времени.": "Üzgünüm, şu an vaktim yok.",
    "entschuldigung, ich habe gerade keine zeit.": "Üzgünüm, şu an vaktim yok.",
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
        "benim için taksi çağırabilir misiniz?": "Can you call a taxi for me?",
        "hoş geldiniz, size nasıl yardımcı olabilirim?": "Welcome, how can I help you?",
        "check-in işleminiz tamamlandı, iyi konaklamalar dileriz.": "Your check-in is complete. We wish you a pleasant stay.",
        "check-out saatiniz öğlen 12.00'dir.": "Your check-out time is 12:00 noon.",
        "geç çıkış talebiniz için saat 14.00'e kadar uzatma yapabiliriz.": "We can extend your check-out until 2:00 PM for a late check-out request.",
        "kahvaltı salonumuz 07.00 ile 10.30 saatleri arasında açıktır.": "Our breakfast restaurant is open from 7:00 to 10:30 AM.",
        "odanıza en kısa sürede bir ekip göndereceğiz.": "We will send a team to your room as soon as possible.",
        "sorununuz için özür dileriz, konuyu hemen ilgilendiriyoruz.": "We apologize for the inconvenience, we are looking into it right away.",
        "yardımcı olabileceğim başka bir konu var mı?": "Is there anything else I can help you with?",
        "havalimanı transferiniz sabah 06.00'da hazır olacak.": "Your airport transfer will be ready at 6:00 AM.",
        "wi-fi bağlantı bilgileriniz oda kartınızın arkasındadır.": "Your Wi-Fi details are on the back of your room card.",
        "minibar kullanımınız hesabınıza işlenecektir.": "Your minibar usage will be charged to your account.",
        "lütfen hesabınızı kontrol etmek için resepsiyona uğrayın.": "Please stop by the reception to check your bill.",
        "havuz ve spa alanı saat 09.00 ile 21.00 arasında hizmetinizdedir.": "The pool and spa area are open for you from 9:00 AM to 9:00 PM.",
        "kayıp eşyanızı bulduk, resepsiyondan teslim alabilirsiniz.": "We found your lost item. You can collect it from the reception.",
        "oda değişikliği talebiniz alınmıştır, kısa süre içinde bilgilendirileceksiniz.": "Your room change request has been received. You will be informed shortly.",
        "rezervasyonunuz onaylanmıştır.": "Your reservation has been confirmed.",
        "bir dakika lütfen, konuyu kontrol ediyorum.": "One moment please, I am checking on this.",
        "bu hizmet ücretlidir, fiyat bilgisini size iletebilirim.": "This service is chargeable. I can share the price details with you.",
        "eczane ve doktor ihtiyacınız olursa resepsiyon size yardımcı olacaktır.": "If you need a pharmacy or a doctor, the reception will assist you.",
        "acil bir durumda lütfen dahili 0 numarayı arayın.": "In case of an emergency, please dial extension 0.",
        "iyi geceler, iyi uykular dileriz.": "Good night, we wish you a pleasant sleep.",
        "iyi günler dileriz.": "Have a nice day.",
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
        "benim için taksi çağırabilir misiniz?": "Вы не могли бы вызвать мне такси?",
        "hoş geldiniz, size nasıl yardımcı olabilirim?": "Добро пожаловать, чем могу помочь?",
        "check-in işleminiz tamamlandı, iyi konaklamalar dileriz.": "Ваше заселение завершено. Желаем приятного пребывания.",
        "check-out saatiniz öğlen 12.00'dir.": "Время выезда из номера — 12:00.",
        "geç çıkış talebiniz için saat 14.00'e kadar uzatma yapabiliriz.": "По вашему запросу мы можем продлить выезд до 14:00.",
        "kahvaltı salonumuz 07.00 ile 10.30 saatleri arasında açıktır.": "Наш ресторан для завтрака открыт с 7:00 до 10:30.",
        "odanıza en kısa sürede bir ekip göndereceğiz.": "Мы отправим к вам в номер бригаду как можно скорее.",
        "sorununuz için özür dileriz, konuyu hemen ilgilendiriyoruz.": "Приносим извинения за неудобства, мы сразу займёмся этим вопросом.",
        "yardımcı olabileceğim başka bir konu var mı?": "Могу ли я помочь вам с чем-нибудь ещё?",
        "havalimanı transferiniz sabah 06.00'da hazır olacak.": "Ваш трансфер в аэропорт будет готов в 6:00.",
        "wi-fi bağlantı bilgileriniz oda kartınızın arkasındadır.": "Данные для подключения Wi-Fi указаны на обратной стороне вашей карты от номера.",
        "minibar kullanımınız hesabınıza işlenecektir.": "Использование мини-бара будет добавлено в ваш счёт.",
        "lütfen hesabınızı kontrol etmek için resepsiyona uğrayın.": "Пожалуйста, зайдите на ресепшен, чтобы проверить ваш счёт.",
        "havuz ve spa alanı saat 09.00 ile 21.00 arasında hizmetinizdedir.": "Бассейн и зона спа работают для вас с 9:00 до 21:00.",
        "kayıp eşyanızı bulduk, resepsiyondan teslim alabilirsiniz.": "Мы нашли вашу потерянную вещь, вы можете забрать её на ресепшене.",
        "oda değişikliği talebiniz alınmıştır, kısa süre içinde bilgilendirileceksiniz.": "Ваш запрос на смену номера принят, вскоре мы вас проинформируем.",
        "rezervasyonunuz onaylanmıştır.": "Ваше бронирование подтверждено.",
        "bir dakika lütfen, konuyu kontrol ediyorum.": "Одну минуту, пожалуйста, я уточняю этот вопрос.",
        "bu hizmet ücretlidir, fiyat bilgisini size iletebilirim.": "Эта услуга платная, я могу сообщить вам стоимость.",
        "eczane ve doktor ihtiyacınız olursa resepsiyon size yardımcı olacaktır.": "Если вам понадобится аптека или врач, ресепшен поможет вам.",
        "acil bir durumda lütfen dahili 0 numarayı arayın.": "В экстренной ситуации, пожалуйста, наберите внутренний номер 0.",
        "iyi geceler, iyi uykular dileriz.": "Спокойной ночи, приятных снов.",
        "iyi günler dileriz.": "Хорошего дня.",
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
        "benim için taksi çağırabilir misiniz?": "Können Sie bitte ein Taxi für mich rufen?",
        "hoş geldiniz, size nasıl yardımcı olabilirim?": "Willkommen, wie kann ich Ihnen helfen?",
        "check-in işleminiz tamamlandı, iyi konaklamalar dileriz.": "Ihr Check-in ist abgeschlossen. Wir wünschen Ihnen einen angenehmen Aufenthalt.",
        "check-out saatiniz öğlen 12.00'dir.": "Ihre Check-out-Zeit ist 12:00 Uhr mittags.",
        "geç çıkış talebiniz için saat 14.00'e kadar uzatma yapabiliriz.": "Für Ihren späten Check-out können wir die Zeit bis 14:00 Uhr verlängern.",
        "kahvaltı salonumuz 07.00 ile 10.30 saatleri arasında açıktır.": "Unser Frühstücksraum ist von 7:00 bis 10:30 Uhr geöffnet.",
        "odanıza en kısa sürede bir ekip göndereceğiz.": "Wir schicken so schnell wie möglich ein Team zu Ihrem Zimmer.",
        "sorununuz için özür dileriz, konuyu hemen ilgilendiriyoruz.": "Wir entschuldigen uns für die Unannehmlichkeiten, wir kümmern uns sofort darum.",
        "yardımcı olabileceğim başka bir konu var mı?": "Kann ich Ihnen noch bei etwas anderem helfen?",
        "havalimanı transferiniz sabah 06.00'da hazır olacak.": "Ihr Flughafentransfer wird um 6:00 Uhr morgens bereitstehen.",
        "wi-fi bağlantı bilgileriniz oda kartınızın arkasındadır.": "Ihre WLAN-Zugangsdaten finden Sie auf der Rückseite Ihrer Zimmerkarte.",
        "minibar kullanımınız hesabınıza işlenecektir.": "Ihre Minibar-Nutzung wird Ihrem Konto belastet.",
        "lütfen hesabınızı kontrol etmek için resepsiyona uğrayın.": "Bitte kommen Sie an der Rezeption vorbei, um Ihre Rechnung zu prüfen.",
        "havuz ve spa alanı saat 09.00 ile 21.00 arasında hizmetinizdedir.": "Pool und Spa-Bereich stehen Ihnen von 9:00 bis 21:00 Uhr zur Verfügung.",
        "kayıp eşyanızı bulduk, resepsiyondan teslim alabilirsiniz.": "Wir haben Ihren verlorenen Gegenstand gefunden. Sie können ihn an der Rezeption abholen.",
        "oda değişikliği talebiniz alınmıştır, kısa süre içinde bilgilendirileceksiniz.": "Ihre Anfrage zur Zimmeränderung ist eingegangen. Sie werden in Kürze informiert.",
        "rezervasyonunuz onaylanmıştır.": "Ihre Reservierung wurde bestätigt.",
        "bir dakika lütfen, konuyu kontrol ediyorum.": "Einen Moment bitte, ich prüfe das gerade.",
        "bu hizmet ücretlidir, fiyat bilgisini size iletebilirim.": "Dieser Service ist kostenpflichtig. Ich kann Ihnen gerne die Preisinformationen mitteilen.",
        "eczane ve doktor ihtiyacınız olursa resepsiyon size yardımcı olacaktır.": "Falls Sie eine Apotheke oder einen Arzt benötigen, hilft Ihnen die Rezeption gerne weiter.",
        "acil bir durumda lütfen dahili 0 numarayı arayın.": "Im Notfall wählen Sie bitte die interne Nummer 0.",
        "iyi geceler, iyi uykular dileriz.": "Gute Nacht, wir wünschen Ihnen einen angenehmen Schlaf.",
        "iyi günler dileriz.": "Wir wünschen Ihnen einen schönen Tag.",
    },
}