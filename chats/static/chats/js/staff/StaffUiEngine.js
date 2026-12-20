/**
 * StaffUiEngine: GR personel paneli ana kontrol motoru (i18n Ready).
 */

import { StaffApiService } from './StaffApiService.js';
import { StaffWebSocketManager } from './StaffWebSocketManager.js';

const TRANSLATIONS = {
    en: {
        guest_chats: "GUEST CHATS",
        no_canned: "No templates available.",
        active_tab: "Active",
        archived_tab: "Archived",
        archive_badge: "Archive",
        online_label: "Online",
        seen_label: "Seen",
        toggle_translation: "Toggle Translation",
        edit_tag_tooltip: "Edit name & color",
        edit_label: "Edit",
        empty_active: "No active conversations.",
        empty_archived: "No archived conversations.",
        anonymous_guest: "Anonymous Guest",
        unassigned_room: "Unassigned",
        room_prefix: "Room",
        no_messages_yet: "No messages yet...",
        unassigned_header: "Room: Unassigned",
        no_tags_defined: "No tags defined.",
        saving_tags: "Updating tag...",
        tag_updated: "Tag updated",
        tag_update_failed: "Tag update failed!",
        loading_messages: "Loading messages...",
        no_chat_history: "No conversation history yet.",
        msg_deleted_guest: "This message was deleted",
        msg_deleted_staff: "This message was deleted",
        edited_tag: "(edited)",
        auto_translation: "AUTO TRANSLATION",
        translation_disclaimer: "(may contain errors)",
        edit_prompt: "Edit your message:",
        delete_confirm: "Are you sure you want to delete this message?",
        select_chat_first: "Please select a conversation first.",
        connection_failed: "Connection failed, message could not be sent.",
        unarchive_confirm: "Do you want to move this conversation to active list?",
        archive_confirm: "Are you sure you want to archive this conversation?",
        unarchive_btn: "UNARCHIVE",
        archive_btn: "ARCHIVE",
        action_error: "An error occurred during the operation.",
        saving_meta: "Saving...",
        saved_meta: "Saved",
        failed_meta: "Update failed!",
        edit_tag_title: 'Edit "{name}" Tag',
        new_tag_title: "Add New Tag / Status",
        update_btn: "Update",
        add_btn: "Add",
        delete_btn: "Delete",
        loading: "Loading...",
        no_staff_found: "No staff members registered.",
        change_pwd_btn: "Change Password",
        pwd_prompt: "Enter new password for {username} (Min 6 characters):",
        pwd_min_len: "Password must be at least 6 characters.",
        pwd_success: "Password for {username} successfully updated.",
        delete_canned_confirm: "Are you sure you want to delete this template?",
        delete_tag_confirm: "Are you sure you want to delete this tag?",
        staff_created: "Staff member successfully created.",
        link_copied: "Copied!",
        copy_link: "Copy Link",
        link_fetch_err: "Could not fetch link.",
        conn_err: "Connection error."
    },
    tr: {
        guest_chats: "MİSAFİR SOHBETLERİ",
        no_canned: "Hazır şablon bulunmuyor.",
        active_tab: "Aktif",
        archived_tab: "Arşiv",
        archive_badge: "Arşiv",
        online_label: "Çevrimiçi",
        seen_label: "Görüldü",
        toggle_translation: "Çeviriyi Aç/Kapat",
        edit_tag_tooltip: "Adı ve rengi düzenle",
        edit_label: "Düzenle",
        empty_active: "Aktif sohbet bulunmuyor.",
        empty_archived: "Arşivlenmiş sohbet bulunmuyor.",
        anonymous_guest: "İsimsiz Misafir",
        unassigned_room: "Atanmadı",
        room_prefix: "Oda",
        no_messages_yet: "Henüz mesaj yok...",
        unassigned_header: "Oda: Atanmadı",
        no_tags_defined: "Tanımlı etiket bulunmuyor.",
        saving_tags: "Etiket güncelleniyor...",
        tag_updated: "Etiket güncellendi",
        tag_update_failed: "Etiket güncellenemedi!",
        loading_messages: "Mesajlar yükleniyor...",
        no_chat_history: "Henüz sohbet geçmişi yok.",
        msg_deleted_guest: "Bu mesaj silindi",
        msg_deleted_staff: "Bu mesaj silindi",
        edited_tag: "(düzenlendi)",
        auto_translation: "OTOMATİK ÇEVİRİ",
        translation_disclaimer: "(hata payı olabilir)",
        edit_prompt: "Mesajınızı düzenleyin:",
        delete_confirm: "Mesajı silmek istediğinize emin misiniz?",
        select_chat_first: "Lütfen önce bir sohbet seçin.",
        connection_failed: "Bağlantı kurulamadı, mesaj gönderilemedi.",
        unarchive_confirm: "Bu sohbeti aktif listeye taşımak istiyor musunuz?",
        archive_confirm: "Bu sohbeti arşivlemek istediğinize emin misiniz?",
        unarchive_btn: "ARŞİVDEN ÇIKAR",
        archive_btn: "ARŞİVLE",
        action_error: "İşlem sırasında bir hata oluştu.",
        saving_meta: "Kaydediliyor...",
        saved_meta: "Kaydedildi",
        failed_meta: "Güncellenemedi!",
        edit_tag_title: '"{name}" Etiketini Düzenle',
        new_tag_title: "Yeni Etiket / Statü Ekle",
        update_btn: "Güncelle",
        add_btn: "Ekle",
        delete_btn: "Sil",
        loading: "Yükleniyor...",
        no_staff_found: "Kayıtlı personel bulunamadı.",
        change_pwd_btn: "Şifre Değiş",
        pwd_prompt: "{username} için yeni şifreyi girin (En az 6 karakter):",
        pwd_min_len: "Şifre en az 6 karakter olmalıdır.",
        pwd_success: "{username} kullanıcısının şifresi başarıyla güncellendi.",
        delete_canned_confirm: "Bu şablonu silmek istediğinize emin misiniz?",
        delete_tag_confirm: "Bu etiketi silmek istediğinize emin misiniz?",
        staff_created: "Personel başarıyla oluşturuldu.",
        link_copied: "Kopyalandı!",
        copy_link: "Linki Kopyala",
        link_fetch_err: "Link alınamadı.",
        conn_err: "Bağlantı hatası."
    }
};

export class StaffUiEngine {
    constructor() {
        this.appContainer = document.getElementById('app-container');
        this.currentLang = this.detectLanguage();

        this.listPanel = document.getElementById('chat-list-panel');
        this.detailPanel = document.getElementById('chat-detail-panel');
        this.noChatSelected = document.getElementById('no-chat-selected');
        this.activeChatContainer = document.getElementById('active-chat-container');
        this.backToListBtn = document.getElementById('back-to-list-btn');
        this.sessionListContainer = document.getElementById('session-list');
        this.activeSessionCountBadge = document.getElementById('active-session-count');

        this.tabActiveBtn = document.getElementById('tab-active-btn');
        this.tabArchivedBtn = document.getElementById('tab-archived-btn');
        this.currentTab = 'ACTIVE';

        this.guestHeaderName = document.getElementById('guest-header-name');
        this.guestHeaderRoom = document.getElementById('guest-header-room');
        this.guestHeaderDates = document.getElementById('guest-header-dates');
        this.guestHeaderTags = document.getElementById('guest-header-tags');
        this.chatMessagesContainer = document.getElementById('staff-chat-messages');
        this.archiveSessionBtn = document.getElementById('archive-session-btn');
        this.cannedBar = document.getElementById('canned-responses-bar');

        this.assignInfoBtn = document.getElementById('assign-info-btn');
        this.metaEditDrawer = document.getElementById('meta-edit-drawer');
        this.editGuestNameInput = document.getElementById('edit-guest-name');
        this.editRoomNumberInput = document.getElementById('edit-room-number');
        this.editCheckInInput = document.getElementById('edit-check-in');
        this.editCheckOutInput = document.getElementById('edit-check-out');
        this.tagSelectorContainer = document.getElementById('tag-selector-container');
        this.metaStatusText = document.getElementById('meta-status-text');

        this.mgmtModal = document.getElementById('hotel-management-modal');
        this.openSettingsBtn = document.getElementById('open-settings-btn');
        this.closeMgmtModalBtn = document.getElementById('close-mgmt-modal-btn');
        this.editingTagId = null;

        this.sessions = new Map();
        this.onlineSessions = new Set();
        this.availableTags = [];
        this.cannedResponses = [];
        this.selectedSessionUUID = null;
        this.wsManager = null;

        this.notificationAudio = new Audio('/static/chats/audio/notification.mp3');
        this.notificationAudio.preload = 'auto';
        this.isAudioUnlocked = false;

        this.init();
    }

    detectLanguage() {
        const langAttr = this.appContainer?.getAttribute('data-lang') || document.documentElement.lang || 'en';
        return langAttr.toLowerCase().startsWith('tr') ? 'tr' : 'en';
    }

    t(key, params = {}) {
        let text = TRANSLATIONS[this.currentLang]?.[key] || TRANSLATIONS.en[key] || key;
        Object.keys(params).forEach(p => {
            text = text.replaceAll(`{${p}}`, String(params[p]));
        });
        return text;
    }

    async init() {
        this.initEvents();
        this.initManagementEvents();
        this.setCheckOutMinDate();
        await this.loadHotelTags();
        await this.loadCannedResponses();
        await this.loadSessionsForCurrentTab();
        this.initWebSocket();
    }

    setCheckOutMinDate() {
        if (this.editCheckOutInput) {
            const today = new Date().toISOString().split('T')[0];
            this.editCheckOutInput.setAttribute('min', today);
        }
    }

    async loadHotelTags() {
        this.availableTags = await StaffApiService.fetchTags();
    }

    async loadCannedResponses() {
        this.cannedResponses = await StaffApiService.fetchCannedResponses();
        this.renderCannedBar();
    }

    renderCannedBar() {
        if (!this.cannedBar) return;
        this.cannedBar.innerHTML = '';

        if (!this.cannedResponses || this.cannedResponses.length === 0) {
            this.cannedBar.innerHTML = `<span style="font-size:11px; color:#7A7E80;">${this.t('no_canned')}</span>`;
            return;
        }

        this.cannedResponses.forEach(cr => {
            const btn = document.createElement('button');
            btn.type = 'button';
            btn.className = 'canned-chip';
            btn.textContent = cr.title;
            btn.setAttribute('data-message', cr.content);
            this.cannedBar.appendChild(btn);
        });
    }

    getContrastColor(hexColor) {
        if (!hexColor || typeof hexColor !== 'string') return '#FFFFFF';
        let hex = hexColor.replace('#', '');
        if (hex.length === 3) {
            hex = hex.split('').map(c => c + c).join('');
        }
        if (hex.length !== 6) return '#FFFFFF';

        const r = parseInt(hex.substring(0, 2), 16);
        const g = parseInt(hex.substring(2, 4), 16);
        const b = parseInt(hex.substring(4, 6), 16);

        const yiq = ((r * 299) + (g * 587) + (b * 114)) / 1000;
        return (yiq >= 160) ? '#1C1C1E' : '#FFFFFF';
    }

    initEvents() {
        if (this.tabActiveBtn && this.tabArchivedBtn) {
            this.tabActiveBtn.addEventListener('click', () => this.switchTab('ACTIVE'));
            this.tabArchivedBtn.addEventListener('click', () => this.switchTab('ARCHIVED'));
        }

        const unlockAudio = () => {
            if (!this.isAudioUnlocked && this.notificationAudio) {
                this.notificationAudio.play().then(() => {
                    this.notificationAudio.pause();
                    this.notificationAudio.currentTime = 0;
                    this.isAudioUnlocked = true;
                }).catch(() => {});
            }
            document.removeEventListener('click', unlockAudio);
            document.removeEventListener('keydown', unlockAudio);
        };
        document.addEventListener('click', unlockAudio);
        document.addEventListener('keydown', unlockAudio);

        if (this.backToListBtn) {
            this.backToListBtn.addEventListener('click', () => this.showListOnMobile());
        }

        if (this.assignInfoBtn) {
            this.assignInfoBtn.addEventListener('click', () => {
                if (this.metaEditDrawer) {
                    this.metaEditDrawer.classList.toggle('hidden');
                }
            });
        }

        if (this.editGuestNameInput) this.editGuestNameInput.addEventListener('blur', (e) => this.handleMetaUpdate(e));
        if (this.editRoomNumberInput) this.editRoomNumberInput.addEventListener('blur', (e) => this.handleMetaUpdate(e));
        if (this.editCheckInInput) this.editCheckInInput.addEventListener('change', (e) => this.handleMetaUpdate(e));
        if (this.editCheckOutInput) this.editCheckOutInput.addEventListener('change', (e) => this.handleMetaUpdate(e));

        document.addEventListener('click', (e) => {
            const translateToggle = e.target.closest('.translate-toggle-btn');
            if (translateToggle) {
                const targetBoxId = translateToggle.getAttribute('data-target');
                const box = document.getElementById(targetBoxId);
                if (box) {
                    const isHidden = box.style.display === 'none' || box.classList.contains('hidden');
                    box.style.display = isHidden ? 'block' : 'none';
                    box.classList.toggle('hidden', !isHidden);
                    translateToggle.classList.toggle('active', isHidden);
                }
                return;
            }

            const editBtn = e.target.closest('.edit-btn');
            if (editBtn) {
                const msgId = editBtn.getAttribute('data-id');
                const msgRow = editBtn.closest('.message-row');
                const rawContent = msgRow ? msgRow.getAttribute('data-content-original') || '' : '';
                this.editStaffMessage(msgId, rawContent);
                return;
            }

            const deleteBtn = e.target.closest('.delete-btn');
            if (deleteBtn) {
                const msgId = deleteBtn.getAttribute('data-id');
                if (confirm(this.t('delete_confirm'))) {
                    this.deleteStaffMessage(msgId);
                }
                return;
            }

            const sendBtn = e.target.closest('#send-message-btn') || e.target.closest('.send-btn');
            if (sendBtn) {
                e.preventDefault();
                this.sendStaffMessage();
                return;
            }

            const chip = e.target.closest('.canned-chip');
            if (chip) {
                const textToSend = chip.getAttribute('data-message') || chip.textContent.trim();
                this.sendDirectMessage(textToSend);
                return;
            }

            const tagChip = e.target.closest('.tag-pill-chip');
            if (tagChip) {
                const tagId = tagChip.getAttribute('data-tag-id');
                this.toggleSessionTag(tagId);
            }
        });

        document.addEventListener('keydown', (e) => {
            if (e.target && e.target.id === 'staff-message-input') {
                if (e.key === 'Enter' && !e.shiftKey) {
                    e.preventDefault();
                    this.sendStaffMessage();
                }
            }
        });

        if (this.archiveSessionBtn) {
            this.archiveSessionBtn.addEventListener('click', () => this.toggleArchiveCurrentSession());
        }
    }

    initManagementEvents() {
        if (this.openSettingsBtn) {
            this.openSettingsBtn.addEventListener('click', () => {
                if (this.mgmtModal) {
                    this.mgmtModal.classList.remove('hidden');
                    this.loadStaffList();
                }
            });
        }

        if (this.closeMgmtModalBtn) {
            this.closeMgmtModalBtn.addEventListener('click', () => {
                if (this.mgmtModal) this.mgmtModal.classList.add('hidden');
                this.resetTagFormMode();
            });
        }

        const tabStaff = document.getElementById('modal-tab-staff');
        const tabCanned = document.getElementById('modal-tab-canned');
        const tabTags = document.getElementById('modal-tab-tags');
        const tabQr = document.getElementById('modal-tab-qr');

        const viewStaff = document.getElementById('mgmt-view-staff');
        const viewCanned = document.getElementById('mgmt-view-canned');
        const viewTags = document.getElementById('mgmt-view-tags');
        const viewQr = document.getElementById('mgmt-view-qr');

        const switchModalTab = (activeTab, activeView) => {
            [tabStaff, tabCanned, tabTags, tabQr].forEach(t => t?.classList.remove('active'));
            [viewStaff, viewCanned, viewTags, viewQr].forEach(v => v?.classList.add('hidden'));
            activeTab?.classList.add('active');
            activeView?.classList.remove('hidden');
        };

        tabStaff?.addEventListener('click', () => { switchModalTab(tabStaff, viewStaff); this.loadStaffList(); });
        tabCanned?.addEventListener('click', () => { switchModalTab(tabCanned, viewCanned); this.loadCannedList(); });
        tabTags?.addEventListener('click', () => { switchModalTab(tabTags, viewTags); this.loadTagsManagementList(); });
        tabQr?.addEventListener('click', () => { switchModalTab(tabQr, viewQr); this.loadHotelQrLink(); });

        const copyBtn = document.getElementById('copy-guest-url-btn');
        copyBtn?.addEventListener('click', () => {
            const input = document.getElementById('hotel-guest-url-input');
            if (input && input.value) {
                navigator.clipboard.writeText(input.value).then(() => {
                    copyBtn.textContent = this.t('link_copied');
                    setTimeout(() => { copyBtn.textContent = this.t('copy_link'); }, 2000);
                });
            }
        });

        const btnShowAddStaff = document.getElementById('btn-show-add-staff');
        const addStaffForm = document.getElementById('add-staff-form');
        btnShowAddStaff?.addEventListener('click', () => addStaffForm?.classList.toggle('hidden'));

        addStaffForm?.addEventListener('submit', async (e) => {
            e.preventDefault();
            const username = document.getElementById('new-staff-username').value.trim();
            const email = document.getElementById('new-staff-email').value.trim();
            const fullName = document.getElementById('new-staff-fullname').value.trim();
            const password = document.getElementById('new-staff-password').value;

            const res = await StaffApiService.createStaffMember({
                username, email, first_name: fullName, password, role: 'GUEST_RELATIONS'
            });

            if (res.ok) {
                alert(this.t('staff_created'));
                addStaffForm.reset();
                addStaffForm.classList.add('hidden');
                this.loadStaffList();
            } else {
                alert(res.error || this.t('action_error'));
            }
        });

        const addCannedForm = document.getElementById('add-canned-form');
        addCannedForm?.addEventListener('submit', async (e) => {
            e.preventDefault();
            const title = document.getElementById('new-canned-title').value.trim();
            const content = document.getElementById('new-canned-content').value.trim();

            const res = await StaffApiService.createCannedResponse(title, content);
            if (res.ok) {
                addCannedForm.reset();
                await this.loadCannedResponses();
                this.loadCannedList();
            } else {
                alert(res.error || this.t('action_error'));
            }
        });

        const addTagForm = document.getElementById('add-tag-form');
        const cancelTagEditBtn = document.getElementById('tag-cancel-edit-btn');

        cancelTagEditBtn?.addEventListener('click', () => {
            this.resetTagFormMode();
        });

        addTagForm?.addEventListener('submit', async (e) => {
            e.preventDefault();
            const name = document.getElementById('new-tag-name').value.trim();
            const color_code = document.getElementById('new-tag-color').value;

            if (this.editingTagId) {
                const res = await StaffApiService.updateTag(this.editingTagId, { name, color_code });
                if (res.ok) {
                    this.resetTagFormMode();
                    await this.loadHotelTags();
                    this.loadTagsManagementList();
                    const activeSession = this.selectedSessionUUID ? this.sessions.get(this.selectedSessionUUID) : null;
                    if (activeSession) {
                        this.renderTagSelectorBox(activeSession);
                    }
                } else {
                    alert(res.error || this.t('action_error'));
                }
            } else {
                const res = await StaffApiService.createTag(name, color_code);
                if (res.ok) {
                    addTagForm.reset();
                    await this.loadHotelTags();
                    this.loadTagsManagementList();

                    const activeSession = this.selectedSessionUUID ? this.sessions.get(this.selectedSessionUUID) : null;
                    if (activeSession) {
                        this.renderTagSelectorBox(activeSession);
                    }
                } else {
                    alert(res.error || this.t('action_error'));
                }
            }
        });
    }

    async loadHotelQrLink() {
        const qrImg = document.getElementById('hotel-qr-img');
        const urlInput = document.getElementById('hotel-guest-url-input');
        if (!urlInput || !qrImg) return;

        urlInput.value = this.t('loading');

        try {
            const response = await fetch('/api/v1/chats/sessions/guest-link/', {
                headers: { 'Accept': 'application/json' }
            });
            if (response.ok) {
                const data = await response.json();
                const guestUrl = data.guest_url;
                urlInput.value = guestUrl;

                qrImg.src = `https://api.qrserver.com/v1/create-qr-code/?size=250x250&data=${encodeURIComponent(guestUrl)}`;
            } else {
                urlInput.value = this.t('link_fetch_err');
            }
        } catch (e) {
            console.error('[QR Load Error]', e);
            urlInput.value = this.t('conn_err');
        }
    }

    resetTagFormMode() {
        this.editingTagId = null;
        const formTitle = document.getElementById('tag-form-title');
        const nameInput = document.getElementById('new-tag-name');
        const colorInput = document.getElementById('new-tag-color');
        const submitBtn = document.getElementById('tag-submit-btn');
        const cancelBtn = document.getElementById('tag-cancel-edit-btn');

        if (formTitle) formTitle.textContent = this.t('new_tag_title');
        if (nameInput) nameInput.value = '';
        if (colorInput) colorInput.value = '#124E52';
        if (submitBtn) {
            submitBtn.textContent = this.t('add_btn');
            submitBtn.style.backgroundColor = '#124E52';
        }
        if (cancelBtn) cancelBtn.classList.add('hidden');
    }

    async loadStaffList() {
        const tbody = document.getElementById('staff-table-body');
        if (!tbody) return;
        tbody.innerHTML = `<tr><td colspan="3">${this.t('loading')}</td></tr>`;

        const members = await StaffApiService.fetchStaffMembers();
        tbody.innerHTML = '';

        if (!members || members.length === 0) {
            tbody.innerHTML = `<tr><td colspan="3">${this.t('no_staff_found')}</td></tr>`;
            return;
        }

        members.forEach(m => {
            const tr = document.createElement('tr');
            tr.innerHTML = `
                <td><b>${this.escapeHTML(m.username)}</b><br><small style="color:#7A7E80;">${this.escapeHTML(m.email || '')}</small></td>
                <td><span style="font-size:10px; background:#e0f2f1; color:#124E52; padding:2px 6px; border-radius:4px; font-weight:700;">${this.escapeHTML(m.role)}</span></td>
                <td><button class="btn-action-small reset-pwd-btn" data-id="${this.escapeHTML(m.id)}" data-username="${this.escapeHTML(m.username)}">${this.t('change_pwd_btn')}</button></td>
            `;
            tbody.appendChild(tr);
        });

        tbody.querySelectorAll('.reset-pwd-btn').forEach(btn => {
            btn.addEventListener('click', async () => {
                const staffId = btn.getAttribute('data-id');
                const username = btn.getAttribute('data-username');
                const newPass = prompt(this.t('pwd_prompt', { username }));
                if (!newPass || newPass.trim().length < 6) {
                    if (newPass) alert(this.t('pwd_min_len'));
                    return;
                }

                const res = await StaffApiService.resetStaffPassword(staffId, newPass.trim());
                if (res.ok) {
                    alert(this.t('pwd_success', { username }));
                } else {
                    alert(res.error || this.t('action_error'));
                }
            });
        });
    }

    loadCannedList() {
        const container = document.getElementById('canned-list-container');
        if (!container) return;
        container.innerHTML = '';

        this.cannedResponses.forEach(cr => {
            const row = document.createElement('div');
            row.style.display = 'flex';
            row.style.justifyContent = 'space-between';
            row.style.alignItems = 'center';
            row.style.background = 'rgba(0,0,0,0.02)';
            row.style.padding = '8px';
            row.style.borderRadius = '6px';
            row.innerHTML = `
                <div>
                    <b>${this.escapeHTML(cr.title)}</b>
                    <p style="margin:2px 0 0 0; font-size:11px; color:#7A7E80;">${this.escapeHTML(cr.content)}</p>
                </div>
                <button class="btn-action-small btn-action-danger delete-canned-btn" data-id="${this.escapeHTML(cr.id)}">${this.t('delete_btn')}</button>
            `;
            container.appendChild(row);
        });

        container.querySelectorAll('.delete-canned-btn').forEach(btn => {
            btn.addEventListener('click', async () => {
                const id = btn.getAttribute('data-id');
                if (confirm(this.t('delete_canned_confirm'))) {
                    await StaffApiService.deleteCannedResponse(id);
                    await this.loadCannedResponses();
                    this.loadCannedList();
                }
            });
        });
    }

    loadTagsManagementList() {
        const container = document.getElementById('tags-management-list');
        if (!container) return;
        container.innerHTML = '';

        this.availableTags.forEach(tag => {
            const color = tag.color_code || '#3B82F6';
            const textColor = this.getContrastColor(color);

            const badge = document.createElement('div');
            badge.style.display = 'inline-flex';
            badge.style.alignItems = 'center';
            badge.style.gap = '6px';
            badge.style.padding = '4px 10px';
            badge.style.borderRadius = '6px';
            badge.style.background = color;
            badge.style.color = textColor;
            badge.style.fontSize = '11px';
            badge.style.fontWeight = '700';
            badge.style.cursor = 'pointer';
            badge.title = this.t('edit_tag_tooltip');
            badge.innerHTML = `
                <span class="tag-title-click" data-id="${this.escapeHTML(tag.id)}">${this.escapeHTML(tag.name)} ✎</span>
                <span class="delete-tag-btn" data-id="${this.escapeHTML(tag.id)}" style="cursor:pointer; font-size:13px; margin-left:4px; opacity:0.8;">×</span>
            `;
            container.appendChild(badge);
        });

        container.querySelectorAll('.tag-title-click').forEach(span => {
            span.addEventListener('click', (e) => {
                e.stopPropagation();
                const tagId = span.getAttribute('data-id');
                const tagObj = this.availableTags.find(tag => String(tag.id) === String(tagId));
                if (!tagObj) return;

                this.editingTagId = tagId;

                const formTitle = document.getElementById('tag-form-title');
                const nameInput = document.getElementById('new-tag-name');
                const colorInput = document.getElementById('new-tag-color');
                const submitBtn = document.getElementById('tag-submit-btn');
                const cancelBtn = document.getElementById('tag-cancel-edit-btn');

                if (formTitle) formTitle.textContent = this.t('edit_tag_title', { name: tagObj.name });
                if (nameInput) {
                    nameInput.value = tagObj.name;
                    nameInput.focus();
                }
                if (colorInput) colorInput.value = tagObj.color_code || '#3B82F6';
                if (submitBtn) {
                    submitBtn.textContent = this.t('update_btn');
                    submitBtn.style.backgroundColor = '#10B981';
                }
                if (cancelBtn) cancelBtn.classList.remove('hidden');
            });
        });

        container.querySelectorAll('.delete-tag-btn').forEach(btn => {
            btn.addEventListener('click', async (e) => {
                e.stopPropagation();
                const tagId = btn.getAttribute('data-id');
                if (confirm(this.t('delete_tag_confirm'))) {
                    await StaffApiService.deleteTag(tagId);
                    if (this.editingTagId === tagId) this.resetTagFormMode();
                    await this.loadHotelTags();
                    this.loadTagsManagementList();

                    this.sessions.forEach(sess => {
                        if (!sess.tags || sess.tags.length === 0) return;

                        const filteredTags = sess.tags.filter(tag => String(tag.id) !== String(tagId));
                        if (filteredTags.length === sess.tags.length) return;

                        sess.tags = filteredTags;
                        this.renderSessionCard(sess, false);

                        if (this.selectedSessionUUID === sess.id) {
                            this.updateHeaderAndFormInfo(sess);
                        }
                    });
                }
            });
        });
    }

    switchTab(tabName) {
        if (this.currentTab === tabName) return;
        this.currentTab = tabName;

        if (tabName === 'ACTIVE') {
            this.tabActiveBtn.style.fontWeight = '600';
            this.tabActiveBtn.style.borderBottom = '2px solid var(--hotel-primary, #124E52)';
            this.tabActiveBtn.style.color = 'inherit';
            this.tabArchivedBtn.style.fontWeight = '400';
            this.tabArchivedBtn.style.borderBottom = 'none';
            this.tabArchivedBtn.style.color = 'var(--hotel-text-muted, #7A7E80)';
        } else {
            this.tabArchivedBtn.style.fontWeight = '600';
            this.tabArchivedBtn.style.borderBottom = '2px solid var(--hotel-primary, #124E52)';
            this.tabArchivedBtn.style.color = 'inherit';
            this.tabActiveBtn.style.fontWeight = '400';
            this.tabActiveBtn.style.borderBottom = 'none';
            this.tabActiveBtn.style.color = 'var(--hotel-text-muted, #7A7E80)';
        }

        this.loadSessionsForCurrentTab();
    }

    playNotificationSound() {
        try {
            if (this.notificationAudio) {
                const soundClone = this.notificationAudio.cloneNode();
                soundClone.volume = 1.0;
                soundClone.play().catch(err => {
                    console.warn('[Audio] Notification sound could not play:', err);
                });
            }
        } catch (e) {
            console.error('[Audio Error]', e);
        }
    }

    async loadSessionsForCurrentTab() {
        const allSessions = await StaffApiService.fetchActiveSessions();

        if (this.sessionListContainer) {
            this.sessionListContainer.innerHTML = '';
        }

        this.sessions.clear();

        if (!allSessions || allSessions.length === 0) {
            this.renderEmptyState();
            return;
        }

        const filtered = allSessions.filter(s => {
            const isArchived = s.status && String(s.status).toUpperCase() === 'ARCHIVED';
            return this.currentTab === 'ARCHIVED' ? isArchived : !isArchived;
        });

        if (this.activeSessionCountBadge) {
            this.activeSessionCountBadge.textContent = filtered.length;
        }

        if (filtered.length === 0) {
            this.renderEmptyState();
            return;
        }

        const getTime = (s) => {
            const rawDate = s.last_message?.created_at || s.updated_at || s.created_at;
            const time = new Date(rawDate).getTime();
            return isNaN(time) ? 0 : time;
        };

        filtered.sort((a, b) => getTime(b) - getTime(a));

        filtered.forEach(session => {
            if (this.selectedSessionUUID === session.id) {
                session.unread_count = 0;
            } else {
                session.unread_count = Number(session.unread_count) || 0;
            }

            this.sessions.set(session.id, session);
            this.renderSessionCard(session, false);
        });
    }

    renderEmptyState() {
        if (this.sessionListContainer) {
            this.sessionListContainer.innerHTML = `
                <div class="empty-state-text">
                    ${this.currentTab === 'ACTIVE' ? this.t('empty_active') : this.t('empty_archived')}
                </div>`;
        }
        if (this.activeSessionCountBadge) {
            this.activeSessionCountBadge.textContent = '0';
        }
    }

    renderSessionCard(session, moveToTop = false) {
        const existingCard = document.getElementById(`session-card-${session.id}`);

        const card = document.createElement('div');
        card.id = `session-card-${session.id}`;
        card.className = `session-card ${this.selectedSessionUUID === session.id ? 'active' : ''}`;

        const guestName = session.guest_name || this.t('anonymous_guest');
        const roomNumber = session.room_number ? `${this.t('room_prefix')} ${session.room_number}` : this.t('unassigned_room');

        const isArchived = session.status && String(session.status).toUpperCase() === 'ARCHIVED';
        const badgeHtml = isArchived
            ? ` <span style="font-size:10px; background:#ff9500; color:#fff; padding:2px 6px; border-radius:4px;">${this.escapeHTML(this.t('archive_badge'))}</span>`
            : '';

        let tagsHtml = '';
        if (session.tags && session.tags.length > 0) {
            session.tags.forEach(tag => {
                const color = tag.color_code || '#3B82F6';
                const textColor = this.getContrastColor(color);
                tagsHtml += `<span class="tag-badge" style="background-color: ${color}; color: ${textColor};">${this.escapeHTML(tag.name)}</span>`;
            });
        }

        let lastMessageText = this.t('no_messages_yet');
        if (session.last_message && session.last_message.content_original) {
            lastMessageText = session.last_message.content_original;
        } else if (session.prefetched_last_message_list && session.prefetched_last_message_list.length > 0) {
            lastMessageText = session.prefetched_last_message_list[0].content_original;
        }

        const headerDiv = document.createElement('div');
        headerDiv.className = 'session-card-header';

        const nameBox = document.createElement('div');
        nameBox.className = 'guest-name-box';

        if (tagsHtml) {
            const tagsSpan = document.createElement('span');
            tagsSpan.style.display = 'inline-flex';
            tagsSpan.style.gap = '4px';
            tagsSpan.style.flexWrap = 'wrap';
            tagsSpan.style.marginBottom = '2px';
            tagsSpan.innerHTML = tagsHtml;
            nameBox.appendChild(tagsSpan);
        }

        const isOnline = this.onlineSessions.has(session.id);
        const onlineDotHtml = isOnline ? `<span class="online-dot" title="${this.escapeHTML(this.t('online_label'))}"></span> ` : '';

        const guestNameSpan = document.createElement('span');
        guestNameSpan.className = 'guest-name';
        guestNameSpan.innerHTML = `${onlineDotHtml}${this.escapeHTML(guestName)}${badgeHtml}`;
        nameBox.appendChild(guestNameSpan);

        const roomNumberSpan = document.createElement('span');
        roomNumberSpan.className = 'room-number';
        roomNumberSpan.textContent = roomNumber;

        headerDiv.appendChild(nameBox);
        headerDiv.appendChild(roomNumberSpan);

        const bodyDiv = document.createElement('div');
        bodyDiv.className = 'session-card-body';

        const lastMessageP = document.createElement('p');
        lastMessageP.className = 'last-message';
        lastMessageP.textContent = lastMessageText;

        bodyDiv.appendChild(lastMessageP);

        if (session.unread_count && session.unread_count > 0) {
            const unreadBadge = document.createElement('span');
            unreadBadge.className = 'unread-badge';
            unreadBadge.textContent = session.unread_count;
            bodyDiv.appendChild(unreadBadge);
        }

        card.appendChild(headerDiv);
        card.appendChild(bodyDiv);

        card.addEventListener('click', () => this.selectSession(session.id));

        if (this.sessionListContainer) {
            if (existingCard) {
                if (moveToTop) {
                    existingCard.remove();
                    this.sessionListContainer.prepend(card);
                } else {
                    existingCard.replaceWith(card);
                }
            } else if (moveToTop) {
                this.sessionListContainer.prepend(card);
            } else {
                this.sessionListContainer.appendChild(card);
            }
        }
    }

    async selectSession(sessionUUID) {
        if (this.selectedSessionUUID === sessionUUID) return;

        this.selectedSessionUUID = sessionUUID;

        document.querySelectorAll('.session-card').forEach(c => c.classList.remove('active'));
        const selectedCard = document.getElementById(`session-card-${sessionUUID}`);
        if (selectedCard) selectedCard.classList.add('active');

        this.selectChatUI();

        const session = this.sessions.get(sessionUUID);
        if (session) {
            session.unread_count = 0;
            this.renderSessionCard(session, false);
            this.updateHeaderAndFormInfo(session);
        }

        await this.loadMessages(sessionUUID);
    }

    formatDisplayDate(dateStr) {
        if (!dateStr) return '';
        const parts = dateStr.split('-');
        if (parts.length === 3) {
            return `${parts[2]}.${parts[1]}.${parts[0]}`;
        }
        return dateStr;
    }

    updateHeaderAndFormInfo(session) {
        const guestName = session.guest_name || this.t('anonymous_guest');
        const roomNumber = session.room_number ? `${this.t('room_prefix')} ${session.room_number}` : this.formatUpper(this.t('unassigned_header'));

        const isOnline = this.onlineSessions.has(session.id);
        const onlineBadgeHtml = isOnline
            ? ` <span class="online-status-badge"><span class="online-dot"></span> ${this.escapeHTML(this.t('online_label'))}</span>`
            : '';

        if (this.guestHeaderName) this.guestHeaderName.innerHTML = this.escapeHTML(this.formatUpper(guestName)) + onlineBadgeHtml;
        if (this.guestHeaderRoom) this.guestHeaderRoom.textContent = roomNumber;

        if (this.guestHeaderTags) {
            this.guestHeaderTags.innerHTML = '';
            if (session.tags && session.tags.length > 0) {
                session.tags.forEach(tag => {
                    const color = tag.color_code || '#3B82F6';
                    const textColor = this.getContrastColor(color);
                    const badge = document.createElement('span');
                    badge.className = 'tag-badge';
                    badge.style.backgroundColor = color;
                    badge.style.color = textColor;
                    badge.textContent = tag.name;
                    this.guestHeaderTags.appendChild(badge);
                });
            }
        }

        if (this.guestHeaderDates) {
            const checkInFormatted = this.formatDisplayDate(session.check_in_date);
            const checkOutFormatted = this.formatDisplayDate(session.check_out_date);

            if (checkInFormatted || checkOutFormatted) {
                this.guestHeaderDates.textContent = `📅 ${checkInFormatted || '?'} - ${checkOutFormatted || '?'}`;
                this.guestHeaderDates.classList.remove('hidden');
            } else {
                this.guestHeaderDates.textContent = '';
                this.guestHeaderDates.classList.add('hidden');
            }
        }

        if (this.editGuestNameInput) this.editGuestNameInput.value = session.guest_name || '';
        if (this.editRoomNumberInput) this.editRoomNumberInput.value = session.room_number || '';
        if (this.editCheckInInput) this.editCheckInInput.value = session.check_in_date || '';
        if (this.editCheckOutInput) this.editCheckOutInput.value = session.check_out_date || '';
        if (this.metaStatusText) this.metaStatusText.textContent = '';

        this.renderTagSelectorBox(session);

        const isArchived = session.status && String(session.status).toUpperCase() === 'ARCHIVED';
        if (this.archiveSessionBtn) {
            this.archiveSessionBtn.textContent = isArchived ? this.t('unarchive_btn') : this.t('archive_btn');
            this.archiveSessionBtn.className = isArchived ? 'ios-text-btn text-green' : 'ios-text-btn text-red';
        }
    }

    renderTagSelectorBox(session) {
        if (!this.tagSelectorContainer) return;
        this.tagSelectorContainer.innerHTML = '';

        if (!this.availableTags || this.availableTags.length === 0) {
            this.tagSelectorContainer.innerHTML = `<div class="empty-state-text" style="padding:4px 0;">${this.t('no_tags_defined')}</div>`;
            return;
        }

        const activeTagIds = (session.tags || []).map(tag => String(tag.id));

        this.availableTags.forEach(tag => {
            const isSelected = activeTagIds.includes(String(tag.id));
            const color = tag.color_code || '#3B82F6';
            const textColor = this.getContrastColor(color);

            const chip = document.createElement('button');
            chip.type = 'button';
            chip.className = `tag-pill-chip ${isSelected ? 'selected' : ''}`;
            chip.setAttribute('data-tag-id', tag.id);
            chip.textContent = `${isSelected ? '✓ ' : '+ '}${tag.name}`;

            if (isSelected) {
                chip.style.backgroundColor = color;
                chip.style.borderColor = color;
                chip.style.color = textColor;
            } else {
                chip.style.backgroundColor = 'rgba(0, 0, 0, 0.04)';
                chip.style.borderColor = color;
                chip.style.color = color;
            }

            this.tagSelectorContainer.appendChild(chip);
        });
    }

    async toggleSessionTag(tagId) {
        if (!this.selectedSessionUUID) return;

        const session = this.sessions.get(this.selectedSessionUUID);
        if (!session) return;

        let currentTagIds = (session.tags || []).map(tag => String(tag.id));
        const targetIdStr = String(tagId);

        if (currentTagIds.includes(targetIdStr)) {
            currentTagIds = currentTagIds.filter(id => id !== targetIdStr);
        } else {
            currentTagIds.push(targetIdStr);
        }

        if (this.metaStatusText) {
            this.metaStatusText.textContent = this.t('saving_tags');
            this.metaStatusText.className = 'meta-status text-saving';
        }

        const updatedSession = await StaffApiService.updateSessionDetails(this.selectedSessionUUID, { tags: currentTagIds });

        if (updatedSession) {
            if (this.metaStatusText) {
                this.metaStatusText.textContent = this.t('tag_updated');
                this.metaStatusText.className = 'meta-status text-success';
            }

            this.sessions.set(this.selectedSessionUUID, updatedSession);
            this.updateHeaderAndFormInfo(updatedSession);
            this.renderSessionCard(updatedSession, false);

            setTimeout(() => {
                if (this.metaStatusText) this.metaStatusText.textContent = '';
            }, 2000);
        } else {
            if (this.metaStatusText) {
                this.metaStatusText.textContent = this.t('tag_update_failed');
                this.metaStatusText.className = 'meta-status text-error';
            }
        }
    }

    async loadMessages(sessionUUID) {
        if (!this.chatMessagesContainer) return;

        this.chatMessagesContainer.innerHTML = `<div class="empty-state-text">${this.t('loading_messages')}</div>`;

        const messages = await StaffApiService.fetchMessages(sessionUUID);

        this.chatMessagesContainer.innerHTML = '';

        if (!messages || messages.length === 0) {
            this.chatMessagesContainer.innerHTML = `<div class="empty-state-text">${this.t('no_chat_history')}</div>`;
            return;
        }

        messages.forEach(msg => {
            this.appendMessageBubble(msg);
        });

        this.scrollToBottom();
    }

    isWithin10Minutes(createdAtString) {
        if (!createdAtString) return true;
        const msgTime = new Date(createdAtString).getTime();
        const currentTime = Date.now();
        if (isNaN(msgTime)) return true;
        const diffInMinutes = (currentTime - msgTime) / (1000 * 60);
        return diffInMinutes >= 0 && diffInMinutes <= 10;
    }

    renderTickIcon(msg) {
        if (msg.sender_type !== 'STAFF') return '';

        const seenLabel = this.escapeHTML(this.t('seen_label'));
        if (msg.is_read) {
            return `<span class="tick-mark read" title="${seenLabel}">✓✓</span>`;
        } else if (msg.is_delivered) {
            return `<span class="tick-mark delivered" title="${seenLabel}">✓✓</span>`;
        }
        return '<span class="tick-mark sent" title="Sent">✓</span>';
    }

    appendMessageBubble(msg) {
        if (!this.chatMessagesContainer) return;

        const msgId = msg.id || msg.message_id;
        const rawContent = msg.content_original || msg.content || '';
        const messageRow = document.createElement('div');
        const isStaff = msg.sender_type === 'STAFF';
        messageRow.className = `message-row ${isStaff ? 'staff' : 'guest'}`;
        if (msgId) messageRow.setAttribute('data-message-id', msgId);
        messageRow.setAttribute('data-content-original', rawContent);

        const bubble = document.createElement('div');
        bubble.className = 'bubble';

        if (msg.is_deleted) {
            bubble.classList.add('deleted-bubble');
            bubble.innerHTML = `<i>${isStaff ? this.t('msg_deleted_staff') : this.t('msg_deleted_guest')}</i>`;
        } else {
            let contentHtml = `<span class="bubble-text">${this.formatMessageText(rawContent)}</span>`;

            if (msg.content_translated && msg.content_translated.trim().toLowerCase() !== rawContent.trim().toLowerCase()) {
                const langLabel = (msg.detected_language || msg.lang || 'AUTO').toUpperCase();
                const boxId = `tr-box-${msgId || Math.random().toString(36).substring(7)}`;
                const toggleTitle = this.escapeHTML(this.t('toggle_translation'));

                contentHtml += `
                    <div style="margin-top: 6px;">
                        <button type="button" class="translate-toggle-btn" data-target="${boxId}" title="${toggleTitle}" style="display: inline-flex; align-items: center; gap: 4px; vertical-align: middle; background: rgba(0, 0, 0, 0.06); border: 1px solid rgba(0, 0, 0, 0.12); border-radius: 12px; padding: 2px 8px; font-size: 10.5px; font-weight: 600; cursor: pointer; color: inherit; line-height: 1.4; transition: all 0.2s ease;">
                            <span style="font-size: 11px;">🌐</span>
                            <span>${this.escapeHTML(langLabel)}</span>
                        </button>
                    </div>
                    <div id="${boxId}" class="translated-box hidden" style="display: none; margin-top: 8px; padding: 7px 10px; background: rgba(0, 0, 0, 0.04); border-radius: 8px; border-left: 2.5px solid rgba(0, 0, 0, 0.35); font-size: 13px;">
                        <div style="font-size: 9.5px; font-weight: 700; opacity: 0.65; display: flex; justify-content: space-between; align-items: center; margin-bottom: 3px; letter-spacing: 0.4px;">
                            <span>🌐 ${this.t('auto_translation')} (${this.escapeHTML(langLabel)})</span>
                            <span style="font-weight: 400; font-size: 8px; opacity: 0.85;">${this.t('translation_disclaimer')}</span>
                        </div>
                        <div class="bubble-text" style="font-weight: 500; line-height: 1.45;">${this.formatMessageText(msg.content_translated)}</div>
                    </div>
                `;
            }

            if (msg.is_edited) {
                contentHtml += ` <small class="edited-tag">${this.t('edited_tag')}</small>`;
            }
            bubble.innerHTML = contentHtml;
        }

        const timeDiv = document.createElement('div');
        timeDiv.className = 'message-time';
        timeDiv.innerHTML = `${this.formatTime(msg.created_at)} ${this.renderTickIcon(msg)}`;

        messageRow.appendChild(bubble);
        messageRow.appendChild(timeDiv);

        const canModify = isStaff && !msg.is_deleted && msgId && this.isWithin10Minutes(msg.created_at);

        if (canModify) {
            const editLabel = this.escapeHTML(this.t('edit_label'));
            const deleteLabel = this.escapeHTML(this.t('delete_btn'));
            const actionContainer = document.createElement('div');
            actionContainer.className = 'msg-actions';
            actionContainer.innerHTML = `
                <button class="msg-action-btn edit-btn" title="${editLabel}" data-id="${this.escapeHTML(msgId)}">
                    <svg width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="M11 4H4a2 2 0 0 0-2 2v14a2 2 0 0 0 2 2h14a2 2 0 0 0 2-2v-7"></path><path d="M18.5 2.5a2.121 2.121 0 0 1 3 3L12 15l-4 1 1-4 9.5-9.5z"></path></svg>
                </button>
                <button class="msg-action-btn delete-btn" title="${deleteLabel}" data-id="${this.escapeHTML(msgId)}">
                    <svg width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><polyline points="3 6 5 6 21 6"></polyline><path d="M19 6v14a2 2 0 0 1-2 2H7a2 2 0 0 1-2-2V6m3 0V4a2 2 0 0 1 2-2h4a2 2 0 0 1 2 2v2"></path><line x1="10" y1="11" x2="10" y2="17"></line><line x1="14" y1="11" x2="14" y2="17"></line></svg>
                </button>
            `;
            messageRow.appendChild(actionContainer);
        }

        this.chatMessagesContainer.appendChild(messageRow);
    }

    async editStaffMessage(msgId, currentContent) {
        if (!msgId || String(msgId).startsWith('temp-')) return;
        const newText = prompt(this.t('edit_prompt'), currentContent);
        if (!newText || newText.trim() === currentContent) return;

        const res = await StaffApiService.editMessage(msgId, newText.trim());
        if (!res.success) {
            alert(res.error || this.t('action_error'));
        }
    }

    async deleteStaffMessage(msgId) {
        if (!msgId || String(msgId).startsWith('temp-')) return;
        const res = await StaffApiService.deleteMessage(msgId);
        if (!res.success) {
            console.error('[StaffUI] Mesaj silinemedi:', res.error);
            alert(res.error || this.t('action_error'));
        } else {
            const msgRow = document.querySelector(`[data-message-id="${msgId}"]`);
            if (msgRow) {
                const isStaff = msgRow.classList.contains('staff');
                const bubble = msgRow.querySelector('.bubble');
                if (bubble) {
                    bubble.classList.add('deleted-bubble');
                    bubble.innerHTML = `<i>${isStaff ? this.t('msg_deleted_staff') : this.t('msg_deleted_guest')}</i>`;
                }
                const actions = msgRow.querySelector('.msg-actions');
                if (actions) actions.remove();
            }
        }
    }

    sendStaffMessage() {
        const messageInput = document.getElementById('staff-message-input');
        if (!messageInput) return;
        const text = messageInput.value.trim();
        if (!text) return;

        if (this.sendDirectMessage(text)) {
            messageInput.value = '';
        }
    }

    sendDirectMessage(text) {
        if (!this.selectedSessionUUID) {
            alert(this.t('select_chat_first'));
            return false;
        }

        const payload = {
            type: 'chat_message',
            session_uuid: this.selectedSessionUUID,
            content: text.trim()
        };

        const isSent = this.wsManager && this.wsManager.send(payload);
        if (!isSent) {
            alert(this.t('connection_failed'));
            return false;
        }

        const tempId = `temp-${Date.now()}`;
        const optimisticMsg = {
            id: tempId,
            sender_type: 'STAFF',
            content_original: text.trim(),
            content_translated: null,
            detected_language: null,
            is_delivered: false,
            is_read: false,
            created_at: new Date().toISOString()
        };
        this.appendMessageBubble(optimisticMsg);
        this.scrollToBottom();

        const session = this.sessions.get(this.selectedSessionUUID);
        if (session) {
            session.last_message = optimisticMsg;
            this.renderSessionCard(session, true);
        }

        return true;
    }

    async toggleArchiveCurrentSession() {
        if (!this.selectedSessionUUID) return;

        const session = this.sessions.get(this.selectedSessionUUID);
        if (!session) return;

        const isCurrentlyArchived = session.status && String(session.status).toUpperCase() === 'ARCHIVED';
        const newStatus = isCurrentlyArchived ? 'ACTIVE' : 'ARCHIVED';
        const confirmMsg = isCurrentlyArchived ? this.t('unarchive_confirm') : this.t('archive_confirm');

        if (!confirm(confirmMsg)) return;

        const updatedSession = await StaffApiService.updateSessionDetails(this.selectedSessionUUID, { status: newStatus });

        if (updatedSession) {
            this.sessions.delete(this.selectedSessionUUID);
            const card = document.getElementById(`session-card-${this.selectedSessionUUID}`);
            if (card) card.remove();

            this.selectedSessionUUID = null;
            this.activeChatContainer.classList.add('hidden');
            this.noChatSelected.classList.remove('hidden');

            await this.loadSessionsForCurrentTab();

            if (window.innerWidth <= 768) {
                this.showListOnMobile();
            }
        } else {
            alert(this.t('action_error'));
        }
    }

    async handleMetaUpdate(e) {
        if (!this.selectedSessionUUID) return;
        const fieldName = e.target.name;
        const fieldValue = e.target.value ? e.target.value.trim() : null;
        const session = this.sessions.get(this.selectedSessionUUID);
        if (!session || session[fieldName] === fieldValue) return;

        if (this.metaStatusText) {
            this.metaStatusText.textContent = this.t('saving_meta');
            this.metaStatusText.className = 'meta-status text-saving';
        }

        const payload = { [fieldName]: fieldValue };
        const updatedSession = await StaffApiService.updateSessionDetails(this.selectedSessionUUID, payload);

        if (updatedSession) {
            if (this.metaStatusText) {
                this.metaStatusText.textContent = this.t('saved_meta');
                this.metaStatusText.className = 'meta-status text-success';
            }

            this.sessions.set(this.selectedSessionUUID, updatedSession);
            this.updateHeaderAndFormInfo(updatedSession);
            this.renderSessionCard(updatedSession, false);

            setTimeout(() => {
                if (this.metaStatusText) this.metaStatusText.textContent = '';
            }, 2000);
        } else {
            if (this.metaStatusText) {
                this.metaStatusText.textContent = this.t('failed_meta');
                this.metaStatusText.className = 'meta-status text-error';
            }
        }
    }

    initWebSocket() {
        this.wsManager = new StaffWebSocketManager({
            onMessage: (payload) => this.handleIncomingWSMessage(payload)
        });
        this.wsManager.connect();
    }

    handleIncomingWSMessage(payload) {
        if (!payload || !payload.type) return;

        if (payload.type === 'user_status_change') {
            const sessionUUID = payload.session_uuid;
            const isOnline = Boolean(payload.is_online);

            if (isOnline) {
                this.onlineSessions.add(sessionUUID);
            } else {
                this.onlineSessions.delete(sessionUUID);
            }

            const session = this.sessions.get(sessionUUID);
            if (session) {
                this.renderSessionCard(session, false);
                if (this.selectedSessionUUID === sessionUUID) {
                    this.updateHeaderAndFormInfo(session);
                }
            }
            return;
        }

        if (payload.type === 'messages_read' && payload.session_uuid === this.selectedSessionUUID) {
            const msgIds = payload.message_ids || [];
            const seenLabel = this.t('seen_label');
            msgIds.forEach(id => {
                const msgRow = document.querySelector(`[data-message-id="${id}"]`);
                if (msgRow) {
                    const tickSpan = msgRow.querySelector('.tick-mark');
                    if (tickSpan) {
                        tickSpan.className = 'tick-mark read';
                        tickSpan.title = seenLabel;
                        tickSpan.textContent = '✓✓';
                    }
                }
            });
            return;
        }

        const sessionUUID = payload.session_uuid;
        if (!sessionUUID) return;

        const session = this.sessions.get(sessionUUID);

        if (payload.type === 'chat_message') {
            const realMsgId = payload.message_id || payload.id;
            const senderType = payload.sender_type || 'GUEST';
            const isGuest = String(senderType).toUpperCase() === 'GUEST';

            const newMsg = {
                id: realMsgId,
                sender_type: senderType,
                content_original: payload.content || payload.content_original || payload.message,
                content_translated: payload.content_translated || null,
                detected_language: payload.detected_language || payload.lang || null,
                is_delivered: Boolean(payload.is_delivered),
                is_read: Boolean(payload.is_read),
                created_at: payload.created_at || new Date().toISOString()
            };

            if (!session) {
                this.loadSessionsForCurrentTab();
            } else {
                session.last_message = newMsg;

                if (isGuest && this.selectedSessionUUID !== sessionUUID) {
                    session.unread_count = (session.unread_count || 0) + 1;
                }

                this.renderSessionCard(session, true);
            }

            if (this.selectedSessionUUID === sessionUUID) {
                if (!isGuest) {
                    const tempRow = this.chatMessagesContainer.querySelector('.message-row.staff[data-message-id^="temp-"]');
                    if (tempRow && realMsgId) {
                        tempRow.setAttribute('data-message-id', realMsgId);

                        if (newMsg.content_translated && newMsg.content_translated.trim().toLowerCase() !== newMsg.content_original.trim().toLowerCase()) {
                            const bubble = tempRow.querySelector('.bubble');
                            if (bubble && !bubble.querySelector('.translated-box')) {
                                const langLabel = this.escapeHTML((newMsg.detected_language || 'AUTO').toUpperCase());
                                const toggleTitle = this.escapeHTML(this.t('toggle_translation'));
                                const boxId = `tr-box-${realMsgId}`;
                                bubble.innerHTML += `
                                    <div style="margin-top: 6px;">
                                        <button type="button" class="translate-toggle-btn" data-target="${boxId}" title="${toggleTitle}" style="display: inline-flex; align-items: center; gap: 4px; vertical-align: middle; background: rgba(255, 255, 255, 0.18); border: 1px solid rgba(255, 255, 255, 0.35); border-radius: 12px; padding: 2px 8px; font-size: 10.5px; font-weight: 600; cursor: pointer; color: inherit; line-height: 1.4; transition: all 0.2s ease;">
                                            <span style="font-size: 11px;">🌐</span>
                                            <span>${langLabel}</span>
                                        </button>
                                    </div>
                                    <div id="${boxId}" class="translated-box hidden" style="display: none; margin-top: 8px; padding: 7px 10px; background: rgba(0, 0, 0, 0.15); border-radius: 8px; border-left: 2.5px solid rgba(255, 255, 255, 0.6); font-size: 13px;">
                                        <div style="font-size: 9.5px; font-weight: 700; opacity: 0.65; display: flex; justify-content: space-between; align-items: center; margin-bottom: 3px; letter-spacing: 0.4px;">
                                            <span>🌐 ${this.t('auto_translation')} (${langLabel})</span>
                                            <span style="font-weight: 400; font-size: 8px; opacity: 0.85;">${this.t('translation_disclaimer')}</span>
                                        </div>
                                        <div class="bubble-text" style="font-weight: 500; line-height: 1.45;">${this.formatMessageText(newMsg.content_translated)}</div>
                                    </div>
                                `;
                            }
                        }

                        const editBtn = tempRow.querySelector('.edit-btn');
                        if (editBtn) editBtn.setAttribute('data-id', realMsgId);
                        const deleteBtn = tempRow.querySelector('.delete-btn');
                        if (deleteBtn) deleteBtn.setAttribute('data-id', realMsgId);
                    }
                } else {
                    const existingRow = document.querySelector(`[data-message-id="${realMsgId}"]`);
                    if (!existingRow) {
                        this.appendMessageBubble(newMsg);
                        this.scrollToBottom();
                        this.playNotificationSound();
                    }
                }
            } else if (isGuest) {
                this.playNotificationSound();
            }
        } else if (payload.type === 'message_edited') {
            const msgRow = document.querySelector(`[data-message-id="${payload.message_id}"]`);
            if (msgRow) {
                msgRow.setAttribute('data-content-original', payload.content);
                const bubbleText = msgRow.querySelector('.bubble-text');
                if (bubbleText) {
                    bubbleText.innerHTML = `${this.formatMessageText(payload.content)} <small class="edited-tag">${this.t('edited_tag')}</small>`;
                }
            }
        } else if (payload.type === 'message_deleted') {
            const msgRow = document.querySelector(`[data-message-id="${payload.message_id}"]`);
            if (msgRow) {
                const isStaff = msgRow.classList.contains('staff');
                const bubble = msgRow.querySelector('.bubble');
                if (bubble) {
                    bubble.classList.add('deleted-bubble');
                    bubble.innerHTML = `<i>${isStaff ? this.t('msg_deleted_staff') : this.t('msg_deleted_guest')}</i>`;
                }
                const actions = msgRow.querySelector('.msg-actions');
                if (actions) actions.remove();
            }
        } else if (payload.type === 'session_meta_updated') {
            if (!session) {
                this.loadSessionsForCurrentTab();
                return;
            }

            session.guest_name = payload.guest_name ?? null;
            session.room_number = payload.room_number ?? null;
            if (payload.status) session.status = payload.status;
            if (payload.updated_at) session.updated_at = payload.updated_at;

            this.sessions.set(sessionUUID, session);
            this.renderSessionCard(session, false);
            if (this.selectedSessionUUID === sessionUUID) {
                this.updateHeaderAndFormInfo(session);
            }
        }
    }

    scrollToBottom() {
        if (this.chatMessagesContainer) {
            this.chatMessagesContainer.scrollTop = this.chatMessagesContainer.scrollHeight;
        }
    }

    selectChatUI() {
        if (this.noChatSelected) this.noChatSelected.classList.add('hidden');
        if (this.activeChatContainer) this.activeChatContainer.classList.remove('hidden');

        if (window.innerWidth <= 768) {
            if (this.listPanel) this.listPanel.classList.add('hidden-on-mobile');
            if (this.detailPanel) this.detailPanel.classList.remove('hidden-on-mobile');
        }
    }

    showListOnMobile() {
        if (window.innerWidth <= 768) {
            if (this.detailPanel) this.detailPanel.classList.add('hidden-on-mobile');
            if (this.listPanel) this.listPanel.classList.remove('hidden-on-mobile');
        }
    }

    formatTime(dateString) {
        if (!dateString) return '';
        const d = new Date(dateString);
        return isNaN(d.getTime()) ? '' : d.toLocaleTimeString([], { hour: '2-digit', minute: '2-digit' });
    }

    escapeHTML(str) {
        if (!str) return '';
        const p = document.createElement('p');
        p.textContent = String(str);
        return p.innerHTML;
    }

    formatMessageText(text) {
        if (!text) return '';

        let formatted = this.escapeHTML(text);

        const urlRegex = /(https?:\/\/[^\s]+|www\.[^\s]+)/g;
        formatted = formatted.replace(urlRegex, (url) => {
            const href = url.startsWith('www.') ? 'http://' + url : url;
            return `<a href="${href}" target="_blank" rel="noopener noreferrer" class="chat-link">${url}</a>`;
        });

        formatted = formatted.replace(/(?:\*([^*\n\r]+)\*)/g, '<strong>$1</strong>');
        formatted = formatted.replace(/(?:_([^_\n\r]+)_)/g, '<em>$1</em>');
        formatted = formatted.replace(/(?:~([^~\n\r]+)~)/g, '<del>$1</del>');
        formatted = formatted.replace(/^([•\-])\s+/gm, '&nbsp;&nbsp;• ');

        return formatted;
    }

    formatUpper(text) {
        if (!text) return '';
        const locale = this.currentLang === 'tr' ? 'tr-TR' : 'en-US';
        return String(text).toLocaleUpperCase(locale);
    }
    
}

document.addEventListener('DOMContentLoaded', () => {
    window.staffUI = new StaffUiEngine();
});