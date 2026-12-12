const defaultApi = window.location.protocol === 'https:' ? window.location.origin : 'http://localhost:8000';
const API_BASE = (import.meta.env.VITE_API_URL || defaultApi).replace(/\/$/, '');
export async function submitEnergy(houses) {
  const response = await fetch(`${API_BASE}/api/submissions`, { method: 'POST', headers: {'Content-Type':'application/json'}, body: JSON.stringify({houses}) });
  const data = await response.json().catch(() => ({detail:'Unreadable server response'}));
  if (!response.ok) throw new Error(typeof data.detail === 'string' ? data.detail : 'Check all four houses have valid non-negative numbers.');
  return data;
}
export async function getVerificationKey() {
  const response = await fetch(`${API_BASE}/api/public-key`);
  if (!response.ok) throw new Error('Could not fetch response verification key.');
  return (await response.json()).public_key_pem;
}
