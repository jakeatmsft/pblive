// Simple helpers around fetch JSON

export async function getSessions() {
  const res = await fetch('/api/sessions/');
  if (!res.ok) throw new Error('Failed sessions');
  return res.json();
}

export async function getSession(slug) {
  const res = await fetch(`/api/sessions/${slug}/`);
  if (!res.ok) throw new Error('Session not found');
  return res.json();
}

export async function registerTeam(slug, teamName, code) {
  const res = await fetch(`/api/sessions/${slug}/register/`, {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify({ team_name: teamName, code }),
  });
  if (!res.ok) throw new Error('Registration failed');
  return res.json();
}
