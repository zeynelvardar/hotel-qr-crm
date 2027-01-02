/**
 * @file apps.js (GuestChatApp.js)
 * @description REST API, WebSocket, and client-side system notification manager
 *              for the Guest panel.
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

        // true: kullanıcı listenin en altında (veya çok yakınında) -> yeni içerik/klavye değişiminde alta yapış
        this.stickToBottom = true;
        this._resetScrollTimer = 0;

        this.appContainer = document.getElementById('app-container');
        this.messageContainer = document.getElementById('chat-messages');
        
        this.messageForm = document.getElementById('message-form');
        if (!this.messageForm) {
            console.error('Guest chat init failed: #message-form not found');
            return;
        }
        
        this.messageInput = document.getElementById('message-input');
        this.sendBtn = document.getElementById('send-btn');
        this.statusDot = document.getElementById('status-dot');
        this.statusText = document.getElementById('status-text');

        // Notification Sound Engine
        this.notificationAudio = new Audio('/static/chats/audio/notification.mp3');
        this.notificationAudio.preload = 'auto';
        this.isAudioUnlocked = false;

        // Notification Permission Status
        this.hasNotificationPermission = false;

        this.init();
    }

    async init() {
        this.setupVisualViewport();
        this.setupNoScrollFocus();
        this.bindEvents();
        this.checkNotificationPermission();
        await this.loadPastMessages();
        this.connectWebSocket();
        this.maybeOpenGuestProfileSheet();
    }

    /**
     * KÖK NEDEN ÇÖZÜMÜ:
     * iOS Safari, input'a dokunulunca görsel viewport'u kendisi yukarı kaydırır
     * (başlığın kaçıp geri gelmesi). Bunu engellemek için ilk dokunuşta native odaklanmayı
     * iptal edip focus({ preventScroll: true }) ile kendimiz odaklanırız.
     * Input zaten odaktaysa dokunuşa karışmayız (imleç konumlandırma normal çalışır).
     */
    setupNoScrollFocus() {
        const input = this.messageInput;
        if (!input) return;

        input.addEventListener('touchend', (e) => {
            if (document.activeElement === input) return;
            if (e.changedTouches && e.changedTouches.length > 1) return;
            e.preventDefault();
            input.focus({ preventScroll: true });
            const end = input.value.length;
            try { input.setSelectionRange(end, end); } catch (_) { /* yoksay */ }
        }, { passive: false });
    }

    /**
     * Konteyner, görsel viewport'a (visualViewport) yapıştırılır.
     * - Normalde Safari kaydırması engellendiği için offsetTop = 0 kalır.
     * - Yine de kayma olursa (yedek) konteyner transform ile her karede izler.
     * - Klavye AÇILIRKEN yükseklik JS ile kare kare küçültülür; aynı karede scrollTop alta sabitlenir.
     * - Klavye KAPANIRKEN yükseklik anında uygulanır.
     * - Klavye kapandıktan sonra sayfa kaymış kalırsa, bir kez sıfırlanır.
     */
    setupVisualViewport() {
        const root = document.documentElement;
        const vv = window.visualViewport;
        const container = this.appContainer;
        let rafId = 0;
        let animId = 0;
        let trackId = 0;
        let trackUntil = 0;
        let lastTop = null;
        let currentHeight = 0;   // ekrana şu an uygulanan yükseklik
        let targetHeight = 0;    // ulaşılmak istenen yükseklik

        // Konteyneri görsel viewport'un üst kenarına yapıştırır (senkron, gecikmesiz)
        const syncOffset = () => {
            const top = vv ? vv.offsetTop : 0;
            if (top === lastTop) return;
            lastTop = top;
            root.style.setProperty('--keyboard-offset', `${top}px`);
            if (container) {
                container.style.transform = top ? `translate3d(0, ${top}px, 0)` : '';
            }
        };

        // Odak/klavye geçişi boyunca her karede offsetTop'u izle (olaylar geç/seyrek gelebilir)
        const track = (duration = 900) => {
            trackUntil = performance.now() + duration;
            if (trackId) return;
            const tick = () => {
                syncOffset();
                if (performance.now() < trackUntil) {
                    trackId = requestAnimationFrame(tick);
                } else {
                    trackId = 0;
                }
            };
            trackId = requestAnimationFrame(tick);
        };

        const writeHeight = (h) => {
            currentHeight = h;
            root.style.setProperty('--viewport-height', `${Math.round(h)}px`);
            if (this.stickToBottom && this.messageContainer) {
                this.messageContainer.scrollTop = this.messageContainer.scrollHeight;
            }
        };

        const cancelAnim = () => {
            if (animId) {
                cancelAnimationFrame(animId);
                animId = 0;
            }
        };

        // Klavye eğrisine yakın ease-out; süre iOS klavyesine yakın (~250ms)
        const animateHeight = (from, to, duration = 250) => {
            cancelAnim();
            const start = performance.now();
            const easeOut = (t) => 1 - Math.pow(1 - t, 3);
            const step = (now) => {
                const t = Math.min(1, (now - start) / duration);
                writeHeight(from + (to - from) * easeOut(t));
                syncOffset();
                if (t < 1) {
                    animId = requestAnimationFrame(step);
                } else {
                    animId = 0;
                    writeHeight(to);
                }
            };
            animId = requestAnimationFrame(step);
        };

        const apply = () => {
            rafId = 0;
            const height = vv ? vv.height : window.innerHeight;
            const offsetTop = vv ? vv.offsetTop : 0;

            syncOffset();

            const keyboardOpen = vv ? (window.innerHeight - vv.height) > 120 : false;
            root.classList.toggle('keyboard-open', keyboardOpen);

            // Klavye kapandıysa ve sayfa kaymış kaldıysa, bir kez sıfırla
            if (!keyboardOpen && (window.scrollY || offsetTop)) {
                clearTimeout(this._resetScrollTimer);
                this._resetScrollTimer = setTimeout(() => window.scrollTo(0, 0), 350);
            }

            if (Math.abs(height - targetHeight) <= 1) return;
            const previousTarget = targetHeight;
            targetHeight = height;

            if (!previousTarget) {
                // İlk açılış: animasyonsuz
                writeHeight(height);
            } else if (height < currentHeight) {
                // Klavye açılıyor: JS ile yumuşak küçült
                animateHeight(currentHeight, height);
            } else {
                // Klavye kapanıyor / büyüme: anında
                cancelAnim();
                writeHeight(height);
            }
        };

        const schedule = () => {
            if (!rafId) rafId = requestAnimationFrame(apply);
        };

        if (vv) {
            vv.addEventListener('resize', () => {
                syncOffset();
                track(900);
                schedule();
            });
            vv.addEventListener('scroll', () => {
                syncOffset(); // senkron: bir kare gecikme olmasın
                schedule();
            });
        } else {
            window.addEventListener('resize', schedule);
        }

        // Odak değişiminde Safari'nin kaydırması başlamadan izlemeyi başlat (yedek)
        document.addEventListener('focusin', () => track(900));
        document.addEventListener('focusout', () => track(900));

        apply();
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
                console.warn('[Notification] Error while requesting permission:', e);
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
                console.warn('[Notification] Failed to trigger system notification:', err);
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

        // Kullanıcı listenin altına yakın mı? (yalnızca gerçek scroll olaylarında güncellenir)
        this.messageContainer.addEventListener('scroll', () => {
            const el = this.messageContainer;
            this.stickToBottom = (el.scrollHeight - el.scrollTop - el.clientHeight) < 80;
        }, { passive: true });

        // Gönder: <form> submit (düğme + klavyedeki "Gönder/Enter")
        this.messageForm.addEventListener('submit', (e) => {
            e.preventDefault();
            this.handleSendMessage();
        });

        // Düğmeye dokunmak input'u blur ettirmesin -> klavye açık kalır
        ['pointerdown', 'mousedown'].forEach((type) => {
            this.sendBtn.addEventListener(type, (e) => e.preventDefault());
        });


        // Translation Panel Toggle Delegation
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

        // font-size 16px: iOS'un odakta otomatik zoom yapmasını önler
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
                        <div id="gp-title" style="font-weight: 700; font-size: 17px; color: #0f172a; letter-spacing: -0.01em;">Guest Information</div>
                        <div style="font-size: 12.5px; color: #64748b; margin-top: 3px; line-height: 1.45;">
                            This information is optional. You can leave the room number blank if it has not been assigned yet.
                        </div>
                    </div>
                    <button id="gp-close" type="button" aria-label="Close" style="
                        width: 30px; height: 30px; flex-shrink: 0;
                        border: none; border-radius: 999px;
                        background: rgba(15, 23, 42, 0.06); color: #475569;
                        font-size: 16px; line-height: 1; cursor: pointer;
                    ">×</button>
                </div>

                <div style="display: flex; flex-direction: column; gap: 10px; margin-bottom: 12px;">
                    <input id="gp-name" type="text" placeholder="Full Name (optional)" value="${this.escapeHTML(prefill.guest_name || '')}"
                        style="width: 100%; box-sizing: border-box; padding: 11px 13px; border: 1px solid #cbd5e1; border-radius: 12px; font-size: 16px; color: #0f172a; background: #fff; outline: none;">
                    <input id="gp-room" type="text" placeholder="Room No. (e.g. 402, Villa 3)" value="${this.escapeHTML(prefill.room_number || '')}"
                        style="width: 100%; box-sizing: border-box; padding: 11px 13px; border: 1px solid #cbd5e1; border-radius: 12px; font-size: 16px; color: #0f172a; background: #fff; outline: none;">
                </div>

                <label style="
                    display: flex; align-items: center; gap: 9px;
                    padding: 10px 12px; border-radius: 12px;
                    background: rgba(18, 78, 82, 0.05);
                    font-size: 13px; color: #334155; margin-bottom: 16px; cursor: pointer;
                ">
                    <input id="gp-room-pending" type="checkbox" style="accent-color: #124E52; width: 15px; height: 15px;">
                    <span>I don't know yet / Add it later</span>
                </label>

                <div style="display: flex; gap: 10px;">
                    <button id="gp-skip" type="button" style="
                        flex: 1; padding: 11px 14px;
                        border: 1px solid #cbd5e1; background: #fff; color: #334155;
                        border-radius: 12px; font-weight: 600; font-size: 14px; cursor: pointer;
                    ">Skip</button>
                    <button id="gp-save" type="button" style="
                        flex: 1.6; padding: 11px 14px;
                        border: none; background: #124E52; color: #fff;
                        border-radius: 12px; font-weight: 600; font-size: 14px; cursor: pointer;
                        box-shadow: 0 8px 20px rgba(18, 78, 82, 0.25);
                    ">Save</button>
                </div>
            </div>
        `;

        const dialog = sheet.querySelector('[role="dialog"]');

        // Modal açıkken arkadaki sohbet odaklanamaz: iOS klavye çubuğundaki ^ v okları
        // arkadaki #message-input'a gitmez, ekran okuyucu da arka planı okumaz.
        const setBackgroundInert = (value) => {
            if (this.appContainer) {
                this.appContainer.toggleAttribute('inert', value);
            }
        };

        const closeSheet = () => {
            StorageService.markGuestProfilePrompted(this.guestUUID);
            setBackgroundInert(false);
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

        // Subtle highlight for the focus ring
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
            saveBtn.textContent = 'Saving...';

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
                    alert(res.data?.detail || res.error || 'Unable to save information.');
                }
            } finally {
                this.isSavingProfile = false;
                if (document.body.contains(saveBtn)) {
                    saveBtn.disabled = false;
                    skipBtn.disabled = false;
                    closeBtn.disabled = false;
                    saveBtn.textContent = 'Save';
                }
            }
        });

        document.body.appendChild(sheet);
        setBackgroundInert(true);
        requestAnimationFrame(() => {
            sheet.style.opacity = '1';
            if (dialog) dialog.style.transform = 'translateY(0) scale(1)';
        });
    }

    playNotificationSound() {
        if (this.notificationAudio) {
            this.notificationAudio.currentTime = 0;
            this.notificationAudio.play().catch(err => {
                console.warn('[Audio] Unable to play sound:', err.message);
            });
        }
    }

    async loadPastMessages() {
        const messages = await ApiService.fetchMessageHistory(this.guestUUID);
        if (Array.isArray(messages) && messages.length > 0) {
            messages.forEach(msg => this.renderMessageBubble(msg));
            this.scrollToBottom({ force: true });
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

                // Yalnızca kullanıcı altta ise kaydırır; eski mesajları okuyanı rahatsız etmez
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
            // Update the name/room badge here if you add one to the header in the future.
            this.currentGuestMeta = {
                guest_name: payload.guest_name ?? null,
                room_number: payload.room_number ?? null,
                status: payload.status || null,
            };
        }
    }

    /** Odağı #message-input üzerinde tutar (klavye açık kalır). Jest içinde senkron çağrılmalı. */
    keepInputFocus() {
        if (document.activeElement !== this.messageInput) {
            this.messageInput.focus({ preventScroll: true });
        }
    }

    handleSendMessage() {
        if (this.isSending) return;

        const content = this.messageInput.value.trim();
        if (!content) {
            this.keepInputFocus();
            return;
        }

        if (!this.wsManager) {
            this.keepInputFocus();
            return;
        }
        
        this.isSending = true;

        try {
            const success = this.wsManager.send({ message: content });
            if (!success) {
                console.warn('[Chat] Send skipped: WebSocket not open.');
                return;
            }

            this.renderMessageBubble({
                sender_type: 'GUEST',
                content_original: content,
                created_at: new Date().toISOString()
            });
            this.messageInput.value = '';
            this.scrollToBottom?.({ force: true });
        } finally {
            this.isSending = false;

            // Post-DOM keep the focus; flow won't be corrupted, button is not disabled.
            this.keepInputFocus();
        }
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

            // SAFETY CHECK: Never render a translation box if the translated text is identical to the original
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
                const rawLang = String(msg.detected_language || msg.lang || 'AUTO').toUpperCase();
                const langLabel = /^[A-Z]{2,3}(-[A-Z]{2,4})?$/.test(rawLang) ? rawLang : 'AUTO';
                const safeId = String(msgId || Math.random().toString(36).substring(2, 10))
                .replace(/[^a-zA-Z0-9_-]/g, '');
                const boxId = `guest-tr-${safeId}`;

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

    /** Yükseklik geçişi boyunca (ms) her karede alta sabitler: liste sıçramaz. */
    pinDuringTransition(duration = 420) {
        const el = this.messageContainer;
        if (!el) return;
        const end = performance.now() + duration;
        const tick = () => {
            if (!this.stickToBottom) return;
            el.scrollTop = el.scrollHeight;
            if (performance.now() < end) requestAnimationFrame(tick);
        };
        requestAnimationFrame(tick);
    }

    /** Anında (animasyonsuz) alta kaydırır. */
    pinToBottomNow() {
        const el = this.messageContainer;
        if (!el) return;
        el.scrollTop = el.scrollHeight;
        // Layout oturduktan sonra bir kez daha (görsel/font geç yüklenmesi için)
        requestAnimationFrame(() => { el.scrollTop = el.scrollHeight; });
    }

    /**
     * @param {{force?: boolean}} opts force=true: kullanıcı nerede olursa olsun alta git
     *        (kendi mesajı, ilk yükleme). Aksi halde yalnızca alta yapışıksa kaydırır.
     */
    scrollToBottom({ force = false } = {}) {
        if (force) this.stickToBottom = true;
        if (!this.stickToBottom) return;
        requestAnimationFrame(() => this.pinToBottomNow());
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
        return String(str)
        .replace(/&/g, '&amp;')
        .replace(/</g, '&lt;')
        .replace(/>/g, '&gt;')
        .replace(/"/g, '&quot;')
        .replace(/'/g, '&#39;');
    }

    formatMessageText(text) {
        if (!text) return '';

        const urlRegex = /(https?:\/\/[^\s]+|www\.[^\s]+)/g;
        const parts = String(text).split(urlRegex);

        return parts.map((part, index) => {
            const safe = this.escapeHTML(part);
            
            if (index % 2 === 1) {
                const href = part.startsWith('www.') ? 'http://' + safe : safe;
                return `<a href="${href}" target="_blank" rel="noopener noreferrer" class="chat-link">${safe}</a>`;
            }

            return safe
                .replace(/\*([^*\n\r]+)\*/g, '<strong>$1</strong>')
                .replace(/_([^_\n\r]+)_/g, '<em>$1</em>')
                .replace(/~([^~\n\r]+)~/g, '<del>$1</del>')
                .replace(/^([•\-])\s+/gm, '&nbsp;&nbsp;• ');
        }).join('');
    }
}

document.addEventListener('DOMContentLoaded', () => {
    window.guestApp = new GuestChatApp();
});
