"""Matches a student's answers to careers by comparing text. Nothing is trained.

Same answers always give the same result, and every reason shown to the student
is something they typed.
"""
import re
from typing import List

from sklearn.feature_extraction.text import TfidfVectorizer

from career_data import CAREER_KEYWORDS, CAREER_METADATA
from schemas import CareerRecommendation, GuidanceResponse, MatchReason, UserAssessment

RESULTS = 6
MIN_SIMILARITY = 0.05  # below this, shared letters are chance
# Label = how many of the student's own answers match the career. Soft skills are left
# out because almost everyone lists them and they fit almost every career.
STRONG_ANSWERS, GOOD_ANSWERS = 3, 2

ALIASES = {
    "git": "version control", "github": "version control", "ml": "machine learning",
    "ai": "artificial intelligence", "js": "javascript", "dl": "deep learning",
}
# Too common to count as a reason on their own ("time management" is not "product management").
GENERIC = set(
    "a an and at by for from in into my of on or the to with other people things "
    "skill management analysis analytical development planning strategy strategic work working "
    "system technical tool professional social general data design research thinking making "
    "problem solving creative critical time high level lead digital science "
    "engineer engineering developer specialist manager scientist analyst researcher officer "
    "consultant expert strategist club basic advanced software plan"
    .split()
)
EMPTY_ANSWERS = {"", "none", "no", "nothing", "na", "n/a", "nil"}


SUFFIXES = {"", *"s e es er or ing ed y ist ian al ial ic ical ics ine ation ion ive ment tic".split()}


def words(text: str) -> List[str]:
    found = re.findall(r"[a-z0-9][a-z0-9+#.]*", text.lower())
    found = [w.rstrip(".") for w in found]
    return [w[:-1] if len(w) > 3 and w.endswith("s") and not w.endswith("ss") else w for w in found]


def same_word(a: str, b: str) -> bool:
    """True for equal words and close forms such as teaching/teacher."""
    if a == b:
        return True
    return any(
        a[:k] == b[:k] and a[k:] in SUFFIXES and b[k:] in SUFFIXES
        for k in range(4, min(len(a), len(b)) + 1)
    )


def split_answers(value) -> List[str]:
    parts = value if isinstance(value, list) else re.split(r"[,;\n]", value or "")
    return [p.strip() for p in parts if p.strip().lower() not in EMPTY_ANSWERS]


def has_skill(required: str, user_skills: List[str]) -> bool:
    options = [words(option) for option in required.split("/")]  # "C++/C#" means either one
    for skill in user_skills:
        have = words(ALIASES.get(skill.lower(), skill))
        if any(all(any(same_word(n, h) for h in have) for n in need) for need in options if need):
            return True
    return False


def skill_gap(career: str, assessment: UserAssessment) -> List[str]:
    """The career's recommended skills that the student did not list."""
    mine = split_answers(assessment.tech_skills) + split_answers(assessment.soft_skills)
    return [s for s in CAREER_METADATA[career]["recommended_skills"] if not has_skill(s, mine)]


def _career_terms(title: str) -> List[str]:
    meta = CAREER_METADATA[title]
    raw = CAREER_KEYWORDS.get(title, []) + meta["recommended_skills"] + meta["tech_stack"] + [title]
    return [part.strip() for term in raw for part in term.split("/") if part.strip()]


def _document(title: str) -> str:
    meta = CAREER_METADATA[title]
    listed = meta["recommended_skills"] + meta["tech_stack"] + meta["potential_jobs"]
    keywords = " ".join(CAREER_KEYWORDS.get(title, []))
    return " ".join([title, title, title, meta["description"], *listed, keywords, keywords])


TITLES = list(CAREER_METADATA)
TERMS = {title: _career_terms(title) for title in TITLES}
_documents = [_document(title) for title in TITLES]
_letters = TfidfVectorizer(analyzer="char_wb", ngram_range=(3, 5), sublinear_tf=True)
_words = TfidfVectorizer(stop_words="english", sublinear_tf=True)
_letter_matrix = _letters.fit_transform(_documents)
_word_matrix = _words.fit_transform(_documents)


def _similarity(assessment: UserAssessment):
    """0 to 1 for each career. Interests and technical skills count double."""
    interests = " ".join(split_answers(assessment.interests))
    tech = " ".join(split_answers(assessment.tech_skills))
    soft = " ".join(split_answers(assessment.soft_skills))
    extra = " ".join(split_answers(assessment.extracurriculars))
    query = [" ".join([interests, interests, tech, tech, soft, extra])]
    letters = (_letters.transform(query) @ _letter_matrix.T).toarray()[0]
    whole = (_words.transform(query) @ _word_matrix.T).toarray()[0]
    return (letters + whole) / 2


def _reasons(title: str, assessment: UserAssessment) -> List[MatchReason]:
    reasons = []
    for source, value in (
        ("Interest", assessment.interests),
        ("Technical skill", assessment.tech_skills),
        ("Soft skill", assessment.soft_skills),
        ("Activity", assessment.extracurriculars),
    ):
        for answer in split_answers(value):
            mine = words(ALIASES.get(answer.lower(), answer))
            for term in TERMS[title]:
                theirs = words(term)
                shared = any(
                    same_word(m, t) for m in mine for t in theirs
                    if m not in GENERIC and t not in GENERIC
                )
                if shared or mine == theirs:
                    reasons.append(MatchReason(source=source, answer=answer, matches=term))
                    break
    return reasons


def _level(reasons: List[MatchReason]) -> str:
    matched = len({r.answer.lower() for r in reasons if r.source != "Soft skill"})
    if matched >= STRONG_ANSWERS:
        return "Strong"
    return "Good" if matched >= GOOD_ANSWERS else "Possible"


def get_career_guidance(assessment: UserAssessment) -> GuidanceResponse:
    scores = _similarity(assessment)
    details = []
    for i, title in enumerate(TITLES):
        if scores[i] < MIN_SIMILARITY:
            continue
        reasons = _reasons(title, assessment)
        if all(r.source == "Soft skill" for r in reasons):
            continue  # nothing specific to show the student
        listed = list(dict.fromkeys(r.answer for r in reasons))
        details.append(CareerRecommendation(
            career_title=title,
            match_level=_level(reasons),
            match_score=round(float(scores[i]), 4),
            why_it_matches=f"You mentioned {', '.join(listed)}.",
            reasons=reasons,
            **CAREER_METADATA[title],
        ))
    details.sort(key=lambda d: -d.match_score)
    details = details[:RESULTS]
    # A career never gets a stronger label than one ranked above it.
    order = ["Strong", "Good", "Possible"]
    for above, below in zip(details, details[1:]):
        below.match_level = max(above.match_level, below.match_level, key=order.index)

    if not details:
        return GuidanceResponse(
            is_valid=False,
            validation_message=(
                "We could not match your answers to any career we know. "
                "Please add more detail, such as subjects, tools or activities you enjoy."
            ),
        )
    return GuidanceResponse(career_details=details, skill_gap=skill_gap(details[0].career_title, assessment))
