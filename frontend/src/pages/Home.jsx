import React, { useEffect, useState } from 'react';
import { Link } from 'react-router-dom';
import { getSessions } from '../api';

export default function Home() {
  const [sessions, setSessions] = useState([]);

  useEffect(() => {
    getSessions().then((data) => setSessions(data.sessions));
  }, []);

  return (
    <div style={{ padding: '2rem' }}>
      <h1>PBLive Sessions</h1>
      {sessions.map((s) => (
        <div key={s.name}>
          <Link to={`/session/${s.name}`}>{s.title}</Link>
        </div>
      ))}
    </div>
  );
}
