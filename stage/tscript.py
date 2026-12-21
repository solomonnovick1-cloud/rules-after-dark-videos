"""THREE TRIAL VIDEOS for the NEW story ("followers are the money": the main character builds a military base, every follower = $1).
Trial 1 "THE $1 WALL" (countdown + shop + gun 8 dollars short), trial 2 "ONE FOLLOW, ONE SOLDIER" (army grows with followers, horde arrives),
trial 3 "YOU CHOOSE WHAT I BUILD" (50 dollars, tower or gate, comment vote). All 40 s, Dennis voice, music, one clear idea per scene."""
BASE = "A calm, smooth storyteller telling a tense survival story at night. Close and quiet, urgent, a little uneasy. Not theatrical."
TR = {}
TR[1] = dict(
    name="the-one-dollar-wall", title="THE $1 WALL",
    LINES={
        1: "Every follower you give me is one dollar.",
        2: "The dead will reach my camp in one hour.",
        3: "Right now I have no walls, no guns, and zero dollars.",
        4: "A wall costs ten dollars. That is just ten followers.",
        5: "You follow, and every single dollar builds the wall.",
        6: "A tower costs twenty-five dollars. You paid for that too.",
        7: "Then the first zombies slam into my new wall.",
        8: "It cracks. I need a gun, and a gun costs fifty dollars.",
        9: "I have forty-two dollars. I am eight dollars short.",
        10: "The gate breaks, and the dead pour into my camp.",
        11: "Just eight more followers can save my whole camp tonight.",
        12: "Follow now. Every follower is one dollar, and ten likes are one more.",
    },
    STYLE={1: "Urgent and hushed, grabbing attention from the first word. The last two words slow and clear.",
           2: "Low and tense, a warning. The last three words slow and heavy.",
           3: "Flat and bleak, a list. The last two words slow.",
           4: "Calm and plain, explaining the price. The last three words slow and clear.",
           5: "Hopeful and driven. The last three words slow and firm.",
           6: "Quiet relief, a small smile in the voice. The last two words slow.",
           7: "Tense and fast, then the last four words slow and heavy.",
           8: "Alarmed, then low and focused. The last two words slow.",
           9: "Quiet and strained. The last four words slow and heavy.",
           10: "Fast and frightened. The last words slow.",
           11: "Pleading, close and quiet. The last four words slow and urgent.",
           12: "Warm and direct, a call to the audience. The last six words slow and clear."},
    HITS={"s1": [("one", "coin")], "s2": [("hour", "boom")], "s3": [("zero", "down")], "s4": [("ten", "coin")], "s5": [("wall", "hammer")],
          "s6": [("paid", "coin"), ("tower", "hammer")], "s7": [("slam", "crack")], "s8": [("cracks", "crack"), ("fifty", "down")],
          "s9": [("short", "down")], "s10": [("breaks", "crack"), ("pour", "growl")], "s11": [("eight", "up"), ("camp", "boom")]},
    MUSIC="tick", END_BIG="FOLLOW = $1", END_SUB="8 MORE FOR THE GUN", OPT=None)
TR[2] = dict(
    name="one-follow-one-soldier", title="ONE FOLLOW, ONE SOLDIER",
    LINES={
        1: "Every follower you give me is one soldier.",
        2: "I am the last survivor of a dead city, and I am alone.",
        3: "A zombie horde is marching toward my camp tonight.",
        4: "I cannot fight them alone, so I made a deal with you.",
        5: "One dollar hires one soldier. One follower is one dollar.",
        6: "You follow, and a soldier appears at my gate.",
        7: "Ten followers. Ten soldiers. Now the line holds the wall.",
        8: "Then the horde arrives. Thousands of them, all hungry.",
        9: "My ten soldiers fire, but there are too many.",
        10: "Each follower is another soldier. I need fifty more soldiers.",
        11: "Right now the horde is climbing over the wall.",
        12: "Follow and like. Ten likes are one dollar too.",
    },
    STYLE={1: "Urgent and hushed, grabbing attention from the first word. The last two words slow and clear.",
           2: "Low and bleak, alone. The last four words slow and heavy.",
           3: "Tense, a warning. The last three words slow.",
           4: "Quiet and resolved. The last three words slow.",
           5: "Calm and clear, explaining a deal. The last six words slow and plain.",
           6: "Hopeful and driven. The last words slow and firm.",
           7: "Proud and steady, three short beats. The last four words slow.",
           8: "Dread rising. The last three words slow and heavy.",
           9: "Fast and desperate, then the last four words slow and heavy.",
           10: "Urgent and pleading. The last three words slow and clear.",
           11: "Quiet and strained. The last words slow.",
           12: "Warm and direct, a call to the audience. The last words slow and clear."},
    HITS={"s1": [("soldier", "coin")], "s2": [("survivor", "down")], "s3": [("marching", "boom")], "s4": [("deal", "thump")], "s5": [("hires", "coin")],
          "s6": [("soldier", "coin"), ("gate", "thump")], "s7": [("ten", "up"), ("holds", "boom")], "s8": [("horde", "boom"), ("thousands", "growl")],
          "s9": [("fire", "gun"), ("many", "down")], "s10": [("fifty", "coin")], "s11": [("wall", "crack")]},
    MUSIC="drums", END_BIG="FOLLOW = 1 SOLDIER", END_SUB="EVERY FOLLOWER IS $1", OPT=None)
TR[3] = dict(
    name="you-choose-what-i-build", title="YOU CHOOSE WHAT I BUILD",
    LINES={
        1: "Fifty dollars decides if my base lives or dies.",
        2: "Every follower you give me is one dollar.",
        3: "The dead attack at midnight. It is eleven fifty, and they are close.",
        4: "I have wood, steel, and one worker. Just me.",
        5: "Option one: a tall watchtower. It sees every zombie coming.",
        6: "Option two: a heavy steel gate. It stops them cold.",
        7: "But fifty dollars buys only one of them.",
        8: "Listen carefully. The groans are getting closer and closer.",
        9: "Their hands are already on the fence.",
        10: "The next dollar could save my life tonight.",
        11: "Comment one for the tower, or comment two for the gate.",
        12: "Follow and like, and your dollar builds it before the dead arrive.",
    },
    STYLE={1: "Urgent and hushed, grabbing attention from the first word. The last three words slow and heavy.",
           2: "Calm and plain. The last four words slow and clear.",
           3: "Low and tense, a countdown. The last three words slow and heavy.",
           4: "Flat and bleak, a list. The last words slow.",
           5: "Clear and focused, offering a choice. The last four words slow.",
           6: "Clear and focused, offering a choice. The last four words slow.",
           7: "Quiet and strained. The last words slow and heavy.",
           8: "Whispered, tense. The last words slow.",
           9: "Hushed and frightened. The last words slow.",
           10: "Quiet and urgent. The last words slow and clear.",
           11: "Direct and warm, asking the audience. Clear and distinct on each option.",
           12: "Warm and direct. The last words slow and clear."},
    HITS={"s1": [("fifty", "coin")], "s2": [("dollar", "coin")], "s3": [("midnight", "boom"), ("fifty", "down")], "s4": [("worker", "thump")],
          "s5": [("watchtower", "up")], "s6": [("gate", "up")], "s7": [("only", "down")], "s8": [("groans", "growl")], "s9": [("fence", "crack")],
          "s10": [("dollar", "coin"), ("life", "boom")], "s11": [("comment", "up")]},
    MUSIC="pad", END_BIG="COMMENT 1 OR 2", END_SUB="FOLLOW = $1 FOR THE BUILD", OPT="Watchtower|Steel gate")
import os as _os
if _os.environ.get("BLAKE"):
    TR[3]["LINES"].update({4: "I have wood, steel, and one worker. Just me, all alone.", 7: "But fifty dollars buys only one of them. Choose carefully.", 9: "Their hands are already on the fence, shaking it hard."})
for n in TR:
    c = TR[n]
    c["GROUPS"] = [("s%d" % i, [i]) for i in range(1, 12)]
    c["SCRIPT"] = [(k, [(i, c["LINES"][i]) for i in ids]) for k, ids in c["GROUPS"]]
    c["VOTE_ID"] = 12
    c["VOTE_TEXT"] = c["LINES"][12]
    c["VO"] = "vot%d" % n
if __name__ == "__main__":
    import json, os
    for n, c in TR.items():
        os.makedirs("/home/claude/work/" + c["VO"], exist_ok=True)
        todo = [{"id": i, "body": {"text": c["LINES"][i], "intent": {"language": "en-US", "region": "US"}, "voice": "Dennis", "model": "inworld-tts-2",
                                    "instructions": BASE + " " + c["STYLE"][i], "constraints": {"allowedProviders": {"tts": ["inworld"]}}}} for i in sorted(c["LINES"])]
        json.dump(todo, open("/home/claude/work/" + c["VO"] + "/todo.json", "w"), indent=1)
        print(n, sum(len(v.split()) for v in c["LINES"].values()), "words")
