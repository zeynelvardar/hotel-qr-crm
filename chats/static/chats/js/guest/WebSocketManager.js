/**
 * @file WebSocketManager.js
 * @description Manages the guest-side real-time WebSocket connection lifecycle and reconnection process.
 */

import { StorageService } from "./StorageService.js";

export class WebSocketManager {
    constructor({ guestUUID, onMessage, onStatusChange }) {
        this.guestUUID = guestUUID;
        this.onMessage = onMessage;
        this.onStatusChange = onStatusChange || (() => {});
        
        this.socket = null;
        this.reconnectTimer = null;
        this.reconnectAttempts = 0;
        this.maxReconnectDelay = 16000;
        this.isExplicitlyClosed = false; 

        this.initVisibilityAndFocusListeners();
    }

    getWebSocketUrl() {
        const urlParams = new URLSearchParams(window.location.search);
        let token = urlParams.get('token');

        if (token) {
            localStorage.setItem('qr_guest_token', token);
        } else {
            token = localStorage.getItem('qr_guest_token');
        }

        const protocol = window.location.protocol === 'https:' ? 'wss:' : 'ws:';
        const host = window.location.host;
        let wsUrl = `${protocol}//${host}/ws/chat/${this.guestUUID}/`;

        if (token) {
            wsUrl += `?token=${encodeURIComponent(token)}`;
        }

        return wsUrl;
    }

    initVisibilityAndFocusListeners() {
        document.addEventListener('visibilitychange', () => {
            if (document.hidden) {
                this.sendPresenceStatus(false);
            } else {
                this.sendPresenceStatus(true);
                this.sendReadReceipt();
            }
        });

        window.addEventListener('focus', () => {
            this.sendPresenceStatus(true);
            this.sendReadReceipt();
        });
    }

    sendPresenceStatus(isOnline) {
        if (this.socket && this.socket.readyState === WebSocket.OPEN) {
            this.send({
                type: 'presence_change',
                is_online: Boolean(isOnline)
            });
        }
    }

    sendReadReceipt() {
        if (this.socket && this.socket.readyState === WebSocket.OPEN) {
            this.send({ type: 'read_receipt' });
        }
    }

    connect() {

        if (this.socket &&
            (this.socket.readyState === WebSocket.CONNECTING ||
             this.socket.readyState === WebSocket.OPEN)) {
            return;
        }
        clearTimeout(this.reconnectTimer);

        this.isExplicitlyClosed = false;
        this.onStatusChange('CONNECTING');

        const wsUrl = this.getWebSocketUrl();
        const socket = new WebSocket(wsUrl);
        this.socket = socket;

        socket.onopen = () => {
            if (this.socket !== socket) return;
            this.reconnectAttempts = 0;
            this.onStatusChange('CONNECTED'); 

            this.sendPresenceStatus(true);
            this.sendReadReceipt();
        };

        socket.onmessage = (event) => {
            if (this.socket !== socket) return; 
            try {
                const data = JSON.parse(event.data);
                this.onMessage(data); 
                if (document.hasFocus() && !document.hidden) {
                    this.sendReadReceipt();
                }
            } catch (err) {
                console.error('[WS] Payload parse error:', err);
            } 
        };

        socket.onerror = () => {
            if (this.socket !== socket) return;
            console.warn('[WS] Transport error encountered.');
        };

        socket.onclose = (event) => {
            if (this.socket !== socket) return;
            this.socket = null; 
            this.onStatusChange('DISCONNECTED');

            if (event.code === 4003) {
                StorageService.resetGuestUUID();
                window.location.reload();
                return;
            }

            if (!this.isExplicitlyClosed) {
                this.scheduleReconnect();
            }
        };
    }

    scheduleReconnect() {
        this.reconnectAttempts++;
        const delay = Math.min( 
            1000 * Math.pow(2, this.reconnectAttempts - 1),
            this.maxReconnectDelay
        );

        this.reconnectTimer = setTimeout(() => {
            if (!this.isExplicitlyClosed) { 
                this.connect();
            }
        }, delay);
    }

    send(payload) {
        if (this.socket && this.socket.readyState === WebSocket.OPEN) {
            this.socket.send(JSON.stringify(payload));
            return true;
        }
        return false; 
    }

    close() {
        this.isExplicitlyClosed = true;
        clearTimeout(this.reconnectTimer);
        if (this.socket) {
            this.sendPresenceStatus(false);
            this.socket.close();
        }
    }
}