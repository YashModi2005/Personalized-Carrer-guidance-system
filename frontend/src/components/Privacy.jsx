import React, { useEffect, useState } from 'react';
import { callApi } from '../api';

/* The notice text comes from the server, because it names the school and depends on the settings. */
const Privacy = ({ onLoaded }) => {
    const [notice, setNotice] = useState(null);
    const [error, setError] = useState('');

    useEffect(() => {
        callApi('/privacy').then(n => { setNotice(n); onLoaded?.(n.version); }, e => setError(e.message));
        // eslint-disable-next-line react-hooks/exhaustive-deps -- load once
    }, []);

    if (error) return <p className="g-error" role="alert">{error}</p>;
    if (!notice) return <p role="status">Loading...</p>;
    return (
        <div className="g-notice">
            {notice.sections.map(s => <section key={s.heading}><h2>{s.heading}</h2><p>{s.text}</p></section>)}
        </div>
    );
};

export default Privacy;
