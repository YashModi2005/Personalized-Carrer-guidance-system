import React, { useState } from 'react';
import { callApi } from '../api';
import Privacy from './Privacy';

const useForm = (send) => {
    const [state, setState] = useState({ error: '', busy: false });
    const submit = async (e) => {
        e?.preventDefault();
        setState({ error: '', busy: true });
        try {
            await send();
            setState({ error: '', busy: false });
        } catch (err) {
            setState({ error: err.message, busy: false });
        }
    };
    return { ...state, submit };
};

const Password = ({ label, value, onChange, ...rest }) => (
    <label className="g-field"><span>{label}</span>
        <input className="g-input" type="password" required maxLength={128} value={value} onChange={e => onChange(e.target.value)} {...rest} />
    </label>
);

const Failed = ({ text }) => text && <p className="g-error" role="alert">{text}</p>;

export const ChangePassword = ({ apiHeaders, onToken, temporary }) => {
    const [current, setCurrent] = useState('');
    const [wanted, setWanted] = useState('');
    const [again, setAgain] = useState('');
    const [done, setDone] = useState(false);
    const { error, busy, submit } = useForm(async () => {
        setDone(false);
        if (wanted !== again) throw new Error('The two new passwords are not the same.');
        const { access_token: token } = await callApi('/account/password', apiHeaders, { current_password: current, new_password: wanted });
        setCurrent(''); setWanted(''); setAgain(''); setDone(true);
        onToken(token);
    });
    return (
        <form onSubmit={submit}>
            <Password label={temporary ? 'Temporary password' : 'Current password'} value={current} onChange={setCurrent} autoComplete="current-password" />
            <Password label="New password (8+ characters, letters and numbers)" value={wanted} onChange={setWanted} minLength={8} autoComplete="new-password" />
            <Password label="New password again" value={again} onChange={setAgain} autoComplete="new-password" />
            <Failed text={error} />
            {done && <p className="g-note" role="status">Your password was changed. Other devices were logged out.</p>}
            <button className="btn-vibrance" disabled={busy}>Change password</button>
        </form>
    );
};

export const DeleteAccount = ({ apiHeaders, onDeleted }) => {
    const [open, setOpen] = useState(false);
    const [password, setPassword] = useState('');
    const { error, busy, submit } = useForm(async () => {
        await callApi('/account/delete', apiHeaders, { password });
        onDeleted();
    });
    if (!open) return <button type="button" className="btn-outline g-danger" onClick={() => setOpen(true)}>Delete my account</button>;
    return (
        <form onSubmit={submit}>
            <p className="g-lead">This deletes your account, all your results and all your coach chats. You cannot undo it.</p>
            <Password label="Your password" value={password} onChange={setPassword} autoComplete="current-password" />
            <Failed text={error} />
            <div className="g-actions">
                <button type="button" className="btn-outline" onClick={() => setOpen(false)}>Keep my account</button>
                <button className="btn-outline g-danger" disabled={busy}>Delete everything</button>
            </div>
        </form>
    );
};

const Notice = ({ apiHeaders, onChange }) => {
    const [version, setVersion] = useState('');
    const [age, setAge] = useState('');
    const [read, setRead] = useState(false);
    const { error, busy, submit } = useForm(async () => {
        if (!age) throw new Error('Please choose your age.');
        if (!read) throw new Error('Please confirm that you have read the notice.');
        await callApi('/account/notice', apiHeaders, { version, age_group: age });
        await onChange();
    });
    return (
        <form onSubmit={submit} noValidate>
            <h1>Your data and your choices</h1>
            <p className="g-lead">Please read this before you start.</p>
            <Privacy onLoaded={setVersion} />
            <fieldset className="g-choices">
                <legend>How old are you?</legend>
                <div>
                    {[['minor', 'Under 18'], ['adult', '18 or older']].map(([key, label]) => (
                        <label key={key} className={age === key ? 'is-on' : ''}><input type="radio" name="age" checked={age === key} onChange={() => setAge(key)} /><span>{label}</span></label>
                    ))}
                </div>
            </fieldset>
            {age === 'minor' && <p className="g-note">Your parent or guardian has to agree too. Your school or college will give you a form for them.</p>}
            <label className="g-check"><input type="checkbox" checked={read} onChange={e => setRead(e.target.checked)} /> {age === 'minor' ? 'I have read this notice.' : 'I have read this notice and agree to it.'}</label>
            <Failed text={error} />
            <button className="btn-vibrance" disabled={busy || !version}>Continue</button>
        </form>
    );
};

/* Shown instead of the app until the password, the notice and a parent's consent are in place. */
export const AccountGate = ({ account, apiHeaders, onToken, onChange, onDeleted }) => {
    const { error, busy, submit } = useForm(onChange);
    return (
        <div className="g-form">
            {account.status === 'password' && <>
                <h1>Choose a new password</h1>
                <p className="g-lead">An admin gave you a temporary password. Choose one that only you know.</p>
                <ChangePassword temporary apiHeaders={apiHeaders} onToken={onToken} />
            </>}
            {account.status === 'notice' && <Notice apiHeaders={apiHeaders} onChange={onChange} />}
            {account.status === 'parent' && <>
                <h1>Waiting for your parent or guardian</h1>
                <p className="g-lead">You are under 18, so a parent or guardian has to agree first. Ask your teacher for the consent form, have it signed and give it back.</p>
                <p className="g-note">Tell your teacher your username: <b>{account.username}</b></p>
                <Failed text={error} />
                <button type="button" className="btn-vibrance" disabled={busy} onClick={submit}>Check again</button>
            </>}
            {account.role === 'student' && account.status !== 'password' && <div className="g-below"><DeleteAccount apiHeaders={apiHeaders} onDeleted={onDeleted} /></div>}
        </div>
    );
};

const Account = ({ account, apiHeaders, onToken, onDeleted }) => (
    <div className="g-form">
        <h1>My account</h1>
        <p className="g-lead">Username: <b>{account.username}</b></p>
        <section><h2>Change password</h2><ChangePassword apiHeaders={apiHeaders} onToken={onToken} /></section>
        <section className="g-below"><h2>Your data</h2><details><summary>Read the privacy notice</summary><Privacy /></details></section>
        {account.role === 'student' && <section className="g-below"><h2>Delete account</h2><DeleteAccount apiHeaders={apiHeaders} onDeleted={onDeleted} /></section>}
    </div>
);

export default Account;
