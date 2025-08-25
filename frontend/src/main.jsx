import React from 'react';
import { createRoot } from 'react-dom/client';
import App from './App';

import 'semantic-ui-css/semantic.min.css';

const rootEl = document.getElementById('root');
const root = createRoot(rootEl);
root.render(<App />);
