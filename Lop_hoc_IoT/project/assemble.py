"""Assemble the static classroom with no runtime requests, including for file URLs."""
import json
import os
import random
import tempfile
from pathlib import Path

PROJECT = Path(__file__).resolve().parent
ROOT = PROJECT.parent
CHAPTERS = [(1, 8), (9, 16), (17, 21), (22, 31)]

def read(path):
    return json.loads(path.read_text(encoding="utf-8"))

def build():
    lessons = read(PROJECT / "course.json")
    quizzes = read(PROJECT / "quiz.json")
    study = read(PROJECT / "study.json")
    if [q["n"] for q in lessons] != list(range(1, 32)) or [q["n"] for q in study] != list(range(1, 32)):
        raise ValueError("The lesson and study banks must contain questions 1 through 31 in order")
    for chapter, (first, last) in enumerate(CHAPTERS, 1):
        graphics = read(PROJECT / f"visuals{chapter}.json")
        for n in range(first, last + 1):
            lesson = lessons[n - 1]
            visual = graphics[n - first]
            cues = read(ROOT / "videos" / f"bai-{n:02}.json")
            order = [0, 1, 2]
            random.Random(379 * n).shuffle(order)
            lesson.update(group=chapter, title=visual[0], scenes=[v[0] for v in visual[1:]],
                          cues=cues, duration=cues[-1]["end"],
                          choices=[quizzes[n-1][k] for k in order], correct=order.index(0),
                          study=study[n-1])
    text = "window.IOT_COURSE = " + json.dumps(lessons, ensure_ascii=False, separators=(",", ":")) + ";\n"
    destination = ROOT / "assets" / "course.js"
    with tempfile.NamedTemporaryFile(mode="w", encoding="utf-8", dir=destination.parent, delete=False) as temp:
        temp.write(text)
    try:
        os.replace(temp.name, destination)
    finally:
        Path(temp.name).unlink(missing_ok=True)
    print(f"{len(lessons)} lessons, {sum(len(q['study']['variants']) for q in lessons)} transfer questions")

if __name__ == "__main__":
    build()
