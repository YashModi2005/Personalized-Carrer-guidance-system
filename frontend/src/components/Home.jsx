import React from 'react';
import { motion } from 'framer-motion';
import { MoveRight, Sparkles, ListChecks, Search, Route, MessageSquare } from 'lucide-react';

const STEPS = [
  'You type your interests, skills and activities.',
  'Your words are compared with 72 career descriptions.',
  'Careers that share the most with your answers come first.',
  'Each result shows which of your answers matched.'
];

const Home = ({ onStart }) => {
  const containerVariants = {
    hidden: { opacity: 0 },
    visible: { opacity: 1, transition: { staggerChildren: 0.15 } }
  };

  const itemVariants = {
    hidden: { opacity: 0, y: 30 },
    visible: { opacity: 1, y: 0, transition: { duration: 0.8, ease: "easeOut" } }
  };

  return (
    <motion.div
      className="nexus-home"
      initial="hidden"
      animate="visible"
      variants={containerVariants}
    >
      {/* --- HERO SECTION --- */}
      <section className="hero-nexus">
        <div className="hero-grid">
          <motion.div className="hero-left" variants={itemVariants}>
            <h1 className="hero-title-mega">
              Find Your <br />
              <span className="text-gradient-nexus">Career</span>
            </h1>
            <p className="hero-desc-nexus">
              Tell us what you enjoy and what you can do. We suggest careers that fit your answers, explain why, and show you what to learn next.
            </p>
            <div className="hero-actions-nexus">
              <button onClick={onStart} className="btn-nexus-main">
                <span>Start Assessment</span>
                <MoveRight size={20} />
              </button>
            </div>
          </motion.div>

          {/* --- HOW IT WORKS (RIGHT SIDE) --- */}
          <motion.div className="hero-right" variants={itemVariants}>
            <div className="intelligence-terminal glass-dark">
              <div className="terminal-header">
                <div className="terminal-dots">
                  <span></span><span></span><span></span>
                </div>
                <span className="terminal-title">How it works</span>
              </div>
              <div className="terminal-body">
                {STEPS.map((step, i) => (
                  <div key={step} className="feed-line">
                    <span className="line-prefix">{i + 1}.</span>
                    <span className="line-text">{step}</span>
                  </div>
                ))}
              </div>
            </div>
          </motion.div>
        </div>

        {/* --- FLOATING COSMIC BACKGROUND --- */}
        <div className="cosmic-bg">
          <div className="orb orb-1"></div>
          <div className="orb orb-2"></div>
        </div>
      </section>

      {/* --- FEATURE GRID --- */}
      <section className="nexus-features">
        <div className="features-container">
          <div className="features-intro">
            <h2 className="section-title-nexus">What you get</h2>
            <p>Suggestions to help you start. Talk to a teacher or counselor before you decide.</p>
          </div>
          <div className="nexus-grid">
            <FeatureCard icon={<Search />} title="Career matches" desc="Up to six careers that fit your answers." color="indigo" />
            <FeatureCard icon={<ListChecks />} title="Clear reasons" desc="See exactly which of your answers matched." color="cyan" />
            <FeatureCard icon={<Route />} title="Skills and roadmap" desc="What you already have and what to learn next." color="purple" />
            <FeatureCard icon={<MessageSquare />} title="Career coach" desc="Answers to common questions about your match." color="blue" />
          </div>
        </div>
      </section>

      {/* --- FOOTER CTA --- */}
      <section className="nexus-footer-cta">
        <motion.div whileHover={{ scale: 1.01 }} className="cta-glass-card">
          <h2>Ready to start?</h2>
          <p>The assessment has three short steps.</p>
          <button onClick={onStart} className="btn-nexus-main lg">
            <span>Start Assessment</span>
            <Sparkles size={20} />
          </button>
        </motion.div>
      </section>
    </motion.div>
  );
};

const FeatureCard = ({ icon, title, desc, color }) => (
  <motion.div 
    whileHover={{ y: -10 }}
    className={`nexus-feature-card ${color}`}
  >
    <div className="feature-icon-wrapper">{icon}</div>
    <h3>{title}</h3>
    <p>{desc}</p>
  </motion.div>
);

export default Home;

