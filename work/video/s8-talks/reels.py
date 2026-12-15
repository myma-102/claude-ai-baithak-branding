"""Edit lists for the Session 8 talking reels (original voice, subtitles, graphics).

Each reel is a list of segments cut from one source clip: src, a, b are the clip and the in/out seconds.
  ivNN  = clip NN of the Drive "Interviews" folder (DJI camera)      phNNN = clip NNN of the "Phone captured" folder
caps are subtitles as (start, end, text) in the SOURCE clip's seconds; *word* is shown in orange.
The subtitles were written from an automatic transcript and have not been checked by ear: check them before posting.
"""
REELS = {
    # 1. Attendee and speaker reactions, shot against the banner
    "interviews": dict(
        tag="SESSION 8 · REACTIONS", hook=["WHAT THEY SAID", "ABOUT SESSION 8"], end="COME BUILD WITH US",
        segs=[
            dict(src="iv03", a=0.30, b=6.45, caps=[(0.37, 1.45, "Assalam o alaikum!"), (1.47, 4.35, "Aaj mera *first session* tha AI Baithak ke saath"), (4.39, 6.43, "aur humne *AI* ke bare mein cheezein seekhin.")]),
            dict(src="iv00", a=3.40, b=5.52, caps=[(3.48, 4.68, "Bohat *acha* laga,"), (4.70, 5.52, "bohat *maza* aaya!")]),
            dict(src="iv01", a=5.55, b=14.42, caps=[(5.60, 7.46, "*Game develop* kiya humne yahan pe"), (7.48, 10.74, "aur end mein khud *practical* kar ke dikhaya."), (10.76, 12.08, "Ye cheez yahan bohat achi hai"), (12.10, 14.42, "ke aap ko *practical* karwate hain.")]),
            dict(src="iv03", a=37.25, b=47.68, caps=[(37.33, 40.72, "Humne *activities* ki, *group work* kiya, *networking* ki."), (41.35, 45.18, "Bohat saari different cheezon ka pata chala, different logon se."), (45.21, 47.66, "Aur *speaker* bhi bohat ache the, bohat help ki.")]),
            dict(src="iv00", a=31.85, b=36.50, caps=[(31.90, 34.28, "Overall session was *so good*, so amazing."), (34.30, 36.48, "I have learned *a lot of things* from the session.")]),
            dict(src="iv01", a=20.35, b=26.86, caps=[(20.42, 22.42, "InshaAllah *next time* aap log bhi"), (22.44, 25.12, "AI Baithak ke saath ye session *join* karein."), (25.14, 26.86, "Bohat kuch *seekhne* ko milega!")]),
            dict(src="iv02", a=5.70, b=20.90, label=("OMER RASTGAR", "SPEAKER · SESSION 8"),
                 caps=[(5.78, 9.24, "I was here speaking for *AI Baithak*"), (9.26, 11.24, "and it was a *wonderful event*."), (11.26, 13.20, "We had a wonderful time."), (13.32, 16.40, "A lot of students made very *interesting projects*"), (16.52, 18.70, "and I had a wonderful time"), (18.74, 20.90, "*teaching* them and *learning* from them.")]),
        ]),
    # 2. Walk-around question: is making art with AI cheating or creativity?
    "voxpop": dict(
        tag="SESSION 8 · WE ASKED", hook=["AI ART:", "CHEATING YA", "CREATIVITY?"], end="AAP KYA KEHTE HAIN? COMMENT KAREIN",
        score=[(1, 19.6, 1, 0), (2, 27.3, 2, 0), (3, 34.2, 3, 0), (4, 43.3, 3, 1)],        # (segment, source second, creativity count, cheating count)
        segs=[
            dict(src="iv07", a=0.00, b=7.05, caps=[(0.00, 1.75, "Hello guys, this is Saad here."), (1.80, 5.90, "Aaj hum jaante hain: AI se art banwana *cheating* hai ya *creativity*?"), (5.96, 7.00, "Let's go!")]),
            dict(src="iv07", a=12.90, b=20.30, caps=[(13.36, 14.90, "Assalam o alaikum!"), (15.00, 16.00, "Walaikum assalam."), (16.14, 19.40, "AI se art banwana *cheating* hai ya *creativity*?"), (19.54, 20.30, "*Creativity.*")]),
            dict(src="iv07", a=26.95, b=28.20, caps=[(27.10, 28.20, "*Creativity.*")]),
            dict(src="iv07", a=33.95, b=35.00, caps=[(34.05, 35.00, "*Creativity.*")]),
            dict(src="iv07", a=41.20, b=52.50, caps=[(41.38, 43.80, "Somewhat it can be considered *cheating* as well,"), (43.90, 46.20, "but it depends on where you are competing."), (46.36, 49.80, "If it's a competition where everyone has to work manually"), (49.90, 52.40, "and you use AI, then it's *cheating*.")]),
        ]),
    # 3. The scripted answer to the same question
    "skit": dict(
        tag="AI BAITHAK", hook=["CREATIVITY", "YA CHEATING?"], end="COME BUILD WITH US",
        segs=[
            dict(src="iv11", a=3.10, b=16.00, caps=[(3.26, 4.55, "Abdullah bhai, aap se ek question hai."), (4.58, 5.34, "Ji, poochein."), (5.36, 7.64, "AI se art banwana *creativity* hai ya *cheating*?"),
                                                   (7.66, 9.90, "Jise nahi aata, woh ise *cheating* kehta hai"), (9.92, 11.95, "aur jise aata hai, woh ise *creativity* kehta hai."), (14.30, 15.95, "Aur ye art aap ko *AI Baithak* sikhata hai.")]),
        ]),
    # 4. Two things the speaker explained during the session (phone clips, room sound)
    "tips": dict(
        tag="SESSION 8 · FROM THE SPEAKER", hook=["2 THINGS WE", "LEARNED AT", "SESSION 8"], end="COME BUILD WITH US",
        segs=[
            dict(src="ph043", a=0.00, b=15.70, head=("1", "PROMPT IN URDU"), label=("OMER RASTGAR", "SPEAKER · SESSION 8"),
                 caps=[(0.00, 4.10, "Agar aap ne English mein prompts nahi dene,"), (4.18, 6.60, "to aap mic mein *Urdu* mein bhi bol sakte hain."), (6.62, 8.80, "“Ye code do, mujhe samajh nahi aa raha.”"),
                       (8.82, 10.30, "Aur wo khud hi *figure out* kar lega."), (10.40, 14.18, "Kyunke is ko Urdu aur different languages aati hain,"), (14.20, 15.65, "to aap *Urdu* bhi bol sakte hain.")]),
            dict(src="ph044", a=176.60, b=183.20, head=("2", "ONE PROMPT, A 3D MODEL"),
                 caps=[(176.90, 179.50, "Yahan ek *simple prompt* daalo,"), (179.60, 181.60, "bas, ek *3D model* aa jayega.")]),
        ]),
}
