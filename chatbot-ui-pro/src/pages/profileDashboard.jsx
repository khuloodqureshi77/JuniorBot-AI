import React, { useState, useEffect } from 'react';
import { motion } from 'framer-motion';

const API_BASE = 'http://127.0.0.1:8000';

const ProfileDashboard = () => {
  const [coursePerformance, setCoursePerformance] = useState({});
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState('');
  const [userInfo, setUserInfo] = useState({});
  const token = localStorage.getItem('token');

  const authHeaders = token ? { Authorization: `Bearer ${token}` } : {};

  useEffect(() => {
    if (token) {
      loadUserData();
    } else {
      setError('Please log in to view your dashboard.');
      setLoading(false);
    }
  }, [token]);

  const loadUserData = async () => {
    try {
      setLoading(true);
      
      // Load course performance
      const perfRes = await fetch(`${API_BASE}/quiz/course-performance`, {
        headers: authHeaders,
      });
      
      if (perfRes.ok) {
        const perfData = await perfRes.json();
        setCoursePerformance(perfData.course_performance || {});
        setUserInfo({
          id: perfData.user_id,
          overallLevel: perfData.overall_intelligence_level
        });
      } else {
        throw new Error('Failed to load course performance');
      }
      
    } catch (e) {
      console.error('Failed to load user data:', e);
      setError('Failed to load your dashboard data. Please try again.');
    } finally {
      setLoading(false);
    }
  };

  const getLevelColor = (level) => {
    switch (level) {
      case 'advanced':
        return 'from-green-500 to-emerald-500';
      case 'intermediate':
        return 'from-yellow-500 to-orange-500';
      case 'beginner':
        return 'from-blue-500 to-purple-500';
      default:
        return 'from-gray-500 to-gray-600';
    }
  };

  const getLevelBadgeColor = (level) => {
    switch (level) {
      case 'advanced':
        return 'bg-green-100 text-green-800 border-green-200';
      case 'intermediate':
        return 'bg-yellow-100 text-yellow-800 border-yellow-200';
      case 'beginner':
        return 'bg-blue-100 text-blue-800 border-blue-200';
      default:
        return 'bg-gray-100 text-gray-800 border-gray-200';
    }
  };

  const getProgressColor = (score) => {
    if (score >= 0.9) return 'bg-green-500';
    if (score >= 0.7) return 'bg-yellow-500';
    return 'bg-blue-500';
  };

  const getMotivationalMessage = (course, performance) => {
    if (!performance.total_attempts || performance.total_attempts === 0) {
      return `Ready to start your ${course} journey? Take your first quiz!`;
    }
    
    if (performance.intelligence_level === 'advanced') {
      return `Excellent work! You're mastering ${course}. Keep pushing your limits!`;
    } else if (performance.intelligence_level === 'intermediate') {
      return `Great progress in ${course}! You're building a strong foundation.`;
    } else {
      return `Keep practicing ${course}! Every quiz brings you closer to mastery.`;
    }
  };

  if (loading) {
    return (
      <div className="min-h-screen w-screen flex items-center justify-center bg-cover bg-center" style={{ backgroundImage: "url('/background.png')" }}>
        <motion.div
          initial={{ opacity: 0, scale: 0.95 }}
          animate={{ opacity: 1, scale: 1 }}
          transition={{ duration: 0.5 }}
          className="relative w-[900px] min-h-[600px] flex flex-col gap-6 border border-white/20 shadow-2xl bg-white/80 backdrop-blur-2xl rounded-3xl overflow-hidden p-6"
        >
          <div className="flex items-center justify-center h-full">
            <div className="text-center">
              <div className="animate-spin rounded-full h-16 w-16 border-b-2 border-blue-500 mx-auto mb-4"></div>
              <p className="text-lg text-gray-600">Loading your dashboard...</p>
            </div>
          </div>
        </motion.div>
      </div>
    );
  }

  if (error) {
    return (
      <div className="min-h-screen w-screen flex items-center justify-center bg-cover bg-center" style={{ backgroundImage: "url('/background.png')" }}>
        <motion.div
          initial={{ opacity: 0, scale: 0.95 }}
          animate={{ opacity: 1, scale: 1 }}
          transition={{ duration: 0.5 }}
          className="relative w-[900px] min-h-[600px] flex flex-col gap-6 border border-white/20 shadow-2xl bg-white/80 backdrop-blur-2xl rounded-3xl overflow-hidden p-6"
        >
          <div className="flex items-center justify-center h-full">
            <div className="text-center">
              <div className="text-red-500 text-6xl mb-4">⚠️</div>
              <p className="text-lg text-red-600 mb-4">{error}</p>
              <button
                onClick={() => window.location.href = '/profile'}
                className="px-6 py-3 bg-blue-500 text-white rounded-lg hover:bg-blue-600 transition"
              >
                Back to Profile
              </button>
            </div>
          </div>
        </motion.div>
      </div>
    );
  }

  return (
    <div className="min-h-screen w-screen flex items-center justify-center bg-cover bg-center" style={{ backgroundImage: "url('/background.png')" }}>
      <motion.div
        initial={{ opacity: 0, scale: 0.95 }}
        animate={{ opacity: 1, scale: 1 }}
        transition={{ duration: 0.5 }}
        className="relative w-[1000px] min-h-[700px] flex flex-col gap-6 border border-white/20 shadow-2xl bg-white/80 backdrop-blur-2xl rounded-3xl overflow-hidden p-6"
      >
        {/* Header */}
        <div className="flex items-center justify-between">
          <div className="flex items-center gap-2">
            <img src="/juniorbot-icon.png" alt="JuniorBot" className="w-7 h-7 object-contain" />
            <span className="text-xl font-bold bg-gradient-to-r from-pink-500 to-blue-500 text-transparent bg-clip-text">JUNIORBOT AI</span>
          </div>
          <div className="flex gap-3">
            <a href="/" className="px-4 py-2 rounded-full bg-gradient-to-r from-pink-500 to-blue-500 text-white font-semibold shadow hover:scale-105 transition">Chat</a>
            <a href="/profile" className="px-4 py-2 rounded-full bg-white text-black border border-gray-200 shadow hover:scale-105 transition">Profile</a>
            <a href="/quiz" className="px-4 py-2 rounded-full bg-gradient-to-r from-green-500 to-blue-500 text-white font-semibold shadow hover:scale-105 transition">Take Quiz</a>
          </div>
        </div>

        {/* Dashboard Title */}
        <div className="text-center">
          <h1 className="text-3xl font-bold text-gray-800 mb-2">Learning Dashboard</h1>
          <p className="text-gray-600">Track your progress across all STEM subjects</p>
        </div>

        {/* Overall Performance Summary */}
        {userInfo.overallLevel && (
          <div className="bg-gradient-to-r from-purple-500 to-pink-500 rounded-2xl p-6 text-white text-center">
            <h2 className="text-2xl font-bold mb-2">Overall Intelligence Level</h2>
            <div className="text-4xl font-bold mb-2">
              {userInfo.overallLevel.charAt(0).toUpperCase() + userInfo.overallLevel.slice(1)}
            </div>
            <p className="text-purple-100">
              Your current level across all subjects
            </p>
          </div>
        )}

        {/* Course Performance Grid */}
        <div className="grid grid-cols-2 gap-6">
          {Object.entries(coursePerformance).map(([course, performance]) => (
            <motion.div
              key={course}
              whileHover={{ scale: 1.02 }}
              className={`bg-gradient-to-r ${getLevelColor(performance.intelligence_level)} rounded-2xl p-6 text-white shadow-lg`}
            >
              <div className="flex items-center justify-between mb-4">
                <h3 className="text-2xl font-bold capitalize">{course}</h3>
                <span className={`px-3 py-1 rounded-full text-sm font-medium bg-white/20 backdrop-blur-sm`}>
                  {performance.intelligence_level.charAt(0).toUpperCase() + performance.intelligence_level.slice(1)}
                </span>
              </div>

              {/* Performance Stats */}
              <div className="space-y-4">
                {/* Average Score */}
                <div>
                  <div className="flex justify-between items-center mb-2">
                    <span className="text-white/80">Average Score</span>
                    <span className="font-bold text-xl">
                      {(performance.average_score * 100).toFixed(0)}%
                    </span>
                  </div>
                  <div className="w-full bg-white/20 rounded-full h-3">
                    <div
                      className={`h-3 rounded-full ${getProgressColor(performance.average_score)} transition-all duration-500`}
                      style={{ width: `${performance.average_score * 100}%` }}
                    ></div>
                  </div>
                </div>

                {/* Quiz Attempts */}
                <div className="flex justify-between items-center">
                  <span className="text-white/80">Total Quizzes</span>
                  <span className="font-bold text-xl">{performance.total_attempts}</span>
                </div>

                {/* Last Updated */}
                {performance.last_updated && (
                  <div className="text-xs text-white/60 text-center pt-2 border-t border-white/20">
                    Last updated: {new Date(performance.last_updated).toLocaleDateString()}
                  </div>
                )}
              </div>

              {/* Motivational Message */}
              <div className="mt-4 p-3 bg-white/10 rounded-lg">
                <p className="text-sm text-white/90 text-center">
                  {getMotivationalMessage(course, performance)}
                </p>
              </div>
            </motion.div>
          ))}
        </div>

        {/* Quick Actions */}
        <div className="bg-white/50 rounded-2xl p-6 border border-white/30">
          <h3 className="text-xl font-bold text-gray-800 mb-4 text-center">Quick Actions</h3>
          <div className="grid grid-cols-3 gap-4">
            <a
              href="/quiz"
              className="p-4 bg-gradient-to-r from-blue-500 to-purple-500 text-white rounded-xl text-center font-semibold hover:scale-105 transition transform duration-200 shadow-lg"
            >
              🧠 Take New Quiz
            </a>
            <a
              href="/profile"
              className="p-4 bg-gradient-to-r from-green-500 to-blue-500 text-white rounded-xl text-center font-semibold hover:scale-105 transition transform duration-200 shadow-lg"
            >
              👤 View Profile
            </a>
            <a
              href="/"
              className="p-4 bg-gradient-to-r from-pink-500 to-orange-500 text-white rounded-xl text-center font-semibold hover:scale-105 transition transform duration-200 shadow-lg"
            >
              💬 Start Chat
            </a>
          </div>
        </div>

        {/* Performance Insights */}
        <div className="bg-white/50 rounded-2xl p-6 border border-white/30">
          <h3 className="text-xl font-bold text-gray-800 mb-4 text-center">Performance Insights</h3>
          <div className="grid grid-cols-2 gap-6">
            <div className="text-center">
              <div className="text-3xl font-bold text-blue-600 mb-2">
                {Object.values(coursePerformance).filter(p => p.intelligence_level === 'advanced').length}
              </div>
              <p className="text-gray-600">Advanced Level Courses</p>
            </div>
            <div className="text-center">
              <div className="text-3xl font-bold text-green-600 mb-2">
                {Object.values(coursePerformance).reduce((total, p) => total + p.total_attempts, 0)}
              </div>
              <p className="text-gray-600">Total Quiz Attempts</p>
            </div>
          </div>
        </div>
      </motion.div>
    </div>
  );
};

export default ProfileDashboard;
