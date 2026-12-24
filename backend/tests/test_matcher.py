import pytest
from profiles import HOLDOUT, TUNING

from career_data import CAREER_KEYWORDS, CAREER_METADATA
from matcher import get_career_guidance, same_word, skill_gap
from schemas import UserAssessment


def student(interests="", tech="", soft="", activities="", name="Asha"):
    return UserAssessment(name=name, academic_percentage=80, interests=interests, tech_skills=tech,
                          soft_skills=soft, extracurriculars=activities)


def results(*answers, **kw):
    return get_career_guidance(student(*answers, **kw)).career_details


@pytest.mark.parametrize("profiles, first, top3", [(TUNING, 60, 68), (HOLDOUT, 16, 18)])
def test_right_career_is_usually_found(profiles, first, top3):
    ranked = [([c.career_title for c in results(*p[:4])], p[4]) for p in profiles]
    assert sum(bool(r) and r[0] in ok for r, ok in ranked) >= first
    assert sum(any(c in ok for c in r[:3]) for r, ok in ranked) >= top3


def test_name_and_time_do_not_change_the_result():
    answers = ("statistics and data", "Python, SQL", "Critical thinking", "Maths club")
    a, b = results(*answers, name="Asha"), results(*answers, name="Zubin Q")
    assert a == b


def test_every_reason_is_something_the_student_typed():
    for p in TUNING + HOLDOUT:
        typed = " ".join(p[:4])
        for career in results(*p[:4]):
            assert career.reasons
            assert all(r.answer in typed for r in career.reasons)


def test_labels_never_get_stronger_down_the_list():
    order = ["Strong", "Good", "Possible"]
    for p in TUNING + HOLDOUT:
        levels = [order.index(c.match_level) for c in results(*p[:4])]
        assert levels == sorted(levels)


@pytest.mark.parametrize("interests, tech", [("asdf qwer", "zxcv"), ("blah blah", "foo"), ("none", "none"), ("123", "456")])
def test_junk_gets_a_message_instead_of_a_career(interests, tech):
    guidance = get_career_guidance(student(interests, tech))
    assert not guidance.is_valid and guidance.validation_message and not guidance.career_details


def test_skill_gap_leaves_out_skills_the_student_has():
    required = CAREER_METADATA["Data Scientist"]["recommended_skills"]
    assert skill_gap("Data Scientist", student(tech=required)) == []
    assert skill_gap("Data Scientist", student(tech=required[:1])) == required[1:]
    assert "Version Control" not in skill_gap("Software Engineer", student(tech="Git"))
    assert skill_gap("Game Developer", student(tech="C++, Unity")) == ["3D Modeling", "Game Physics"]


@pytest.mark.parametrize("a, b, same", [
    ("teaching", "teacher", True), ("statistic", "statistical", True), ("music", "musician", True),
    ("java", "javascript", False), ("communication", "community", False), ("c", "c++", False),
])
def test_same_word(a, b, same):
    assert same_word(a, b) is same


def test_career_data_is_complete():
    assert set(CAREER_KEYWORDS) <= set(CAREER_METADATA)
    for title, meta in CAREER_METADATA.items():
        assert all(meta[k] for k in ("description", "recommended_skills", "tech_stack", "learning_roadmap")), title
