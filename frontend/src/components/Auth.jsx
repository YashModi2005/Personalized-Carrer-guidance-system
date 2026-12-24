import React, { useState } from 'react';
import { Shield, User, Lock, ArrowRight, Sparkles, Compass } from 'lucide-react';
import Toast from './Toast';
import { errorText } from '../api';

const Auth = ({ onLogin, apiBaseUrl, onPrivacy }) => {
    const [isLogin, setIsLogin] = useState(true);
    const [formData, setFormData] = useState({
        username: '',
        password: '',
        role: 'student',
        secretKey: ''
    });
    const [loading, setLoading] = useState(false);
    const [toast, setToast] = useState(null);

    const handleSubmit = async (e) => {
        e.preventDefault();
        setLoading(true);

        const endpoint = isLogin ? '/auth/login' : '/auth/signup';

        try {
            let body;
            let headers = {};

            if (isLogin) {
                body = new URLSearchParams();
                body.append('username', formData.username);
                body.append('password', formData.password);
                if (formData.role === 'counselor') {
                    body.append('secret_key', formData.secretKey);
                }
                headers['Content-Type'] = 'application/x-www-form-urlencoded';
            } else {
                const signupData = {
                    username: formData.username,
                    password: formData.password,
                    role: formData.role,
                    secret_key: formData.role === 'counselor' ? formData.secretKey : undefined
                };
                body = JSON.stringify(signupData);
                headers['Content-Type'] = 'application/json';
            }

            const res = await fetch(`${apiBaseUrl}${endpoint}`, {
                method: 'POST',
                headers,
                body
            });

            const data = await res.json();

            if (!res.ok) throw new Error(errorText(data, 'Please check your details and try again.'));

            if (isLogin) {
                onLogin(data.access_token, data.role);
            } else {
                setToast({ message: 'Account created! Now sign in.', type: 'success' });
                setIsLogin(true);
            }
        } catch (err) {
            setToast({ message: err.message, type: 'error' });
        } finally {
            setLoading(false);
        }
    };

    return (
        <div className="auth-page-wrapper">
            <div className="auth-side-branding">
                <div className="branding-content">
                    <div className="branding-logo">
                        <Compass size={40} color="white" />
                    </div>
                    <h1 className="branding-title">
                        Find Your <br />
                        <span style={{ color: '#60a5fa' }}>Career</span>
                    </h1>
                    <p className="branding-subtitle">
                        Tell us what you enjoy and what you can do, and see which careers fit.
                    </p>
                </div>
            </div>

            <div className="auth-side-form">
                <div className="premium-glass-card">
                    <div style={{ marginBottom: '2.5rem' }}>
                        <h2 className="gradient-text" style={{ fontSize: '2rem', marginBottom: '0.5rem' }}>
                            {isLogin ? 'Welcome Back' : 'Get Started'}
                        </h2>
                        <p style={{ color: 'var(--text-dim)', fontSize: '0.9rem' }}>
                            {isLogin ? 'Sign in to see your results' : 'Create an account to take the assessment'}
                        </p>
                    </div>

                    <div className="auth-mode-toggle">
                        <button 
                            className={`mode-btn ${isLogin ? 'active' : ''}`}
                            onClick={() => setIsLogin(true)}
                        >
                            Sign In
                        </button>
                        <button 
                            className={`mode-btn ${!isLogin ? 'active' : ''}`}
                            onClick={() => setIsLogin(false)}
                        >
                            Create Account
                        </button>
                    </div>

                    <form onSubmit={handleSubmit}>
                        <div className="input-premium-group">
                            <input
                                className="input-premium"
                                type="text"
                                required
                                value={formData.username}
                                onChange={(e) => setFormData({ ...formData, username: e.target.value })}
                                placeholder="Username"
                                aria-label="Username"
                                autoComplete="username"
                                maxLength={50}
                            />
                            <div className="input-icon">
                                <User size={18} />
                            </div>
                        </div>

                        <div className="input-premium-group">
                            <input
                                className="input-premium"
                                type="password"
                                required
                                value={formData.password}
                                onChange={(e) => setFormData({ ...formData, password: e.target.value })}
                                placeholder={isLogin ? 'Password' : 'Password (8+ characters, letters and numbers)'}
                                minLength={isLogin ? undefined : 8}
                                maxLength={128}
                                aria-label="Password"
                                autoComplete={isLogin ? 'current-password' : 'new-password'}
                            />
                            <div className="input-icon">
                                <Lock size={18} />
                            </div>
                        </div>

                        <div className="input-premium-group">
                            <select
                                className="input-premium"
                                value={formData.role}
                                onChange={(e) => setFormData({ ...formData, role: e.target.value })}
                                style={{ appearance: 'none' }}
                            >
                                <option value="student">Student</option>
                                <option value="counselor">Admin</option>
                            </select>
                            <div className="input-icon">
                                <Shield size={18} />
                            </div>
                        </div>

                        {formData.role === 'counselor' && (
                            <div className="input-premium-group animate-fade-in" style={{ marginTop: '1rem' }}>
                                <input
                                    className="input-premium"
                                    type="password"
                                    required
                                    value={formData.secretKey}
                                    onChange={(e) => setFormData({ ...formData, secretKey: e.target.value })}
                                    placeholder="Enter Admin Secret Key"
                                />
                                <div className="input-icon">
                                    <Sparkles size={18} color="#60a5fa" />
                                </div>
                            </div>
                        )}

                        <button 
                            className="btn-vibrance" 
                            style={{ width: '100%', marginTop: '1.5rem', justifyContent: 'center' }} 
                            disabled={loading}
                        >
                            {loading ? 'Please wait...' : (
                                <>
                                    {isLogin ? 'Sign In' : 'Create Account'}
                                    <ArrowRight size={18} />
                                </>
                            )}
                        </button>
                    </form>
                    {isLogin && <p className="g-hint" style={{ marginTop: '1rem' }}>Forgot your password? Ask your teacher or admin to reset it.</p>}
                    <button type="button" className="g-link" style={{ paddingLeft: 0 }} onClick={onPrivacy}>Privacy notice</button>
                </div>
            </div>

            {toast && (
                <Toast
                    message={toast.message}
                    type={toast.type}
                    onClose={() => setToast(null)}
                />
            )}
        </div>
    );
};

export default Auth;
