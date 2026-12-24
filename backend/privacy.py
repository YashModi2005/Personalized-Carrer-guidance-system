"""The privacy notice. Change NOTICE_VERSION when the text changes: everyone is then asked again."""
import config

NOTICE_VERSION = "2026-12-24"


def notice() -> dict:
    runs = f"{config.ORG_NAME} runs" if config.ORG_NAME else "The people who set up this copy of the app run"
    contact = config.PRIVACY_CONTACT or "the person who gave you this app"
    return {"version": NOTICE_VERSION, "sections": [{"heading": h, "text": t} for h, t in (
        ("Who runs this", f"{runs} this app. For anything about your data, contact {contact}."),
        ("What we store",
         "Your username, and your password in a scrambled form that nobody can read. Your assessments: the name you type, class, subjects, "
         "marks, answers, strengths, goals, budget and your results. Your messages to the coach and its replies. The dates of these. "
         "Whether you are under 18, and when a parent's consent was recorded. The server also keeps a technical log with internet addresses."),
        ("Why", "Only to suggest careers, show you your past results and let your school or college guide you. We do not sell your data, show adverts or track you on other websites."),
        ("Who can see it",
         f"You. Admins at {config.ORG_NAME or 'your school or college'} can see your assessments and results. The app does not show them your coach chats, "
         "but the people who run the server could read everything stored on it."),
        ("If you are under 18", "A parent or guardian must agree before you can take the assessment. They can take their consent back at any time by contacting us."),
        ("How long we keep it",
         f"Until you delete your account or ask us to. Deleting removes your account, assessments and chats at once. Backup copies are kept for about {config.BACKUP_DAYS} days, then removed."),
        ("Your choices", "You can see your results under My Journey and delete everything under My Account. You can also ask us to show, correct or delete your data."),
    )]}
