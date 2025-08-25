import React, { useState } from 'react';
import { Button, Form, Header, Image } from 'semantic-ui-react';

export default function TypeQuestion({ qnum, data, socket }) {
  const { prompt, image, answer_form } = data;
  const [value, setValue] = useState('');

  function submit(e) {
    e.preventDefault();
    const trimmed = value.trim();
    if (!trimmed) return;
    socket.emit('answer', qnum, [trimmed]);
  }

  return (
    <div>
      {prompt && <Header as="h3">{prompt}</Header>}
      {image && <Image centered src={`/image/${image}`} size="medium" />}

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
    </div>
  );
}
