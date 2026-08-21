#Otel Modeli

import uuid
from django.db import models # models = veritabanı tablolarını python sınıfları olarak tanımlamayı sağlayan modül. 

# ============================================================
# OTEL YÖNETİM ALTYAPISI
# ============================================================
class Hotel(models.Model):
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False) #her kayıt için benzersiz kimlik atar
    name = models.CharField(max_length=255, verbose_name="Otel Adı") #kullanıcının otel adı girmesini sağlar
    is_active = models.BooleanField(default=True, verbose_name="Aktif mi?") #kullanıcı aktif mi değil mi?
    welcome_message = models.TextField(
        default="Merhaba! Size nasıl yardımcı olabiliriz?",
        verbose_name="Karşılama mesajı"
    )
    created_at = models.DateTimeField(auto_now_add=True) #tarih saat oluşturur, kayıt ilk oluşturulduğu anda mevcut saati otomatik yazar.
    updated_at = models.DateTimeField(auto_now=True) #tarih saat oluşturur

    class Meta: #django davranış ayarları sınıfı
        db_table = "hotels"
        verbose_name = "Otel"
        verbose_name_plural = "Oteller"

    def __str__(self): #nesnenin görülen adını belirler.
        return self.name
    

# ============================================================
# HAZIR CEVAP (CANNED RESPONSE) YÖNETİMİ
# ============================================================
class CannedResponse(models.Model): #hazır cevapları temsil eden veritabanı modeli.
    hotel = models.ForeignKey(  # Hotel modeliyle bire-çok (Many-to-One) ilişki kurar.
        Hotel, #Hangi otel kaydına ait olduğunu belirtir
        on_delete=models.CASCADE, #otel sinilirse ona bağlı hazır cevaplar da gider.
        related_name="canned_responses",
        db_index=True, #veritabanı indeksi oluştur, sorgular hızlanır
        verbose_name="İlgili Otel"
    )

    title = models.CharField(max_length=100, verbose_name="Kısayol Başlığı")
    content = models.TextField(verbose_name="Hazır Şablon İçeriği")
    created_at = models.DateTimeField(auto_now_add=True, verbose_name="Oluşturulma Tarihi")
    updated_at = models.DateTimeField(auto_now=True, verbose_name="Güncellenme Tarihi")

    class Meta:
        db_table = "canned_responses"
        verbose_name = "Hazır Cevap"
        verbose_name_plural = "Hazır Cevaplar"

        constraints = [
            models.UniqueConstraint(
                fields=["hotel", "title"],
                name="unique_hotel_canned_response_title"
            )
        ]
        

    def __str__(self):
        return f"{self.title} ({self.hotel.name})"