"""Survive the Apocalypse, Night 8 (40 s): "The Doctor Locked Nora in a Cage" (give my blood or run away?)
Owner orders: 2026-12-16 "videos 40 seconds long, a lot more clearer, I don't want things to get confusing" (TOTAL=40, CLARITY RULES).
The Night 7 vote (read 2026-12-18 ~7 AM ET, Windsor cache): option 1 HAND HER OVER 1 (TikTok "Hand her over"), option 2 RUN WITH HER 0.
Clarity design: ONE place (the harbor lab), ONE question (give blood or run), names: Nora, the doctor, the harbor lab (Mia only on the last tag);
hook first (the doctor locks Nora in a cage), one recap line (the vote), one story-so-far line (Nora was bitten by a zombie but never turned);
PLANT = Nora's blood is the cure but the machine needs a second sample from a healthy match (two slots, CURE SAMPLES 1/2 chip) + nine cages with tags,
nine people tested, nobody matched (the fresh backstory); TWIST = the scanner says the narrator (Mia) is the match; PAYOFF = Nora whispers "The nine never
walked out", the doctor blocks the only door, the cage next to Nora opens with the tag MIA (the cliffhanger image); the cost of each option is in the
spoken vote line. Danny is parked again (rule 7: one thread only).
VERSION 2 (after the first review scored story 5 / clarity 5): lines 3, 4, 9, 10 were rewritten (v1 was "At the harbor lab, Nora's blood is the cure." /
"He draws her blood. The vial glows green." / "Nora whispers: I warned you. Nobody walks out." / "Soldiers block the only door."); script18_v1.py is the old one."""
LINES = {
    1: "The doctor locked Nora in a cage.",
    2: "You said: hand her over. So I did.",
    3: "Nora was bitten by a zombie, but never turned.",
    4: "Her blood is the cure. The vial glows green.",
    5: "The machine needs one more sample, from a healthy match.",
    6: "Nine cages. Nine people tested. Nobody matched.",
    7: "Then he points the scanner at me.",
    8: "The screen turns green. Match.",
    9: "Nora whispers: The nine never walked out.",
    10: "The doctor blocks the only door.",
    11: "The cage next to Nora swings open. The tag says Mia. My name.",
    12: "Option one: give blood. Nora lives, but I may never walk out. Option two: run. I live, but Nora stays locked in. Answer in the comments.",
}
BASE = "A calm, smooth storyteller telling a scary story at night. Close and quiet, a little uneasy. Not theatrical."
STYLE = {
    1: "Urgent and hushed, grabbing attention from the first word. No pause inside the sentence. The last words land slow and heavy.",
    2: "Quiet and plain, a short reminder. The last three words slower.",
    3: "Low and plain, a clear statement. The last three words, never turned, slow and a little amazed.",
    4: "Tense and quiet, two short sentences. The last words slow and wondering.",
    5: "Low and focused, explaining the rule. The last three words slow and a little ominous.",
    6: "Cold and flat, three short sentences, each one slower than the last. The last word lands heavy.",
    7: "Tense and quiet, a held breath. The last words slow and cold.",
    8: "Quiet, stunned. A beat before the last word, which is slow and hushed, almost a whisper.",
    9: "A hushed whisper, quoting her, frightened. The last three words slow and heavy.",
    10: "Flat and cold, short. The last two words slow.",
    11: "Slow and quiet, a held breath. Then the last three words almost silent and cold, the final two words slowest.",
    12: "Warm and a little energetic, like a host asking the audience to vote, but still calm. Clear and distinct on each option, with a short pause between them.",
}
SRC = {}
GROUPS = [("s%d" % i, [i]) for i in range(1, 12)]


def _ln(x):
    return (x, LINES[x]) if isinstance(x, int) else (x[0], LINES[x[0]], x[1])


SCRIPT = [(k, [_ln(i) for i in ids]) for k, ids in GROUPS]
VOTE_ID = 12
VOTE_TEXT = LINES[12]
OPT = "Give my blood|Run away"
NIGHT, NEXT_NIGHT, NEXT_CLOCK = "8", "9", "12:26 AM"
TITLE = "The Cure Needs Two People: Zombie Outbreak Night 8"
VO = "vo13"

if __name__ == "__main__":
    import json, os
    print(sum(len(v.split()) for v in LINES.values()), "words,", len(LINES), "lines")
    os.makedirs("/home/claude/work/" + VO, exist_ok=True)
    todo = []
    for i in sorted(LINES):
        if i in SRC:
            continue
        todo.append({"id": i, "body": {"text": LINES[i], "intent": {"language": "en-US", "region": "US"}, "voice": "Dennis",
                                         "model": "inworld-tts-2", "instructions": BASE + " " + STYLE.get(i, "Calm and steady."),
                                         "constraints": {"allowedProviders": {"tts": ["inworld"]}}}})
    json.dump(todo, open("/home/claude/work/" + VO + "/todo.json", "w"), indent=1)
    print(len(todo), "lines to record ->", VO + "/todo.json")
