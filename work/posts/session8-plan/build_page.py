"""Builds the review page for the Session 8 content plan: web/index.html (published as an artifact with web/v, web/p, web/c).
Captions live here so the page and the posting notes stay in one place."""
import os, re, json, html
HERE = os.path.dirname(os.path.abspath(__file__))
sym = json.loads('"' + re.search(r'window\.LOGO_SYMBOL="(.*)";?\s*$', open(os.path.join(HERE, "../../video/s8-colabs-recap/logo.js")).read(), re.S).group(1) + '"')
TAGS = "#AIBaithak #BeyondVibeCoding #Session8 #KarachiTech #AICommunity #BuildWithAI #LearnAI #TechCommunityPakistan #Colabs #FreeAICommunity"
POSTS = [
 dict(id="team", kind="carousel", n=17, day="Post 1", when="Tomorrow", title="The people behind Session 8", form="Carousel · 17 slides · 1080×1350",
      note="One team member per slide, picked by matching each person in the team group photo to their portrait. Please check that everyone shown is on the team and that nobody is missing. Names and roles can be added to each slide if you send them.",
      caption="The people behind a successful Session 8. 🧡\n\nA session like Beyond Vibe Coding doesn't run itself. These are the people who planned it, set up the room, ran the mic, shot the photos, helped at every laptop and stayed back to pack up.\n\nSwipe to meet the team, and say thanks to them in the comments. 👇\n\nAnd to everyone who showed up and built with us: this community is free, in person, and growing because of you.\n\n" + TAGS),
 dict(id="reactions", kind="reel", len="0:57", day="Post 2", when="This week", title="What they said about Session 8", form="Reel · attendee and speaker reactions",
      note="Four voices from the banner interviews: three attendees and the speaker. Subtitles are in the speakers' own words (Roman Urdu and English).",
      caption="First session for some. Not the last. 🧡\n\nWe asked people what they thought of Session 8: Beyond Vibe Coding. They built a game, pitched it, met new people and left wanting more.\n\nThank you to everyone who came, and to our speaker Omer Rastgar for teaching and learning with us.\n\nWant in for the next one? Follow @ai_baithak. It's free.\n\n" + TAGS),
 dict(id="voxpop", kind="reel", len="0:31", day="Post 3", when="Next week", title="AI art: cheating ya creativity?", form="Reel · walk-around question",
      note="Saad asks four people the same question; a score counter keeps track on screen. The last answer is subtitled in English from an automatic transcript, so check that one closely.",
      caption="AI se art banwana: cheating hai ya creativity? 🤔\n\nWe walked around Session 8 and asked. Three said creativity. One said it depends.\n\nAap kya kehte hain? Comment mein batayein. 👇\n\n" + TAGS),
 dict(id="skit", kind="reel", len="0:16", day="Post 4", when="Next week", title="Creativity ya cheating: the answer", form="Reel · short skit",
      note="The scripted take from the DJI camera. There are four takes in the folder; this is the cleanest one. Works well a day or two after the vox pop.",
      caption="“Jise nahi aata, woh ise cheating kehta hai. Jise aata hai, woh ise creativity kehta hai.” 😄\n\nAur ye art aap ko AI Baithak sikhata hai. Free. In person. In Karachi.\n\nFollow @ai_baithak for the next session.\n\n" + TAGS),
 dict(id="tips", kind="reel", len="0:25", day="Post 5", when="Next week", title="2 things we learned at Session 8", form="Reel · from the speaker · collab with Omer",
      note="Two short explanations from the phone clips. This is room sound, not a clip-on mic, so the voice is echoey and only the clearest parts were usable. Tag or invite Omer Rastgar as a collaborator when posting.",
      caption="2 things Omer Rastgar taught us at Session 8. 🎤\n\n1. You don't need perfect English to prompt. Speak to it in Urdu and it will figure it out.\n2. One simple prompt can give you a 3D model.\n\nThis is what Beyond Vibe Coding looked like: real tools, built live, explained simply.\n\nThank you @[Omer's handle] for an amazing session. 🙌\n\n" + TAGS),
]
def media(p):
    if p["kind"] == "carousel":
        slides = "".join('<img class="slide" loading="lazy" src="c/%02d.jpg" alt="Slide %d of %d" width="1080" height="1350">' % (k, k, p["n"]) for k in range(1, p["n"] + 1))
        return '<div class="car"><div class="track" id="track" tabindex="0" aria-label="Carousel slides">%s</div><div class="carnav"><button type="button" id="prev" aria-label="Previous slide">←</button><span id="pos">1 / %d</span><button type="button" id="next" aria-label="Next slide">→</button></div></div>' % (slides, p["n"])
    return '<video id="v-%s" src="v/%s.mp4" poster="p/%s.jpg" controls playsinline preload="none" aria-label="%s"></video>' % (p["id"], p["id"], p["id"], html.escape(p["title"]))
plan = "".join('<a class="step" href="#%s"><span class="d">%s</span><b>%s</b><span class="w">%s · %s</span></a>' % (p["id"], p["day"], html.escape(p["title"]), p["when"], "Carousel" if p["kind"] == "carousel" else "Reel " + p["len"]) for p in POSTS)
secs = ""
for p in POSTS:
    secs += '''<section id="%s"><div class="wrap post %s"><div class="media">%s</div><div class="info"><p class="eyebrow">%s · %s</p><h2>%s</h2><p class="form">%s</p><p class="note">%s</p>
<div class="capbox"><div class="caphead"><span>Caption</span><button type="button" class="copy" data-for="cap-%s">Copy</button></div><pre id="cap-%s">%s</pre></div></div></div></section>
''' % (p["id"], p["kind"], media(p), p["day"], p["when"], html.escape(p["title"]), p["form"] + (" · " + p["len"] if p.get("len") else ""), html.escape(p["note"]), p["id"], p["id"], html.escape(p["caption"]))
page = r'''<title>Session 8 content plan</title>
<meta name="claude:viewport-fit-sides" content="cover">
<meta name="claude:search" content="AI Baithak's posting plan after Session 8: a team carousel and four reels (reactions, a cheating-or-creativity vox pop, a short skit and speaker tips), each with its caption ready to copy and a suggested posting order. Dark page with orange accents; play the reels and swipe the carousel on the page.">
<link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Anton&family=Poppins:wght@400;500;600;800&display=swap">
<style>
/* Layout: a five-step posting order up top, then one band per post: media on the left, caption and notes on the right. */
:root{
  color-scheme:dark;
  --ink:#0D0D0D; --panel:#17140f; --line:#2c2620; --orange:#F7941D; --cream:#F4EFE4; --mute:#a89f90;
  --display:'Anton','Poppins',system-ui,sans-serif; --body:'Poppins',system-ui,-apple-system,'Segoe UI',sans-serif;
}
body{background:var(--ink);color:var(--cream);font-family:var(--body);font-size:15px;line-height:1.55}
.wrap{max-width:1080px;margin:0 auto;padding-left:max(16px,env(safe-area-inset-left,0px));padding-right:max(16px,env(safe-area-inset-right,0px))}
header .wrap{padding-block:36px 26px;display:flex;flex-direction:column;gap:16px}
.logo{width:150px;height:auto;color:var(--cream);display:block}
h1{font-family:var(--display);font-weight:400;font-size:clamp(40px,8vw,72px);line-height:1;margin:0;text-transform:uppercase;text-wrap:balance}
h1 em{font-style:normal;color:var(--orange)}
.lede{margin:0;max-width:64ch;color:var(--mute)}
.plan{display:grid;grid-template-columns:repeat(5,minmax(0,1fr));gap:10px;margin-top:6px}
.step{display:flex;flex-direction:column;gap:4px;text-decoration:none;color:var(--cream);background:var(--panel);border:1px solid var(--line);border-radius:12px;padding:12px 14px;min-width:0}
.step:hover,.step:focus-visible{border-color:var(--orange);outline:none}
.step .d{font-size:12px;font-weight:600;letter-spacing:.12em;text-transform:uppercase;color:var(--orange)}
.step b{font-weight:600;font-size:14px;line-height:1.3}
.step .w{font-size:12px;color:var(--mute)}
section{border-top:1px solid var(--line);scroll-margin-top:12px}
.post{padding-block:40px;display:grid;grid-template-columns:minmax(0,340px) minmax(0,1fr);gap:32px;align-items:start}
.post.carousel{grid-template-columns:minmax(0,420px) minmax(0,1fr)}
.media{min-width:0}
video{display:block;width:100%;max-width:100%;aspect-ratio:9/16;background:var(--panel);border-radius:14px;object-fit:cover}
video:focus-visible,.track:focus-visible{outline:2px solid var(--orange);outline-offset:3px}
.track{display:flex;overflow-x:auto;scroll-snap-type:x mandatory;border-radius:14px;background:var(--panel);scrollbar-width:none}
.track::-webkit-scrollbar{display:none}
.slide{flex:0 0 100%;width:100%;height:auto;aspect-ratio:4/5;object-fit:cover;scroll-snap-align:start;display:block}
.carnav{display:flex;align-items:center;justify-content:center;gap:16px;margin-top:10px;font-size:13px;color:var(--mute);font-variant-numeric:tabular-nums}
.carnav button,.copy{font:600 13px var(--body);color:var(--cream);background:transparent;border:1px solid var(--line);border-radius:999px;padding:6px 14px;cursor:pointer}
.carnav button:hover,.copy:hover,.carnav button:focus-visible,.copy:focus-visible{border-color:var(--orange);color:var(--orange);outline:none}
.info{display:flex;flex-direction:column;gap:12px;min-width:0}
.eyebrow{margin:0;font-size:12px;font-weight:600;letter-spacing:.14em;text-transform:uppercase;color:var(--orange)}
h2{margin:0;font-family:var(--display);font-weight:400;font-size:clamp(28px,4.4vw,40px);line-height:1.05;text-transform:uppercase;text-wrap:balance}
.form{margin:0;font-size:13px;color:var(--mute);letter-spacing:.04em}
.note{margin:0;max-width:62ch}
.capbox{border:1px solid var(--line);border-radius:12px;background:var(--panel);overflow:hidden}
.caphead{display:flex;align-items:center;justify-content:space-between;padding:8px 10px 8px 14px;border-bottom:1px solid var(--line);font-size:12px;font-weight:600;letter-spacing:.12em;text-transform:uppercase;color:var(--mute)}
pre{margin:0;padding:14px;white-space:pre-wrap;overflow-wrap:anywhere;font:400 14px/1.55 var(--body);color:var(--cream)}
.check{border-top:1px solid var(--line)}
.check .wrap{padding-block:32px 48px;display:flex;flex-direction:column;gap:10px}
.check h3{margin:0;font-family:var(--display);font-weight:400;font-size:26px;text-transform:uppercase}
.check ul{margin:0;padding-left:20px;max-width:70ch;color:var(--mute);display:flex;flex-direction:column;gap:6px}
@media (max-width:820px){ .plan{grid-template-columns:1fr 1fr} .post,.post.carousel{grid-template-columns:1fr} .media{max-width:380px} }
</style>
<svg width="0" height="0" style="position:absolute" aria-hidden="true"><defs>__SYM__</defs></svg>
<header><div class="wrap">
  <svg class="logo" viewBox="0 0 2807 880" role="img" aria-label="AI Baithak"><use href="#lg"/></svg>
  <h1>Session 8 <em>content plan</em></h1>
  <p class="lede">Five posts from the Session 8 footage, in a suggested posting order: one team carousel and four reels. Each has its caption ready to copy. The files here are web-size copies for review; post the full-quality files sent in the chat.</p>
  <div class="plan">__PLAN__</div>
</div></header>
<main>__SECS__</main>
<div class="check"><div class="wrap">
  <h3>Before posting</h3>
  <ul>
    <li>Subtitles were written from an automatic transcript and have not been checked by ear. Watch each reel once with sound and tell me any line that is wrong.</li>
    <li>The team carousel was put together from the team group photo. Confirm everyone shown is on the team.</li>
    <li>Add Omer Rastgar's Instagram handle to the speaker-tips caption, or invite him as a collaborator.</li>
    <li>The posting days are suggestions; the order matters more than the dates.</li>
  </ul>
</div></div>
<script>
const vids=[...document.querySelectorAll('video')];
vids.forEach(v=>v.addEventListener('play',()=>vids.forEach(o=>{ if(o!==v) o.pause(); })));
const track=document.getElementById('track'), pos=document.getElementById('pos'), total=track.children.length;
const idx=()=>Math.round(track.scrollLeft/track.clientWidth);
const go=i=>track.scrollTo({left:Math.max(0,Math.min(total-1,i))*track.clientWidth,behavior:'smooth'});
track.addEventListener('scroll',()=>{ pos.textContent=(idx()+1)+' / '+total; },{passive:true});
document.getElementById('prev').addEventListener('click',()=>go(idx()-1));
document.getElementById('next').addEventListener('click',()=>go(idx()+1));
track.addEventListener('keydown',e=>{ if(e.key==='ArrowRight'){ e.preventDefault(); go(idx()+1); } if(e.key==='ArrowLeft'){ e.preventDefault(); go(idx()-1); } });
document.querySelectorAll('.copy').forEach(b=>b.addEventListener('click',()=>{ const el=document.getElementById(b.dataset.for), done=()=>{ b.textContent='Copied'; setTimeout(()=>{ b.textContent='Copy'; },1600); };
  const pick=()=>{ const r=document.createRange(); r.selectNodeContents(el); const s=getSelection(); s.removeAllRanges(); s.addRange(r); b.textContent='Selected'; setTimeout(()=>{ b.textContent='Copy'; },1600); };
  try{ navigator.clipboard.writeText(el.textContent).then(done,pick); }catch(e){ pick(); } }));
</script>
'''
open(os.path.join(HERE, "web", "index.html"), "w", encoding="utf-8").write(page.replace("__SYM__", sym).replace("__PLAN__", plan).replace("__SECS__", secs))
print("page written", len(page))
