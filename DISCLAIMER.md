# DISCLAIMER

> ## 🚨 THE HUGE ASS DISCLAIMER 🚨
>
> **Most of the code in this repository was written in collaboration with
> AI tools**, for **my own personal use**, in **my own personal time**, on
> **my own personal repos**, for **my own personal reasons**.
>
> If that offends you — if the mere existence of AI-assisted code in a
> stranger's personal repo has genuinely gotten under your skin — please,
> as a treat: go touch some grass, make some coffee, eat some ice cream,
> whatever it takes. Redirect that energy into literally anything else.
> Being mad at what a random person on the internet does in their own
> personal life, on their own personal time, in their own personal repo,
> is not a good use of the one life you get. Perhaps some grass-touching
> will do ye some good.

### An open letter to whoever's about to open an issue asking "is this AI??"

Yes.

That's it, that's the disclaimer. You can go now.

Still here? Fine. Let's actually do this.

## Yes, I Use AI

I write code with Claude. Sometimes Opus, sometimes Sonnet, whatever's not
having a bad day. I use it to scaffold, to refactor, to catch the dumb bug
I've been staring at for 40 minutes, to write the skill docs in this very
repo. If that's a dealbreaker for you, the back button is free and
frictionless. Use it.

## Yes, I've Actually Done This For a Living

I've worked in software engineering. Professionally. For money. For
probably longer than a fair number of people who are going to slide into
my repo's issues going "slop slop slop 🤖🤖🤖" like a broken smoke detector.
I've shipped things, broken production, had Slack start chirping like a
hungry cat at 3 AM, and fixed it before coffee. I am not a tourist who found a chatbot last Tuesday. I know
what the code does. I read every diff. The AI is a tool in the loop, not
the loop.

## And No, I Genuinely Do Not Give a Fuck

Not in the "I'm too cool to care" way. In the "I have shipped enough real
software to know this argument is mostly vibes" way. Keep reading, that's
the actual point.

## Nobody Cares How The Bug Got Fixed

Here's a harder truth, and I want you to sit with it: if a clanker reads
a stack trace and a diff and finds the bug you'd have spent 20 fucking
hours manually debugging — in under an hour — those 20 hours don't mean
jack squat. Not to the Slack channel that finally shut up. Not to the customer
whose checkout works again. Not to your manager. Not to production.

Production does not hand out points for suffering. It does not care about
the noble, candlelit, artisanal struggle of a human staring at logs deep
into the night out of sheer principle. Production cares about exactly one thing:
**is the bug fixed and are things back to normal.** That's the whole
scoreboard. Whether the fix was written by a human, a baboon, a raccoon
committee, or some silicon guzzling water and electricity to guess the
next token — nobody who depends on that system cares, and neither should
you.

## The Big Reveal Nobody Wants to Hear

Here's the thing that's going to ruin the narrative for the purists:

**Humans write shitty code in production too. All the time. Constantly.
Right now, as you read this.**

If your mental model of "real" software engineering is platinum-clad,
100%-covered, hexagonally-architected, every-abstraction-perfectly-sound
craftsmanship handed down from the mountain by senior engineers who never
once copy-pasted from Stack Overflow at 11 PM — I regret to inform you
that you have never actually worked in this industry. You've read about
it in a blog post. Possibly one written by someone selling a course.

The real thing is duct tape, `// TODO: fix this properly`, a config file
nobody's touched since 2019 because everyone's scared of it, three
different date-parsing utilities in the same repo, and a critical service
that runs because everyone's collectively agreed not to look at it too
hard. That's not the AI-slop era. That's every era. That's the whole
history of shipped software. Human-written, artisanal, small-batch, and
absolutely held together with duct tape and best wishes.

AI didn't invent bad code. AI just made it faster to produce code at all —
good, bad, or otherwise — and now the bad code is easier to point at, so
it gets a name. "Slop." Cute. The unnamed human version has been running
your bank's backend for thirty years.

Don't believe me? Go read some real, load-bearing, been-in-production-
for-decades source. Go read a C standard library's `printf` implementation
and look at the format-string state machine held together by decades of
"well it has to also do THIS now." Go read the history of the Linux USB
subsystem and the sheer volume of per-device, per-vendor quirks and
workarounds bolted on because hardware manufacturers lied about spec
compliance. Or go read `vkd3d-proton` — the project translating Direct3D
12 to Vulkan so Windows games run on Linux — and watch grown engineers
build genuinely BONKERS workarounds to jump through hoops between a
broken driver, a game engine's undocumented assumptions, and whatever a
specific GPU vendor's silicon decided "spec compliant" means that week.

None of that is pretty. Not by a long shot. It is ugly, load-bearing,
duct-taped, hard-won, and it works — because that's what shipping software
actually looks like once real hardware and real users get involved.
Humans made imperfect things. Surprise, Batman.

## So Here's My Actual Challenge

If you're the type who's about to comment "this is just AI slop" on
something in this repo: cool, show me yours.

Show me your code. Show me it's cleaner, more correct, better tested, and
better architected than what I ship with Opus and actual direction —
actual review, actual architectural decisions, actual taste applied on
top of the model's output, not just "type a prompt and pray."

If you can do that — genuinely, not hypothetically — I'll take the
critique seriously, buy you a coffee, and mean it.

If you can't, then respectfully: sod off, and go enjoy your own pristine,
unadulterated, 100% human-written slop, held together with duct tape and
best wishes same as everyone else's.

And here's a bet for the road: come back and yell "slop" at me again in
20 years, after you've shipped a real production system that real people
depend on, gotten dragged out of bed in the middle of the night because
of it, and fixed something
ugly just to make the bleeding stop. I'd put money on you not caring anymore about the
soul and purity of human-written code by then either. You'll just want
the ATM to work. You won't ask who wrote the fix or how. Harsh, yes. But
that's the job. We are not living in fantasyland.

---

*This message was drafted with AI assistance, reviewed by a human who has
in fact shipped production software, and contains zero apologies.*
