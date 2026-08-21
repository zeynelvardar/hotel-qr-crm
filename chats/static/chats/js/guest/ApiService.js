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
}