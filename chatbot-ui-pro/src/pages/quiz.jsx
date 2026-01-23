import React, { useState, useEffect } from 'react';
import { motion } from 'framer-motion';

const API_BASE = 'http://127.0.0.1:8000';

const Quiz = () => {
  const [step, setStep] = useState('subject');
  const [selectedSubject, setSelectedSubject] = useState('');
  const [selectedTopic, setSelectedTopic] = useState('');
  const [questions, setQuestions] = useState([]);
  const [quizId, setQuizId] = useState(null);
  const [selections, setSelections] = useState({});
  const [loading, setLoading] = useState(false);
  const [result, setResult] = useState(null);
  const [error, setError] = useState('');
  const [coursePerformance, setCoursePerformance] = useState({});
  const [recommendedTopics, setRecommendedTopics] = useState([]);
  const token = localStorage.getItem('token');

  const authHeaders = token ? { Authorization: `Bearer ${token}` } : {};

  // Load course performance on component mount
  useEffect(() => {
    if (token) {
      loadCoursePerformance();
    }
  }, [token]);

  // Load recommended topics when subject changes
  useEffect(() => {
    if (selectedSubject && token) {
      loadRecommendedTopics(selectedSubject);
    }
  }, [selectedSubject, token]);

  const loadCoursePerformance = async () => {
    try {
      const res = await fetch(`${API_BASE}/quiz/course-performance`, {
        headers: authHeaders,
      });
      if (res.ok) {
        const data = await res.json();
        setCoursePerformance(data.course_performance || {});
      }
    } catch (e) {
      console.error('Failed to load course performance:', e);
    }
  };

  const loadRecommendedTopics = async (subject) => {
    try {
      const res = await fetch(`${API_BASE}/quiz/recommended-topics/${subject}`, {
        headers: authHeaders,
      });
      if (res.ok) {
        const data = await res.json();
        setRecommendedTopics(data.recommended_topics || []);
      }
    } catch (e) {
      console.error('Failed to load recommended topics:', e);
      setRecommendedTopics(subjects[subject] || []);
    }
  };

  // Debug effect to monitor selections changes
  useEffect(() => {
    console.log('=== SELECTIONS STATE CHANGED ===');
    console.log('New selections state:', selections);
    console.log('Selections keys:', Object.keys(selections));
    console.log('Selections values:', Object.values(selections));
  }, [selections]);

  const subjects = {
    'science': ['Physics', 'Chemistry', 'Biology', 'Astronomy', 'Geology'],
    'technology': ['Computer Science', 'Programming', 'Web Development', 'Artificial Intelligence', 'Cybersecurity'],
    'engineering': ['Civil Engineering', 'Mechanical Engineering', 'Electrical Engineering', 'Chemical Engineering', 'Aerospace Engineering'],
    'mathematics': ['Algebra', 'Geometry', 'Calculus', 'Statistics', 'Trigonometry']
  };

  const generateQuiz = async () => {
    if (!token) { setError('Please log in to generate a quiz.'); return; }
    setLoading(true);
    setError('');
    setResult(null);
    try {
      const res = await fetch(`${API_BASE}/quiz/generate`, {
        method: 'POST',
        headers: { 'Content-Type': 'application/json', ...authHeaders },
        body: JSON.stringify({ topic: selectedTopic }),
      });
      if (!res.ok) {
        const errorText = await res.text();
        console.error('Quiz generation failed:', errorText);
        setError(`Failed to generate quiz (${res.status}): ${errorText}`);
        return;
      }
      const data = await res.json();
      
      console.log('=== QUIZ GENERATED ===');
      console.log('Quiz data:', data);
      console.log('Questions:', data.questions);
      console.log('Question IDs:', data.questions?.map(q => q.id));
      console.log('Quiz ID from backend:', data.quiz_id);
      console.log('Quiz ID type:', typeof data.quiz_id);
      
      if (!data.quiz_id) {
        console.error('ERROR: No quiz_id received from backend!');
        setError('Failed to generate quiz: No quiz ID received');
        return;
      }
      
      setQuizId(data.quiz_id);
      setQuestions(data.questions || []);
      setSelections({});
      setStep('quiz');
    } catch (e) {
      console.error(e);
      setError('Failed to generate quiz.');
    } finally {
      setLoading(false);
    }
  };

  const submitQuiz = async () => {
    if (!token) { setError('Please log in to submit.'); return; }
    if (!quizId) return;
    
    console.log('Submit button clicked!');
    console.log('Quiz ID:', quizId);
    console.log('Quiz ID type:', typeof quizId);
    console.log('Quiz ID truthy check:', !!quizId);
    console.log('Selections:', selections);
    console.log('Questions:', questions);
    
    if (!quizId) {
      console.error('ERROR: quizId is null/undefined!');
      setError('No quiz ID available. Please generate a new quiz.');
      return;
    }
    
    setLoading(true);
    setError('');
    
    // Convert selections to backend format (already in correct format now)
    const answersForBackend = {};
    
    // Ensure question IDs are integers as expected by backend
    Object.entries(selections).forEach(([questionId, answer]) => {
      answersForBackend[parseInt(questionId)] = answer;
    });
    
    console.log('Answers for backend:', answersForBackend);
    
    try {
      console.log('Making API call to:', `${API_BASE}/quiz/submit`);
      
      // Ensure quiz_id is an integer and format answers correctly
      const requestBody = {
        quiz_id: parseInt(quizId),
        answers: answersForBackend
      };
      
      console.log('Request body:', requestBody);
      
      const res = await fetch(`${API_BASE}/quiz/submit`, {
        method: 'POST',
        headers: { 'Content-Type': 'application/json', ...authHeaders },
        body: JSON.stringify(requestBody),
      });
      
      console.log('Response status:', res.status);
      console.log('Response headers:', res.headers);
      
      if (!res.ok) {
        const errorText = await res.text();
        console.error('Response error text:', errorText);
        console.error('Response status:', res.status);
        console.error('Response headers:', res.headers);
        setError(`Failed to submit quiz (${res.status}): ${errorText}`);
        return;
      }
      
      const data = await res.json();
      console.log('Response data:', data);
      setResult(data);
      
      // Refresh course performance after quiz submission
      await loadCoursePerformance();
    } catch (e) {
      console.error('Submit error:', e);
      setError(`Failed to submit quiz: ${e.message}`);
    } finally {
      setLoading(false);
    }
  };

  const handleOptionClick = (questionId, answer) => {
    console.log(`=== OPTION CLICK DEBUG ===`);
    console.log(`Question ID: ${questionId}, Answer: ${answer}`);
    console.log(`Current selections BEFORE:`, selections);
    
    setSelections(prevSelections => {
      // Create a completely new object to ensure React detects the change
      const newSelections = {};
      
      // Copy all existing selections
      Object.keys(prevSelections).forEach(key => {
        newSelections[key] = prevSelections[key];
      });
      
      // Set the new selection for this specific question
      newSelections[questionId] = answer;
      
      console.log(`New selections AFTER:`, newSelections);
      console.log(`Question ${questionId} should now have answer: ${newSelections[questionId]}`);
      
      return newSelections;
    });
  };

  const resetQuiz = () => {
    setStep('subject');
    setSelectedSubject('');
    setSelectedTopic('');
    setQuestions([]);
    setQuizId(null);
    setSelections({});
    setResult(null);
    setError('');
  };

  const renderSubjectSelection = () => (
    <div className="bg-white/70 rounded-2xl p-6 border border-white/30">
      <h2 className="text-2xl font-bold text-center mb-6 text-gray-800">Choose a STEM Subject</h2>
      
      <div className="grid grid-cols-2 gap-4">
        {Object.keys(subjects).map((subject) => (
          <button
            key={subject}
            onClick={() => {
              setSelectedSubject(subject);
              setSelectedTopic(''); // Clear topic when switching subjects
              setStep('topic');
            }}
            className="p-6 rounded-xl bg-gradient-to-r from-blue-500 to-purple-500 text-white font-semibold text-lg shadow-lg hover:scale-105 transition transform duration-200 relative"
          >
            <div className="text-center">
              <div className="text-xl font-bold mb-2">{subject.charAt(0).toUpperCase() + subject.slice(1)}</div>
            </div>
          </button>
        ))}
      </div>
    </div>
  );

  const renderTopicSelection = () => (
    <div className="bg-white/70 rounded-2xl p-6 border border-white/30">
      <div className="flex items-center justify-between mb-6">
        <h2 className="text-2xl font-bold text-gray-800">Choose a Topic in {selectedSubject.charAt(0).toUpperCase() + selectedSubject.slice(1)}</h2>
        <button
          onClick={() => setStep('subject')}
          className="px-4 py-2 rounded-lg bg-gray-500 text-white hover:bg-gray-600 transition"
        >
          Back
        </button>
      </div>
      
      {/* Manual Topic Input */}
      <div className="mb-6 p-4 bg-blue-50 rounded-lg border border-blue-200">
        <h3 className="font-semibold text-blue-800 mb-2">Or enter a custom topic:</h3>
        <div className="flex gap-2">
          <input
            type="text"
            placeholder={`e.g., Newton's First Law, Quantum Physics, etc.`}
            value={selectedTopic}
            onChange={(e) => setSelectedTopic(e.target.value)}
            className="flex-1 px-3 py-2 border border-blue-300 rounded-lg focus:outline-none focus:ring-2 focus:ring-blue-500"
          />
          <button
            onClick={generateQuiz}
            disabled={loading || !selectedTopic.trim()}
            className="px-4 py-2 bg-blue-500 text-white rounded-lg hover:bg-blue-600 transition disabled:opacity-60"
          >
            Generate Quiz
          </button>
        </div>
      </div>

      {/* Predefined Topics */}
      <div className="mb-4">
        <h3 className="font-semibold text-gray-700 mb-3">Choose from recommended topics:</h3>
        
        {/* Performance-based recommendations */}
        {recommendedTopics.length > 0 && (
          <div className="mb-4 p-3 bg-green-50 rounded-lg border border-green-200">
            <h4 className="font-medium text-green-800 mb-2">🎯 Recommended for your level:</h4>
            <div className="grid grid-cols-1 gap-2">
              {recommendedTopics.map((topic) => (
                <button
                  key={topic}
                  onClick={() => setSelectedTopic(topic)}
                  className={`p-3 rounded-lg text-left transition ${
                    selectedTopic === topic
                      ? 'bg-green-500 text-white'
                      : 'bg-green-100 text-green-800 hover:bg-green-200'
                  }`}
                >
                  {topic}
                </button>
              ))}
            </div>
          </div>
        )}
        
        {/* All available topics */}
        <div className="p-3 bg-gray-50 rounded-lg border border-gray-200">
          <h4 className="font-medium text-gray-700 mb-2">📚 All available topics:</h4>
          <div className="grid grid-cols-1 gap-2">
            {subjects[selectedSubject].map((topic) => (
              <button
                key={topic}
                onClick={() => setSelectedTopic(topic)}
                className={`p-3 rounded-lg text-left transition ${
                  selectedTopic === topic
                    ? 'bg-blue-500 text-white'
                    : recommendedTopics.includes(topic)
                    ? 'bg-blue-100 text-blue-800 hover:bg-blue-200 border-l-4 border-blue-400'
                    : 'bg-gray-100 text-gray-800 hover:bg-gray-200'
                }`}
              >
                {topic}
                {recommendedTopics.includes(topic) && (
                  <span className="ml-2 text-xs bg-blue-200 text-blue-800 px-2 py-1 rounded">Recommended</span>
                )}
              </button>
            ))}
          </div>
        </div>
      </div>
      
      {selectedTopic && (
        <div className="mt-6 text-center">
          <button
            onClick={generateQuiz}
            disabled={loading}
            className="px-6 py-3 rounded-xl bg-gradient-to-r from-green-500 to-blue-500 text-white font-semibold shadow-lg hover:scale-105 transition disabled:opacity-60"
          >
            {loading ? 'Generating Quiz...' : `Generate Quiz`}
          </button>
        </div>
      )}
      {error && <div className="mt-3 text-sm text-red-600 text-center">{error}</div>}
    </div>
  );

  const renderQuiz = () => (
    <div className="bg-white/70 rounded-2xl p-6 border border-white/30 space-y-6">
      <div className="flex items-center justify-between">
        <h2 className="text-2xl font-bold text-gray-800">{selectedTopic} Quiz</h2>
        <button
          onClick={resetQuiz}
          className="px-4 py-2 rounded-lg bg-gray-500 text-white hover:bg-gray-600 transition"
        >
          New Quiz
        </button>
      </div>
      
      {questions.map((q, index) => {
        // Use array index + 1 as fallback if q.id is undefined
        const questionId = q.id || (index + 1);
        const selectedAnswer = selections[questionId];
        
        console.log(`=== RENDER DEBUG for Question ${questionId} ===`);
        console.log(`Question object:`, q);
        console.log(`Question ID: ${questionId}, Selected Answer: ${selectedAnswer}`);
        console.log(`All selections:`, selections);
        console.log(`selections[${questionId}]:`, selections[questionId]);
        
        // Add a visual indicator of the question ID being used
        const idSource = q.id ? 'from backend' : 'fallback (index+1)';
        
        return (
          <div key={`question-${questionId}`} className="text-black border border-gray-200 rounded-lg p-4">
            <div className="font-semibold text-lg mb-4">
              Q{questionId}. {q.question}
              <span className="text-sm text-gray-500 ml-2">
                (Selected: {selectedAnswer || 'None'}) - ID: {idSource}
              </span>
            </div>
            <div className="space-y-3">
              {q.options.map((opt, idx) => {
                const optionLetter = opt.charAt(0);
                const isSelected = selectedAnswer === optionLetter;
                
                console.log(`Option ${optionLetter} for Question ${questionId}: isSelected = ${isSelected}, selectedAnswer = ${selectedAnswer}`);
                
                return (
                  <div 
                    key={`option-${questionId}-${idx}`} 
                    onClick={() => handleOptionClick(questionId, optionLetter)}
                    className={`p-3 rounded-lg border cursor-pointer transition-all ${
                      isSelected 
                        ? 'bg-blue-500 text-white border-blue-500' 
                        : 'bg-white text-gray-800 border-gray-300 hover:bg-gray-50'
                    }`}
                  >
                    <div className="flex items-center">
                      <div className={`w-4 h-4 rounded-full border-2 mr-3 ${
                        isSelected 
                          ? 'bg-white border-white' 
                          : 'border-gray-400'
                      }`}>
                        {isSelected && (
                          <div className="w-2 h-2 bg-blue-500 rounded-full m-0.5"></div>
                        )}
                      </div>
                      {opt}
                    </div>
                  </div>
                );
              })}
            </div>
          </div>
        );
      })}
      
      <div className="flex justify-between items-center pt-4 border-t border-gray-200">
        <div className="text-sm text-gray-600">
          {Object.keys(selections).length} of {questions.length} questions answered
        </div>
        <div className="text-xs text-gray-500">
          Button disabled: {loading || Object.keys(selections).length < questions.length ? 'Yes' : 'No'}
          <br />
          Loading: {loading ? 'Yes' : 'No'}
          <br />
          Selections: {Object.keys(selections).length}, Questions: {questions.length}
          <br />
          <div className="mt-2 p-2 bg-gray-100 rounded text-xs">
            <strong>Debug - Current Selections:</strong>
            <pre className="text-xs mt-1">{JSON.stringify(selections, null, 2)}</pre>
          </div>
          <div className="mt-2 p-2 bg-blue-100 rounded text-xs">
            <strong>Test - Click to test selection:</strong>
            <button 
              onClick={() => {
                console.log('Testing selection system...');
                handleOptionClick(1, 'A');
                handleOptionClick(2, 'B');
                handleOptionClick(3, 'C');
              }}
              className="ml-2 px-2 py-1 bg-blue-500 text-white rounded text-xs"
            >
              Test Selections
            </button>
          </div>
        </div>
        <button
          onClick={() => {
            console.log('Button clicked!');
            submitQuiz();
          }}
          disabled={loading || Object.keys(selections).length < questions.length}
          className="px-6 py-3 rounded-xl bg-gradient-to-r from-pink-500 to-blue-500 text-white font-semibold shadow-lg hover:scale-105 transition disabled:opacity-60"
        >
          {loading ? 'Submitting...' : 'Submit Quiz'}
        </button>
      </div>
    </div>
  );

  return (
    <div className="min-h-screen w-screen flex items-center justify-center bg-cover bg-center" style={{ backgroundImage: "url('/background.png')" }}>
      <motion.div
        initial={{ opacity: 0, scale: 0.95 }}
        animate={{ opacity: 1, scale: 1 }}
        transition={{ duration: 0.5 }}
        className="relative w-[900px] min-h-[600px] flex flex-col gap-6 border border-white/20 shadow-2xl bg-white/80 backdrop-blur-2xl rounded-3xl overflow-hidden p-6"
      >
        <div className="flex items-center justify-between">
          <div className="flex items-center gap-2">
            <img src="/juniorbot-icon.png" alt="JuniorBot" className="w-7 h-7 object-contain" />
            <span className="text-xl font-bold bg-gradient-to-r from-pink-500 to-blue-500 text-transparent bg-clip-text">JUNIORBOT AI</span>
          </div>
          <div className="flex gap-3">
            <a href="/" className="px-4 py-2 rounded-full bg-gradient-to-r from-pink-500 to-blue-500 text-white font-semibold shadow hover:scale-105 transition">Chat</a>
            <a href="/profile" className="px-4 py-2 rounded-full bg-white text-black border border-gray-200 shadow hover:scale-105 transition">Profile</a>
            <a href="/dashboard" className="px-4 py-2 rounded-full bg-gradient-to-r from-green-500 to-blue-500 text-white font-semibold shadow hover:scale-105 transition">Dashboard</a>
          </div>
        </div>

        {step === 'subject' && renderSubjectSelection()}
        {step === 'topic' && renderTopicSelection()}
        {step === 'quiz' && renderQuiz()}

        {result && (
          <div className="bg-white/70 rounded-2xl p-6 border border-white/30 text-black">
            <h3 className="text-xl font-bold mb-4 text-center">Quiz Results</h3>
            
            {/* Course Performance Update */}
            {selectedSubject && coursePerformance[selectedSubject] && (
              <div className="mb-4 p-3 bg-blue-50 rounded-lg border border-blue-200">
                <h4 className="font-medium text-blue-800 mb-2">📊 Course Performance Update:</h4>
                <div className="grid grid-cols-2 gap-4 text-sm">
                  <div>
                    <span className="font-medium">Course:</span> {selectedSubject.charAt(0).toUpperCase() + selectedSubject.slice(1)}
                  </div>
                  <div>
                    <span className="font-medium">Current Level:</span> 
                    <span className={`ml-2 px-2 py-1 rounded text-xs font-medium ${
                      coursePerformance[selectedSubject].intelligence_level === 'advanced' ? 'bg-green-100 text-green-800' :
                      coursePerformance[selectedSubject].intelligence_level === 'intermediate' ? 'bg-yellow-100 text-yellow-800' :
                      'bg-red-100 text-red-800'
                    }`}>
                      {coursePerformance[selectedSubject].intelligence_level.charAt(0).toUpperCase() + coursePerformance[selectedSubject].intelligence_level.slice(1)}
                    </span>
                  </div>
                  <div>
                    <span className="font-medium">Average Score:</span> {(coursePerformance[selectedSubject].average_score * 100).toFixed(0)}%
                  </div>
                  <div>
                    <span className="font-medium">Total Quizzes:</span> {coursePerformance[selectedSubject].total_attempts}
                  </div>
                </div>
              </div>
            )}
            
            <div className="grid grid-cols-2 gap-4 text-center">
              <div className="bg-blue-50 p-4 rounded-lg">
                <div className="text-2xl font-bold text-blue-600">{(result.score * 100).toFixed(0)}%</div>
                <div className="text-sm text-gray-600">Score</div>
              </div>
              <div className="bg-green-50 p-4 rounded-lg">
                <div className="text-2xl font-bold text-green-600">{result.correct_answers}/{result.total_questions}</div>
                <div className="text-sm text-gray-600">Correct Answers</div>
              </div>
            </div>
            <div className="mt-4 text-center">
              <div className="text-lg font-semibold">Level: {result.intelligence_level}</div>
              {result.new_intelligence_level && result.new_intelligence_level !== result.intelligence_level && (
                <div className="text-green-600 font-semibold">New Level: {result.new_intelligence_level}</div>
              )}
            </div>
            <div className="mt-6 text-center">
              <button
                onClick={resetQuiz}
                className="px-6 py-3 rounded-xl bg-gradient-to-r from-blue-500 to-purple-500 text-white font-semibold shadow-lg hover:scale-105 transition"
              >
                Take Another Quiz
              </button>
            </div>
          </div>
        )}
      </motion.div>
    </div>
  );
};

export default Quiz;