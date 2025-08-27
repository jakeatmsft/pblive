import { useEffect, useRef, useState } from 'react';

// Hook that opens websocket to session and provides helper for emit
export default function useSessionSocket(slug, enabled) {
  const socketRef = useRef(null);
  const [contentHtml, setContentHtml] = useState('');
  const [sidebarHtml, setSidebarHtml] = useState('');
  const [question, setQuestion] = useState(null);

  useEffect(() => {
    if (!enabled) return;

    const wsScheme = window.location.protocol === 'https:' ? 'wss' : 'ws';
    let host = window.location.host;
    if (host.endsWith(':5173')) {
      host = host.replace(':5173', ':8000');
    }
    const url = `${wsScheme}://${host}/ws/session/${slug}/`;
    const s = new WebSocket(url);

    // Socket.IO like emit helper
    s.emit = function (eventName, ...args) {
      s.send(JSON.stringify({ action: eventName, args }));
    };

    s.onopen = () => {
      s.send(JSON.stringify({ action: 'join' }));
      try {
        const saved = JSON.parse(localStorage.getItem(`team_${slug}`) || 'null');
        if (saved && saved.team && saved.code) {
          s.send(JSON.stringify({ action: 'register_meta', team_name: saved.team, code: saved.code }));
        }
      } catch {}
    };

    s.onmessage = (event) => {
      try {
        const payload = JSON.parse(event.data);
        if (payload.update_html !== undefined) setContentHtml(payload.update_html);
        if (payload.update_left !== undefined) setSidebarHtml(payload.update_left);
        if (payload.question !== undefined) setQuestion(payload.question);
      } catch (e) {
        console.error('Bad WS message', e);
      }
    };

    socketRef.current = s;

    return () => {
      s.close();
    };
  }, [slug, enabled]);

  return {
    socket: socketRef.current,
    contentHtml,
    sidebarHtml,
    question,
  };
}
