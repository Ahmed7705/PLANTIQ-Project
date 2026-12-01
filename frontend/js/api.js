/**
 * PLANTIQ Unified REST API Client
 * Manages JWT tokens, authenticated requests, error interception, and endpoint wrappers.
 */

const API = {
  baseUrl: '/api',

  getToken() {
    return localStorage.getItem('plantiq_token') || null;
  },

  setToken(token) {
    if (token) {
      localStorage.setItem('plantiq_token', token);
    } else {
      localStorage.removeItem('plantiq_token');
    }
  },

  getCurrentUser() {
    try {
      const u = localStorage.getItem('plantiq_user');
      return u ? JSON.parse(u) : null;
    } catch {
      return null;
    }
  },

  setCurrentUser(user) {
    if (user) {
      localStorage.setItem('plantiq_user', JSON.stringify(user));
    } else {
      localStorage.removeItem('plantiq_user');
    }
  },

  async request(endpoint, options = {}) {
    const url = `${this.baseUrl}${endpoint}`;
    const headers = options.headers || {};

    const token = this.getToken();
    if (token && !headers['Authorization']) {
      headers['Authorization'] = `Bearer ${token}`;
    }

    if (!(options.body instanceof FormData) && !headers['Content-Type']) {
      headers['Content-Type'] = 'application/json';
    }

    const config = {
      ...options,
      headers
    };

    try {
      const response = await fetch(url, config);
      const data = await response.json().catch(() => ({}));

      if (response.status === 401) {
        const msg = String(data?.error || '').toLowerCase();
        const isActionPasswordError =
          (endpoint === '/devices/pair' || endpoint === '/auth/password') &&
          !msg.includes('token');
        if (isActionPasswordError) {
          return { ...data, success: false, error: data.error || 'Incorrect password.', status: 401 };
        }
        // Invalidate session
        this.setToken(null);
        this.setCurrentUser(null);
        if (window.App && window.App.currentScreen !== 'login' && window.App.currentScreen !== 'landing') {
          window.App.navigate('login');
        }
        return { ...data, success: false, error: data.error || 'Session expired. Please log in.', status: 401 };
      }

      if (response.status === 403) {
        if (data && data.requires_verification) {
          return { ...data, success: false, requires_verification: true, email: data.email || null, error: data.error, status: 403 };
        }
        if (data && data.requires_device_pairing) {
          const u = API.getCurrentUser();
          if (u) {
            u.has_paired_device = false;
            u.paired_devices = [];
            API.setCurrentUser(u);
            if (window.App) window.App.currentUser = u;
          }
          if (window.App && window.App.currentScreen !== 'pair-device') {
            window.App.navigate('pair-device');
          }
          return { ...data, success: false, requires_device_pairing: true, error: data.error_ar || data.error, status: 403 };
        }
        if (window.App && typeof window.App.showToast === 'function') {
          window.App.showToast(data.error || 'Access Denied: 403 Forbidden.', 'critical');
        }
        return { ...data, success: false, error: data.error, status: 403 };
      }

      if (!response.ok) {
        return { ...data, success: false, error: data.error || `HTTP ${response.status} Error`, status: response.status };
      }

      return data;
    } catch (err) {
      console.error(`API Error [${endpoint}]:`, err);
      return { success: false, error: 'Network communication failure. Please check server.' };
    }
  },

  // --- Auth Endpoints ---
  auth: {
    async login(identifier, password) {
      const res = await API.request('/auth/login', {
        method: 'POST',
        body: JSON.stringify({ username: identifier, password })
      });
      if (res.success && res.token) {
        API.setToken(res.token);
        API.setCurrentUser(res.user);
      }
      return res;
    },

    async register(payload) {
      const res = await API.request('/auth/register', {
        method: 'POST',
        body: JSON.stringify(payload)
      });
      if (res.success && res.token) {
        API.setToken(res.token);
        API.setCurrentUser(res.user);
      }
      return res;
    },

    async verifyEmail(email, code) {
      const res = await API.request('/auth/verify-email', {
        method: 'POST',
        body: JSON.stringify({ email, code })
      });
      if (res.success && res.token) {
        API.setToken(res.token);
        API.setCurrentUser(res.user);
      }
      return res;
    },

    async resendVerification(email) {
      return await API.request('/auth/resend-verification', {
        method: 'POST',
        body: JSON.stringify({ email })
      });
    },

    async forgotPassword(email) {
      return await API.request('/auth/forgot-password', {
        method: 'POST',
        body: JSON.stringify({ email })
      });
    },

    async resetPassword(email, code, new_password) {
      return await API.request('/auth/reset-password', {
        method: 'POST',
        body: JSON.stringify({ email, code, new_password })
      });
    },

    async logout() {
      await API.request('/auth/logout', { method: 'POST' });
      API.setToken(null);
      API.setCurrentUser(null);
      return { success: true };
    },

    async getMe() {
      return await API.request('/auth/me');
    },

    async updateProfile(payload) {
      return await API.request('/auth/profile', {
        method: 'PUT',
        body: JSON.stringify(payload)
      });
    },

    async changePassword(currentPassword, newPassword) {
      return await API.request('/auth/password', {
        method: 'PUT',
        body: JSON.stringify({ current_password: currentPassword, new_password: newPassword })
      });
    }
  },

  // --- PlantIQ AI Intelligence Endpoints ---
  ai: {
    async chat(message, lang) {
      return await API.request('/ai/chat', {
        method: 'POST',
        body: JSON.stringify({ message, lang: lang || (typeof I18N !== 'undefined' ? I18N.currentLang : 'ar') })
      });
    },
    async prescribe(cropName = 'Tomato') {
      return await API.request('/ai/prescribe', {
        method: 'POST',
        body: JSON.stringify({ crop_name: cropName })
      });
    }
  },

  // --- Dashboard Endpoints ---
  dashboard: {
    async getSummary(zoneId = 'all') {
      return await API.request(`/dashboard/summary?zone_id=${zoneId}`);
    },
    async getMoistureTrends(timeframe = '24h', zoneId = 'all') {
      return await API.request(`/dashboard/moisture-trends?timeframe=${timeframe}&zone_id=${zoneId}`);
    },
    async getCropHealth() {
      return await API.request('/dashboard/crop-health');
    },
    async getRecentAlerts() {
      return await API.request('/dashboard/recent-alerts');
    }
  },

  // --- Soil Endpoints ---
  soil: {
    async getCurrent(zone = 'all') {
      return await API.request(`/soil/current?zone=${encodeURIComponent(zone)}`);
    },
    async getNodes() {
      return await API.request('/soil/nodes');
    },
    async getTrends() {
      return await API.request('/soil/trends');
    },
    async runDeepAnalysis() {
      return await API.request('/soil/deep-analysis', { method: 'POST' });
    },
    async checkSuitability(data) {
      return await API.request('/soil/suitability', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify(data || {})
      });
    },
    async irrigate(data) {
      return await API.request('/soil/suitability', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify(data || {})
      });
    },
    async saveSchedule(data) {
      return await API.request('/soil/schedule', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify(data || {})
      });
    }
  },

  // --- Plant Health & Disease Endpoints ---
  plantHealth: {
    async analyze(formData) {
      return await API.request('/plant-health/analyze', {
        method: 'POST',
        body: formData
      });
    },
    async getHistory(search = '') {
      return await API.request(`/plant-health/history?search=${encodeURIComponent(search)}`);
    },
    async triggerFieldScan() {
      return await API.request('/plant-health/field-scan', { method: 'POST' });
    }
  },

  // --- Pest Detection Endpoints ---
  pest: {
    async getStatus() {
      return await API.request('/pest/status');
    },
    async detect(cameraId = 'Cam 01 - Zone C') {
      return await API.request('/pest/detect', {
        method: 'POST',
        body: JSON.stringify({ camera_id: cameraId })
      });
    },
    async triggerDeterrent(deviceId, pattern = 'Pattern B', duration = 10) {
      return await API.request('/pest/deterrent/trigger', {
        method: 'POST',
        body: JSON.stringify({ device_id: deviceId, pattern, duration })
      });
    },
    async stopDeterrent(deviceId) {
      return await API.request('/pest/deterrent/stop', {
        method: 'POST',
        body: JSON.stringify({ device_id: deviceId })
      });
    },
    async updateSettings(payload) {
      return await API.request('/pest/settings', {
        method: 'PUT',
        body: JSON.stringify(payload)
      });
    },
    async getHistory() {
      return await API.request('/pest/history');
    }
  },

  // --- Device Management & Pairing Endpoints ---
  devices: {
    async list() {
      return await API.request('/devices');
    },
    async pair(serialNumber, devicePassword) {
      return await API.request('/devices/pair', {
        method: 'POST',
        body: JSON.stringify({ serial_number: serialNumber, device_password: devicePassword })
      });
    },
    async changePairingPassword(deviceId, currentPassword, newPassword) {
      return await API.request(`/devices/${encodeURIComponent(deviceId)}/pairing-password`, {
        method: 'PUT',
        body: JSON.stringify({ current_password: currentPassword, new_password: newPassword })
      });
    },
    async getZones() {
      return await API.request('/devices/zones');
    },
    async getDetail(id) {
      return await API.request(`/devices/${id}`);
    },
    async create(data) {
      return await API.request('/devices', {
        method: 'POST',
        body: JSON.stringify(data)
      });
    },
    async update(id, data) {
      return await API.request(`/devices/${id}`, {
        method: 'PUT',
        body: JSON.stringify(data)
      });
    },
    async delete(id) {
      return await API.request(`/devices/${id}`, { method: 'DELETE' });
    },
    async ping(id) {
      return await API.request(`/devices/${id}/ping`, { method: 'POST' });
    }
  },

  // --- Online IoT Hardware Ingestion & Guide Endpoints ---
  iot: {
    async getCredentials() {
      return await API.request('/iot/credentials');
    },
    async sendSoilTest(payload) {
      return await API.request('/iot/soil', {
        method: 'POST',
        body: JSON.stringify(payload)
      });
    },
    async getDeviceStatus(deviceId = 'PIQ-2026-001') {
      return await API.request(`/iot/status?device_id=${encodeURIComponent(deviceId)}`);
    }
  },

  // --- Alerts Endpoints ---
  alerts: {
    async list(severity = 'ALL', status = 'ALL', search = '', page = 1) {
      return await API.request(`/alerts?severity=${severity}&status=${status}&search=${encodeURIComponent(search)}&page=${page}`);
    },
    async resolve(id) {
      return await API.request(`/alerts/${id}/resolve`, { method: 'PUT' });
    },
    async resolveAll() {
      return await API.request('/alerts/read-all', { method: 'PUT' });
    },
    async delete(id) {
      return await API.request(`/alerts/${id}`, { method: 'DELETE' });
    }
  },

  // --- Reports & History Endpoints ---
  reports: {
    async generate(period = 'week', zoneId = 'all') {
      return await API.request(`/reports/generate?period=${period}&zone_id=${zoneId}`);
    },
    async getHistory(category = 'all', timeframe = 'all', search = '', page = 1) {
      return await API.request(`/reports/history?category=${category}&timeframe=${timeframe}&search=${encodeURIComponent(search)}&page=${page}`);
    },
    async exportCsv(period = 'week', zoneId = 'all') {
      const token = API.getToken();
      const res = await fetch(`${API.baseUrl}/reports/export?period=${period}&zone_id=${zoneId}`, {
        headers: token ? { 'Authorization': `Bearer ${token}` } : {}
      });
      if (!res.ok) throw new Error('Export failed');
      const blob = await res.blob();
      const url = window.URL.createObjectURL(blob);
      const a = document.createElement('a');
      a.href = url;
      a.download = `PlantIQ_Agronomic_Telemetry_${period}.csv`;
      document.body.appendChild(a);
      a.click();
      a.remove();
      window.URL.revokeObjectURL(url);
      return { success: true };
    },
    async exportHistoryCsv(category = 'all', timeframe = 'all') {
      const token = API.getToken();
      const res = await fetch(`${API.baseUrl}/reports/history/export?category=${category}&timeframe=${timeframe}`, {
        headers: token ? { 'Authorization': `Bearer ${token}` } : {}
      });
      if (!res.ok) throw new Error('Export failed');
      const blob = await res.blob();
      const url = window.URL.createObjectURL(blob);
      const a = document.createElement('a');
      a.href = url;
      a.download = `PlantIQ_History_Logs_${category}_${timeframe}.csv`;
      document.body.appendChild(a);
      a.click();
      a.remove();
      window.URL.revokeObjectURL(url);
      return { success: true };
    }
  },

  // --- Notifications Endpoints ---
  notifications: {
    async list() {
      return await API.request('/notifications');
    },
    async markRead(id) {
      return await API.request(`/notifications/${id}/read`, { method: 'PUT' });
    },
    async markAllRead() {
      return await API.request('/notifications/read-all', { method: 'PUT' });
    }
  },

  // --- Administrator Endpoints ---
  admin: {
    async getStats() {
      return await API.request('/admin/stats');
    },
    async listUsers(role = 'ALL', status = 'ALL', search = '', page = 1) {
      return await API.request(`/admin/users?role=${role}&status=${status}&search=${encodeURIComponent(search)}&page=${page}`);
    },
    async createUser(payload) {
      return await API.request('/admin/users', {
        method: 'POST',
        body: JSON.stringify(payload)
      });
    },
    async updateUser(id, payload) {
      return await API.request(`/admin/users/${id}`, {
        method: 'PUT',
        body: JSON.stringify(payload)
      });
    },
    async deleteUser(id) {
      return await API.request(`/admin/users/${id}`, { method: 'DELETE' });
    },
    async listDevices() {
      return await API.request('/admin/devices');
    },
    async createDevice(payload) {
      return await API.request('/admin/devices', {
        method: 'POST',
        body: JSON.stringify(payload)
      });
    },
    async updateDevice(id, payload) {
      return await API.request(`/admin/devices/${id}`, {
        method: 'PUT',
        body: JSON.stringify(payload)
      });
    },
    async deleteDevice(id) {
      return await API.request(`/admin/devices/${id}`, { method: 'DELETE' });
    },
    async listSensors() {
      return await API.request('/admin/sensors');
    },
    async updateSensor(id, payload) {
      return await API.request(`/admin/sensors/${id}`, {
        method: 'PUT',
        body: JSON.stringify(payload)
      });
    },
    async createSensor(payload) {
      return await API.request('/admin/sensors', {
        method: 'POST',
        body: JSON.stringify(payload)
      });
    },
    async deleteSensor(id) {
      return await API.request(`/admin/sensors/${id}`, { method: 'DELETE' });
    },
    async listPlants() {
      return await API.request('/admin/plants');
    },
    async createCrop(payload) {
      return await API.request('/admin/plants', {
        method: 'POST',
        body: JSON.stringify(payload)
      });
    },
    async deleteCrop(id) {
      return await API.request(`/admin/plants/${id}`, { method: 'DELETE' });
    },
    async getAuditLogs(action = 'ALL', search = '', page = 1) {
      return await API.request(`/admin/logs?action=${action}&search=${encodeURIComponent(search)}&page=${page}`);
    },
    async getSettings() {
      return await API.request('/admin/settings');
    },
    async updateSettings(payload) {
      return await API.request('/admin/settings', {
        method: 'PUT',
        body: JSON.stringify(payload)
      });
    }
  }
};

window.API = API;
