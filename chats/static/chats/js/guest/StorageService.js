/**
 * @file StorageService.js
 * @description Manages guest device identification and the 30-day session lifecycle.
 */

const GUEST_UUID_KEY = 'qr_hotel_guest_uuid';
const GUEST_SESSION_TIME_KEY = 'qr_hotel_session_created_at';
const GUEST_TOKEN_KEY = 'qr_guest_token';
const THIRTY_DAYS_MS = 30 * 24 * 60 * 60 * 1000;

export class StorageService {
    static getOrCreateGuestUUID() {
        const urlParams = new URLSearchParams(window.location.search);
        const currentUrlToken = urlParams.get('token');
        const storedToken = localStorage.getItem(GUEST_TOKEN_KEY);

        // 1. Reset the previous session if the guest scans a QR code from a different hotel
        if (currentUrlToken && storedToken && currentUrlToken !== storedToken) {
            this.resetGuestSession();
        }

        if (currentUrlToken) {
            localStorage.setItem(GUEST_TOKEN_KEY, currentUrlToken);
        }

        // 2. Check the session age on the device (30 days)
        const sessionCreatedAt = localStorage.getItem(GUEST_SESSION_TIME_KEY);
        const now = Date.now();

        if (sessionCreatedAt && (now - Number(sessionCreatedAt)) > THIRTY_DAYS_MS) {
            this.resetGuestSession();
        }

        let guestUUID = localStorage.getItem(GUEST_UUID_KEY);
        if (!guestUUID) {
            guestUUID = typeof crypto.randomUUID === 'function'
                ? crypto.randomUUID()
                : this._generateFallbackUUID();

            localStorage.setItem(GUEST_UUID_KEY, guestUUID);
            localStorage.setItem(GUEST_SESSION_TIME_KEY, String(now));
        }

        return guestUUID;
    }

    static resetGuestSession() {
        localStorage.removeItem(GUEST_UUID_KEY);
        localStorage.removeItem(GUEST_SESSION_TIME_KEY);
    }

    static resetGuestUUID() {
        this.resetGuestSession();
        localStorage.removeItem(GUEST_TOKEN_KEY);
    }

    static hasPromptedGuestProfile(guestUUID) {
        if (!guestUUID) return false;
        return localStorage.getItem(`guest_profile_prompted_${guestUUID}`) === '1';
    }

    static markGuestProfilePrompted(guestUUID) {
        if (!guestUUID) return;
        localStorage.setItem(`guest_profile_prompted_${guestUUID}`, '1');
    }

    static _generateFallbackUUID() {
        return 'xxxxxxxx-xxxx-4xxx-yxxx-xxxxxxxxxxxx'.replace(/[xy]/g, (c) => {
            const r = Math.random() * 16 | 0;
            const v = c === 'x' ? r : (r & 0x3 | 0x8);
            return v.toString(16);
        });
    }
}