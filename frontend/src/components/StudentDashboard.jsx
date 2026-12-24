import React, { useState, useEffect } from 'react';
import { motion, AnimatePresence } from 'framer-motion';
import {
    History, MessageSquare, ChevronRight, Calendar, Sparkles,
    Briefcase, Clock, Target, ClipboardList
} from 'lucide-react';

const StudentDashboard = ({ apiBaseUrl, apiHeaders, onDetailView, onStart }) => {
    const [history, setHistory] = useState([]);
    const [chats, setChats] = useState([]);
    const [loading, setLoading] = useState(true);
    const [failed, setFailed] = useState(false);
    const [activeTab, setActiveTab] = useState('assessments');

    const fetchHistory = async () => {
        try {
            const [histRes, chatRes] = await Promise.all([
                fetch(`${apiBaseUrl}/student/history`, { headers: apiHeaders }),
                fetch(`${apiBaseUrl}/student/chats`, { headers: apiHeaders })
            ]);

            if (!histRes.ok || !chatRes.ok) {
                throw new Error('Could not load history');
            }

            const histData = await histRes.json();
            const chatData = await chatRes.json();

            setHistory(histData.recommendations || []);
            setChats(chatData.chats || []);
        } catch (err) {
            console.error(err);
            setFailed(true);
        } finally {
            setLoading(false);
        }
    };

    useEffect(() => {
        fetchHistory();
        // eslint-disable-next-line react-hooks/exhaustive-deps -- load once when the page opens
    }, []);

    if (loading) {
        return (
            <div className="nexus-loader">
                <p>Loading your history...</p>
            </div>
        );
    }

    return (
        <div className="nexus-dashboard">
            {/* --- DASHBOARD HEADER --- */}
            <motion.header 
                initial={{ opacity: 0, y: -20 }}
                animate={{ opacity: 1, y: 0 }}
                className="nexus-header"
            >
                <div className="header-content">
                    <div className="title-section">
                                                <h1>My <span className="text-glow">Journey</span></h1>
                    </div>
                    <div className="stats-mini">
                        <div className="stat-pill">
                            <ClipboardList size={14} className="text-cyan" />
                            <span>{history.length} {history.length === 1 ? 'Assessment' : 'Assessments'}</span>
                        </div>
                        <div className="stat-pill">
                            <MessageSquare size={14} className="text-purple" />
                            <span>{chats.length} {chats.length === 1 ? 'Coach reply' : 'Coach replies'}</span>
                        </div>
                    </div>
                </div>
            </motion.header>

            {/* --- CORE METRICS PANEL --- */}
            <AnimatePresence mode="wait">
                {activeTab === 'assessments' && history.length > 0 && (
                    <motion.div 
                        initial={{ opacity: 0, scale: 0.95 }}
                        animate={{ opacity: 1, scale: 1 }}
                        exit={{ opacity: 0, scale: 0.95 }}
                        className="metrics-grid"
                    >
                        <MetricCard icon={<Target size={24} />} label="Latest match" value={history[0].predicted_career} color="cyan" />
                        <MetricCard icon={<Sparkles size={24} />} label="Match level" value={history[0].match_level || 'Not rated'} color="indigo" />
                    </motion.div>
                )}
            </AnimatePresence>

            {/* --- NAVIGATION TABS --- */}
            <div className="nexus-tabs">
                <button 
                    className={`nexus-tab ${activeTab === 'assessments' ? 'active' : ''}`}
                    onClick={() => setActiveTab('assessments')}
                >
                    <History size={18} />
                    <span>Assessments</span>
                    {activeTab === 'assessments' && <motion.div layoutId="tab-underline" className="tab-underline" />}
                </button>
                <button 
                    className={`nexus-tab ${activeTab === 'chats' ? 'active' : ''}`}
                    onClick={() => setActiveTab('chats')}
                >
                    <MessageSquare size={18} />
                    <span>Coach chats</span>
                    {activeTab === 'chats' && <motion.div layoutId="tab-underline" className="tab-underline" />}
                </button>
            </div>

            {/* --- MAIN CONTENT AREA --- */}
            <main className="nexus-content">
                <AnimatePresence mode="wait">
                    {activeTab === 'assessments' ? (
                        <motion.div 
                            key="assessments"
                            initial={{ opacity: 0, x: -20 }}
                            animate={{ opacity: 1, x: 0 }}
                            exit={{ opacity: 0, x: 20 }}
                            className="trajectory-list"
                        >
                            {history.length === 0 ? (
                                <EmptyState icon={<ClipboardList size={64} />} text={failed ? 'Could not load your history. Please try again later.' : 'You have not taken an assessment yet.'} onStart={onStart} />
                            ) : (
                                history.map((reg, idx) => (
                                    <TrajectoryCard 
                                        key={reg.id} 
                                        reg={reg} 
                                        idx={history.length - idx}
                                        onView={() => onDetailView(reg.profile_json && JSON.parse(reg.profile_json), { ...JSON.parse(reg.full_json), id: reg.id })}
                                    />
                                ))
                            )}
                        </motion.div>
                    ) : (
                        <motion.div 
                            key="chats"
                            initial={{ opacity: 0, x: 20 }}
                            animate={{ opacity: 1, x: 0 }}
                            exit={{ opacity: 0, x: -20 }}
                            className="chat-log-list"
                        >
                            {chats.length === 0 ? (
                                <EmptyState icon={<MessageSquare size={64} />} text={failed ? 'Could not load your chats. Please try again later.' : 'You have not chatted with the coach yet.'} />
                            ) : (
                                <ChatLogs chats={chats} />
                            )}
                        </motion.div>
                    )}
                </AnimatePresence>
            </main>
        </div>
    );
};

/* --- SUB-COMPONENTS --- */

const MetricCard = ({ icon, label, value, color }) => (
    <div className={`metric-card glass-glow ${color}`}>
        <div className="metric-icon">{icon}</div>
        <div className="metric-info">
            <p className="metric-label">{label}</p>
            <h3 className="metric-value">{value}</h3>
        </div>
        <div className="card-flare"></div>
    </div>
);

const TrajectoryCard = ({ reg, idx, onView }) => (
    <motion.div 
        whileHover={{ scale: 1.02, x: 5 }}
        className="trajectory-card glass-card"
    >
        <div className="card-main">
            <div className="card-icon-wrapper">
                <Briefcase size={24} />
            </div>
            <div className="card-body">
                <div className="card-header-row">
                    <h3>{reg.predicted_career}</h3>
                    <span className="idx-tag">#{idx}</span>
                </div>
                <div className="card-meta">
                    <span><Calendar size={14} /> {new Date(reg.created_at).toLocaleDateString()}</span>
                    <span className="match-tag"><Sparkles size={14} /> {reg.match_level || 'Not rated'}{reg.match_level ? ' match' : ''}</span>
                </div>
            </div>
        </div>
        <button className="nexus-btn-sm" onClick={onView}>
            <span>Open</span>
            <ChevronRight size={16} />
        </button>
    </motion.div>
);

const ChatLogs = ({ chats }) => {
    const sessions = chats.reduce((acc, chat) => {
        const sid = chat.session_id || 'Earlier chats';
        if (!acc[sid]) acc[sid] = [];
        acc[sid].push(chat);
        return acc;
    }, {});

    return Object.entries(sessions).reverse().map(([sid, sessionChats]) => (
        <div key={sid} className="chat-session-group">
            <div className="session-divider">
                <div className="divider-line"></div>
                <span>{new Date(sessionChats[0].created_at).toLocaleDateString()}</span>
                <div className="divider-line"></div>
            </div>
            {sessionChats.map(chat => (
                <div key={chat.id} className="chat-log-item glass-card">
                    <div className="log-time"><Clock size={12} /> {new Date(chat.created_at).toLocaleTimeString()}</div>
                    <div className="log-content">
                        <div className="user-query">
                            <label>You</label>
                            <p>{chat.message}</p>
                        </div>
                        <div className="coach-reply">
                            <label>Coach</label>
                            <p>{chat.response}</p>
                        </div>
                    </div>
                </div>
            ))}
        </div>
    ));
};

const EmptyState = ({ icon, text, onStart }) => (
    <div className="nexus-empty">
        <div className="empty-icon">{icon}</div>
        <p>{text}</p>
        {onStart && <button className="btn-vibrance sm" onClick={onStart}>Start Assessment</button>}
    </div>
);

export default StudentDashboard;

