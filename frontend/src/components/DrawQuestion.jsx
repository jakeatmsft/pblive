import React, { useEffect, useRef, useState } from 'react';
import { Button, Header } from 'semantic-ui-react';

export default function DrawQuestion({ qnum, data, socket, yourAnswer }) {
  const { prompt, image } = data;
  const canvasRef = useRef(null);
  const [drawing, setDrawing] = useState(false);

  function ctx() {
    return canvasRef.current?.getContext('2d') || null;
  }

  function pointerPos(e) {
    const rect = canvasRef.current.getBoundingClientRect();
    const client = e.touches ? e.touches[0] : e;
    return { x: client.clientX - rect.left, y: client.clientY - rect.top };
  }

  function start(e) {
    if (e && e.preventDefault) e.preventDefault();
    setDrawing(true);
    const c = ctx();
    if (!c) return;
    const { x, y } = pointerPos(e);
    c.beginPath();
    c.moveTo(x, y);
  }

  function draw(e) {
    if (e && e.preventDefault) e.preventDefault();
    if (!drawing) return;
    const c = ctx();
    if (!c) return;
    const { x, y } = pointerPos(e);
    c.lineWidth = 2;
    c.lineCap = 'round';
    c.strokeStyle = '#000';
    c.lineTo(x, y);
    c.stroke();
  }

  function end() {
    setDrawing(false);
  }

  const answered = !!(yourAnswer && yourAnswer.length);
  const [submittedNow, setSubmittedNow] = useState(false);
  const [submittedValue, setSubmittedValue] = useState(['']);

  function submit() {
    const dataUrl = canvasRef.current.toDataURL('image/png');
    socket.emit('answer', qnum, [dataUrl]);
    setSubmittedNow(true);
    setSubmittedValue([dataUrl]);
  }

  // Load base image and draw onto canvas, scaling to fit
  useEffect(() => {
    if (!image || !canvasRef.current) return;
    const img = new window.Image();
    img.onload = () => {
      const maxWidth = Math.min(800, document.getElementById('root')?.clientWidth || img.width);
      const maxHeight = Math.min(Math.floor(window.innerHeight * 0.8), img.height);
      const scale = Math.min(maxWidth / img.width, maxHeight / img.height);
      const cw = Math.max(1, Math.floor(img.width * (isFinite(scale) && scale > 0 ? scale : 1)));
      const ch = Math.max(1, Math.floor(img.height * (isFinite(scale) && scale > 0 ? scale : 1)));
      const canvas = canvasRef.current;
      canvas.width = cw;
      canvas.height = ch;
      const c = canvas.getContext('2d');
      c.clearRect(0, 0, cw, ch);
      c.drawImage(img, 0, 0, cw, ch);
    };
    img.src = `/image/${image}`;
  }, [image]);

  return (
    <div>
      {prompt && <Header as="h3">{prompt}</Header>}
      <canvas
        ref={canvasRef}
        style={{ border: '1px solid #ccc', display: 'block', marginTop: '1rem' }}
        onMouseDown={start}
        onMouseMove={draw}
        onMouseUp={end}
        onMouseLeave={end}
        onTouchStart={start}
        onTouchMove={draw}
        onTouchEnd={end}
      />

      {answered || submittedNow ? (
        <p style={{ marginTop: '1rem', wordBreak: 'break-all' }}>
          you answered: {String((submittedNow ? submittedValue : yourAnswer)[0])}
        </p>
      ) : (
        <Button primary style={{ marginTop: '1rem' }} onClick={submit}>
          Submit drawing
        </Button>
      )}
    </div>
  );
}
