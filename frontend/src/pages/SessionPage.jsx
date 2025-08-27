import React, { useEffect, useState, useRef } from 'react';
import { useParams } from 'react-router-dom';
import { Form, Input, Button, Message, Segment, Header, Icon } from 'semantic-ui-react';
import { getSession, registerTeam } from '../api';
import useSessionSocket from '../hooks/useSessionSocket';
import MCQQuestion from '../components/MCQQuestion';
import DrawQuestion from '../components/DrawQuestion';
import TypeQuestion from '../components/TypeQuestion';
import RandomQuestion from '../components/RandomQuestion';
import Landing from '../components/Landing';

export default function SessionPage() {
  const { slug } = useParams();
  const [sessionData, setSessionData] = useState(null);
  const [registered, setRegistered] = useState(false);
  const [team, setTeam] = useState('');
  const [code, setCode] = useState('');
  const [submitting, setSubmitting] = useState(false);
  const [error, setError] = useState('');

  // Retrieve persisted team from localStorage to auto-register
  useEffect(() => {
    try {
      const saved = JSON.parse(localStorage.getItem(`team_${slug}`) || 'null');
      if (saved && saved.team && /^[A-Za-z0-9]{5}$/.test(saved.code || '')) {
        setRegistered(true);
      }
    } catch {}
  }, [slug]);

  useEffect(() => {
    getSession(slug).then((data) => setSessionData(data));
  }, [slug]);

  async function handleRegister(e) {
    e.preventDefault();
    setError('');
    const teamTrim = team.trim();
    const codeTrim = code.trim();
    if (!teamTrim) {
      setError('Please enter a team name.');
      return;
    }
    if (!/^[A-Za-z0-9]{5}$/.test(codeTrim)) {
      setError('Code must be exactly 5 alphanumeric characters (A–Z, a–z, 0–9).');
      return;
    }
    try {
      setSubmitting(true);
      await registerTeam(slug, teamTrim, codeTrim);
      localStorage.setItem(`team_${slug}`, JSON.stringify({ team: teamTrim, code: codeTrim }));
      setRegistered(true);
    } catch (err) {
      setError('Registration failed. Please check your details and try again.');
    } finally {
      setSubmitting(false);
    }
  }

  function handleChangeTeam() {
    try { localStorage.removeItem(`team_${slug}`); } catch {}
    setRegistered(false);
  }

  const { contentHtml, sidebarHtml, question, socket } = useSessionSocket(slug, registered);
  const contentRef = useRef(null);

  if (!sessionData) return <p>Loading…</p>;

  // show register form until joined
  if (!registered) {
    return (
      <div style={{ padding: '2rem', maxWidth: 520, margin: '0 auto' }}>
        <Header as='h2'>
          <Icon name='group' />
          <Header.Content>
            Join session: {sessionData.session.title}
            <Header.Subheader>Enter your team name and 5-character join code</Header.Subheader>
          </Header.Content>
        </Header>
        <Segment>
          <Form onSubmit={handleRegister} error={!!error} loading={submitting}>
            <Form.Field required>
              <label>Team name</label>
              <Input
                name='team'
                placeholder='e.g. Quiz Wizards'
                value={team}
                onChange={(e) => setTeam(e.target.value)}
                icon='users'
                iconPosition='left'
              />
            </Form.Field>
            <Form.Field required>
              <label>5-character code (A–Z, a–z, 0–9)</label>
              <Input
                name='code'
                placeholder='e.g. A1B2C'
                maxLength={5}
                value={code}
                onChange={(e) => setCode(e.target.value)}
                icon='key'
                iconPosition='left'
              />
            </Form.Field>
            {error && (
              <Message error content={error} />
            )}
            <Button primary type='submit' disabled={submitting}>Join</Button>
          </Form>
        </Segment>
      </div>
    );
  }

  // read saved team for display
  let savedTeam = null;
  try { savedTeam = JSON.parse(localStorage.getItem(`team_${slug}`) || 'null'); } catch {}
  const teamName = savedTeam?.team || '';

  return (
    <div style={{ display: 'flex' }}>
      <div
        style={{ width: '200px', padding: '1rem', borderRight: '1px solid #ccc' }}
        dangerouslySetInnerHTML={{ __html: sidebarHtml || '&nbsp;' }}
      />
      <div style={{ flex: 1, padding: '1rem' }}>
        {teamName && (
          <div style={{ marginBottom: '1rem', display: 'flex', alignItems: 'center', gap: '0.5rem' }}>
            <strong>Joined as:</strong> <span>{teamName}</span>
            <Button size='tiny' basic onClick={() => { try { localStorage.removeItem(`team_${slug}`); } catch {}; setRegistered(false); }}>Change team</Button>
          </div>
        )}
        {question ? (
          {
            mcq: <MCQQuestion qnum={question.question_num} data={question.question} socket={socket} yourAnswer={question.your_answer} />,
            draw: <DrawQuestion qnum={question.question_num} data={question.question} socket={socket} yourAnswer={question.your_answer} />,
            type: <TypeQuestion qnum={question.question_num} data={question.question} socket={socket} yourAnswer={question.your_answer} />,
            random: <RandomQuestion qnum={question.question_num} data={question.question} socket={socket} />,
            landing: <Landing slug={slug} />,
          }[question.question.type] || (
            <Landing slug={slug} />
          )
        ) : (
          <div dangerouslySetInnerHTML={{ __html: contentHtml || '' }} />
        )}
      </div>
    </div>
  );
}
