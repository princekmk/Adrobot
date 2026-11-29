
import axios from 'axios'

const api = axios.create({
  baseURL: 'http://127.0.0.1:8000',
  headers: {
    'Content-Type': 'application/json',
  },
  timeout: 30000,
})

export const campaignsApi = {
  getAll: () => api.get('/api/campaigns/'),
  getOne: (id) => api.get(`/api/campaigns/${id}`),
  create: (data) => api.post('/api/campaigns/', data),
}

export const offersApi = {
  getAll: (campaignId) =>
    api.get(`/api/campaigns/${campaignId}/offers`),

  create: (campaignId, data) =>
    api.post(`/api/campaigns/${campaignId}/offers`, data),

  update: (offerId, data) =>
    api.patch(`/api/offers/${offerId}`, data),

  delete: (offerId) =>
    api.delete(`/api/offers/${offerId}`),
}

export const referencesApi = {
  getDomains: () => api.get('/api/references/domains'),
  getGroups: () => api.get('/api/references/groups'),
  getTrafficSources: () => api.get('/api/references/traffic-sources'),
  getOffers: () => api.get('/api/references/offers'),
}

export default api
