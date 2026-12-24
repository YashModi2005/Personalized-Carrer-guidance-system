import React, { useState, useEffect, useRef } from 'react';
import axios from 'axios';
import ReactMarkdown from 'react-markdown';
import { Bot, User, Download, ChevronRight, Volume2, VolumeX, Send } from 'lucide-react';
import { API_BASE, errorText } from '../api';

class Particle {
    constructor(canvas) {
        this.canvas = canvas;
        this.x = Math.random() * canvas.width;
        this.y = Math.random() * canvas.height;
        this.vx = (Math.random() - 0.5) * 0.5;
        this.vy = (Math.random() - 0.5) * 0.5;
    }
    update() {
        this.x += this.vx;
        this.y += this.vy;
        if (this.x < 0 || this.x > this.canvas.width) this.vx *= -1;
        if (this.y < 0 || this.y > this.canvas.height) this.vy *= -1;
    }
}

const ChatBackground = () => {
    const canvasRef = useRef(null);
    useEffect(() => {
        const canvas = canvasRef.current;
        const ctx = canvas.getContext('2d');
        let particles = [];
        let frame;
        const particleCount = 40;
        
        const resize = () => {
            canvas.width = canvas.offsetWidth;
            canvas.height = canvas.offsetHeight;
        };
        
        for (let i = 0; i < particleCount; i++) particles.push(new Particle(canvas));

        const animate = () => {
            ctx.clearRect(0, 0, canvas.width, canvas.height);
            ctx.strokeStyle = 'rgba(37, 99, 235, 0.05)';
            ctx.lineWidth = 0.5;
            
            particles.forEach((p, i) => {
                p.update();
                particles.slice(i + 1).forEach(p2 => {
                    const dist = Math.hypot(p.x - p2.x, p.y - p2.y);
                    if (dist < 150) {
                        ctx.beginPath();
                        ctx.moveTo(p.x, p.y);
                        ctx.lineTo(p2.x, p2.y);
                        ctx.stroke();
                    }
                });
            });
            frame = requestAnimationFrame(animate);
        };

        window.addEventListener('resize', resize);
        resize();
        animate();
        return () => {
            cancelAnimationFrame(frame);
            window.removeEventListener('resize', resize);
        };
    }, []);

    return <canvas ref={canvasRef} style={{ position: 'absolute', top: 0, left: 0, width: '100%', height: '100%', pointerEvents: 'none', zIndex: 0 }} />;
};

const AudioVisualizer = ({ active }) => (
    <div style={{ display: 'flex', gap: '2px', alignItems: 'flex-end', height: '12px' }}>
        {[1, 2, 3, 4].map(i => (
            <div key={i} style={{ 
                width: '2px', 
                height: active ? `${40 + i * 15}%` : '20%',
                background: '#2563eb',
                borderRadius: '1px',
                transition: 'height 0.1s ease',
                animation: active ? `bounce ${0.3 + i * 0.1}s infinite alternate` : 'none'
            }} />
        ))}
    </div>
);

const TypingMessage = ({ text, onComplete }) => {
    const [length, setLength] = useState(0);

    useEffect(() => {
        if (length >= text.length) {
            onComplete();
            return;
        }
        const timer = setTimeout(() => setLength(n => n + 3), 10);
        return () => clearTimeout(timer);
    }, [length, text, onComplete]);

    return <ReactMarkdown>{text.slice(0, length)}</ReactMarkdown>;
};

const Chat = ({ assessmentData }) => {
    const [messages, setMessages] = useState([
        {
            text: "Hello! I answer common questions about your results. You can also name any career, such as **nurse or doctor?** I am a simple program, not a person.",
            isAgent: true,
            isTyped: true,
            suggestions: [
                "Why this career?",
                "What should I do this week?",
                "Which exams do I need?",
                "What are the fees?",
                "How do I talk to my parents?",
                "I am confused"
            ]
        }
    ]);
    const [input, setInput] = useState("");
    const [isLoading, setIsLoading] = useState(false);
    const [isSpeaking, setIsSpeaking] = useState(false);
    const [isMuted, setIsMuted] = useState(true);  // reading aloud is off until the student turns it on
    const [sessionId] = useState(() => `session_${Math.random().toString(36).slice(2, 11)}`);
    const listRef = useRef(null);
    const scrollToBottom = () => {
        if (listRef.current) {
            listRef.current.scrollTo({
                top: listRef.current.scrollHeight,
                behavior: 'smooth'
            });
        }
    };

    useEffect(scrollToBottom, [messages]);

    const exportChat = () => {
        const chatText = messages.map(m => `${m.isAgent ? 'COACH' : 'YOU'}: ${m.text}`).join('\n\n---\n\n');
        const blob = new Blob([chatText], { type: 'text/plain' });
        const url = URL.createObjectURL(blob);
        const a = document.createElement('a');
        a.href = url;
        a.download = `career_session_${sessionId.slice(0,8)}.txt`;
        document.body.appendChild(a);
        a.click();
        document.body.removeChild(a);
    };

    const speak = (text) => {
        if (isMuted) return;
        window.speechSynthesis.cancel();
        const utterance = new SpeechSynthesisUtterance(text.replace(/[*#]/g, ''));
        utterance.rate = 1.1;
        utterance.onstart = () => setIsSpeaking(true);
        utterance.onend = () => setIsSpeaking(false);
        window.speechSynthesis.speak(utterance);
    };

    const handleSend = async (text) => {
        if (!text.trim()) return;

        const userMsg = { text, isAgent: false };
        setMessages(prev => [...prev, userMsg]);
        setInput("");
        setIsLoading(true);

        const token = sessionStorage.getItem('cp_token');

        try {
            const response = await axios.post(`${API_BASE}/chat`, {
                message: text,
                session_id: sessionId,
                context: assessmentData
            }, {
                headers: {
                    'Authorization': `Bearer ${token}`,
                    'Content-Type': 'application/json'
                }
            });

            const agentMsg = {
                text: response.data.response,
                isAgent: true,
                isTyped: false,
                suggestions: response.data.suggestions
            };

            setMessages(prev => [...prev, agentMsg]);
            if (!isMuted) speak(response.data.response);
        } catch (error) {
            setMessages(prev => [...prev, {
                text: errorText(error?.response?.data, "I can't reach the server right now. Please try again in a moment."),
                isAgent: true,
                isTyped: true
            }]);
        } finally {
            setIsLoading(false);
        }
    };

    return (
        <div className="chat-layout" style={{ display: 'flex', gap: '1rem', height: 'min(75vh, 720px)', width: '100%' }}>
            <div className="chat-container" style={{ 
                flex: 1,
                display: 'flex', 
                flexDirection: 'column', 
                background: 'white',
                borderRadius: '24px',
                overflow: 'hidden',
                border: '1px solid #e2e8f0',
                boxShadow: '0 8px 32px rgba(30,58,95,0.08)',
                position: 'relative'
            }}>
                {/* CHAT HEADER STATUS BAR */}
                <div style={{ 
                    padding: '0.75rem 1.25rem', 
                    background: '#f8fafc', 
                    borderBottom: '1px solid #e2e8f0',
                    display: 'flex',
                    justifyContent: 'space-between',
                    alignItems: 'center'
                }}>
                    <div style={{ display: 'flex', alignItems: 'center', gap: '0.8rem' }}>
                        <div style={{ position: 'relative' }}>
                            <div style={{ width: 10, height: 10, borderRadius: '50%', background: '#10b981', boxShadow: '0 0 10px #10b981' }}></div>
                            {isLoading && (
                                <div style={{ 
                                    position: 'absolute', 
                                    top: -2, 
                                    left: -2, 
                                    width: 14, 
                                    height: 14, 
                                    borderRadius: '50%', 
                                    border: '2px solid #10b981',
                                    borderTopColor: 'transparent',
                                    animation: 'spin 1s linear infinite'
                                }}></div>
                            )}
                        </div>
                        <span style={{ fontSize: '0.7rem', fontWeight: 800, color: '#1e3a5f', textTransform: 'uppercase', letterSpacing: '0.05em' }}>Career Coach</span>
                    </div>
                    
                    <div style={{ display: 'flex', gap: '0.75rem', alignItems: 'center' }}>
                        <button 
                            aria-label={isMuted ? 'Read replies aloud' : 'Stop reading replies aloud'}
                            onClick={() => { window.speechSynthesis.cancel(); setIsSpeaking(false); setIsMuted(!isMuted); }}
                            style={{ 
                                background: 'transparent', 
                                border: 'none', 
                                color: '#64748b', 
                                cursor: 'pointer',
                                display: 'flex',
                                alignItems: 'center',
                                gap: '8px'
                            }}
                        >
                            <AudioVisualizer active={isSpeaking && !isMuted} />
                            {isMuted ? <VolumeX size={16} /> : <Volume2 size={16} />}
                        </button>
                        <div style={{ width: 1, height: 16, background: '#e2e8f0' }}></div>
                        <button 
                            onClick={exportChat}
                            style={{ 
                                background: 'transparent', 
                                border: 'none', 
                                color: '#64748b', 
                                cursor: 'pointer',
                                display: 'flex',
                                alignItems: 'center',
                                gap: '0.4rem',
                                fontSize: '0.7rem',
                                fontWeight: 700
                            }}
                        >
                            <Download size={14} /> Export
                        </button>
                    </div>
                </div>

                <div className="chat-messages" ref={listRef} style={{ 
                    flex: 1, 
                    padding: '1.5rem', 
                    overflowY: 'auto', 
                    background: 'linear-gradient(180deg, #ffffff 0%, #f8fafc 100%)', 
                    position: 'relative' 
                }}>
                    <ChatBackground />
                    {messages.map((msg, idx) => (
                        <div key={idx} className={`message ${msg.isAgent ? 'message-agent' : 'message-user'}`} style={{ 
                            marginBottom: '1.5rem',
                            display: 'flex',
                            gap: '1rem',
                            flexDirection: msg.isAgent ? 'row' : 'row-reverse',
                            alignItems: 'flex-start'
                        }}>
                            {/* AVATAR */}
                            <div style={{ 
                                width: 36, 
                                height: 36, 
                                borderRadius: '12px', 
                                background: msg.isAgent ? 'linear-gradient(135deg, #1e3a5f, #2563eb)' : '#f1f5f9',
                                color: msg.isAgent ? 'white' : '#64748b',
                                display: 'flex',
                                alignItems: 'center',
                                justifyContent: 'center',
                                flexShrink: 0,
                                boxShadow: msg.isAgent ? '0 4px 12px rgba(37,99,235,0.2)' : 'none',
                                animation: msg.isAgent && isLoading ? 'neuralPulse 1.5s infinite ease-in-out' : 'none'
                            }}>
                                {msg.isAgent ? <Bot size={20} /> : <User size={20} />}
                            </div>

                            <div style={{ 
                                display: 'flex', 
                                flexDirection: 'column', 
                                alignItems: msg.isAgent ? 'flex-start' : 'flex-end',
                                maxWidth: '80%'
                            }}>
                                <div className="message-content" style={{
                                    padding: '1.1rem 1.4rem',
                                    borderRadius: '18px',
                                    borderTopLeftRadius: msg.isAgent ? '4px' : '18px',
                                    borderTopRightRadius: msg.isAgent ? '18px' : '4px',
                                    fontSize: '0.94rem',
                                    lineHeight: 1.6,
                                    background: msg.isAgent ? 'rgba(248, 250, 252, 0.8)' : '#1e3a5f',
                                    backdropFilter: msg.isAgent ? 'blur(8px)' : 'none',
                                    color: msg.isAgent ? '#1e293b' : 'white',
                                    border: msg.isAgent ? '1px solid rgba(226, 232, 240, 0.5)' : 'none',
                                    boxShadow: msg.isAgent ? '0 4px 12px rgba(0,0,0,0.03)' : '0 6px 18px rgba(30,58,95,0.15)',
                                    position: 'relative',
                                    zIndex: 1
                                }}>
                                    {msg.isAgent && !msg.isTyped ? (
                                        <TypingMessage 
                                            text={msg.text} 
                                            onComplete={() => {
                                                setMessages(prev => prev.map((m, i) => i === idx ? { ...m, isTyped: true } : m));
                                                scrollToBottom();
                                            }} 
                                        />
                                    ) : (
                                        <ReactMarkdown>{msg.text}</ReactMarkdown>
                                    )}
                                </div>

                                {msg.isAgent && msg.suggestions && msg.suggestions.length > 0 && msg.isTyped && (
                                    <div className="suggestion-row" style={{ marginTop: '0.85rem', display: 'flex', gap: '0.6rem', flexWrap: 'wrap' }}>
                                        {msg.suggestions.map((s, i) => (
                                            <button
                                                key={i}
                                                className="suggestion-chip"
                                                onClick={() => handleSend(s)}
                                                style={{
                                                    padding: '0.4rem 1rem',
                                                    borderRadius: '12px',
                                                    border: '1px solid rgba(37,99,235,0.2)',
                                                    background: 'rgba(255,255,255,0.8)',
                                                    backdropFilter: 'blur(4px)',
                                                    color: '#2563eb',
                                                    fontSize: '0.75rem',
                                                    fontWeight: 800,
                                                    cursor: 'pointer',
                                                    transition: 'all 0.3s cubic-bezier(0.175, 0.885, 0.32, 1.275)',
                                                    display: 'flex',
                                                    alignItems: 'center',
                                                    gap: '0.4rem',
                                                    animation: `slideUpFade 0.4s ease-out forwards ${i * 0.1}s`,
                                                    opacity: 0,
                                                    boxShadow: '0 2px 8px rgba(37,99,235,0.05)'
                                                }}
                                            >
                                                <ChevronRight size={14} /> {s}
                                            </button>
                                        ))}
                                    </div>
                                )}
                            </div>
                        </div>
                    ))}
                {isLoading && (
                    <div className="message message-agent" style={{ marginBottom: '1.5rem' }}>
                        <div style={{ display: 'flex', alignItems: 'center', gap: '0.75rem' }}>
                            <div className="thinking-loader" style={{ display: 'flex', gap: '4px' }}>
                                <span className="thinking-dot"></span>
                                <span className="thinking-dot"></span>
                                <span className="thinking-dot"></span>
                            </div>
                            <span style={{ fontSize: '0.7rem', fontWeight: 800, color: '#2563eb', textTransform: 'uppercase', letterSpacing: '0.05em' }}>
                                Writing a reply...
                            </span>
                        </div>
                    </div>
                )}
            </div>

                <div className="chat-input-area" style={{ padding: '1.25rem 2rem', background: '#f8fafc', borderTop: '1px solid #e2e8f0' }}>
                    <div className="chat-input-row" style={{ display: 'flex', gap: '1rem', alignItems: 'center' }}>
                        <input
                            className="input-vibrance"
                            placeholder="Ask about your results..."
                            aria-label="Your question"
                            maxLength={2000}
                            value={input}
                            onChange={(e) => setInput(e.target.value)}
                            onKeyDown={(e) => e.key === 'Enter' && !isLoading && handleSend(input)}
                            style={{ 
                                flex: 1, 
                                padding: '1rem 1.25rem', 
                                borderRadius: '14px', 
                                border: '1.5px solid #e2e8f0',
                                outline: 'none',
                                fontSize: '0.9rem'
                            }}
                        />
                        <button
                            className="btn-vibrance"
                            style={{ 
                                padding: '0.85rem 2rem', 
                                borderRadius: '14px', 
                                fontSize: '0.9rem',
                                display: 'flex',
                                alignItems: 'center',
                                gap: '0.6rem'
                            }}
                            onClick={() => handleSend(input)}
                            disabled={isLoading}
                        >
                            <Send size={18} />
                            <span>{isLoading ? 'Sending' : 'Send'}</span>
                        </button>
                    </div>
                </div>
            </div>

        </div>
    );
};

export default Chat;
