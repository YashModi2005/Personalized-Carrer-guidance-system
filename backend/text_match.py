"""Compares words the student typed with a career's keywords."""
import re
from typing import List, Optional

EMPTY_ANSWERS = {"", "none", "no", "nothing", "na", "n/a", "nil", "idk", "i don't know", "i dont know", "not sure"}
ALIASES = {"ml": "machine learning", "js": "javascript", "ias": "ias", "maths": "math", "mathematics": "math"}
SUFFIXES = {"", *"s e es er or ing ed y ist ian al ial ic ical ics ine ation ion ive ment tic".split()}
# Too common to be a reason on their own
GENERIC = set("a an and at by for from i in into like love my of on or the to with other people things job work working make making "
              "good social own government force video health real language foreign".split())


def words(text: str) -> List[str]:
    found = [w.rstrip(".") for w in re.findall(r"[a-z0-9][a-z0-9+#.]*", text.lower())]
    return [w[:-1] if len(w) > 3 and w.endswith("s") and not w.endswith("ss") else w for w in found]


def same_word(a: str, b: str) -> bool:
    """True for equal words and close forms such as teaching/teacher."""
    return a == b or any(
        a[:k] == b[:k] and a[k:] in SUFFIXES and b[k:] in SUFFIXES for k in range(4, min(len(a), len(b)) + 1))


def split_answers(text: str) -> List[str]:
    parts = (p.strip() for p in re.split(r"[,;\n]| and | aur ", text or ""))
    return [p for p in parts if p.lower() not in EMPTY_ANSWERS]


def find_match(answer: str, keywords: List[str]) -> Optional[str]:
    mine = words(ALIASES.get(answer.lower(), answer))
    for keyword in keywords:
        theirs = words(ALIASES.get(keyword.lower(), keyword))
        if mine == theirs or any(same_word(m, t) for m in mine for t in theirs if m not in GENERIC and t not in GENERIC):
            return keyword
    return None
