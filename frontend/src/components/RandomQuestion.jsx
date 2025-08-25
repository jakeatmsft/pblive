import React from 'react';
import { Button, Header, Image, Message } from 'semantic-ui-react';

export default function RandomQuestion({ qnum, data, socket }) {
  const { prompt, image } = data;

  const pass = () => socket.emit('pass_question');

  return (
    <div>
      {prompt && <Header as="h3">{prompt}</Header>}
      {image && <Image centered src={`/image/${image}`} size="medium" />}

      <Message info content="Waiting for host to reveal answerer…" />
      <Button onClick={pass}>Pass</Button>
    </div>
  );
}
