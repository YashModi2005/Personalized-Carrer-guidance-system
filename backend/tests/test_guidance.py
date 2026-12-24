import pytest
from pydantic import ValidationError

from assessment import IMPROVE, QUIZ, STRENGTHS, TYPES, VALUES
from careers import CAREERS, COST, EXAMS, PAY, STREAM_ADVICE, SUBJECTS
from guidance import RESULTS, evaluate, get_guidance
from schemas import Profile
from students import HOLDOUT, TUNING, student
from text_match import find_match

LEVELS = ["Strong", "Good", "Possible"]


def change(profile, **new):
    return Profile(**{**profile.model_dump(), **new})


def test_career_list_is_complete():
    assert len(CAREERS) >= 80
    for title, c in CAREERS.items():
        assert set(c["code"]) <= set(TYPES) and 2 <= len(c["code"]) <= 3, title
        assert c["strengths"] and set(c["strengths"]) <= set(STRENGTHS), title
        assert set(c["values"]) <= set(VALUES), title
        assert c["needs"] in SUBJECTS and c["stream"] in STREAM_ADVICE and c["pay"] in PAY and c["cost"] in COST, title
        assert c["backup"] in CAREERS and c["backup"] != title, title
        assert set(c["exams"]) <= set(EXAMS) and c["route"] and c["try_now"] and len(c["skills"]) == 4, title
    assert set(IMPROVE) == set(STRENGTHS)
    assert [sum(q[1] == t for q in QUIZ) for t in TYPES] == [4] * 6


@pytest.mark.parametrize("students, first, top_three", [(TUNING, 14, 16), (HOLDOUT, 13, 14)])
def test_sample_students_get_a_suitable_career(students, first, top_three):
    results = [([m.title for m in get_guidance(p).matches], wanted) for p, wanted in students.values()]
    assert sum(titles[0] in wanted for titles, wanted in results) >= first
    assert sum(any(t in wanted for t in titles[:3]) for titles, wanted in results) >= top_three


@pytest.mark.parametrize("name", [*TUNING, *HOLDOUT])
def test_every_result_is_ordered_and_complete(name):
    profile = {**TUNING, **HOLDOUT}[name][0]
    guidance = get_guidance(profile)
    assert guidance == get_guidance(profile)  # same answers, same result
    assert len(guidance.matches) == RESULTS and guidance.summary
    assert [m.score for m in guidance.matches] == sorted((m.score for m in guidance.matches), reverse=True)
    for m in guidance.matches:
        assert m.route_status != "closed" and m.level in LEVELS and len(m.plan) >= 5
        assert all(".." not in s.what and "  " not in s.what for s in m.plan), m.plan
    assert all(m.route_status == "closed" and m.watch for m in guidance.blocked)
    assert bool(guidance.stream_advice) == (profile.stage == "school")


def test_the_same_interests_give_different_plans_at_each_stage():
    base = student("school", "I5 S5", "science5 people5", "helping")[0]
    school = evaluate("Doctor (MBBS)", base)
    arts = evaluate("Doctor (MBBS)", change(base, stage="senior", stream="ARTS"))
    biology = evaluate("Doctor (MBBS)", change(base, stage="senior", stream="PCB"))
    graduate = evaluate("Doctor (MBBS)", change(base, stage="college", field="arts"))
    assert (school.route_status, arts.route_status, biology.route_status, graduate.route_status) == ("open", "closed", "open", "closed")
    assert any("Class 11" in s.when for s in school.plan) and not any("Class 11" in s.when for s in biology.plan)
    assert "Doctor (MBBS)" not in [m.title for m in get_guidance(change(base, stage="senior", stream="ARTS")).matches]


def test_a_closed_route_is_shown_with_its_reason():
    guidance = get_guidance(student("senior", "A5 I4 R4", "design5 maths4", "creative", stream="ARTS", likes="buildings")[0])
    architect = next(m for m in guidance.blocked if m.title == "Architect")
    assert "Physics and Maths" in architect.watch[0]


def test_money_years_and_marks_change_the_advice():
    base = student("passed12", "R5 I4 E3", "science4 maths4 hands4", stream="PCM", budget="high")[0]
    rich, poor = evaluate("Commercial Pilot", base), evaluate("Commercial Pilot", change(base, budget="low"))
    assert poor.score < rich.score and any("budget" in w for w in poor.watch) and not any("budget" in w for w in rich.watch)
    short = evaluate("Research Scientist", change(base, study="3"))
    assert any("longer than the 3 years" in w for w in short.watch)
    low = evaluate("Doctor (MBBS)", change(base, stream="PCB", marks=45))
    assert any("NEET UG needs at least 50%" in w for w in low.watch)
    assert not any("NEET UG needs" in w for w in evaluate("Doctor (MBBS)", change(base, stream="PCB", marks=50)).watch)
    assert evaluate("Doctor (MBBS)", change(base, marks=None)).watch


def test_reasons_use_the_students_own_answers():
    match = evaluate("Graphic Designer", student("school", "A5 S1", "design5 tech1", "creative", likes="posters")[0])
    text = " ".join(match.why)
    assert "draw, paint or design" in text and "drawing and design" in text and "making new things" in text and "posters" in text
    assert any("computers and gadgets" in w for w in match.watch)
    teacher = evaluate("Primary School Teacher", student("school", "A5 S1", "design5")[0])
    assert any("would not enjoy" in w for w in teacher.watch)


def test_the_second_option_is_open_to_the_student():
    for profile, _ in [*TUNING.values(), *HOLDOUT.values()]:
        for title in CAREERS:
            match = evaluate(title, profile)
            assert match.backup != title and evaluate(match.backup, profile).route_status == "open", (title, match.backup)


def test_not_for_me_removes_a_career():
    profile = TUNING["class 10, draws all day"][0]
    first = get_guidance(profile).matches[0].title
    assert first not in [m.title for m in get_guidance(change(profile, exclude=[first])).matches]
    assert not get_guidance(change(profile, exclude=list(CAREERS))).is_valid


def test_answers_that_are_all_the_same_get_a_message():
    flat = student("school", "R3 I3 A3 S3 E3 C3", "")[0]
    assert not get_guidance(flat).is_valid
    helped = get_guidance(change(flat, likes="cooking"))
    assert helped.is_valid and "Chef" in [m.title for m in helped.matches]


@pytest.mark.parametrize("new", [
    {"name": "   "}, {"stage": "senior", "stream": None}, {"stage": "college", "field": "nonsense"}, {"values": ["income"] * 4},
    {"values": ["fame"]}, {"quiz": {"R1": 5}}, {"strengths": {}}, {"marks": 101}, {"stage": "baby"}, {"likes": "x" * 501},
])
def test_incomplete_or_wrong_answers_are_refused(new):
    with pytest.raises(ValidationError):
        change(TUNING["class 10, draws all day"][0], **new)


@pytest.mark.parametrize("answer, keywords, match", [
    ("teaching", ["teacher"], "teacher"), ("java", ["javascript"], None), ("maths", ["mathematics"], "mathematics"),
    ("I love cricket", ["cricket"], "cricket"), ("good job", ["government job"], None), ("c++", ["c++"], "c++"), ("space", ["spa"], None),
])
def test_word_matching(answer, keywords, match):
    assert find_match(answer, keywords) == match


def test_texts_speak_to_the_student():
    for profile, _ in [*TUNING.values(), *HOLDOUT.values()]:
        for m in get_guidance(profile).matches:
            text = " ".join([*m.why, *m.watch, *(s.what for s in m.plan)]).lower()
            assert " my " not in text and "myself" not in text, text


def test_nursing_is_open_to_every_stream_through_the_diploma():
    arts = evaluate("Nurse", student("passed12", "S5 I4", "people5", "helping", "", stream="ARTS")[0])
    science = evaluate("Nurse", student("passed12", "S5 I4", "people5", "helping", "", stream="PCB")[0])
    assert arts.route_status == science.route_status == "open"
    assert "GNM" in arts.route and "40%" in arts.watch[0] and "B.Sc" in science.route


def test_summary_uses_the_right_article():
    profile = student("school", "C5 E4", "organise5", "security", "")
    text = get_guidance(profile[0]).summary
    assert "an Organiser" in text and "a Leader" in text


def test_a_closed_route_never_tells_the_student_to_apply():
    for profile, _ in [*TUNING.values(), *HOLDOUT.values()]:
        for title in CAREERS:
            match = evaluate(title, profile)
            told = any("Apply: " in s.what or s.when == "Next 6 months" for s in match.plan)
            assert told == (match.route_status == "open"), title
