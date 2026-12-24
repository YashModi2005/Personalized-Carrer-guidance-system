import React from 'react';
import { motion } from 'framer-motion';
import { MoveRight, Sparkles, ListChecks, Search, Route, MessageSquare } from 'lucide-react';

const STEPS = [
  'You say what you enjoy, what you are good at and what matters to you.',
  'Your answers are compared with more than 80 careers.',
  'Your class, subjects, marks, budget and time are checked against each route.',
  'You get reasons, warnings and a plan for your best careers.'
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
              Find careers that suit you, and see how to reach them from the class you are in now. You don't need to know what you want yet.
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
            <FeatureCard icon={<Search />} title="Career matches" desc="Six careers that fit your interests, strengths and goals." color="indigo" />
            <FeatureCard icon={<ListChecks />} title="Clear reasons" desc="See why each career fits you, and what speaks against it." color="cyan" />
            <FeatureCard icon={<Route />} title="A plan from your class" desc="Subjects, exams and first steps, from Class 8 to after college." color="purple" />
            <FeatureCard icon={<MessageSquare />} title="Career coach" desc="Ask about exams, fees, your parents or a second option." color="blue" />
          </div>
        </div>
      </section>

      {/* --- FOOTER CTA --- */}
      <section className="nexus-footer-cta">
        <motion.div whileHover={{ scale: 1.01 }} className="cta-glass-card">
          <h2>Ready to start?</h2>
          <p>It takes about five minutes.</p>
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

