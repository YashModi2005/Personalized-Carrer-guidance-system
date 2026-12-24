import React, { useEffect, useRef, useState } from 'react';
import { AlertCircle, ChevronLeft, ChevronRight, Sparkles } from 'lucide-react';
import { errorText } from '../api';

const DRAFT = 'cp_draft';
const PER_PAGE = 8;
const FEELINGS = ['Hate it', 'Not for me', 'It is okay', 'Like it', 'Love it'];
const RATINGS = ['Weak', 'Below average', 'Average', 'Good', 'Very good'];
const EMPTY = { name: '', stage: '', stream: null, field: null, marks: '', quiz: {}, strengths: {}, values: [], study: '10', budget: 'unsure', likes: '' };

const loadDraft = () => {
    try {
        return { page: 0, form: EMPTY, ...JSON.parse(sessionStorage.getItem(DRAFT)) };
    } catch {
        return { page: 0, form: EMPTY };
    }
};

/* One question with a row of answers. Real radio buttons, so the keyboard works too. */
const Scale = ({ name, text, labels, value, onChange }) => (
    <fieldset className="g-scale">
        <legend>{text}</legend>
        <div className="g-scale-row">
            {labels.map((label, i) => (
                <label key={label} className={value === i + 1 ? 'is-on' : ''}>
                    <input type="radio" name={name} checked={value === i + 1} onChange={() => onChange(i + 1)} />
                    <span>{label}</span>
                </label>
            ))}
        </div>
    </fieldset>
);

const Choices = ({ name, legend, hint, options, value, onChange }) => (
    <fieldset className="g-choices">
        <legend>{legend}</legend>
        {hint && <p className="g-hint">{hint}</p>}
        <div>
            {Object.entries(options).map(([key, label]) => (
                <label key={key} className={value === key ? 'is-on' : ''}>
                    <input type="radio" name={name} checked={value === key} onChange={() => onChange(key)} />
                    <span>{label}</span>
                </label>
            ))}
        </div>
    </fieldset>
);

const Assessment = ({ questions: q, onComplete, onBack, apiBaseUrl, apiHeaders }) => {
    const [{ page, form }, setState] = useState(loadDraft);
    const [error, setError] = useState('');
    const [sending, setSending] = useState(false);
    const topRef = useRef(null);
    const firstRender = useRef(true);

    useEffect(() => sessionStorage.setItem(DRAFT, JSON.stringify({ page, form })), [page, form]);
    useEffect(() => {
        if (firstRender.current) firstRender.current = false;
        else topRef.current?.scrollIntoView({ block: 'start' });
    }, [page]);

    const set = (changes) => { setError(''); setState(s => ({ ...s, form: { ...s.form, ...changes } })); };
    const rate = (group, key, n) => { setError(''); setState(s => ({ ...s, form: { ...s.form, [group]: { ...s.form[group], [key]: n } } })); };

    const quizPages = Math.ceil(q.quiz.length / PER_PAGE);
    const pages = 1 + quizPages + 2;
    const quizItems = page >= 1 && page <= quizPages ? q.quiz.slice((page - 1) * PER_PAGE, page * PER_PAGE) : null;
    const needsStream = form.stage === 'senior' || form.stage === 'passed12';

    const problem = () => {
        if (page === 0) {
            if (!form.name.trim()) return 'Please enter your name.';
            if (!form.stage) return 'Please choose your class.';
            if (needsStream && !form.stream) return 'Please choose your Class 11-12 subjects.';
            if (form.stage === 'college' && !form.field) return 'Please choose what you study or studied.';
            if (form.marks !== '' && !(form.marks >= 0 && form.marks <= 100)) return 'Marks must be between 0 and 100.';
        }
        if (quizItems) {
            const left = quizItems.filter(i => !form.quiz[i.id]).length;
            if (left) return `Please answer ${left === 1 ? 'one more activity' : `${left} more activities`}.`;
        }
        if (page === quizPages + 1) {
            const left = Object.keys(q.strengths).filter(k => !form.strengths[k]).length;
            if (left) return `Please rate ${left} more.`;
        }
        return '';
    };

    const go = (to) => { setError(''); setState(s => ({ ...s, page: to })); };

    const next = async (e) => {
        e.preventDefault();
        const found = problem();
        if (found) return setError(found);
        if (page < pages - 1) return go(page + 1);

        setSending(true);
        const profile = {
            ...form, marks: form.marks === '' ? null : Number(form.marks), exclude: [],
            stream: needsStream ? form.stream : null, field: form.stage === 'college' ? form.field : null,
        };
        try {
            const response = await fetch(`${apiBaseUrl}/recommend`, {
                method: 'POST', headers: { 'Content-Type': 'application/json', ...apiHeaders }, body: JSON.stringify(profile),
            });
            const data = await response.json();
            if (!response.ok) throw new Error(response.status === 401 ? 'Your login has expired. Log out and log in again. Your answers are kept.' : errorText(data, 'Please check your answers and try again.'));
            if (!data.is_valid) throw new Error(data.message);
            sessionStorage.removeItem(DRAFT);
            onComplete(profile, data);
        } catch (err) {
            setError(err instanceof TypeError ? 'Cannot reach the server. Is the backend running?' : err.message);
            setSending(false);
        }
    };

    const titles = ['About you', ...Array(quizPages).fill('What you enjoy'), 'What you are good at', 'What matters to you'];

    return (
        <form className="g-form" onSubmit={next} ref={topRef} noValidate>
            <div className="g-progress" role="progressbar" aria-label="Progress" aria-valuemin={1} aria-valuemax={pages} aria-valuenow={page + 1}>
                <span style={{ width: `${((page + 1) / pages) * 100}%` }} />
            </div>
            <p className="g-hint">Page {page + 1} of {pages}</p>
            <h1>{titles[page]}</h1>

            {page === 0 && (
                <>
                    <p className="g-lead">About five minutes. There are no right or wrong answers.</p>
                    <label className="g-field">
                        <span>Your name</span>
                        <input className="g-input" value={form.name} maxLength={100} autoComplete="given-name" onChange={e => set({ name: e.target.value })} />
                    </label>
                    <Choices name="stage" legend="Where are you now?" options={q.stages} value={form.stage} onChange={stage => set({ stage })} />
                    {needsStream && <Choices name="stream" legend="Your Class 11-12 subjects" options={q.streams} value={form.stream} onChange={stream => set({ stream })} />}
                    {form.stage === 'college' && <Choices name="field" legend="What do you study, or what did you study?" options={q.fields} value={form.field} onChange={field => set({ field })} />}
                    {form.stage && (
                        <label className="g-field">
                            <span>Your latest overall marks in % (optional)</span>
                            <input className="g-input g-short" type="number" min="0" max="100" step="0.1" inputMode="decimal" value={form.marks} onChange={e => set({ marks: e.target.value })} />
                        </label>
                    )}
                </>
            )}

            {quizItems && (
                <>
                    <p className="g-lead">How would you feel about doing this? Don't think about marks, money or whether you can do it yet.</p>
                    {quizItems.map(i => <Scale key={i.id} name={i.id} text={i.text} labels={FEELINGS} value={form.quiz[i.id]} onChange={n => rate('quiz', i.id, n)} />)}
                </>
            )}

            {page === quizPages + 1 && (
                <>
                    <p className="g-lead">Compare yourself with others in your class. Be honest, because your plan uses this.</p>
                    {Object.entries(q.strengths).map(([k, text]) => <Scale key={k} name={k} text={text} labels={RATINGS} value={form.strengths[k]} onChange={n => rate('strengths', k, n)} />)}
                </>
            )}

            {page === quizPages + 2 && (
                <>
                    <fieldset className="g-choices">
                        <legend>What do you want most from your work?</legend>
                        <p className="g-hint">Choose up to {q.max_values}.</p>
                        <div>
                            {Object.entries(q.values).map(([k, label]) => {
                                const on = form.values.includes(k);
                                return (
                                    <label key={k} className={on ? 'is-on' : ''}>
                                        <input type="checkbox" checked={on} disabled={!on && form.values.length >= q.max_values}
                                            onChange={() => set({ values: on ? form.values.filter(v => v !== k) : [...form.values, k] })} />
                                        <span>{label}</span>
                                    </label>
                                );
                            })}
                        </div>
                    </fieldset>
                    <Choices name="study" legend={form.stage === 'college' ? 'How much longer can you study or train?' : 'How long can you study after Class 12?'} options={q.study} value={form.study} onChange={study => set({ study })} />
                    {form.stage !== 'college' && <Choices name="budget" legend="How much can your family spend on course fees in total?" options={q.budget} value={form.budget} onChange={budget => set({ budget })} />}
                    <label className="g-field">
                        <span>Anything else you like? Subjects, hobbies or skills (optional)</span>
                        <input className="g-input" value={form.likes} maxLength={500} placeholder="For example: cricket, biology, making videos" onChange={e => set({ likes: e.target.value })} />
                    </label>
                </>
            )}

            {error && <p className="g-error" role="alert"><AlertCircle size={18} /> {error}</p>}
            <div className="g-actions">
                <button type="button" className="btn-outline" onClick={() => page === 0 ? onBack() : go(page - 1)}><ChevronLeft size={18} /> Back</button>
                <button type="submit" className="btn-vibrance" disabled={sending}>
                    {page < pages - 1 ? <>Next <ChevronRight size={18} /></> : <><Sparkles size={18} /> {sending ? 'Working it out...' : 'See my careers'}</>}
                </button>
            </div>
        </form>
    );
};

export default Assessment;
