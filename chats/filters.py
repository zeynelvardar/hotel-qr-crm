# ==============================================================================
# MULTI-TENANT OTEL İZOLASYON FİLTRESİ (Saas Data Security Layer)
# Açıklama: Farklı otellerin verilerinin birbirine sızmasını (Data Leakage) 
# engellemek için QuerySet seviyesinde otomatik `hotel_id` kapsamı uygular.
# ==============================================================================

from rest_framework import filters # DRF filtreleme taban sınıfı import

class TenantHotelFilter(filters.BaseFilterBackend): # Multi-tenant veri izolasyon filtre sınıf

    def filter_queryset(self, request, queryset, view): # QuerySet'i istek bazlı filtreleyen ana metod
        user = request.user # İstekte bulunan mevcut kullanıcı nesnesini alır

        if not user.is_authenticated: # # Kullanıcı oturum açmamışsa
            return queryset.none() # Güvenlik için boş queryset döndür.

        if getattr(user, "is_superuser", False) or getattr(user, "role", "") == "SUPERADMIN":  # Superadmin veya sistem yöneticisi kontrolü
            return queryset # Tüm verileri filtresiz erişime açar.
        
        if getattr(user, "hotel_id", None): #kullanıcı otele atalı mı değil mi kontrolü
            return queryset.filter(hotel_id=user.hotel_id) #verileri sadece otel ID'sine göre süzer.
        
        return queryset.none() #gruba uymayan yetkisiz hesaplar için erişimi kapatır.
        