const API_BASE = process.env.NEXT_PUBLIC_API_URL || 'http://localhost:8000';

async function fetchAPI(endpoint, options = {}) {
  const res = await fetch(`${API_BASE}${endpoint}`, {
    headers: { 'Content-Type': 'application/json', ...options.headers },
    ...options,
  });
  if (!res.ok) throw new Error(`API Error: ${res.status}`);
  return res.json();
}

// Properties
export const getProjects = () => fetchAPI('/api/properties');
export const getProject = (id) => fetchAPI(`/api/properties/${id}`);
export const getProjectUnits = (id) => fetchAPI(`/api/properties/${id}/units`);

// Appointments
export const getSalesAgents = () => fetchAPI('/api/appointments/agents');
export const getAvailableSlots = () => fetchAPI('/api/appointments/slots/available');
export const getAllBookings = () => fetchAPI('/api/appointments/bookings');
export const bookAppointment = (data) =>
  fetchAPI('/api/appointments/book', { method: 'POST', body: JSON.stringify(data) });

// Leads
export const createLead = (data) =>
  fetchAPI('/api/leads', { method: 'POST', body: JSON.stringify(data) });

// Dashboard
export const getDashboardStats = () => fetchAPI('/api/dashboard/stats');
export const getRecentLeads = () => fetchAPI('/api/dashboard/recent-leads');
export const getRecentBookings = () => fetchAPI('/api/dashboard/recent-bookings');

// Amenities
export const getAmenities = (category) =>
  fetchAPI(`/api/amenities${category ? `?category=${category}` : ''}`);
export const getAmenityCategories = () => fetchAPI('/api/amenities/categories');
export const getNearbyAmenities = (lat, lng, radiusKm = 3, category) => {
  const params = new URLSearchParams({ lat, lng, radius_km: radiusKm });
  if (category) params.append('category', category);
  return fetchAPI(`/api/amenities/nearby?${params}`);
};
