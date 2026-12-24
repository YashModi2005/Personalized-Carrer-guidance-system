import React, { useEffect, useState } from 'react';
import { callApi } from '../api';

const STATUS = { ok: 'Ready', parent: 'Waiting for parent', notice: 'Has not read the notice', password: 'Must choose a new password' };

const AdminStudents = ({ apiHeaders, onDeleted }) => {
    const [students, setStudents] = useState(null);
    const [search, setSearch] = useState('');
    const [asking, setAsking] = useState(null); // {student, action}
    const [typed, setTyped] = useState('');
    const [message, setMessage] = useState(null);
    const [busy, setBusy] = useState(false);

    const load = () => callApi('/admin/students', apiHeaders).then(d => setStudents(d.students), e => setMessage({ error: e.message }));
    useEffect(() => {
        load();
        // eslint-disable-next-line react-hooks/exhaustive-deps -- load once when the tab opens
    }, []);

    const ask = (student, action) => { setMessage(null); setTyped(''); setAsking({ student, action }); };

    const run = async (e) => {
        e.preventDefault();
        const { student, action } = asking;
        const [path, body] = {
            consent: ['parent-consent', { given: true }], withdraw: ['parent-consent', { given: false }],
            reset: ['reset-password', {}], remove: ['delete', { username: typed }],
        }[action];
        setBusy(true);
        try {
            const reply = await callApi(`/admin/students/${student.id}/${path}`, apiHeaders, body);
            setMessage(action === 'reset' ? { password: reply.temporary_password, username: reply.username }
                : { text: { consent: `Parent consent recorded for ${student.username}.`, withdraw: `Parent consent removed for ${student.username}. The student is blocked now.`, remove: `${student.username} and all their data were deleted.` }[action] });
            setAsking(null);
            if (action === 'remove') onDeleted();
            await load();
        } catch (err) {
            setMessage({ error: err.message });
        } finally {
            setBusy(false);
        }
    };

    const found = (students || []).filter(s => `${s.username} ${s.name || ''}`.toLowerCase().includes(search.toLowerCase()));
    const waiting = (students || []).filter(s => s.status === 'parent').length;
    const QUESTIONS = {
        consent: ['Record parent consent', 'Only confirm this if you have the signed form from the parent or guardian. Your username and the time are saved with it.', 'I have the signed form'],
        withdraw: ['Remove parent consent', 'The student cannot use the app until a parent agrees again. Their data stays until you delete the account.', 'Remove consent'],
        reset: ['Reset password', 'First make sure that you are really talking to this student. You get a temporary password to give them, and their other logins end.', 'Reset password'],
        remove: ['Delete student', 'This deletes the account, all results and all coach chats. You cannot undo it. Type the username to confirm.', 'Delete everything'],
    };

    return (
        <div className="admin-card g-students">
            <h2>Students</h2>
            <p className="g-lead">{waiting ? `${waiting} waiting for a parent's consent.` : 'Nobody is waiting for a parent\'s consent.'}</p>
            {message?.error && <p className="g-error" role="alert">{message.error}</p>}
            {message?.text && <p className="g-note" role="status">{message.text}</p>}
            {message?.password && <p className="g-note" role="status">Temporary password for <b>{message.username}</b>: <code>{message.password}</code><br />Give it to the student in person. It is shown only once, and they must choose a new one when they log in.</p>}

            {asking && (
                <form className="g-ask" onSubmit={run}>
                    <h3>{QUESTIONS[asking.action][0]}: {asking.student.username}</h3>
                    <p>{QUESTIONS[asking.action][1]}</p>
                    {asking.action === 'remove' && <input className="g-input" aria-label="Username" autoComplete="off" value={typed} onChange={e => setTyped(e.target.value)} />}
                    <div className="g-row">
                        <button className={asking.action === 'consent' || asking.action === 'reset' ? 'btn-vibrance' : 'btn-outline g-danger'} disabled={busy || (asking.action === 'remove' && typed.trim() !== asking.student.username)}>{QUESTIONS[asking.action][2]}</button>
                        <button type="button" className="btn-outline" onClick={() => setAsking(null)}>Cancel</button>
                    </div>
                </form>
            )}

            <input className="g-input" type="search" aria-label="Search students" placeholder="Search by username or name" value={search} onChange={e => setSearch(e.target.value)} />
            {!students ? <p role="status">Loading...</p> : (
                <div className="g-table">
                    <table>
                        <thead><tr><th scope="col">Student</th><th scope="col">Status</th><th scope="col">Results</th><th scope="col">Actions</th></tr></thead>
                        <tbody>
                            {found.map(s => (
                                <tr key={s.id}>
                                    <td><b>{s.username}</b>{s.name && <><br />{s.name}</>}<br /><small>Joined {new Date(s.created_at).toLocaleDateString()}</small></td>
                                    <td>{STATUS[s.status]}{s.age_group === 'minor' && <><br /><small>Under 18</small></>}{s.parent_consent_at && <><br /><small>Consent recorded {new Date(s.parent_consent_at).toLocaleDateString()} by {s.parent_consent_by}</small></>}</td>
                                    <td>{s.assessments}</td>
                                    <td><div className="g-row">
                                        {s.status === 'parent' && <button type="button" className="btn-outline" onClick={() => ask(s, 'consent')}>Record consent</button>}
                                        {s.parent_consent_at && <button type="button" className="btn-outline" onClick={() => ask(s, 'withdraw')}>Remove consent</button>}
                                        <button type="button" className="btn-outline" onClick={() => ask(s, 'reset')}>Reset password</button>
                                        <button type="button" className="btn-outline g-danger" onClick={() => ask(s, 'remove')}>Delete</button>
                                    </div></td>
                                </tr>
                            ))}
                            {!found.length && <tr><td colSpan="4">No students found.</td></tr>}
                        </tbody>
                    </table>
                </div>
            )}
        </div>
    );
};

export default AdminStudents;
