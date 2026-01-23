import React from 'react';
import ReactDOM from 'react-dom/client';
import { BrowserRouter, Routes, Route } from 'react-router-dom';

import App from './pages/App';
import Login from './pages/login';
import Signup from './pages/signup';
import Profile from './pages/profile'; // ✅ Import the profile page
import ProfileDashboard from './pages/profileDashboard'; // Import the new dashboard
import Quiz from './pages/quiz';
import './index.css';

ReactDOM.createRoot(document.getElementById('root')).render(
  <React.StrictMode>
    <BrowserRouter>
      <Routes>
        <Route path="/" element={<App />} />
        <Route path="/login" element={<Login />} />
        <Route path="/signup" element={<Signup />} />
        <Route path="/profile" element={<Profile />} /> {/* ✅ Add this line */}
        <Route path="/dashboard" element={<ProfileDashboard />} /> {/* New dashboard route */}
        <Route path="/quiz" element={<Quiz />} />
      </Routes>
    </BrowserRouter>
  </React.StrictMode>
);
