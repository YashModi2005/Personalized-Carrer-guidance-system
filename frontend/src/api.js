// Address of the backend. Empty means the same address as the website, as in production.
export const API_BASE = import.meta.env.VITE_API_URL ?? 'http://localhost:8010';

// The server's error text, or a fallback when it sent none we can show.
export const errorText = (data, fallback) =>
    typeof data?.detail === 'string' ? data.detail : fallback;

// Calls the backend and returns its answer. With a body it sends a POST. Throws an Error with a text we can show.
export const callApi = async (path, headers, body) => {
    let response;
    try {
        response = await fetch(`${API_BASE}${path}`, body === undefined
            ? { headers }
            : { method: 'POST', headers: { ...headers, 'Content-Type': 'application/json' }, body: JSON.stringify(body) });
    } catch {
        throw new Error('Cannot reach the server. Please try again in a moment.');
    }
    const data = await response.json().catch(() => null);
    if (!response.ok) {
        const error = new Error(errorText(data, 'Something went wrong. Please try again.'));
        error.status = response.status;
        throw error;
    }
    return data;
};
