import React, { useEffect, useRef } from 'react';
import { Header, Segment } from 'semantic-ui-react';

export default function Landing({ slug }) {
  const origin = window.location.origin;
  const url = `${origin}/session/${slug}`;
  const canvasRef = useRef(null);

  useEffect(() => {
    // Lazy-load a light QR generator from CDN for simplicity
    const script = document.createElement('script');
    script.src = 'https://cdn.jsdelivr.net/npm/qrcode/build/qrcode.min.js';
    script.onload = () => {
      try {
        window.QRCode.toCanvas(canvasRef.current, url, { width: 180 }, (err) => {
          if (err) console.error(err);
        });
      } catch (e) {}
    };
    document.body.appendChild(script);
    return () => { if (script.parentNode) script.parentNode.removeChild(script); };
  }, [url]);

  return (
    <div>
      <Header as='h2'>On your marks…</Header>
      <p>Waiting for the administrator to start the quiz…</p>
      <Segment>
        <div style={{ display: 'flex', alignItems: 'center', gap: '1rem', flexWrap: 'wrap' }}>
          <div>
            <canvas ref={canvasRef} />
          </div>
          <div>
            <div><strong>Join URL</strong></div>
            <div><a href={url}>{url}</a></div>
          </div>
        </div>
      </Segment>
    </div>
  );
}
