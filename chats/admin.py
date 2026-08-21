# chats/admin.py

from django.contrib import admin
from .models import ChatSession, Message, Tag


@admin.register(Tag)
class TagAdmin(admin.ModelAdmin):
    list_display = ('name', 'hotel', 'color_code')
    list_filter = ('hotel',)
    search_fields = ('name', 'hotel__name')


@admin.register(ChatSession)
class ChatSessionAdmin(admin.ModelAdmin):
    list_display = ('guest_name', 'room_number', 'hotel', 'status', 'created_at')
    list_filter = ('hotel', 'status')
    search_fields = ('guest_name', 'room_number')


@admin.register(Message)
class MessageAdmin(admin.ModelAdmin):
    list_display = ('session', 'sender_type', 'is_read', 'created_at')
    list_filter = ('sender_type', 'is_read')