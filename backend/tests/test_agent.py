import re

import pytest

import database
from agent import MENU, QUESTION, coach_agent, detect_intent, interview_questions, named_careers
from careers import CAREERS
from guidance import get_guidance
from schemas import ChatMessage
from students import HOLDOUT, TUNING

PROFILE = TUNING["class 10, loves computers and maths"][0]
database.init_db()
database.create_user("chat_user", "x", "student")
USER = database.get_user_by_username("chat_user")["id"]


def ask(message, session="s1", context=PROFILE):
    reply = coach_agent.process_message(ChatMessage(message=message, session_id=session, context=context), USER)
    database.save_chat(USER, message, reply.response, session_id=session)
    return reply


@pytest.mark.parametrize("message, intent", [
    ("Start mock interview", "interview_mode"), ("Interview tips", "interview_tips"), ("Show my full plan", "roadmap"),
    ("How do I become a doctor?", "roadmap"), ("What should I do this week?", "today"), ("Why this career?", "explanation"),
    ("Is it good for me?", "explanation"), ("Show other careers", "alternatives"), ("Which exams do I need?", "exams"), ("When is NEET?", "exams"),
    ("Which stream should I take in class 11?", "stream"), ("Science or commerce?", "stream"), ("What are the fees?", "fees"),
    ("Can I get a scholarship?", "fees"), ("What if I fail?", "backup"), ("What if I don't clear NEET?", "backup"), ("How much will I earn?", "salary"),
    ("How long does it take?", "time"), ("My parents want me to be an engineer", "parents"), ("I am so confused", "confused"),
    ("I don\u2019t know what to choose", "confused"), ("I don't like coding", "dislike"), ("I got low marks", "marks"),
    ("How do I improve?", "improve"), ("What skills do I need?", "skills"), ("Is it hard?", "difficulty"), ("Compare my top careers", "compare"),
    ("What's my top match?", "top_match"), ("hello", "greeting"), ("Thank you", "thanks"), ("help", "help"), ("I want to die", "crisis"),
    ("What is the capital of France?", "unknown"), ("\u092e\u0941\u091d\u0947 \u0915\u094d\u092f\u093e \u0915\u0930\u0928\u093e", "unknown"),
])
def test_intent(message, intent):
    assert detect_intent(message) == intent


@pytest.mark.parametrize("message, careers", [
    ("doctor or nurse?", ["Doctor (MBBS)", "Nurse"]), ("tell me about CA", ["Chartered Accountant (CA)"]), ("can I be a teacher", ["School Teacher"]),
    ("primary school teacher", ["Primary School Teacher"]), ("I care about cats", []), ("lawyers", ["Lawyer"]), ("what is a career", []),
])
def test_careers_are_found_by_name(message, careers):
    assert named_careers(message) == careers


@pytest.mark.parametrize("profile", [PROFILE, TUNING["commerce graduate, wants a secure job"][0], HOLDOUT["class 12 arts, NCC cadet"][0]])
def test_every_button_gets_a_real_answer(profile):
    seen, queue, n = set(), list(MENU), 0
    while queue:
        message = queue.pop()
        if message in seen or message in ("Skip to next", "End interview"):
            continue
        seen.add(message)
        n += 1
        reply = ask(message, f"buttons{profile.stage}{n}", profile)
        assert reply.intent not in ("unknown", "no_profile") and len(reply.response) > 30, message
        assert "None" not in reply.response and ".." not in reply.response, reply.response
        queue += reply.suggestions
    assert len(seen) > 12


def test_answers_depend_on_the_student():
    a = ask("Tell me about Lawyer", "a", TUNING["class 12 arts, debates and politics"][0]).response
    b = ask("Tell me about Lawyer", "b", PROFILE).response
    assert "strong match" in a and a != b
    assert "Physics, Chemistry and Biology" in ask("Which exams for doctor?", "c", TUNING["class 12 arts, writes stories"][0]).response


def test_parents_answer_says_when_the_route_is_closed():
    reply = ask("My parents want me to be a doctor", "p", TUNING["class 12 arts, writes stories"][0])
    assert reply.intent == "parents" and "Physics, Chemistry and Biology" in reply.response


def test_comparing_two_careers():
    reply = ask("Doctor or software developer, which is better?")
    assert reply.intent == "compare" and "**Software Developer** fits you better" in reply.response


def test_a_student_in_crisis_gets_a_helpline_even_without_results():
    reply = ask("I feel hopeless", "x", None)
    assert reply.intent == "crisis" and "14416" in reply.response


def test_mock_interview_runs_to_the_end():
    top = get_guidance(PROFILE).matches[0].title
    questions = interview_questions(CAREERS[top])
    reply = ask("Start mock interview", "m")
    for number, question in enumerate(questions, 1):
        assert QUESTION.search(reply.response).group(1) == str(number) and question in reply.response
        reply = ask("My answer is about money and exams", "m")
    assert "last question" in reply.response
    assert ask("Which exams do I need?", "m").intent == "exams"


def test_mock_interview_for_another_career_can_be_stopped():
    assert "for Chef" in ask("Start mock interview for chef", "stop").response
    assert "Question 2 of 5 (for Chef)" in ask("Because I love food", "stop").response
    assert "ended" in ask("End interview", "stop").response


def test_without_results_the_coach_asks_for_the_assessment():
    assert ask("What is the salary?", "none", None).intent == "no_profile"
