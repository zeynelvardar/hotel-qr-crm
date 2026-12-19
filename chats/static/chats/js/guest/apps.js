/**
 * @file apps.js (GuestChatApp.js)
 * @description Misafir (Guest) paneli için REST API, WebSocket ve
 *              istemci düzeyinde Sistem Bildirimleri yöneticisi.
 */

import { StorageService } from './StorageService.js';
import { WebSocketManager } from './WebSocketManager.js';
import { ApiService } from './ApiService.js';

class GuestChatApp {
    constructor() {
        this.guestUUID = StorageService.getOrCreateGuestUUID();
        this.wsManager = null;
        this.isSending = false;
        this.isSavingProfile = false;

        this.appContainer = document.getElementById('app-container');
        this.messageContainer = document.getElementById('chat-messages');
        this.messageInput = document.getElementById('message-input');
        this.sendBtn = document.getElementById('send-btn');
        this.statusDot = document.getElementById('status-dot');
        this.statusText = document.getElementById('status-text');

        // Bildirim Sesi Motoru
        this.notificationAudio = new Audio('/static/chats/audio/notification.mp3');
        this.notificationAudio.preload = 'auto';
        this.isAudioUnlocked = false;

        // Bildirim İzni Durumu
        this.hasNotificationPermission = false;

        this.init();
    }

    async init() {
        this.setupVisualViewport();
        this.bindEvents();
        this.checkNotificationPermission();
        await this.loadPastMessages();
        this.connectWebSocket();
        this.maybeOpenGuestProfileSheet();
    }

    setupVisualViewport() {
        const root = document.documentElement;

        const updateViewport = () => {
            if (window.visualViewport) {
                const height = window.visualViewport.height;
                const offsetTop = window.visualViewport.offsetTop;

                window.scrollTo(0, 0);
                document.body.scrollTop = 0;

                root.style.setProperty('--viewport-height', `${height}px`);
                root.style.setProperty('--keyboard-offset', `${offsetTop}px`);
            } else {
                root.style.setProperty('--viewport-height', `${window.innerHeight}px`);
                root.style.setProperty('--keyboard-offset', '0px');
            }

            this.scrollToBottom();
        };

        if (window.visualViewport) {
            window.visualViewport.addEventListener('resize', updateViewport);
            window.visualViewport.addEventListener('scroll', updateViewport);
        } else {
            window.addEventListener('resize', updateViewport);
        }

        updateViewport();
    }

    checkNotificationPermission() {
        if ('Notification' in window && Notification.permission === 'granted') {
            this.hasNotificationPermission = true;
        }
    }

    async requestNotificationPermission() {
        if (!('Notification' in window)) return;

        if (Notification.permission === 'default') {
            try {
                const permission = await Notification.requestPermission();
                this.hasNotificationPermission = (permission === 'granted');
            } catch (e) {
                console.warn('[Notification] İzin istenirken hata oluştu:', e);
            }
        }
    }

    triggerSystemNotification(title, body) {
        if (document.visibilityState !== 'visible' && this.hasNotificationPermission && 'Notification' in window) {
            try {
                const notification = new Notification(title, {
                    body: body,
                    icon: '/static/chats/img/hotel-logo.png',
                    badge: '/static/chats/img/hotel-logo.png',
                    tag: 'guest-room-chat',
                    renotify: true
                });

                notification.onclick = () => {
                    window.focus();
                    notification.close();
                };
            } catch (err) {
                console.warn('[Notification] Sistem bildirimi tetiklenemedi:', err);
            }
        }
    }

    bindEvents() {
        const unlockInteractions = () => {
            if (!this.isAudioUnlocked && this.notificationAudio) {
                this.notificationAudio.play().then(() => {
                    this.notificationAudio.pause();
                    this.notificationAudio.currentTime = 0;
                    this.isAudioUnlocked = true;
                }).catch(() => {});
            }

            this.requestNotificationPermission();

            document.removeEventListener('click', unlockInteractions);
            document.removeEventListener('touchstart', unlockInteractions);
            document.removeEventListener('keydown', unlockInteractions);
        };

        document.addEventListener('click', unlockInteractions);
        document.addEventListener('touchstart', unlockInteractions);
        document.addEventListener('keydown', unlockInteractions);

        this.sendBtn.addEventListener('click', () => this.handleSendMessage());

        this.messageInput.addEventListener('keydown', (e) => {
            if (e.key === 'Enter' && !e.shiftKey) {
                e.preventDefault();
                this.handleSendMessage();
            }
        });

        this.messageInput.addEventListener('focus', () => {
            setTimeout(() => {
                window.scrollTo(0, 0);
                document.body.scrollTop = 0;
                this.scrollToBottom();
            }, 50);
        });

        this.messageInput.addEventListener('blur', () => {
            setTimeout(() => {
                window.scrollTo(0, 0);
                document.body.scrollTop = 0;
            }, 50);
        });

        // Çeviri Paneli Aç/Kapa Delegasyonu
        document.addEventListener('click', (e) => {
            const translateToggle = e.target.closest('.guest-translate-toggle-btn');
            if (translateToggle) {
                const targetBoxId = translateToggle.getAttribute('data-target');
                const box = document.getElementById(targetBoxId);
                if (box) {
                    const isHidden = box.style.display === 'none' || box.classList.contains('hidden');
                    box.style.display = isHidden ? 'block' : 'none';
                    box.classList.toggle('hidden', !isHidden);
                    translateToggle.classList.toggle('active', isHidden);
                    this.scrollToBottom();
                }
            }
        });
    }

    getGuestToken() {
        const urlParams = new URLSearchParams(window.location.search);
        const urlToken = urlParams.get('token');
        if (urlToken) {
            localStorage.setItem('qr_guest_token', urlToken);
            return urlToken;
        }
        return localStorage.getItem('qr_guest_token') || '';
    }

    maybeOpenGuestProfileSheet() {
        if (!StorageService.hasPromptedGuestProfile(this.guestUUID)) {
            this.openGuestProfileSheet();
        }
    }

    openGuestProfileSheet(prefill = {}) {
        if (document.getElementById('guest-profile-sheet')) return;

        const sheet = document.createElement('div');
        sheet.id = 'guest-profile-sheet';
        sheet.style.cssText = `
            position: fixed; inset: 0; z-index: 9999;
            background: rgba(15, 23, 42, 0.45);
            backdrop-filter: blur(8px); -webkit-backdrop-filter: blur(8px);
            display: flex; align-items: center; justify-content: center;
            padding: 18px;
            opacity: 0; transition: opacity 0.2s ease;
        `;

        sheet.innerHTML = `
            <div role="dialog" aria-modal="true" aria-labelledby="gp-title" style="
                width: 100%; max-width: 400px;
                background: rgba(255, 255, 255, 0.96);
                backdrop-filter: blur(16px); -webkit-backdrop-filter: blur(16px);
                border: 1px solid rgba(18, 78, 82, 0.14);
                border-radius: 22px;
                padding: 22px;
                box-shadow: 0 24px 60px rgba(15, 23, 42, 0.28);
                transform: translateY(10px) scale(0.98);
                transition: transform 0.22s cubic-bezier(0.22, 1, 0.36, 1);
                font-family: inherit;
            ">
                <div style="display: flex; align-items: flex-start; justify-content: space-between; gap: 12px; margin-bottom: 14px;">
                    <div>
                        <div id="gp-title" style="font-weight: 700; font-size: 17px; color: #0f172a; letter-spacing: -0.01em;">Misafir Bilgileri</div>
                        <div style="font-size: 12.5px; color: #64748b; margin-top: 3px; line-height: 1.45;">
                            İsteğe bağlıdır. Oda numaranız henüz belli değilse boş bırakabilirsiniz.
                        </div>
                    </div>
                    <button id="gp-close" type="button" aria-label="Kapat" style="
                        width: 30px; height: 30px; flex-shrink: 0;
                        border: none; border-radius: 999px;
                        background: rgba(15, 23, 42, 0.06); color: #475569;
                        font-size: 16px; line-height: 1; cursor: pointer;
                    ">×</button>
                </div>

                <div style="display: flex; flex-direction: column; gap: 10px; margin-bottom: 12px;">
                    <input id="gp-name" type="text" placeholder="Ad Soyad (opsiyonel)" value="${this.escapeHTML(prefill.guest_name || '')}"
                        style="width: 100%; box-sizing: border-box; padding: 11px 13px; border: 1px solid #cbd5e1; border-radius: 12px; font-size: 14px; color: #0f172a; background: #fff; outline: none;">
                    <input id="gp-room" type="text" placeholder="Oda No (örn. 402, Villa 3)" value="${this.escapeHTML(prefill.room_number || '')}"
                        style="width: 100%; box-sizing: border-box; padding: 11px 13px; border: 1px solid #cbd5e1; border-radius: 12px; font-size: 14px; color: #0f172a; background: #fff; outline: none;">
                </div>

                <label style="
                    display: flex; align-items: center; gap: 9px;
                    padding: 10px 12px; border-radius: 12px;
                    background: rgba(18, 78, 82, 0.05);
                    font-size: 13px; color: #334155; margin-bottom: 16px; cursor: pointer;
                ">
                    <input id="gp-room-pending" type="checkbox" style="accent-color: #124E52; width: 15px; height: 15px;">
                    <span>Henüz bilmiyorum / Daha sonra ekle</span>
                </label>

                <div style="display: flex; gap: 10px;">
                    <button id="gp-skip" type="button" style="
                        flex: 1; padding: 11px 14px;
                        border: 1px solid #cbd5e1; background: #fff; color: #334155;
                        border-radius: 12px; font-weight: 600; font-size: 14px; cursor: pointer;
                    ">Atla</button>
                    <button id="gp-save" type="button" style="
                        flex: 1.6; padding: 11px 14px;
                        border: none; background: #124E52; color: #fff;
                        border-radius: 12px; font-weight: 600; font-size: 14px; cursor: pointer;
                        box-shadow: 0 8px 20px rgba(18, 78, 82, 0.25);
                    ">Kaydet</button>
                </div>
            </div>
        `;

        const dialog = sheet.querySelector('[role="dialog"]');
        const closeSheet = () => {
            StorageService.markGuestProfilePrompted(this.guestUUID);
            sheet.style.opacity = '0';
            if (dialog) dialog.style.transform = 'translateY(8px) scale(0.98)';
            setTimeout(() => sheet.remove(), 180);
        };

        const roomPendingCheckbox = sheet.querySelector('#gp-room-pending');
        const roomInput = sheet.querySelector('#gp-room');
        const nameInput = sheet.querySelector('#gp-name');
        const skipBtn = sheet.querySelector('#gp-skip');
        const closeBtn = sheet.querySelector('#gp-close');
        const saveBtn = sheet.querySelector('#gp-save');

        // Focus halkası için hafif vurgu
        [nameInput, roomInput].forEach((input) => {
            input.addEventListener('focus', () => {
                input.style.borderColor = '#124E52';
                input.style.boxShadow = '0 0 0 3px rgba(18, 78, 82, 0.14)';
            });
            input.addEventListener('blur', () => {
                input.style.borderColor = '#cbd5e1';
                input.style.boxShadow = 'none';
            });
        });

        roomPendingCheckbox.addEventListener('change', (e) => {
            const isPending = e.target.checked;
            roomInput.disabled = isPending;
            roomInput.style.opacity = isPending ? '0.55' : '1';
            if (isPending) {
                roomInput.value = '';
            }
        });

        sheet.addEventListener('click', (e) => {
            if (e.target === sheet) {
                closeSheet();
            }
        });

        closeBtn.addEventListener('click', closeSheet);
        skipBtn.addEventListener('click', closeSheet);

        saveBtn.addEventListener('click', async () => {
            if (this.isSavingProfile) return;

            const guestName = nameInput.value.trim();
            const roomPending = roomPendingCheckbox.checked;
            const roomNumber = roomPending ? null : roomInput.value.trim();

            this.isSavingProfile = true;
            saveBtn.disabled = true;
            skipBtn.disabled = true;
            closeBtn.disabled = true;
            saveBtn.textContent = 'Kaydediliyor...';

            try {
                const res = await ApiService.updateGuestProfile(
                    this.guestUUID,
                    {
                        guest_name: guestName || null,
                        room_number: roomNumber || null,
                        room_pending: roomPending,
                    },
                    this.getGuestToken()
                );

                if (res.ok) {
                    closeSheet();
                } else {
                    alert(res.data?.detail || res.error || 'Bilgiler kaydedilemedi.');
                }
            } finally {
                this.isSavingProfile = false;
                if (document.body.contains(saveBtn)) {
                    saveBtn.disabled = false;
                    skipBtn.disabled = false;
                    closeBtn.disabled = false;
                    saveBtn.textContent = 'Kaydet';
                }
            }
        });

        document.body.appendChild(sheet);
        requestAnimationFrame(() => {
            sheet.style.opacity = '1';
            if (dialog) dialog.style.transform = 'translateY(0) scale(1)';
        });
    }

    playNotificationSound() {
        if (this.notificationAudio) {
            this.notificationAudio.currentTime = 0;
            this.notificationAudio.play().catch(err => {
                console.warn('[Audio] Ses çalınamadı:', err.message);
            });
        }
    }

    async loadPastMessages() {
        const messages = await ApiService.fetchMessageHistory(this.guestUUID);
        if (Array.isArray(messages) && messages.length > 0) {
            messages.forEach(msg => this.renderMessageBubble(msg));
            this.scrollToBottom();
        }
    }

    connectWebSocket() {
        this.wsManager = new WebSocketManager({
            guestUUID: this.guestUUID,
            onMessage: (payload) => this.handleIncomingWSMessage(payload),
            onStatusChange: (status) => this.updateConnectionStatusUI(status)
        });
        
        this.wsManager.connect();
    }

    handleIncomingWSMessage(payload) {
        if (!payload || !payload.type) return;

        const msgId = payload.message_id || payload.id;

        if (payload.type === 'chat_message') {
            const isGuest = payload.sender_type === 'GUEST';
            if (isGuest) return;

            const existingMsg = document.querySelector(`[data-message-id="${msgId}"]`);
            if (!existingMsg) {
                const rawContent = payload.content_original || payload.content || payload.message || '';
                const translatedContent = payload.content_translated || null;
                const lang = payload.detected_language || payload.lang || null;

                this.renderMessageBubble({
                    id: msgId,
                    sender_type: payload.sender_type || 'STAFF',
                    content_original: rawContent,
                    content_translated: translatedContent,
                    detected_language: lang,
                    is_deleted: Boolean(payload.is_deleted),
                    is_edited: Boolean(payload.is_edited),
                    created_at: payload.created_at || new Date().toISOString()
                });
                
                this.scrollToBottom();
                this.playNotificationSound();

                const hotelName = document.querySelector('.hotel-name')?.innerText || 'Guest Relations';
                this.triggerSystemNotification(hotelName, rawContent);
            }
        } 
        else if (payload.type === 'message_edited') {
            const msgRow = document.querySelector(`[data-message-id="${msgId}"]`);
            if (msgRow) {
                const bubble = msgRow.querySelector('.bubble-text');
                if (bubble) {
                    bubble.innerHTML = `${this.formatMessageText(payload.content || payload.message)} <small class="edited-tag">(edited)</small>`;
                }
            }
        } 
        else if (payload.type === 'message_deleted') {
            const msgRow = document.querySelector(`[data-message-id="${msgId}"]`);
            if (msgRow) {
                const bubble = msgRow.querySelector('.bubble');
                if (bubble) {
                    bubble.classList.add('deleted-bubble');
                    bubble.innerHTML = '<i>This message was deleted</i>';
                }
            }
        }
        else if (payload.type === 'session_meta_updated') {
            // İleride header'da ad/oda rozeti gösterirsen buradan güncelleyebilirsin.
            this.currentGuestMeta = {
                guest_name: payload.guest_name ?? null,
                room_number: payload.room_number ?? null,
                status: payload.status || null,
            };
        }
    }

    handleSendMessage() {
        if (this.isSending) return;
        
        const content = this.messageInput.value.trim();
        if (!content) return;

        this.isSending = true;
        this.sendBtn.disabled = true;

        const payload = {
            message: content
        };

        const success = this.wsManager.send(payload);
        if (success) {
            this.renderMessageBubble({
                sender_type: 'GUEST',
                content_original: content,
                created_at: new Date().toISOString()
            });
        
            this.messageInput.value = '';
            this.scrollToBottom();
        }
        
        setTimeout(() => {
            this.isSending = false;
            this.sendBtn.disabled = false;
        }, 300);
    }

    renderMessageBubble(msg) {
        const isGuest = msg.sender_type === 'GUEST';
        const msgId = msg.id || msg.message_id;
        const messageRow = document.createElement('div');
        messageRow.className = `message-row ${isGuest ? 'guest' : 'staff'}`;
        if (msgId) {
            messageRow.setAttribute('data-message-id', msgId);
        }

        const formattedTime = this.formatTime(msg.created_at);

        let bubbleContent = '';
        if (msg.is_deleted) {
            bubbleContent = '<div class="bubble deleted-bubble"><i>This message was deleted</i></div>';
        } else {
            const rawContent = msg.content_original || msg.content || '';
            const translated = msg.content_translated || null;
            
            // SENIOR KORUMA: Çeviri orijinal metinle harfiyen aynıysa asla çeviri kutusu basma
            const hasValidTranslation = Boolean(
                translated && 
                translated.trim().length > 0 && 
                translated.trim().toLowerCase() !== rawContent.trim().toLowerCase()
            );

            let textHtml = `<span class="bubble-text">${this.formatMessageText(rawContent)}</span>`;

            if (msg.is_edited) {
                textHtml += ' <small class="edited-tag">(edited)</small>';
            }

            if (hasValidTranslation) {
                const langLabel = (msg.detected_language || msg.lang || 'AUTO').toUpperCase();
                const boxId = `guest-tr-${msgId || Math.random().toString(36).substring(7)}`;

                textHtml += `
                    <div style="margin-top: 6px;">
                        <button type="button" class="guest-translate-toggle-btn" data-target="${boxId}" title="Show Translation" style="display: inline-flex; align-items: center; gap: 4px; vertical-align: middle; background: rgba(0, 0, 0, 0.06); border: 1px solid rgba(0, 0, 0, 0.12); border-radius: 12px; padding: 2px 8px; font-size: 10.5px; font-weight: 600; cursor: pointer; color: inherit; line-height: 1.4; transition: all 0.2s ease;">
                            <span style="font-size: 11px;">🌐</span>
                            <span>${langLabel}</span>
                        </button>
                    </div>

                    <div id="${boxId}" class="translated-box hidden" style="display: none; margin-top: 8px; padding: 7px 10px; background: rgba(0, 0, 0, 0.05); border-radius: 8px; border-left: 2.5px solid var(--hotel-primary, #007aff); font-size: 13px;">
                        <div style="font-size: 9.5px; font-weight: 700; opacity: 0.75; display: flex; justify-content: space-between; align-items: center; margin-bottom: 3px; letter-spacing: 0.4px;">
                            <span>🌐 TRANSLATION (${langLabel})</span>
                            <span style="font-weight: 400; font-size: 8px; opacity: 0.85;">(auto)</span>
                        </div>
                        <div class="bubble-text" style="font-weight: 500; line-height: 1.45;">${this.formatMessageText(translated)}</div>
                    </div>
                `;
            }

            bubbleContent = `<div class="bubble">${textHtml}</div>`;
        }

        messageRow.innerHTML = `
            ${bubbleContent}
            <span class="message-time">${formattedTime}</span>
        `;

        this.messageContainer.appendChild(messageRow);
    }

    updateConnectionStatusUI(status) {
        this.statusDot.className = 'status-dot';

        switch (status) {
            case 'CONNECTED':
                this.statusDot.classList.add('connected');
                this.statusText.textContent = 'Online';
                this.sendBtn.disabled = false;
                break;
            case 'CONNECTING':
                this.statusDot.classList.add('connecting');
                this.statusText.textContent = 'Connecting...';
                this.sendBtn.disabled = true;
                break;
            case 'DISCONNECTED':
                this.statusDot.classList.add('disconnected');
                this.statusText.textContent = 'Offline';
                this.sendBtn.disabled = true;
                break;
        }
    }

    scrollToBottom() {
        requestAnimationFrame(() => {
            if (this.messageContainer) {
                this.messageContainer.scrollTop = this.messageContainer.scrollHeight;
            }
        });
    }

    formatTime(dateString) {
        if (!dateString) return '';
        try {
            const date = new Date(dateString);
            if (isNaN(date.getTime())) return '';
            return date.toLocaleTimeString([], { hour: '2-digit', minute: '2-digit' });
        } catch {
            return '';
        }
    }

    escapeHTML(str) {
        if (str === null || str === undefined) return '';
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
}

document.addEventListener('DOMContentLoaded', () => {
    window.guestApp = new GuestChatApp();
});