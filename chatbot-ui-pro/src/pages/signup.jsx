import React, { useState } from 'react';
import { useNavigate } from 'react-router-dom';

const API_BASE = 'http://127.0.0.1:8000';

const Signup = () => {
  const [username, setUsername] = useState('');
  const [email, setEmail] = useState('');
  const [password, setPassword] = useState('');
  const [showPassword, setShowPassword] = useState(false);
  const [error, setError] = useState('');
  const navigate = useNavigate();

  const validateEmail = (value) => /^[^\s@]+@[^\s@]+\.[^\s@]+$/.test(value);

  const validatePassword = (value) => {
    const hasUpperCase = /[A-Z]/.test(value);
    const hasSpecialChar = /[!@#$%^&*(),.?":{}|<>]/.test(value);
    return value.length >= 8 && hasUpperCase && hasSpecialChar;
  };

  const handleSignup = async (e) => {
    e.preventDefault();
    setError('');

    if (!validateEmail(email)) {
      setError('Please enter a valid email address.');
      return;
    }
    if (!validatePassword(password)) {
      setError('Password must be at least 8 characters, contain one uppercase letter, and one special character.');
      return;
    }

    try {
      const res = await fetch(`${API_BASE}/auth/register`, {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ username, email, password }),
      });
      if (!res.ok) {
        let msg = `Signup failed (${res.status})`;
        try { const err = await res.json(); msg = err.detail || msg; } catch { /* ignore */ }
        throw new Error(msg);
      }
      // Auto-login after successful signup
      const qp = new URLSearchParams({ username, password });
      const loginRes = await fetch(`${API_BASE}/auth/login?${qp.toString()}`, { method: 'POST' });
      if (!loginRes.ok) throw new Error('Auto-login failed');
      const loginData = await loginRes.json();
      const token = loginData.access_token;
      if (token) {
        localStorage.setItem('token', token);
        localStorage.setItem('currentUser', username);
      }
      navigate('/');
    } catch (err) {
      setError(err.message || 'Unable to sign up. Username or email may already be registered.');
      console.error('Signup error:', err);
    }
  };

  return (
    <div className="flex items-center justify-center h-screen bg-gradient-to-br from-blue-200 to-pink-200">
      <div className="bg-white p-8 rounded-xl shadow-md w-full max-w-md text-center">
        <h2 className="text-2xl font-bold mb-6 text-black">Sign Up</h2>

        {error && <div className="text-red-500 font-medium mb-4">{error}</div>}

        <form className="space-y-4" onSubmit={handleSignup}>
          <input
            type="text"
            placeholder="Username"
            className="w-full p-3 border rounded-md focus:outline-none text-black"
            value={username}
            onChange={(e) => setUsername(e.target.value)}
            required
          />
          <input
            type="email"
            placeholder="Email"
            className="w-full p-3 border rounded-md focus:outline-none text-black"
            value={email}
            onChange={(e) => setEmail(e.target.value)}
            required
          />
          <input
            type={showPassword ? 'text' : 'password'}
            placeholder="Password"
            className="w-full p-3 border rounded-md focus:outline-none text-black"
            value={password}
            onChange={(e) => setPassword(e.target.value)}
            required
          />

          <div className="flex justify-start items-center gap-2 text-black text-sm">
            <input
              type="checkbox"
              id="showPass"
              checked={showPassword}
              onChange={() => setShowPassword(!showPassword)}
            />
            <label htmlFor="showPass">Show Password</label>
          </div>

          <button
            type="submit"
            className="w-full py-3 bg-gradient-to-r from-blue-500 to-pink-500 text-white font-semibold rounded-md hover:scale-105 transition"
          >
            Sign Up
          </button>
        </form>
      </div>
    </div>
  );
};

export default Signup;
