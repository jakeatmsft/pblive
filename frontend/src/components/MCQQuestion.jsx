import React, { useState } from 'react';
import { Button, Segment, Header, Image, Modal } from 'semantic-ui-react';

export default function MCQQuestion({ qnum, data, socket, yourAnswer }) {
  const { prompt, image, answers, maximum } = data;

  const [selected, setSelected] = useState([]);

  function toggle(answer) {
    if (maximum === 1) {
      setSelected([answer]);
    } else {
      setSelected((prev) =>
        prev.includes(answer) ? prev.filter((a) => a !== answer) : [...prev, answer]
      );
    }
  }

  const [confirmOpen, setConfirmOpen] = useState(false);
  const [submitting, setSubmitting] = useState(false);
  const [submitted, setSubmitted] = useState(!!(yourAnswer && yourAnswer.length));
  const [submittedNow, setSubmittedNow] = useState(false);
  const [submittedValue, setSubmittedValue] = useState([]);

  function openConfirm() {
    if (!selected.length) return;
    setConfirmOpen(true);
  }

  function doSubmit() {
    if (!socket) return;
    setSubmitting(true);
    try {
      const payload = maximum === 1 ? [selected[0]] : selected;
      socket.emit('answer', qnum, payload);
      setSubmitted(true);
      setSubmittedNow(true);
      setSubmittedValue(payload);
    } finally {
      setSubmitting(false);
      setConfirmOpen(false);
    }
  }

  return (
    <div>
      {prompt && <Header as="h3">{prompt}</Header>}
      {image && <Image centered src={`/image/${image}`} style={{ maxWidth: '100%' }} />}

      <Segment basic>
        {answers.map((ans) => (
          <Button
            key={ans}
            style={{ margin: '4px' }}
            primary={selected.includes(ans)}
            onClick={() => toggle(ans)}
          >
            {ans}
          </Button>
        ))}
      </Segment>

      {submitted ? (
        <Segment secondary>you answered: {Array.isArray(yourAnswer) ? (yourAnswer.join(', ' )) : String(yourAnswer)}</Segment>
      ) : (
        <Button primary disabled={!selected.length} onClick={openConfirm}>
          Submit
        </Button>
      )}

      <Modal size="small" open={confirmOpen} onClose={() => setConfirmOpen(false)}>
        <Modal.Header>Confirm your answer</Modal.Header>
        <Modal.Content>
          <p>
            You are about to submit:{' '}
            <strong>{maximum === 1 ? selected[0] : selected.join(', ')}</strong>
          </p>
        </Modal.Content>
        <Modal.Actions>
          <Button onClick={() => setConfirmOpen(false)} disabled={submitting}>Cancel</Button>
          <Button primary onClick={doSubmit} loading={submitting} disabled={submitting}>Confirm</Button>
        </Modal.Actions>
      </Modal>
    </div>
  );
}
