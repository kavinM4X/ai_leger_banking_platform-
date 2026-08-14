const getBackendUrl = () => {
  if (import.meta.env.VITE_API_URL && import.meta.env.VITE_API_URL.trim() !== '') {
    return import.meta.env.VITE_API_URL;
  }
  if (typeof window !== 'undefined' && window.location && window.location.hostname) {
    const protocol = window.location.protocol;
    const hostname = window.location.hostname;
    return `${protocol}//${hostname}:5842`;
  }
  return 'http://13.48.105.149:5842';
};

export const BACKEND_URL = getBackendUrl();
export const PYTHON_RAG_URL = (import.meta.env.VITE_PYTHON_RAG_URL && import.meta.env.VITE_PYTHON_RAG_URL.trim() !== '') 
  ? import.meta.env.VITE_PYTHON_RAG_URL 
  : getBackendUrl();
