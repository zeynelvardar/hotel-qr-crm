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