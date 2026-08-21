/**
 * StaffApiService.js
 * GR Personel Paneli için REST API iletişim istemcisi.
 */
export class StaffApiService {
    static DEFAULT_TIMEOUT_MS = 10000;

    static getCsrfToken() {
        const csrfInput = document.querySelector('input[name="csrfmiddlewaretoken"]');
        if (csrfInput && csrfInput.value) return csrfInput.value;

        const metaTag = document.querySelector('meta[name="csrf-token"]');
        if (metaTag && metaTag.getAttribute('content')) return metaTag.getAttribute('content');

        if (document.cookie && document.cookie !== '') {
            const match = document.cookie.match(/(^|;)\s*csrftoken=([^;]+)/);
            if (match) return decodeURIComponent(match[2]);
        }
        return '';
    }

    static handleUnauthorized(response) {
        if (response.status === 401) {
            console.error('[StaffAPI] Unauthorized (401). Redirecting to login...');
            const currentPath = window.location.pathname;
            window.location.href = `/admin/login/?next=${encodeURIComponent(currentPath)}`;
            return true;
        }
        return false;
    }

    static async _request(url, options = {}) {
        const { timeout = this.DEFAULT_TIMEOUT_MS, ...fetchOptions } = options;
        const controller = new AbortController();
        const timeoutId = setTimeout(() => controller.abort(), timeout);

        const defaultHeaders = {
            'Accept': 'application/json',
            'X-Requested-With': 'XMLHttpRequest'
        };

        const csrfToken = this.getCsrfToken();
        if (csrfToken) {
            defaultHeaders['X-CSRFToken'] = csrfToken;
        }

        if (fetchOptions.body && typeof fetchOptions.body === 'string') {
            defaultHeaders['Content-Type'] = 'application/json';
        }

        const config = {
            ...fetchOptions,
            credentials: 'same-origin',
            signal: controller.signal,
            headers: {
                ...defaultHeaders,
                ...(fetchOptions.headers || {})
            }
        };

        try {
            const response = await fetch(url, config);

            if (!response.ok) {
                if (this.handleUnauthorized(response)) {
                    return { ok: false, status: response.status, data: null, error: 'Session expired.' };
                }
                const errorData = await response.json().catch(() => ({}));
                return {
                    ok: false,
                    status: response.status,
                    data: null,
                    error: errorData.error || errorData.detail || `HTTP Error: ${response.status}`
                };
            }

            if (response.status === 204) {
                return { ok: true, status: 204, data: null, error: null };
            }

            const data = await response.json().catch(() => null);
            return { ok: true, status: response.status, data, error: null };

        } catch (error) {
            const isAbort = error.name === 'AbortError';
            return {
                ok: false,
                status: isAbort ? 408 : 500,
                data: null,
                error: isAbort ? 'Request timed out.' : (error.message || 'Network error occurred.')
            };
        } finally {
            clearTimeout(timeoutId);
        }
    }

    // ==========================================
    // SOHBET & MESAJ SERVİSLERİ
    // ==========================================
    static async fetchActiveSessions() {
        const res = await this._request('/api/v1/chats/sessions/');
        return res.ok && Array.isArray(res.data) ? res.data : [];
    }

    static async fetchTags() {
        const res = await this._request('/api/v1/chats/tags/');
        return res.ok && Array.isArray(res.data) ? res.data : [];
    }

    static async createTag(name, color_code = '#3B82F6') {
        const res = await this._request('/api/v1/chats/tags/', {
            method: 'POST',
            body: JSON.stringify({ name, color_code })
        });
        return res;
    }

    static async updateTag(tagId, payload) {
        if (!tagId || !payload) return { ok: false, error: 'Invalid parameters.' };
        return await this._request(`/api/v1/chats/tags/${tagId}/`, {
            method: 'PATCH',
            body: JSON.stringify(payload)
        });
    }

    static async deleteTag(tagId) {
        return await this._request(`/api/v1/chats/tags/${tagId}/`, { method: 'DELETE' });
    }

    static async fetchMessages(sessionUUID) {
        if (!sessionUUID) return [];
        const res = await this._request(`/api/v1/chats/sessions/${sessionUUID}/messages/`);
        return res.ok && Array.isArray(res.data) ? res.data : [];
    }

    static async updateSessionDetails(sessionUUID, payload) {
        if (!sessionUUID || !payload) return null;
        const res = await this._request(`/api/v1/chats/sessions/${sessionUUID}/assign-meta/`, {
            method: 'PATCH',
            body: JSON.stringify(payload)
        });
        return res.ok ? res.data : null;
    }

    static async editMessage(messageId, newContent) {
        if (!messageId || !newContent?.trim()) {
            return { success: false, error: 'Invalid message ID or content.' };
        }
        const res = await this._request(`/api/v1/chats/messages/${messageId}/`, {
            method: 'PATCH',
            body: JSON.stringify({ content_original: newContent.trim() })
        });
        return { success: res.ok, data: res.data, error: res.error };
    }

    static async deleteMessage(messageId) {
        if (!messageId) return { success: false, error: 'Invalid message ID.' };
        const res = await this._request(`/api/v1/chats/messages/${messageId}/`, {
            method: 'DELETE'
        });
        return { success: res.ok, error: res.error };
    }

    // ==========================================
    // HAZIR CEVAP (CANNED RESPONSES) SERVİSLERİ
    // ==========================================
    static async fetchCannedResponses() {
        const res = await this._request('/api/v1/hotels/canned-responses/');
        return res.ok && Array.isArray(res.data) ? res.data : [];
    }

    static async createCannedResponse(title, content) {
        const res = await this._request('/api/v1/hotels/canned-responses/', {
            method: 'POST',
            body: JSON.stringify({ title, content })
        });
        return res;
    }

    static async deleteCannedResponse(id) {
        return await this._request(`/api/v1/hotels/canned-responses/${id}/`, { method: 'DELETE' });
    }

    // ==========================================
    // PERSONEL YÖNETİMİ & ŞİFRE SIFIRLAMA
    // ==========================================
    static async fetchStaffMembers() {
        const res = await this._request('/api/v1/accounts/management/');
        return res.ok && Array.isArray(res.data) ? res.data : [];
    }

    static async createStaffMember(payload) {
        return await this._request('/api/v1/accounts/management/', {
            method: 'POST',
            body: JSON.stringify(payload)
        });
    }

    static async resetStaffPassword(staffId, newPassword) {
        return await this._request(`/api/v1/accounts/management/${staffId}/reset-password/`, {
            method: 'POST',
            body: JSON.stringify({ new_password: newPassword })
        });
    }
}