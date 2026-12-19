/**
 * @file ApiService.js
 * @description Misafir tarafı REST API istemcisi.
 */

export class ApiService {
    /**
     * Misafire ait geçmiş mesaj kayıtlarını asenkron çeker.
     * @param {string} guestUUID
     * @returns {Promise<Array>}
     */
    static async fetchMessageHistory(guestUUID) {
        if (!guestUUID) return [];
        
        try {
            const response = await fetch(`/api/v1/chats/sessions/${guestUUID}/messages/`, {
                headers: {
                    'Accept': 'application/json'
                }
            });

            if (!response.ok) {
                if (response.status === 404) return [];
                throw new Error(`HTTP error! status: ${response.status}`);
            }

            const data = await response.json();
            return Array.isArray(data) ? data : (data.results || []);
        } catch (error) {
            console.warn('[API] History fetch failed:', error.message);
            return [];
        }
    }

    static async updateGuestProfile(guestUUID, { guest_name, room_number, room_pending = false }, token = '') {
        if (!guestUUID) return { ok: false, error: 'Missing session UUID' };

        const headers = {
            'Accept': 'application/json',
            'Content-Type': 'application/json',
        };
        if (token) {
            headers['X-Guest-Token'] = token;
        }

        try {
            const response = await fetch(`/api/v1/chats/sessions/${guestUUID}/guest-profile/`, {
                method: 'PATCH',
                headers,
                body: JSON.stringify({ guest_name, room_number, room_pending }),
            });
            const data = await response.json().catch(() => ({}));
            return { ok: response.ok, status: response.status, data };
        } catch (error) {
            return { ok: false, status: 500, data: null, error: error.message };
        }
    }
}