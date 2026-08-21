/**
 * StaffWebSocketManager.js
 * GR Personeli ile sunucu arasındaki gerçek zamanlı (WSS) iletişimi yönetir.
 */
export class StaffWebSocketManager {
    constructor({ onMessage, onStatusChange }) {
        this.onMessage = onMessage || (() => {});
        this.onStatusChange = onStatusChange || (() => {});
        this.socket = null;
        this.reconnectAttempts = 0;
        this.maxReconnectDelay = 16000;
        this.isExplicitlyClosed = false;
        this.reconnectTimer = null;
    }

    getWebSocketUrl() {
        const protocol = window.location.protocol === 'https:' ? 'wss:' : 'ws:';
        const host = window.location.host;
        return `${protocol}//${host}/ws/chat/staff/`;
    }

    connect() {
        if (this.isExplicitlyClosed) return;

        this.clearReconnectTimer();
        this._cleanupSocket();

        this.onStatusChange('CONNECTING');

        const wsUrl = this.getWebSocketUrl();
        this.socket = new WebSocket(wsUrl);

        this.socket.onopen = () => {
            this.reconnectAttempts = 0;
            this.onStatusChange('CONNECTED');
        };

        this.socket.onmessage = (event) => {
            try {
                const data = JSON.parse(event.data);
                this.onMessage(data);
            } catch (err) {
                console.error('[STAFF WS] Payload parse error:', err);
            }
        };

        this.socket.onerror = () => {
            console.warn('[STAFF WS] Connection error encountered.');
        };

        this.socket.onclose = (event) => {
            this.onStatusChange('DISCONNECTED');

            if (event.code === 4001 || event.code === 4003) {
                console.error("[STAFF WS] Unauthorized or session expired. Redirecting...");
                this.isExplicitlyClosed = true;
                const currentPath = window.location.pathname;
                window.location.href = `/admin/login/?next=${encodeURIComponent(currentPath)}`;
                return;
            }

            if (!this.isExplicitlyClosed) {
                this.scheduleReconnect();
            }
        };
    }

    scheduleReconnect() {
        if (this.isExplicitlyClosed) return;

        this.clearReconnectTimer();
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

    clearReconnectTimer() {
        if (this.reconnectTimer) {
            clearTimeout(this.reconnectTimer);
            this.reconnectTimer = null;
        }
    }

    disconnect() {
        this.isExplicitlyClosed = true;
        this.clearReconnectTimer();
        this._cleanupSocket();
        this.onStatusChange('DISCONNECTED');
    }

    _cleanupSocket() {
        if (this.socket) {
            this.socket.onopen = null;
            this.socket.onmessage = null;
            this.socket.onerror = null;
            this.socket.onclose = null;
            if (this.socket.readyState === WebSocket.OPEN || this.socket.readyState === WebSocket.CONNECTING) {
                this.socket.close();
            }
            this.socket = null;
        }
    }

    send(payload) {
        if (this.socket && this.socket.readyState === WebSocket.OPEN) {
            this.socket.send(JSON.stringify(payload));
            return true;
        }
        return false;
    }
}