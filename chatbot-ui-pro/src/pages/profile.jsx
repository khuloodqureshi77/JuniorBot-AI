import React, { useEffect, useState } from 'react';
import { useNavigate } from 'react-router-dom';

const Profile = () => {
  const navigate = useNavigate();
  const [currentUser, setCurrentUser] = useState(null);
  const [oldPassword, setOldPassword] = useState('');
  const [newPassword, setNewPassword] = useState('');
  const [message, setMessage] = useState('');
  const [error, setError] = useState('');

  useEffect(() => {
    const name = localStorage.getItem('currentUser');
    const users = JSON.parse(localStorage.getItem('users')) || [];
    const user = users.find((u) => u.name === name);
    if (!user) {
      navigate('/');
    } else {
      setCurrentUser(user);
    }
  }, [navigate]);

  const validatePassword = (password) => {
    const hasUpperCase = /[A-Z]/.test(password);
    const hasSpecialChar = /[!@#$%^&*(),.?":{}|<>]/.test(password);
    return password.length >= 8 && hasUpperCase && hasSpecialChar;
  };

  const handlePasswordChange = () => {
    setMessage('');
    setError('');

    if (!oldPassword || oldPassword !== currentUser.password) {
      setError('❌ Incorrect current password.');
      return;
    }

    if (!validatePassword(newPassword)) {
      setError(
        '❌ New password must be at least 8 characters and include an uppercase letter & special character.'
      );
      return;
    }

    const updatedUsers = (JSON.parse(localStorage.getItem('users')) || []).map((u) =>
      u.name === currentUser.name ? { ...u, password: newPassword } : u
    );

    localStorage.setItem('users', JSON.stringify(updatedUsers));
    setMessage('✅ Password updated successfully.');
    setNewPassword('');
    setOldPassword('');
  };

  const handleLogout = () => {
    localStorage.removeItem('currentUser');
    localStorage.removeItem('token'); // Remove the JWT token
    navigate('/');
    window.location.reload();
  };

  if (!currentUser) return null;

  const userInitial = currentUser.name?.[0]?.toUpperCase() || '?';

  return (
    <div className="flex items-center justify-center h-screen bg-gradient-to-br from-purple-200 via-pink-100 to-blue-200">
      <div className="bg-white/40 backdrop-blur-xl p-10 rounded-3xl shadow-2xl w-full max-w-lg text-center border border-white/30">
        <div className="mb-6">
          <div className="w-16 h-16 mx-auto rounded-full bg-gradient-to-r from-pink-500 to-blue-500 text-white flex items-center justify-center text-2xl font-bold shadow-lg">
            {userInitial}
          </div>
          <h2 className="text-3xl font-extrabold mt-4 bg-gradient-to-r from-pink-500 to-blue-500 text-transparent bg-clip-text">Your Profile</h2>
        </div>

        <div className="text-black space-y-2 mb-6">
          <p><span className="font-semibold">Name:</span> {currentUser.name}</p>
          <p><span className="font-semibold">Email:</span> {currentUser.email}</p>
        </div>

        <div className="bg-white/60 p-4 rounded-xl shadow-inner space-y-3">
          <input
            type="password"
            placeholder="Current Password"
            value={oldPassword}
            onChange={(e) => setOldPassword(e.target.value)}
            className="w-full p-3 border border-gray-300 rounded-lg focus:outline-none text-black"
          />
          <input
            type="password"
            placeholder="New Password"
            value={newPassword}
            onChange={(e) => setNewPassword(e.target.value)}
            className="w-full p-3 border border-gray-300 rounded-lg focus:outline-none text-black"
          />
          <button
            onClick={handlePasswordChange}
            className="w-full py-2 bg-gradient-to-r from-pink-500 to-blue-500 text-white font-semibold rounded-lg hover:scale-105 transition"
          >
            Change Password
          </button>
          {error && <div className="text-sm text-red-600">{error}</div>}
          {message && <div className="text-sm text-green-600">{message}</div>}
        </div>

        {/* Dashboard Button */}
        <div className="mt-4">
          <a
            href="/dashboard"
            className="w-full py-3 bg-gradient-to-r from-green-500 to-blue-500 text-white font-semibold rounded-lg hover:scale-105 transition block text-center"
          >
            📊 View Learning Dashboard
          </a>
        </div>

        <button
          onClick={handleLogout}
          className="mt-6 w-full py-2 bg-red-500 text-white font-semibold rounded-lg hover:scale-105 transition"
        >
          Logout
        </button>
      </div>
    </div>
  );
};

export default Profile;
