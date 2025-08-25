import React, { useEffect, useState, useRef } from 'react';
import { useParams } from 'react-router-dom';
import { getSession, registerTeam } from '../api';
import useSessionSocket from '../hooks/useSessionSocket';
import MCQQuestion from '../components/MCQQuestion';
import DrawQuestion from '../components/DrawQuestion';
import TypeQuestion from '../components/TypeQuestion';
import RandomQuestion from '../components/RandomQuestion';

export default function SessionPage() {
  const { slug } = useParams();
  const [sessionData, setSessionData] = useState(null);
  const [registered, setRegistered] = useState(false);

  // Retrieve persisted team from localStorage to auto-register
  useEffect(() => {
    const saved = JSON.parse(localStorage.getItem(`team_${slug}`) || 'null');
    if (saved) setRegistered(true);
  }, [slug]);

  useEffect(() => {
    getSession(slug).then((data) => setSessionData(data));
  }, [slug]);

  async function handleRegister(e) {
    e.preventDefault();
    const form = e.currentTarget;
    const team = (form.elements.team?.value || '').trim();
    const code = (form.elements.code?.value || '').trim();
    if (!team || !/^\d{4}$/.test(code)) return alert('Invalid');
    try {
      await registerTeam(slug, team, code);
      localStorage.setItem(`team_${slug}`, JSON.stringify({ team, code }));
      setRegistered(true);
    } catch (err) {
      alert(err.message);
    }
  }

  const { contentHtml, sidebarHtml, question, socket } = useSessionSocket(slug, registered);
  const contentRef = useRef(null);

  if (!sessionData) return <p>Loading…</p>;

  // show register form until joined
  if (!registered) {
    return (
      <div style={{ padding: '2rem' }}>
        <h2>{sessionData.session.title}</h2>
        <form onSubmit={handleRegister}>
          <div>
            <label>Team name</label>
            <input name="team" />
          </div>
          <div>
            <label>4-digit code</label>
            <input name="code" maxLength={4} />
          </div>
          <button type="submit">Join</button>
        </form>
      </div>
    );
  }

  return (
    <div style={{ display: 'flex' }}>
      <div
        style={{ width: '200px', padding: '1rem', borderRight: '1px solid #ccc' }}
        dangerouslySetInnerHTML={{ __html: sidebarHtml || '&nbsp;' }}
      />
      <div style={{ flex: 1, padding: '1rem' }}>
        {question ? (
          {
            mcq: <MCQQuestion qnum={question.question_num} data={question.question} socket={socket} />,
            draw: <DrawQuestion qnum={question.question_num} data={question.question} socket={socket} />,
            type: <TypeQuestion qnum={question.question_num} data={question.question} socket={socket} />,
            random: <RandomQuestion qnum={question.question_num} data={question.question} socket={socket} />,
          }[question.question.type] || (
            <div dangerouslySetInnerHTML={{ __html: contentHtml || '' }} />
          )
        ) : (
          <div dangerouslySetInnerHTML={{ __html: contentHtml || '' }} />
        )}
      </div>
    </div>
  );
}
