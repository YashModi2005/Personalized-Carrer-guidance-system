import re

import pytest

import database
from agent import INTENTS, MENU, QUESTION, coach_agent, detect_intent
from schemas import ChatMessage, UserAssessment

PROFILE = UserAssessment(name="Asha", academic_percentage=80, interests="neural networks and AI",
                         tech_skills="Python, PyTorch", soft_skills="Curiosity", extracurriculars="Kaggle")
database.init_db()
database.create_user("chat_user", "x", "student")
USER = database.get_user_by_username("chat_user")["id"]


def ask(message, session="s1", context=PROFILE):
    reply = coach_agent.process_message(ChatMessage(message=message, session_id=session, context=context), USER)
    database.save_chat(USER, message, reply.response, session_id=session)
    return reply


@pytest.mark.parametrize("message, intent", [
    ("Start Mock Interview", "interview_mode"), ("Common coding interview questions", "interview_mode"),
    ("Show my roadmap", "roadmap"), ("What is my first step?", "roadmap"), ("How do I become a data scientist?", "roadmap"),
    ("What is the salary for this career?", "salary"), ("Average salary for my role", "salary"), ("How much will I earn?", "salary"),
    ("How to negotiate?", "negotiate"), ("How long to master these?", "difficulty"), ("How hard is it?", "difficulty"),
    ("I don't like coding, what else is there?", "dislike"), ("I don\u2019t like coding", "dislike"), ("i hate maths", "dislike"),
    ("Who will hire me?", "employers"), ("Daily life in this career", "daily_life"), ("Is this a growing field?", "growth"),
    ("Interview tips for me", "interview_tips"), ("What skills am I missing?", "skill_gap"), ("What skills do I need?", "skills"),
    ("What tools are used?", "skills"), ("Why this career?", "explanation"), ("Show other careers", "alternatives"),
    ("What jobs can I get?", "roles"), ("What's my top match?", "top_match"), ("Which certificates should I get?", "certificates"),
    ("How do I build a portfolio?", "portfolio"), ("hello", "greeting"), ("hi there", "greeting"), ("Thank you", "thanks"),
    ("help", "help"), ("\u092e\u0941\u091d\u0947 \u0915\u094d\u092f\u093e \u0915\u0930\u0928\u093e \u091a\u093e\u0939\u093f\u090f", "unknown"),
    ("What is the capital of France?", "unknown"),
])
def test_intent(message, intent):
    assert detect_intent(message) == intent


def test_every_button_gets_a_real_answer():
    """Follows every suggested question from every topic."""
    todo, seen = list(MENU) + ["hello", "thanks", "help", "why", "negotiate", "certificates", "i hate this", "portfolio", "growth"], set()
    while todo:
        message = todo.pop()
        if message in seen:
            continue
        seen.add(message)
        reply = ask(message, session=f"button-{len(seen)}")
        assert reply.intent != "unknown", message
        todo += [s for s in reply.suggestions if s not in ("Skip to next", "End interview")]
    assert len(seen) > 15


def test_every_topic_answers():
    guidance = coach_agent._guidance(PROFILE, USER)
    for name, _ in INTENTS:
        if name != "interview_mode":
            text, _ = coach_agent._answer(name, guidance)
            assert "I don't have an answer" not in text, name


def test_mock_interview_runs_to_the_end():
    reply, asked = ask("Start mock interview", "iv"), []
    while QUESTION.search(reply.response):
        asked.append(reply.response)
        reply = ask("I have Python skills and a project about salary data", "iv")  # words that look like other topics
        assert reply.intent == "interview_mode"
    assert len(asked) == int(re.search(r"of (\d+)", asked[0]).group(1)) and len(set(asked)) == len(asked)
    assert ask("What is the salary?", "iv").intent == "salary"


def test_interview_can_be_stopped():
    ask("Start mock interview", "stop")
    assert "ended" in ask("End interview", "stop").response
    assert ask("Show my roadmap", "stop").intent == "roadmap"


def test_without_an_assessment_it_asks_for_one():
    assert ask("What is the salary?", "none", context=None).intent == "no_profile"
