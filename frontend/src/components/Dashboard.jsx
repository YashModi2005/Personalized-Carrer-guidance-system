import React, { useRef, useState } from 'react';
import { AlertTriangle, Check, ExternalLink, Printer, RefreshCw, X } from 'lucide-react';
import Chat from './Chat';
import { errorText } from '../api';
import { describeProfile } from '../describe';

const FIT = { interests: 'Interests', strengths: 'Strengths', goals: 'Goals' };

const Level = ({ level }) => <span className={`g-level is-${level.toLowerCase()}`}>{level} match</span>;

const Bar = ({ label, value }) => (
    <div className="g-bar">
        <span>{label}</span>
        <div aria-hidden="true"><i style={{ width: `${value ?? 0}%` }} /></div>
        <b>{value == null ? 'No answer' : `${value} / 100`}</b>
    </div>
);

const ExamLinks = ({ links }) => Object.entries(links).map(([name, url]) => url
    ? <a key={name} href={url} target="_blank" rel="noreferrer">{name} <ExternalLink size={12} aria-hidden="true" /></a>
    : <span key={name}>{name}</span>);

const Career = ({ career, onExclude, busy }) => (
    <article className="g-career">
        <header>
            <div>
                <p className="g-hint">{career.group}</p>
                <h2>{career.title}</h2>
            </div>
            {career.route_status === 'closed' ? <span className="g-level is-closed">Closed for now</span> : <Level level={career.level} />}
        </header>
        <p className="g-lead">{career.about}</p>

        <div className="g-two">
            <section>
                <h3>Why it fits you</h3>
                {career.why.length ? <ul className="g-ticks">{career.why.map(w => <li key={w}><Check size={16} aria-hidden="true" /> {w}</li>)}</ul> : <p>Few of your answers point to it.</p>}
                <div className="g-bars">{Object.entries(FIT).map(([k, label]) => <Bar key={k} label={label} value={career.fit[k]} />)}</div>
            </section>
            <section>
                <h3>What to think about</h3>
                {career.watch.length ? <ul className="g-ticks is-watch">{career.watch.map(w => <li key={w}><AlertTriangle size={16} aria-hidden="true" /> {w}</li>)}</ul> : <p>Nothing in your answers speaks against it.</p>}
            </section>
        </div>

        <section>
            <h3>Your plan</h3>
            <ol className="g-plan">
                {career.plan.map(s => (
                    <li key={s.when}>
                        <b>{s.when}</b>
                        <p>{s.what}</p>
                        {Object.keys(s.links).length > 0 && <p className="g-links">Official sites: <ExamLinks links={s.links} /></p>}
                    </li>
                ))}
            </ol>
        </section>

        <dl className="g-facts">
            <div><dt>Time</dt><dd>{career.study_time}</dd></div>
            <div><dt>Course fees</dt><dd>{career.cost}</dd></div>
            <div><dt>Starting pay</dt><dd>{career.pay}</dd></div>
            <div><dt>Skills to build</dt><dd>{career.skills.join(', ')}</dd></div>
        </dl>
        <p className="g-hint">Fees and pay are rough guesses without an official source. Exam rules change every year, so check the official sites.</p>
        {onExclude && <button type="button" className="btn-outline g-noprint" disabled={busy} onClick={() => onExclude(career.title)}><X size={16} /> Not for me</button>}
    </article>
);

const Compare = ({ careers }) => (
    <div className="g-table">
        <table>
            <thead><tr><th scope="col"> </th>{careers.map(c => <th scope="col" key={c.title}>{c.title}</th>)}</tr></thead>
            <tbody>
                <tr><th scope="row">Match</th>{careers.map(c => <td key={c.title}><Level level={c.level} /></td>)}</tr>
                {Object.entries(FIT).map(([k, label]) => <tr key={k}><th scope="row">{label}</th>{careers.map(c => <td key={c.title}>{c.fit[k] == null ? 'No answer' : `${c.fit[k]} / 100`}</td>)}</tr>)}
                <tr><th scope="row">Time</th>{careers.map(c => <td key={c.title}>{c.study_time}</td>)}</tr>
                <tr><th scope="row">Course fees</th>{careers.map(c => <td key={c.title}>{c.cost}</td>)}</tr>
                <tr><th scope="row">Starting pay</th>{careers.map(c => <td key={c.title}>{c.pay}</td>)}</tr>
                <tr><th scope="row">Exams</th>{careers.map(c => <td key={c.title}>{Object.keys(c.exams).join(', ') || 'None'}</td>)}</tr>
                <tr><th scope="row">Think about</th>{careers.map(c => <td key={c.title}>{c.watch[0] || 'Nothing special'}</td>)}</tr>
            </tbody>
        </table>
    </div>
);

const TABS = { careers: 'My careers', compare: 'Compare', answers: 'About me', coach: 'Ask the coach' };

const Dashboard = ({ results, userData, questions, onUpdate, onRetake, apiBaseUrl, apiHeaders }) => {
    const [tab, setTab] = useState('careers');
    const [picked, setPicked] = useState(null);
    const [busy, setBusy] = useState(false);
    const [error, setError] = useState('');
    const detailRef = useRef(null);

    if (results?.version !== 2 || !userData) {
        return (
            <div className="g-page g-empty">
                <h1>This result is from the old version</h1>
                <p>The new assessment asks about your class, interests, strengths and goals, and gives you a plan.</p>
                <button type="button" className="btn-vibrance" onClick={onRetake}>Take the new assessment</button>
            </div>
        );
    }

    const career = results.matches.find(m => m.title === picked) || results.blocked.find(m => m.title === picked) || results.matches[0];

    const open = (title) => {
        setPicked(title);
        // On a phone the details are below the list
        if (window.matchMedia('(max-width: 900px)').matches) requestAnimationFrame(() => detailRef.current?.scrollIntoView({ block: 'start' }));
    };

    const update = async (exclude) => {
        setBusy(true);
        setError('');
        const profile = { ...userData, exclude };
        try {
            const response = await fetch(`${apiBaseUrl}/recommend?assessment_id=${results.id}`, {
                method: 'POST', headers: { 'Content-Type': 'application/json', ...apiHeaders }, body: JSON.stringify(profile),
            });
            const data = await response.json();
            if (!response.ok) throw new Error(errorText(data, 'Please try again.'));
            if (!data.is_valid) throw new Error(data.message);
            onUpdate(profile, data);
            setPicked(null);
        } catch (err) {
            setError(err instanceof TypeError ? 'Cannot reach the server. Is the backend running?' : err.message);
        } finally {
            setBusy(false);
        }
    };

    return (
        <div className="g-page">
            <header className="g-top">
                <div>
                    <h1>{userData.name}, {career === results.matches[0] || tab !== 'careers' ? `${results.matches[0].title} fits you best` : `a look at ${career.title}`}</h1>
                    <p className="g-lead">{results.summary}</p>
                </div>
                <div className="g-noprint">
                    <button type="button" className="btn-outline" onClick={() => window.print()}><Printer size={16} /> Print or save as PDF</button>
                    <button type="button" className="btn-outline" onClick={onRetake}><RefreshCw size={16} /> Retake</button>
                </div>
            </header>
            {results.stream_advice && <p className="g-note"><b>Choosing for Class 11:</b> {results.stream_advice}</p>}

            <div className="g-tabs g-noprint" role="tablist">
                {Object.entries(TABS).map(([key, label]) => (
                    <button key={key} type="button" role="tab" aria-selected={tab === key} className={tab === key ? 'is-on' : ''} onClick={() => setTab(key)}>{label}</button>
                ))}
            </div>
            {error && <p className="g-error" role="alert">{error}</p>}

            {tab === 'careers' && (
                <div className="g-split">
                    <nav className="g-list" aria-label="Your careers">
                        {results.matches.map((m, i) => (
                            <button key={m.title} type="button" aria-current={m === career} onClick={() => open(m.title)}>
                                <span>{i + 1}. {m.title}</span><Level level={m.level} />
                            </button>
                        ))}
                        {results.blocked.length > 0 && <>
                            <h3>Fits you, but the way in is closed from here</h3>
                            {results.blocked.map(m => <button key={m.title} type="button" className="is-blocked" aria-current={m === career} onClick={() => open(m.title)}><span>{m.title}</span></button>)}
                        </>}
                        {userData.exclude.length > 0 && <>
                            <h3>Not for me</h3>
                            {userData.exclude.map(t => <button key={t} type="button" className="is-out" disabled={busy} onClick={() => update(userData.exclude.filter(x => x !== t))}><span>{t}</span><small>Bring back</small></button>)}
                        </>}
                    </nav>
                    <div ref={detailRef} className="g-detail"><Career career={career} busy={busy} onExclude={career.route_status === 'closed' ? null : (title) => update([...userData.exclude, title])} /></div>
                </div>
            )}

            {tab === 'compare' && <Compare careers={results.matches.slice(0, 4)} />}

            {tab === 'answers' && (
                <div className="g-two">
                    <section className="g-card">
                        <h3>Your interests</h3>
                        {results.interests.map(t => <div key={t.letter}><Bar label={t.name} value={t.score} /><p className="g-hint">{t.about}</p></div>)}
                    </section>
                    <section className="g-card">
                        <h3>What you told us</h3>
                        <dl className="g-told">{describeProfile(userData, questions).map(([k, v]) => <div key={k}><dt>{k}</dt><dd>{v}</dd></div>)}</dl>
                    </section>
                </div>
            )}

            {tab === 'coach' && <Chat assessmentData={userData} />}

            <p className="g-hint g-foot">These are suggestions to explore, not a decision. Talk to a teacher, your family and people who do the work.</p>
        </div>
    );
};

export default Dashboard;
