import React, { useState } from 'react';
import { Button, Form, Header, Image } from 'semantic-ui-react';

export default function TypeQuestion({ qnum, data, socket, yourAnswer }) {
  const { prompt, image, answer_form } = data;
  const [value, setValue] = useState('');
  const [submittedNow, setSubmittedNow] = useState(false);
  const [submittedValue, setSubmittedValue] = useState('');

  function submit(e) {
    e.preventDefault();
    const trimmed = value.trim();
    if (!trimmed) return;
    socket.emit('answer', qnum, [trimmed]);
    setSubmittedNow(true)
  }

  const answered = !!(yourAnswer && yourAnswer.length && String(yourAnswer[0]).trim());

  return (
    <div>
      {prompt && <Header as="h3">{prompt}</Header>}
      {image && <Image centered src={`/image/${image}`} size="medium" />}

      {answered || submittedNow ? (
        <p style={{ marginTop: '1rem' }}>
          you answered: <strong>{submittedNow ? submittedValue : String(yourAnswer[0])}</strong>
        </p>
      ) : (
        <Form onSubmit={submit} style={{ marginTop: '1rem' }}>
          <Form.Input
            placeholder={answer_form || 'Your answer'}
            value={value}
            onChange={(_, d) => setValue(d.value)}
          />
          <Button primary disabled={!value.trim()} type="submit">
            Submit
          </Button>
        </Form>
      )}
    </div>
  );
}
