import React, { useEffect, useState } from 'react';
import Navbar from './components/Navbar';
import Home from './components/Home';
import Assessment from './components/Assessment';
import Dashboard from './components/Dashboard';
import AdminDashboard from './components/AdminDashboard';
import StudentDashboard from './components/StudentDashboard';
import Auth from './components/Auth';
import Account, { AccountGate } from './components/Account';
import Privacy from './components/Privacy';
import { API_BASE, callApi } from './api';
import './guidance.css';

const App = () => {
  const [view, setView] = useState('home'); // 'home', 'assessment', 'dashboard', 'admin'
  const [userData, setUserData] = useState(null);
  const [results, setResults] = useState(null);

  // The assessment questions come from the server, so the website and the matching always agree.
  const [questions, setQuestions] = useState(null);
  const [offline, setOffline] = useState(false);
  const loadQuestions = () => {
    fetch(`${API_BASE}/questions`)
      .then(r => (r.ok ? r.json() : Promise.reject(new Error('No questions'))))
      .then(data => { setQuestions(data); setOffline(false); })
      .catch(() => setOffline(true));
  };
  useEffect(loadQuestions, []);

  // Auth State
  const [token, setToken] = useState(sessionStorage.getItem('cp_token'));
  const [userRole, setUserRole] = useState(sessionStorage.getItem('cp_role'));

  const [showPrivacy, setShowPrivacy] = useState(false);

  // What the user still has to do: choose a password, read the notice or wait for a parent.
  const [account, setAccount] = useState(null);
  const [accountError, setAccountError] = useState('');
  const loadAccount = (withToken = token) => callApi('/account', { 'Authorization': `Bearer ${withToken}` }).then(
    (data) => { setAccount(data); setAccountError(''); },
    (error) => { if (error.status === 401) handleLogout(); else setAccountError(error.message); }
  );
  useEffect(() => {
    if (token) loadAccount();
    // eslint-disable-next-line react-hooks/exhaustive-deps -- at login and on each new screen
  }, [token, view]);

  const handleToken = (newToken) => {
    setToken(newToken);
    sessionStorage.setItem('cp_token', newToken);
  };

  const handleLogin = (newToken, role) => {
    setShowPrivacy(false);
    setToken(newToken);
    setUserRole(role);
    sessionStorage.setItem('cp_token', newToken);
    sessionStorage.setItem('cp_role', role);
  };

  const handleLogout = () => {
    setToken(null);
    setAccount(null);
    setUserRole(null);
    sessionStorage.removeItem('cp_token');
    sessionStorage.removeItem('cp_role');
    sessionStorage.removeItem('cp_draft');
    setUserData(null);
    setResults(null);
    setView('home');
  };

  const apiHeaders = {
    'Authorization': `Bearer ${token}`
  };

  const handleStart = () => {
    setView('assessment');
  };

  const handleComplete = (formData, apiResponse) => {
    setUserData(formData);
    setResults(apiResponse);
    setView('dashboard');
  };

  const handleReset = () => {
    setUserData(null);
    setResults(null);
    setView('home');
  };

  return (
    <div className="app-wrapper">
      <div className="bg-canvas"></div>

      {token ? (
        <>
          <Navbar
            onViewChange={setView}
            currentView={view}
            userRole={userRole}
            onLogout={handleLogout}
            ready={account?.status === 'ok'}
          />

          <main className="main-content">
            {!account ? (
              <div className="vibrance-card g-empty" role="status">
                <p>{accountError || 'Loading...'}</p>
                {accountError && <button type="button" className="btn-vibrance" onClick={() => loadAccount()}>Try again</button>}
              </div>
            ) : account.status !== 'ok' ? (
              <div className="vibrance-card">
                <AccountGate account={account} apiHeaders={apiHeaders} onToken={handleToken} onChange={() => loadAccount()} onDeleted={handleLogout} />
              </div>
            ) : view === 'account' ? (
              <div className="vibrance-card">
                <Account account={account} apiHeaders={apiHeaders} onToken={handleToken} onDeleted={handleLogout} />
              </div>
            ) : view === 'home' ? (
              <Home onStart={handleStart} />
            ) : (
              <div className={(view === 'dashboard' || view === 'admin') ? 'dashboard-wrapper' : 'vibrance-card'}>
                {!questions && view !== 'history' && (
                  <div className="g-page g-empty" role="status">
                    <p>{offline ? 'Cannot reach the server. Is the backend running?' : 'Loading...'}</p>
                    {offline && <button type="button" className="btn-vibrance" onClick={loadQuestions}>Try again</button>}
                  </div>
                )}

                {questions && view === 'assessment' && (
                  <Assessment
                    questions={questions}
                    onComplete={handleComplete}
                    onBack={handleReset}
                    apiBaseUrl={API_BASE}
                    apiHeaders={apiHeaders}
                  />
                )}

                {questions && view === 'dashboard' && (
                  <Dashboard
                    results={results}
                    userData={userData}
                    questions={questions}
                    onUpdate={(profile, data) => { setUserData(profile); setResults(data); }}
                    onRetake={handleStart}
                    apiBaseUrl={API_BASE}
                    apiHeaders={apiHeaders}
                  />
                )}

                {questions && view === 'admin' && (
                  <AdminDashboard questions={questions} apiBaseUrl={API_BASE} apiHeaders={apiHeaders} />
                )}

                {view === 'history' && (
                  <StudentDashboard
                    apiBaseUrl={API_BASE}
                    apiHeaders={apiHeaders}
                    onDetailView={handleComplete}
                    onStart={handleStart}
                  />
                )}
              </div>
            )}
          </main>
        </>
      ) : (
        showPrivacy ? (
          <main className="main-content">
            <div className="vibrance-card"><div className="g-form">
              <h1>Privacy notice</h1>
              <Privacy />
              <button type="button" className="btn-vibrance" onClick={() => setShowPrivacy(false)}>Back</button>
            </div></div>
          </main>
        ) : <Auth onLogin={handleLogin} apiBaseUrl={API_BASE} onPrivacy={() => setShowPrivacy(true)} />
      )}

      <footer className="footer" style={{
        textAlign: 'center',
        padding: '2rem',
        color: 'var(--text-dim)',
        fontSize: '0.75rem',
        letterSpacing: '0.1em',
        textTransform: 'uppercase',
        opacity: 0.5
      }}>
        © 2026 CareerPilot
      </footer>
    </div>
  );
};

export default App;
