import React, { useState, useEffect, useRef } from 'react';
import Chat from './Chat';
import {
    Trophy, TrendingUp, Activity, Briefcase, MessageSquare, Sparkles, DollarSign,
    Building2, Zap, Target, RefreshCw, Shield, BookOpen,
    MapPin, BarChart2, Circle, CheckCircle, XCircle, Clock
} from 'lucide-react';

const LEVELS = {
    Strong: { color: '#2563eb', bars: 3, note: 'Three or more of your answers match' },
    Good: { color: '#0d9488', bars: 2, note: 'Two or more of your answers match' },
    Possible: { color: '#7c3aed', bars: 1, note: 'A weaker match, worth a look' }
};
const levelOf = (career) => LEVELS[career.match_level] || LEVELS.Possible;

/* ─── ReasonTable: the student's own answers and what they matched ─── */
const cell = { padding: '0.85rem 1.25rem', textAlign: 'left' };
const ReasonTable = ({ reasons }) => (
    <div style={{ border: '1px solid #e2e8f0', borderRadius: '16px', overflowX: 'auto' }}>
        <table style={{ width: '100%', borderCollapse: 'collapse' }}>
            <thead>
                <tr style={{ background: '#f8fafc', fontSize: '0.7rem', color: '#64748b', textTransform: 'uppercase', letterSpacing: '0.1em' }}>
                    <th style={cell}>What you typed</th>
                    <th style={cell}>From</th>
                    <th style={cell}>What it matched</th>
                </tr>
            </thead>
            <tbody>
                {reasons.map((r, i) => (
                    <tr key={i} style={{ borderTop: '1px solid #f1f5f9', fontSize: '0.9rem', color: '#475569' }}>
                        <td style={{ ...cell, fontWeight: 700, color: '#1e293b' }}>{r.answer}</td>
                        <td style={cell}>{r.source}</td>
                        <td style={cell}>{r.matches}</td>
                    </tr>
                ))}
            </tbody>
        </table>
    </div>
);

/* ─── LevelBars ─────────────────────────────────────────── */
const LevelBars = ({ level }) => (
    <div style={{ display: 'flex', gap: '8px', alignItems: 'flex-end', justifyContent: 'center' }} aria-hidden="true">
        {[1, 2, 3].map(n => (
            <div key={n} style={{ width: 28, height: 24 + n * 22, borderRadius: 8, background: n <= level.bars ? level.color : 'rgba(30,58,95,0.10)' }} />
        ))}
    </div>
);

/* ─── LevelBadge ────────────────────────────────────────── */
const LevelBadge = ({ career }) => {
    const { color } = levelOf(career);
    return (
        <span style={{
            fontWeight: 800, fontSize: '0.8rem', color, whiteSpace: 'nowrap',
            background: `${color}14`, border: `1px solid ${color}35`,
            borderRadius: '8px', padding: '3px 10px'
        }}>{career.match_level || 'Possible'} match</span>
    );
};

/* ─── StatCard ──────────────────────────────────────────── */
const StatCard = ({ label, value, accent, icon: Icon, delay = 0 }) => (
    <div style={{
        background: '#ffffff',
        border: `1px solid rgba(30,58,95,0.09)`,
        borderTop: `3px solid ${accent}`,
        borderRadius: '16px',
        padding: '1.4rem 1.6rem',
        position: 'relative',
        overflow: 'hidden',
        animation: `fadeUp 0.6s ${delay}s both`,
        transition: 'transform 0.25s, box-shadow 0.25s',
        boxShadow: '0 2px 12px rgba(30,58,95,0.06)'
    }}
        onMouseEnter={e => { e.currentTarget.style.transform = 'translateY(-4px)'; e.currentTarget.style.boxShadow = `0 16px 40px -10px ${accent}30`; }}
        onMouseLeave={e => { e.currentTarget.style.transform = ''; e.currentTarget.style.boxShadow = '0 2px 12px rgba(30,58,95,0.06)'; }}
    >
        <div style={{ display: 'flex', alignItems: 'center', gap: '0.6rem', marginBottom: '0.6rem' }}>
            {Icon && <Icon size={14} style={{ color: accent }} />}
            <span style={{ fontSize: '0.65rem', fontWeight: 800, textTransform: 'uppercase', letterSpacing: '0.18em', color: '#94a3b8' }}>{label}</span>
        </div>
        <div style={{ fontSize: '1.05rem', fontWeight: 700, color: accent, lineHeight: 1.3 }}>{value}</div>
    </div>
);

/* ─── RoadmapStep ───────────────────────────────────────── */
const RoadmapStep = ({ step, idx, total }) => (
    <div style={{ display: 'flex', gap: '1rem', alignItems: 'flex-start' }}>
        <div style={{ display: 'flex', flexDirection: 'column', alignItems: 'center', minWidth: '28px' }}>
            <div style={{
                width: 28, height: 28, borderRadius: '50%',
                background: 'linear-gradient(135deg, #1e3a5f, #2563eb)',
                display: 'flex', alignItems: 'center', justifyContent: 'center',
                fontSize: '0.7rem', fontWeight: 800, color: 'white',
                boxShadow: '0 0 10px rgba(37,99,235,0.35)',
                flexShrink: 0
            }}>{idx + 1}</div>
            {idx < total - 1 && (
                <div style={{ width: 1, flex: 1, minHeight: 20, background: 'rgba(37,99,235,0.2)', marginTop: 4 }} />
            )}
        </div>
        <div style={{ paddingBottom: idx < total - 1 ? '1rem' : 0 }}>
            <p style={{ fontSize: '0.95rem', fontWeight: 500, color: '#1e293b', lineHeight: 1.4 }}>{step}</p>
        </div>
    </div>
);

// ─── AlternativeCard ─────────────────────────────────────
const AlternativeCard = ({ rec, idx }) => (
    <div style={{
        background: '#ffffff',
        border: '1px solid rgba(30,58,95,0.09)',
        borderTop: '3px solid #2563eb',
        borderRadius: '20px',
        padding: '2rem',
        animation: `fadeUp 0.5s ${0.1 * idx + 0.3}s both`,
        transition: 'transform 0.3s, box-shadow 0.3s',
        position: 'relative', overflow: 'hidden',
        boxShadow: '0 2px 12px rgba(30,58,95,0.06)'
    }}
        onMouseEnter={e => { e.currentTarget.style.transform = 'translateY(-6px)'; e.currentTarget.style.boxShadow = '0 16px 40px rgba(30,58,95,0.12)'; }}
        onMouseLeave={e => { e.currentTarget.style.transform = ''; e.currentTarget.style.boxShadow = '0 2px 12px rgba(30,58,95,0.06)'; }}
    >
        <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'flex-start', marginBottom: '1rem' }}>
            <h4 style={{ fontSize: '1.2rem', fontWeight: 800, letterSpacing: '-0.02em', lineHeight: 1.2, flex: 1, marginRight: '0.75rem', color: '#0f172a' }}>
                {rec.career_title}
            </h4>
            <LevelBadge career={rec} />
        </div>
        <p style={{ color: '#64748b', fontSize: '0.9rem', lineHeight: 1.6, marginBottom: '1rem' }}>
            {rec.description}
        </p>
        
        {/* IMPROVED WHY MATCHES - ALTERNATIVE CARD */}
        <div style={{ 
            background: 'rgba(37,99,235,0.05)', 
            borderLeft: '3px solid #2563eb',
            borderRadius: '12px', 
            padding: '0.85rem 1rem', 
            marginBottom: '1rem'
        }}>
            <div style={{ display: 'flex', alignItems: 'center', gap: '0.45rem', marginBottom: '0.35rem' }}>
                <Sparkles size={11} style={{ color: '#2563eb' }} />
                <span style={{ fontSize: '0.6rem', fontWeight: 900, textTransform: 'uppercase', letterSpacing: '0.08em', color: '#1e3a5f', opacity: 0.8 }}>Why This Matches</span>
            </div>
            <p style={{ color: '#1e3a5f', fontSize: '0.82rem', fontWeight: 600, margin: 0, lineHeight: 1.5 }}>
                {rec.why_it_matches}
            </p>
        </div>

        <div style={{ display: 'flex', gap: '0.75rem', flexWrap: 'wrap' }}>
            <span style={{ fontSize: '0.8rem', fontWeight: 700, color: '#0d9488', background: 'rgba(13,148,136,0.08)', border: '1px solid rgba(13,148,136,0.2)', borderRadius: '8px', padding: '3px 10px' }}>
                {rec.salary_range}
            </span>
            <span style={{ fontSize: '0.8rem', fontWeight: 600, color: '#475569', background: 'rgba(71,85,105,0.07)', border: '1px solid rgba(71,85,105,0.15)', borderRadius: '8px', padding: '3px 10px' }}>
                {rec.entry_difficulty}
            </span>
        </div>
    </div>
);

// ─── InputReflectionCard ───────────────────────────────────
const InputReflectionCard = ({ userData, topMatch }) => !userData ? null : (
    <div style={{
        background: 'linear-gradient(135deg, #1e3a5f 0%, #2563eb 100%)',
        borderRadius: '24px',
        padding: '2.5rem',
        color: 'white',
        boxShadow: '0 12px 32px rgba(30,58,95,0.25)',
        position: 'relative',
        overflow: 'hidden',
        marginBottom: '1.5rem',
        border: '1px solid rgba(255,255,255,0.1)',
        animation: 'fadeUp 0.6s 0.3s both'
    }}>
        <div style={{ position: 'absolute', right: -30, top: -30, opacity: 0.1, color: 'white' }}>
            <Sparkles size={180} />
        </div>

        <div style={{ position: 'relative', zIndex: 1 }}>
            <div style={{ display: 'flex', alignItems: 'center', gap: '0.75rem', marginBottom: '1.25rem' }}>
                <div style={{ padding: '0.5rem', background: 'rgba(255,255,255,0.15)', borderRadius: '12px', backdropFilter: 'blur(4px)' }}>
                    <Zap size={20} />
                </div>
                <h3 style={{ fontSize: '1.2rem', fontWeight: 800, margin: 0, letterSpacing: '0.02em' }}>Your answers</h3>
            </div>

            <p style={{ fontSize: '1.2rem', lineHeight: 1.8, fontWeight: 500, margin: 0, maxWidth: '1000px' }}>
                {(() => {
                    const highlightColor = '#22d3ee'; // Vibrant Neon Cyan
                    const highlight = {
                        color: highlightColor,
                        fontWeight: 900,
                        textShadow: `0 0 15px ${highlightColor}44`,
                        margin: '0 1px',
                        letterSpacing: '0.01em'
                    };
                    const careerStyle = {
                        color: highlightColor,
                        fontWeight: 900,
                        textTransform: 'uppercase',
                        letterSpacing: '0.06em',
                        fontSize: '1.25rem',
                        textShadow: `0 0 20px ${highlightColor}66`
                    };
                    return (
                        <>
                            Hello <span style={highlight}>{userData.name}</span>. You enjoy <span style={highlight}>{userData.interests}</span>, you
                            know <span style={highlight}>{userData.tech_skills}</span>, and your soft skills are <span style={highlight}>{userData.soft_skills}</span>
                            {userData.extracurriculars ? <>. Outside class, you listed <span style={highlight}>{userData.extracurriculars}</span></> : ''}.
                            Your closest match is <span style={careerStyle}>{topMatch.career_title}</span>.
                        </>
                    );
                })()}
            </p>

        </div>
    </div>
);

/* ════════════════════════════════════════════════════════════
   MAIN DASHBOARD
═══════════════════════════════════════════════════════════ */
const Dashboard = ({ results, userData, onReset }) => {
    const [showChat, setShowChat] = useState(false);
    const [activeTab, setActiveTab] = useState('overview');
    const contentRef = useRef(null);
    const chatRef = useRef(null);
    
    const switchTab = (id) => { 
        setActiveTab(id);
    };

    useEffect(() => {
        if (activeTab === 'coach' && chatRef.current) {
            chatRef.current.scrollIntoView({ behavior: 'smooth', block: 'start' });
        } else {
            window.scrollTo({ top: 0, behavior: 'smooth' });
        }
    }, [activeTab]);

    const recommendations = results?.career_details || [];
    if (recommendations.length === 0) return null;

    const topMatch = recommendations[0];
    const otherMatches = recommendations.slice(1);

    const topLevel = levelOf(topMatch);
    const isWeak = topMatch.match_level === 'Possible';
    const missing = new Set(results.skill_gap || []);

    const tabs = [
        { id: 'overview', label: 'Overview', icon: Target },
        { id: 'roadmap', label: 'Roadmap', icon: MapPin },
        { id: 'alternatives', label: `Other Paths (${otherMatches.length})`, icon: BarChart2 },
        { id: 'coach', label: 'Career Coach', icon: MessageSquare },
    ];

    return (
        <div style={{ width: '100%', maxWidth: '1280px', margin: '0 auto', padding: '2rem 1.5rem 6rem' }}>
            <style>{`
                @keyframes fadeUp {
                    from { opacity: 0; transform: translateY(24px); }
                    to { opacity: 1; transform: translateY(0); }
                }
                @keyframes pulseGlow {
                    0%,100% { box-shadow: 0 0 0 0 rgba(37,99,235,0); }
                    50% { box-shadow: 0 0 0 8px rgba(37,99,235,0.10); }
                }
            `}</style>

            {/* ── WEAK MATCH NOTE ─────────────────────── */}
            {isWeak && (
                <div style={{
                    background: 'linear-gradient(135deg, rgba(245, 158, 11, 0.08) 0%, rgba(251, 191, 36, 0.05) 100%)',
                    border: '1px solid rgba(245, 158, 11, 0.2)',
                    borderRadius: '20px',
                    padding: '1.5rem 2.5rem',
                    marginBottom: '2.5rem',
                    display: 'flex',
                    alignItems: 'center',
                    gap: '1.5rem',
                    animation: 'fadeUp 0.6s both',
                    boxShadow: '0 10px 30px -10px rgba(245, 158, 11, 0.1)'
                }}>
                    <div style={{ 
                        width: 48, height: 48, borderRadius: '14px', 
                        background: 'rgba(245, 158, 11, 0.15)', 
                        display: 'flex', alignItems: 'center', justifyContent: 'center',
                        flexShrink: 0 
                    }}>
                        <Shield size={24} style={{ color: '#d97706' }} />
                    </div>
                    <div style={{ flex: 1 }}>
                        <h4 style={{ margin: 0, fontSize: '1.1rem', fontWeight: 800, color: '#92400e' }}>Only a possible match</h4>
                        <p style={{ margin: '0.4rem 0 0', fontSize: '0.9rem', color: '#b45309', fontWeight: 500, lineHeight: 1.5 }}>
                            Few of your answers match a career we know. Add more interests, skills or activities for a better result.
                        </p>
                    </div>
                    <button 
                        onClick={onReset}
                        className="btn-outline"
                        style={{ 
                            padding: '0.75rem 1.5rem', 
                            borderColor: 'rgba(245, 158, 11, 0.4)',
                            color: '#92400e',
                            background: 'white',
                            fontSize: '0.85rem',
                            fontWeight: 800
                        }}
                    >
                        <RefreshCw size={14} style={{ marginRight: 8 }} />
                        TRY AGAIN
                    </button>
                </div>
            )}

            {/* ── HERO ─────────────────────────────────────────── */}
            <div style={{
                background: 'transparent',
                border: '1px solid rgba(30,58,95,0.08)',
                borderTop: '3px solid #1e3a5f',
                borderRadius: '28px',
                padding: '3rem',
                marginBottom: '2rem',
                position: 'relative',
                overflow: 'hidden',
                animation: 'fadeUp 0.6s both',
                boxShadow: '0 4px 24px rgba(30,58,95,0.08)'
            }}>
                <div style={{ display: 'grid', gridTemplateColumns: 'minmax(0,1fr) auto', gap: '3rem', alignItems: 'center', position: 'relative', zIndex: 1 }}>
                    {/* Left col */}
                    <div>
                        {/* Status pill */}
                        <div style={{ display: 'inline-flex', alignItems: 'center', gap: '0.5rem', background: 'rgba(37,99,235,0.08)', border: '1px solid rgba(37,99,235,0.2)', borderRadius: '100px', padding: '0.35rem 1rem', marginBottom: '1.25rem' }}>
                            <div style={{ width: 6, height: 6, borderRadius: '50%', background: '#2563eb', animation: 'pulseGlow 2s infinite' }} />
                            <span style={{ fontSize: '0.7rem', fontWeight: 800, textTransform: 'uppercase', letterSpacing: '0.2em', color: '#1e3a5f' }}>
                                Closest match
                            </span>
                        </div>

                        <h1 style={{
                            fontSize: 'clamp(2.5rem, 6vw, 4.5rem)',
                            fontWeight: 900,
                            letterSpacing: '-0.04em',
                            lineHeight: 1,
                            marginBottom: '1.25rem',
                            color: '#0f172a',
                        }}>
                            {topMatch.career_title}
                        </h1>

                        <p style={{ fontSize: '1.05rem', color: '#475569', lineHeight: 1.65, maxWidth: '600px', marginBottom: '1.5rem', paddingLeft: '1rem', borderLeft: '2px solid #2563eb' }}>
                            {topMatch.description}
                        </p>

                        {/* WHY THIS MATCHES - PRIMARY */}
                        <div style={{ 
                            background: 'rgba(37,99,235,0.04)', 
                            border: '1px dashed rgba(37,99,235,0.2)', 
                            borderRadius: '16px', 
                            padding: '1.25rem 1.5rem', 
                            marginBottom: '2rem',
                            maxWidth: '650px'
                        }}>
                            <div style={{ display: 'flex', alignItems: 'center', gap: '0.6rem', marginBottom: '0.5rem' }}>
                                <Sparkles size={14} style={{ color: '#2563eb' }} />
                                <span style={{ fontSize: '0.75rem', fontWeight: 800, textTransform: 'uppercase', letterSpacing: '0.12em', color: '#2563eb' }}>Why This Matches Your Profile</span>
                            </div>
                            <p style={{ color: '#1e3a5f', fontSize: '0.95rem', fontWeight: 600, margin: 0, lineHeight: 1.5 }}>
                                {topMatch.why_it_matches}
                            </p>
                        </div>

                        {/* 3-stat row */}
                        <div style={{ display: 'grid', gridTemplateColumns: 'repeat(3, 1fr)', gap: '1rem' }}>
                            <StatCard label="Rough US salary" value={topMatch.salary_range} accent="#0d9488" icon={DollarSign} delay={0.1} />
                            <StatCard label="Outlook" value={topMatch.growth_outlook} accent="#2563eb" icon={TrendingUp} delay={0.2} />
                            <StatCard label="Difficulty" value={topMatch.entry_difficulty} accent="#7c3aed" icon={Shield} delay={0.3} />
                        </div>
                        <p style={{ fontSize: '0.75rem', color: '#64748b', marginTop: '0.75rem' }}>
                            Salary and outlook are rough US estimates without a checked source. Look up current local numbers.
                        </p>
                    </div>

                    {/* Right — match level */}
                    <div style={{ textAlign: 'center', minWidth: 200 }}>
                        <LevelBars level={topLevel} />
                        <div style={{ fontSize: '1.6rem', fontWeight: 900, color: topLevel.color, marginTop: '1rem' }}>
                            {topMatch.match_level || 'Possible'} match
                        </div>
                        <div style={{ fontSize: '0.8rem', color: '#64748b', marginTop: '0.25rem' }}>{topLevel.note}</div>
                    </div>
                </div>
            </div>

            {/* ── TABS ─────────────────────────────────────────── */}
            <div ref={contentRef} style={{
                display: 'flex', gap: '0.4rem', marginBottom: '2rem',
                scrollMarginTop: '100px', /* Ensure it doesn't hidden under navbar */
                background: 'transparent', 
            }}>
                {tabs.map(t => {
                    const Icon = t.icon;
                    const active = activeTab === t.id;
                    return (
                        <button key={t.id} type="button" onClick={() => switchTab(t.id)} style={{
                            display: 'flex', alignItems: 'center', gap: '0.5rem',
                            padding: '0.65rem 1.25rem', borderRadius: '12px',
                            border: 'none', cursor: 'pointer', whiteSpace: 'nowrap',
                            fontSize: '0.875rem', fontWeight: active ? 700 : 500,
                            fontFamily: 'Plus Jakarta Sans, sans-serif',
                            background: active ? 'rgba(255, 255, 255, 0.4)' : 'transparent', /* Subtle glass blend */
                            backdropFilter: active ? 'blur(10px)' : 'none',
                            color: active ? '#1e3a5f' : '#475569',
                            transition: 'all 0.2s',
                            boxShadow: active ? '0 4px 12px rgba(30,58,95,0.04)' : 'none'
                        }}>
                            <Icon size={15} />
                            {t.label}
                        </button>
                    );
                })}
            </div>

            {/* ── TAB: OVERVIEW ─────────────────────────────────── */}
            {activeTab === 'overview' && (
                <div style={{ animation: 'fadeUp 0.45s both' }}>
                    {/* Personalized Input Reflection Card */}
                    <InputReflectionCard userData={userData} topMatch={topMatch} />

                    <div style={{ display: 'grid', gridTemplateColumns: '1.4fr 1fr', gap: '1.5rem' }}>
                        {/* Why it came first */}
                        <div style={{
                            background: '#ffffff',
                            border: '1px solid rgba(30,58,95,0.09)',
                            borderLeft: '3px solid #2563eb',
                            borderRadius: '24px', padding: '2rem',
                            boxShadow: '0 2px 16px rgba(30,58,95,0.07)'
                        }}>
                            <div style={{ display: 'flex', alignItems: 'center', gap: '0.75rem', marginBottom: '1.5rem' }}>
                                <div style={{ width: 36, height: 36, borderRadius: '10px', background: 'rgba(37,99,235,0.10)', display: 'flex', alignItems: 'center', justifyContent: 'center', border: '1px solid rgba(37,99,235,0.15)' }}>
                                    <Activity size={18} style={{ color: '#2563eb' }} />
                                </div>
                                <div>
                                    <h3 style={{ fontSize: '1.1rem', fontWeight: 800, margin: 0, color: '#0f172a' }}>Why this career came first</h3>
                                    <p style={{ fontSize: '0.7rem', color: '#94a3b8', margin: 0 }}>Your words compared with this career's description</p>
                                </div>
                            </div>
                            <ReasonTable reasons={topMatch.reasons || []} />
                        </div>

                        {/* Right column — Employers + Skill Gap */}
                        <div style={{ display: 'flex', flexDirection: 'column', gap: '1.5rem' }}>
                            {/* Top employers */}
                            <div style={{
                                background: '#ffffff',
                                border: '1px solid rgba(30,58,95,0.09)',
                                borderLeft: '3px solid #0d9488',
                                borderRadius: '24px', padding: '2rem', flex: 1,
                                boxShadow: '0 2px 16px rgba(30,58,95,0.07)'
                            }}>
                                <div style={{ display: 'flex', alignItems: 'center', gap: '0.75rem', marginBottom: '1.25rem' }}>
                                    <div style={{ width: 36, height: 36, borderRadius: '10px', background: 'rgba(13,148,136,0.10)', display: 'flex', alignItems: 'center', justifyContent: 'center', border: '1px solid rgba(13,148,136,0.15)' }}>
                                        <Building2 size={18} style={{ color: '#0d9488' }} />
                                    </div>
                                    <h3 style={{ fontSize: '1.1rem', fontWeight: 800, margin: 0, color: '#0f172a' }}>Example employers</h3>
                                </div>
                                <div style={{ display: 'flex', flexDirection: 'column', gap: '0.6rem' }}>
                                    {topMatch.top_employers?.map((emp, i) => (
                                        <div key={i} style={{
                                            display: 'flex', alignItems: 'center', gap: '0.75rem',
                                            padding: '0.7rem 0.9rem',
                                            background: 'rgba(248,250,252,0.9)',
                                            border: '1px solid rgba(30,58,95,0.08)',
                                            borderRadius: '12px'
                                        }}>
                                            <div style={{ width: 6, height: 6, borderRadius: '50%', background: '#0d9488', flexShrink: 0 }} />
                                            <span style={{ fontSize: '0.9rem', fontWeight: 600, color: '#1e293b' }}>{emp}</span>
                                        </div>
                                    ))}
                                </div>
                            </div>

                            {/* Work-life balance */}
                            <div style={{
                                background: 'rgba(13,148,136,0.04)', border: '1px solid rgba(13,148,136,0.15)',
                                borderRadius: '24px', padding: '1.75rem'
                            }}>
                                <div style={{ display: 'flex', alignItems: 'center', gap: '0.75rem', marginBottom: '0.6rem' }}>
                                    <Clock size={16} style={{ color: '#0d9488' }} />
                                    <span style={{ fontSize: '0.7rem', fontWeight: 800, textTransform: 'uppercase', letterSpacing: '0.15em', color: '#94a3b8' }}>Work-life balance</span>
                                </div>
                                <p style={{ fontSize: '0.95rem', fontWeight: 600, color: '#0d9488' }}>{topMatch.work_life_balance}</p>
                            </div>
                        </div>
                    </div>
                </div>
            )}

            {/* ── TAB: ROADMAP ─────────────────────────────────── */}
            {activeTab === 'roadmap' && (
                <div style={{ display: 'grid', gridTemplateColumns: '1fr 1fr', gap: '1.5rem', animation: 'fadeUp 0.45s both' }}>
                    {/* Learning path */}
                    <div style={{ background: '#ffffff', border: '1px solid rgba(30,58,95,0.09)', borderLeft: '3px solid #2563eb', borderRadius: '24px', padding: '2rem', boxShadow: '0 2px 16px rgba(30,58,95,0.07)' }}>
                        <div style={{ display: 'flex', alignItems: 'center', gap: '0.75rem', marginBottom: '1.75rem' }}>
                            <div style={{ width: 36, height: 36, borderRadius: '10px', background: 'rgba(37,99,235,0.10)', display: 'flex', alignItems: 'center', justifyContent: 'center', border: '1px solid rgba(37,99,235,0.15)' }}>
                                <BookOpen size={18} style={{ color: '#2563eb' }} />
                            </div>
                            <div>
                                <h3 style={{ fontSize: '1.1rem', fontWeight: 800, margin: 0, color: '#0f172a' }}>Roadmap</h3>
                                <p style={{ fontSize: '0.7rem', color: '#94a3b8', margin: 0 }}>Steps towards this career</p>
                            </div>
                        </div>
                        {topMatch.learning_roadmap?.map((step, i) => (
                            <RoadmapStep key={i} step={step} idx={i} total={topMatch.learning_roadmap.length} />
                        ))}
                    </div>

                    {/* Recommended skills + core challenges */}
                    <div style={{ display: 'flex', flexDirection: 'column', gap: '1.5rem' }}>
                        <div style={{ background: '#ffffff', border: '1px solid rgba(30,58,95,0.09)', borderLeft: '3px solid #0d9488', borderRadius: '24px', padding: '2rem', flex: 1, boxShadow: '0 2px 16px rgba(30,58,95,0.07)' }}>
                            <div style={{ display: 'flex', alignItems: 'center', gap: '0.75rem', marginBottom: '1.25rem' }}>
                                <div style={{ width: 36, height: 36, borderRadius: '10px', background: 'rgba(13,148,136,0.10)', display: 'flex', alignItems: 'center', justifyContent: 'center', border: '1px solid rgba(13,148,136,0.15)' }}>
                                    <Trophy size={18} style={{ color: '#0d9488' }} />
                                </div>
                                <h3 style={{ fontSize: '1.1rem', fontWeight: 800, margin: 0, color: '#0f172a' }}>Recommended Skills</h3>
                            </div>
                            <p style={{ fontSize: '0.8rem', color: '#64748b', marginBottom: '1rem' }}>A tick means you listed it. The others are ones to learn.</p>
                            <div style={{ display: 'flex', flexWrap: 'wrap', gap: '0.5rem' }}>
                                {topMatch.recommended_skills?.map((s, i) => {
                                    const has = !missing.has(s);
                                    const color = has ? '#0d9488' : '#64748b';
                                    return (
                                        <div key={i} style={{ display: 'flex', alignItems: 'center', gap: '0.4rem', padding: '0.4rem 0.9rem', background: `${color}12`, border: `1px solid ${color}30`, borderRadius: '10px', color, fontSize: '0.82rem', fontWeight: 600 }}>
                                            {has ? <CheckCircle size={12} /> : <Circle size={12} />}
                                            {s}{has ? '' : ' (to learn)'}
                                        </div>
                                    );
                                })}
                            </div>
                        </div>

                        <div style={{ background: 'rgba(124,58,237,0.04)', border: '1px solid rgba(124,58,237,0.14)', borderRadius: '24px', padding: '2rem' }}>
                            <div style={{ display: 'flex', alignItems: 'center', gap: '0.75rem', marginBottom: '1rem' }}>
                                <div style={{ width: 36, height: 36, borderRadius: '10px', background: 'rgba(124,58,237,0.10)', display: 'flex', alignItems: 'center', justifyContent: 'center', border: '1px solid rgba(124,58,237,0.15)' }}>
                                    <XCircle size={18} style={{ color: '#7c3aed' }} />
                                </div>
                                <h3 style={{ fontSize: '1.1rem', fontWeight: 800, margin: 0, color: '#0f172a' }}>Core Challenges</h3>
                            </div>
                            <p style={{ fontSize: '0.95rem', color: '#475569', lineHeight: 1.65 }}>
                                {topMatch.core_challenges}
                            </p>
                        </div>

                        {/* Potential jobs */}
                        <div style={{ background: 'rgba(13,148,136,0.04)', border: '1px solid rgba(13,148,136,0.15)', borderRadius: '24px', padding: '2rem' }}>
                            <div style={{ display: 'flex', alignItems: 'center', gap: '0.75rem', marginBottom: '1rem' }}>
                                <div style={{ width: 36, height: 36, borderRadius: '10px', background: 'rgba(13,148,136,0.10)', display: 'flex', alignItems: 'center', justifyContent: 'center', border: '1px solid rgba(13,148,136,0.15)' }}>
                                    <Briefcase size={18} style={{ color: '#0d9488' }} />
                                </div>
                                <h3 style={{ fontSize: '1.1rem', fontWeight: 800, margin: 0, color: '#0f172a' }}>Potential Roles</h3>
                            </div>
                            <div style={{ display: 'flex', flexWrap: 'wrap', gap: '0.5rem' }}>
                                {topMatch.potential_jobs?.map((j, i) => (
                                    <span key={i} style={{ padding: '0.35rem 0.85rem', background: 'rgba(13,148,136,0.07)', border: '1px solid rgba(13,148,136,0.18)', borderRadius: '10px', fontSize: '0.82rem', fontWeight: 600, color: '#0d9488' }}>
                                        {j}
                                    </span>
                                ))}
                            </div>
                        </div>
                    </div>
                </div>
            )}

            {/* ── TAB: ALTERNATIVES ────────────────────────────── */}
            {activeTab === 'alternatives' && (
                <div style={{ animation: 'fadeUp 0.45s both' }}>
                    {otherMatches.length === 0 ? (
                        <div style={{ textAlign: 'center', padding: '4rem', color: '#94a3b8' }}>
                            <Briefcase size={48} style={{ marginBottom: '1rem', opacity: 0.3 }} />
                            <p>No other careers matched your answers.</p>
                        </div>
                    ) : (
                        <div style={{ display: 'grid', gridTemplateColumns: 'repeat(3, 1fr)', gap: '1.25rem' }}>
                            {otherMatches.map((rec, idx) => <AlternativeCard key={idx} rec={rec} idx={idx} />)}
                        </div>
                    )}
                </div>
            )}

            {/* ── TAB: COACH ─────────────────────────────────── */}
            {activeTab === 'coach' && (
                <div ref={chatRef} style={{ animation: 'fadeUp 0.45s both' }}>
                    {!showChat ? (
                        <div style={{
                            background: 'linear-gradient(135deg, rgba(37,99,235,0.06), rgba(30,58,95,0.04))',
                            border: '1px solid rgba(37,99,235,0.15)',
                            borderTop: '3px solid #1e3a5f',
                            borderRadius: '28px', padding: '5rem 3rem',
                            textAlign: 'center',
                            boxShadow: '0 4px 24px rgba(30,58,95,0.08)'
                        }}>
                            <div style={{ width: 80, height: 80, borderRadius: '24px', background: 'linear-gradient(135deg, #0f2444, #2563eb)', display: 'flex', alignItems: 'center', justifyContent: 'center', margin: '0 auto 2rem', boxShadow: '0 16px 40px -10px rgba(30,58,95,0.4)' }}>
                                <MessageSquare size={36} style={{ color: 'white' }} />
                            </div>
                            <h2 style={{ fontSize: '2.5rem', fontWeight: 900, letterSpacing: '-0.04em', marginBottom: '1rem', color: '#0f172a' }}>Career Coach</h2>
                            <p style={{ color: '#475569', fontSize: '1.05rem', maxWidth: '540px', margin: '0 auto 2.5rem', lineHeight: 1.65 }}>
                                Ask about your roadmap, missing skills, salary, interviews and more. The coach answers a fixed set of questions about your results.
                            </p>
                            <button
                                onClick={() => { setShowChat(true); }}
                                className="btn-vibrance"
                                style={{ padding: '1.1rem 3rem', fontSize: '1rem' }}
                            >
                                <Sparkles size={18} />
                                Start Chat
                            </button>
                        </div>
                    ) : (
                        <div className="chat-wrapper-integrated" style={{ animation: 'fadeUp 0.45s both' }}>
                            <div style={{ display: 'flex', alignItems: 'center', gap: '1rem', marginBottom: '2rem', padding: '0 1rem' }}>
                                <div style={{ width: 44, height: 44, borderRadius: '14px', background: 'linear-gradient(135deg, #0f2444, #2563eb)', display: 'flex', alignItems: 'center', justifyContent: 'center', boxShadow: '0 8px 20px rgba(30,58,95,0.2)' }}>
                                    <Activity size={22} style={{ color: 'white' }} />
                                </div>
                                <div>
                                    <h3 style={{ fontSize: '1.25rem', fontWeight: 800, margin: 0, color: '#0f172a' }}>Career Coach</h3>
                                </div>
                            </div>
                            <Chat assessmentData={userData} />
                        </div>
                    )}
                </div>
            )}

            {/* ── BOTTOM ACTIONS ────────────────────────────────── */}
            <div style={{
                marginTop: '3rem', display: 'flex', justifyContent: 'center', gap: '1rem',
                paddingTop: '2rem', borderTop: '1px solid rgba(30,58,95,0.09)',
                animation: 'fadeUp 0.6s 0.4s both'
            }}>
                <button onClick={onReset} className="btn-vibrance" style={{ padding: '1rem 2.5rem', fontSize: '0.95rem' }}>
                    <RefreshCw size={16} />
                    New Assessment
                </button>
                <button 
                    onClick={() => {
                        setActiveTab('coach');
                        setShowChat(true); // Jump straight to chat
                    }} 
                    className="btn-outline" 
                    style={{ padding: '1rem 2.5rem', fontSize: '0.95rem' }}
                >
                    <MessageSquare size={16} />
                    Talk to Coach
                </button>
            </div>
        </div>
    );
};

export default Dashboard;
