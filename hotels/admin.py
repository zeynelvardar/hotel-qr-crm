# hotels/admin.py

import urllib.parse
from django.contrib import admin
from django.utils.html import format_html
from .models import Hotel, CannedResponse
from chats.models import Tag
from chats.utils import generate_guest_qr_token
from accounts.models import Staff
from accounts.forms import StaffInlineForm


class StaffInline(admin.TabularInline):
    """Add and manage staff members, including their passwords, directly from the hotel detail page."""
    model = Staff
    form = StaffInlineForm
    fields = ('username', 'email', 'first_name', 'last_name', 'role', 'raw_password', 'is_active')
    extra = 0
    show_change_link = True


class CannedResponseInline(admin.TabularInline):
    """List and add canned message templates directly from the hotel detail page."""
    model = CannedResponse
    fields = ('title', 'content')
    extra = 0


class TagInline(admin.TabularInline):
    """List and add VIP tags and other labels directly from the hotel detail page."""
    model = Tag
    fields = ('name', 'color_code')
    extra = 0


@admin.register(Hotel)
class HotelAdmin(admin.ModelAdmin):
    list_display = ('name', 'is_active', 'get_staff_count', 'get_tags_count', 'created_at')
    list_filter = ('is_active', 'created_at', 'updated_at')
    search_fields = ('name',)

    readonly_fields = ('display_guest_qr_and_link', 'created_at', 'updated_at')

    inlines = [StaffInline, TagInline, CannedResponseInline]

    fields = (
        'name',
        'is_active',
        'display_guest_qr_and_link',
        'welcome_message',
        'created_at',
        'updated_at'
    )

    def get_readonly_fields(self, request, obj=None):
        # Keep created_at and updated_at read-only on both add and change forms.
        return ('display_guest_qr_and_link', 'created_at', 'updated_at')

    @admin.display(description="Staff Count")
    def get_staff_count(self, obj):
        return obj.staff_members.count() if hasattr(obj, 'staff_members') else obj.staff_set.count()

    @admin.display(description="Tag Count")
    def get_tags_count(self, obj):
        return obj.tags.count()

    @admin.display(description="Guest Welcome QR Code & Access Link")
    def display_guest_qr_and_link(self, obj):
        if not obj or not obj.pk:
            return "The QR code and link will be generated automatically after the hotel is saved."

        token = generate_guest_qr_token(hotel_id=obj.pk, room_number="")
        guest_path = f"/chats/guest/?token={token}"

        # Access the request through the ModelAdmin instance to dynamically build the absolute URI.
        request = getattr(self, '_current_request', None)
        if request:
            full_guest_url = request.build_absolute_uri(guest_path)
        else:
            full_guest_url = guest_path

        qr_api_url = f"https://api.qrserver.com/v1/create-qr-code/?size=250x250&data={urllib.parse.quote(full_guest_url)}"

        return format_html(
            """
            <div style="display: flex; gap: 24px; align-items: center; background: #f8fafc; padding: 16px; border-radius: 10px; border: 1px solid #e2e8f0; max-width: 650px;">
                <div>
                    <img src="{}" alt="Hotel QR Code" style="width: 150px; height: 150px; border-radius: 8px; border: 1px solid #cbd5e1; background: #fff; padding: 4px;" />
                </div>
                <div style="flex: 1;">
                    <b style="font-size: 13px; color: #1e293b; display: block; margin-bottom: 6px;">📱 Permanent Guest Welcome Link</b>
                    <p style="font-size: 11px; color: #64748b; margin: 0 0 10px 0;">This link and QR code do not expire and are assigned to the hotel. They can be printed directly on guest cards and reception desk stands.</p>
                    <div style="display: flex; gap: 8px;">
                        <input type="text" id="admin_guest_url_{}" value="{}" readonly style="width: 100%; padding: 6px 10px; font-size: 11px; border: 1px solid #cbd5e1; border-radius: 6px; background: #fff;" />
                        <button type="button" onclick="navigator.clipboard.writeText(document.getElementById('admin_guest_url_{}').value); this.innerText='Copied!';" style="padding: 6px 12px; background: #124E52; color: #fff; border: none; border-radius: 6px; font-size: 11px; font-weight: 600; cursor: pointer; white-space: nowrap;">Copy</button>
                    </div>
                </div>
            </div>
            """,
            qr_api_url,
            obj.pk,
            full_guest_url,
            obj.pk
        )

    def change_view(self, request, object_id, form_url='', extra_context=None):
        self._current_request = request
        return super().change_view(request, object_id, form_url, extra_context)