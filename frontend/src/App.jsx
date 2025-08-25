import React from 'react';
import {
  BrowserRouter as Router,
  Routes,
  Route,
} from 'react-router-dom';

import Home from './pages/Home';
import SessionPage from './pages/SessionPage';

function App() {
  return (
    <Router>
      <Routes>
        <Route path="/" element={<Home />} />
        <Route path="/session/:slug" element={<SessionPage />} />
      </Routes>
    </Router>
  );
}

export default App;
