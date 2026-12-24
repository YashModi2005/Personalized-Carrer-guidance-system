// A student's answers as label and text pairs, for the results page and the admin panel.
export const describeProfile = (profile, q) => {
    const top = Object.keys(q.strengths).filter(k => profile.strengths[k] >= 4).map(k => q.strengths[k]);
    const loved = q.quiz.filter(i => profile.quiz[i.id] === 5).map(i => i.text);
    return [
        ['Class', q.stages[profile.stage]],
        ['Subjects', q.streams[profile.stream]],
        ['Field of study', q.fields[profile.field]],
        ['Marks', profile.marks == null ? null : `${profile.marks}%`],
        ['Strengths', top.join(', ') || 'None rated 4 or 5'],
        ['Goals', profile.values.map(v => q.values[v]).join(', ')],
        ['More study', q.study[profile.study]],
        ['Budget for fees', q.budget[profile.budget]],
        ['Also likes', profile.likes],
        ['Loves to', loved.join('; ')],
        ['Ruled out', profile.exclude.join(', ')],
    ].filter(([, text]) => text);
};
