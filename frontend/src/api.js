// Address of the backend. Set VITE_API_URL in frontend/.env when it runs somewhere else.
export const API_BASE = import.meta.env.VITE_API_URL || 'http://localhost:8000';

// The server's error text, or a fallback when it sent none we can show.
export const errorText = (data, fallback) =>
    typeof data?.detail === 'string' ? data.detail : fallback;
