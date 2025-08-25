import React, { useState } from 'react';
import { Button, Segment, Header, Image } from 'semantic-ui-react';

export default function MCQQuestion({ qnum, data, socket }) {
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

  function submit() {
    if (!selected.length) return;
    socket.emit('answer', qnum, maximum === 1 ? [selected[0]] : selected);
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

      <Button primary disabled={!selected.length} onClick={submit}>
        Submit
      </Button>
    </div>
  );
}
