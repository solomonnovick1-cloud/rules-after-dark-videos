"""Survive the Apocalypse, THE FINALE (40 s): "The Doctor Locked Nora in a Cage" (rebuilt as the last night; replaces the scheduled Night 8; NO vote).
Owner order 2026-12-18: end this story tonight, a new story starts tomorrow. The Night 7 vote (hand her over) is the recap line.
Setup (s1-s5) = the Night 8 cage/cure/machine/scanner beats compressed; resolution (s6-s11): I give my blood (cure ready), take the doctor's key,
free Nora and lock the doctor in her cage, open the nine cages (the nine were alive), everybody walks out; the spoken line over the end card says it is
the last night and a new story starts tomorrow. Clarity rules: one place (the harbor lab), names: Nora, the doctor."""
LINES = {
    1: "The doctor locked Nora in a cage.",
    2: "You said: hand her over. So I did.",
    3: "Her blood is the cure. The vial glows green.",
    4: "The machine needs one more sample: a healthy match.",
    5: "Then he pointed a scanner at me. The screen turned green.",
    6: "I gave my blood, and the cure was ready. Nora would live.",
    7: "While he watched the machine, I took his key.",
    8: "I freed Nora. We locked him in her cage.",
    9: "Behind the wall, nine more cages. Nine people, alive, never let out.",
    10: "I opened every door. The nine walked out.",
    11: "Nora held up the cure. We were free. It was over.",
    12: "That was the last night. A new story starts tomorrow. Come back for it.",
}
BASE = "A calm, smooth storyteller telling a scary story at night. Close and quiet, a little uneasy. Not theatrical."
STYLE = {
    1: "Urgent and hushed, grabbing attention from the first word. No pause inside the sentence. The last words land slow and heavy.",
    2: "Quiet and plain, a short reminder. The last three words slower.",
    3: "Tense and quiet, two short sentences. The last words slow and wondering.",
    4: "Low and focused, explaining the rule. The last three words slow and a little ominous.",
    5: "Tense and quiet. The last words slow and hushed, stunned.",
    6: "Steady and quiet, deciding. The last four words slow and firm.",
    7: "Low and sly, a whispered plan. The last three words slow.",
    8: "Quick and relieved, then the last five words slow and satisfied.",
    9: "Cold and flat, then the last words slow and shocked, a little amazed.",
    10: "Rising, determined, then the last three words slow and moved.",
    11: "Warm and relieved, a smile in the voice. The last three words slow and gentle.",
    12: "Warm and calm, a goodnight to the audience. The last four words slow and friendly.",
}
SRC = {}
GROUPS = [("s%d" % i, [i]) for i in range(1, 12)]


def _ln(x):
    return (x, LINES[x]) if isinstance(x, int) else (x[0], LINES[x[0]], x[1])


SCRIPT = [(k, [_ln(i) for i in ids]) for k, ids in GROUPS]
VOTE_ID = 12
VOTE_TEXT = LINES[12]
OPT = ""
NIGHT, NEXT_NIGHT, NEXT_CLOCK = "8", "", ""
TITLE = "The Doctor Locked Nora in a Cage: The Finale"
VO = "vo14"

if __name__ == "__main__":
    import json, os
    print(sum(len(v.split()) for v in LINES.values()), "words,", len(LINES), "lines")
    os.makedirs("/home/claude/work/" + VO, exist_ok=True)
    todo = []
    for i in sorted(LINES):
        todo.append({"id": i, "body": {"text": LINES[i], "intent": {"language": "en-US", "region": "US"}, "voice": "Dennis",
                                         "model": "inworld-tts-2", "instructions": BASE + " " + STYLE.get(i, "Calm and steady."),
                                         "constraints": {"allowedProviders": {"tts": ["inworld"]}}}})
    json.dump(todo, open("/home/claude/work/" + VO + "/todo.json", "w"), indent=1)
    print(len(todo), "lines to record ->", VO + "/todo.json")
