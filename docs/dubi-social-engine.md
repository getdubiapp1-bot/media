# Dubi Social Engine: the autonomous workflow, v2

*How @getdubi on TikTok and Instagram runs itself: daily research, production, a three-gate review, testing, publishing and learning. Conor's time is capped at about 1 hour a month. Run it the way a top social media manager would: every post earns its slot, every number has a decision attached, and the account becomes the clear owner of one idea.*

## The one idea everything serves

**Dubi is the app that tracks you, not them.** Every post either makes a jealous person feel seen ("same") or turns the 2 a.m. spiral into something funny and sendable. It then lands on relief: the fear was filed, and it didn't happen. The engine optimizes for **sends** and judges a series only by **trials per 1,000 views**.

Organic-feeling never means fake. The account is openly Dubi's. Scripted cases say "dramatized." There are no persona accounts, no invented users, and no AI-generated realistic people.

## The three gates (every post, in this order)

A post has to pass each gate before the next one is scored. A post that fails Distribution never ships, however well it positions the brand. A post that passes Distribution but fails Qualification is worse than no post: it buys the wrong audience, and the algorithm then keeps serving the account to them.

### Gate 1: Distribution — would the algorithm push this?
| Check | Pass standard |
|---|---|
| Hook | Readable on mute in ≤2 s; on-screen text, first frame and voiceover say the same thing |
| Clarity | One subject, one question, no setup before the tension |
| Retention | The payoff is held to the end; nothing over ~20 s unless every beat earns it; loops cleanly |
| Shareability | One obvious person to send it to ("the friend who reads your 2 a.m. drafts") |
| Native feel | Looks phone-made, with platform-native text styles and a different first frame per platform |
| Cropped-name test | Still worth sending with the Dubi name removed |

### Gate 2: Qualification — does this attract the right people?
**Who we want:** adults (18–34 core) in relationships who are *the jealous one*. They know it, they're a little embarrassed by it, and they want to stop.

**Who we screen out**, because they bring junk installs, refunds, bad comments and wrong-audience training:
- **Snooping *methods*, not snoopers.** Checkers are a core audience: people who look at a partner's location, following list or phone because they're anxious are exactly who Dubi is for, and the content should speak straight to them ("checked their location 6 times tonight?") and offer the better alternative. What gets rejected is content that teaches or rewards the checking ("how to see who he's texting," "catch a cheater"), because it attracts people shopping for a spy tool or trying to control a partner, and it breaks the brand promise.
- **Gender-war audiences.** Partner-blaming verdicts get reach from people who want a fight, not a fix.
- **Teens.** No school settings, no high-school relationship scenarios; adult framing throughout.
- **Builders and founders.** "I built this app with Claude" content gets reach from other builders, not jealous partners. It belongs on Conor's personal account (see *Founder lane*), never @getdubi.
- **Pure meme tourists.** If a joke would work with any brand at the end, it qualifies no one.

**The test:** would the person who comments "this is literally me" also be a plausible Dubi subscriber? The comment section is the audit. "This is me / sending to my bf" means qualified. "Drop the app to check his phone" or "men are trash" means unqualified, and the Analyst flags the hook.

### Gate 3: Positioning — does this make Dubi the owner of its niche?
| Check | Pass standard |
|---|---|
| The stance | Takes the anti-sleuthing side: the fear goes on *your* record, the partner is never surveilled |
| Owned language | Uses at least one brand phrase until viewers repeat it back: "draft jail," "your own receipts," "it didn't happen," "tracks you, not them," "Stop snooping. Start trusting." |
| Series recognition | Recognizable as a Dubi series in the first second (template, voice, colour of the 2 a.m. world) |
| Authority without diagnosis | Smart and specific about jealousy, but never labels attachment styles or promises therapy outcomes |
| Product truth | Shows the real app at the relief beat (filing, Draft jail, the morning grade, the record dots) |

**Scoring.** The Critic scores each gate 1–5 per check. Distribution must average ≥4, Qualification ≥4 with no single check under 3, and Positioning ≥3.5. A variant that fails goes back to the Producer once with the Critic's notes. If it fails again, the slot is filled from the evergreen backlog. Every score is written to the Post Log, so the Strategist can later check whether the Critic's predictions matched reality and retune it.

**Hard rejects (any gate):** partner labels ("avoidant," "narcissist"). Checking a real partner shown as a use case. No "dramatized" on a scripted case. AI-generated realistic people or scenes. A price without renewal terms. Copy implying the viewer has a condition. Named competitor apps.

## The stack

| Layer | Tool | Job |
|---|---|---|
| Brain | Google Drive (connected) | Post Log, Hook Bank, Comment Bank, Trend Board, Experiment Log, Watchlist, asset library |
| Publishing + analytics | Metricool MCP (custom connector: `https://ai.metricool.com/mcp`; Starter plan or above) | Schedules TikTok video and photo carousels and IG Reels, carousels and **Trial Reels**; best-time slots; per-post analytics; competitor tracking |
| Retention data | Instagram Insights via Metricool | Reels skip rate (viewers gone in the first 3 s), average watch time, share rate, retention chart |
| Trend data | Metricool competitors (IG), vidIQ (TikTok and IG outliers), TikTok Creative Center (hashtags), Reddit | What's rising, which formats are over-performing for whom |
| Revenue truth | RevenueCat API + onboarding "how did you hear about us" | Trials and payers by source and post date |
| Agents | Claude scheduled tasks | Each loop runs as its own scheduled task in a fresh session that reads and writes Drive |

**Platform limits the engine plans around:**
- Instagram Trial Reels need **1,000+ followers**, and there is a daily cap on API-posted trials.
- TikTok captions via API can't contain line breaks.
- TikTok auto-publish only supports Top 100 trending sounds; anything else needs a 20-second manual finish that Metricool prompts by push notification.
- Metricool's competitor tracking covers Instagram but not TikTok, so TikTok competitor research comes from vidIQ and the watchlist.

## The test lab: never launch an untested hook to your followers

A professional SMM doesn't spend the main feed on guesses. The engine runs a **two-stage test**.

**Stage 1, the cold test.**
- *Before 1K IG followers:* TikTok is the lab. It ranks each post on its own performance regardless of follower count, so every new hook debuts there first.
- *After 1K IG followers:* every new hook also runs as an Instagram Trial Reel, shown only to non-followers, with manual graduation.

**Stage 2, promotion.** A variant that clears the account's median skip rate and share rate in its first 24 hours graduates. On IG it is shared to followers. On TikTok its winning hook is re-cut for the IG main feed and queued as a sequel.

**Variant discipline.** Each test changes **one** thing: the first frame, the hook line, the length, or the reveal moment. Three hook variants of the same body run across 3 days, never all at once. The Experiment Log records the hypothesis, the variable, the result, and what changes next.

## The loops

### 1. Trend Scout (daily, 6 a.m.)
- Pulls rising hashtags from TikTok Creative Center, outlier videos from vidIQ in relationships and dating, top posts from Metricool-tracked IG competitors, and the last 24 hours from a 30-creator watchlist.
- Mines Reddit relationship and anxious-attachment threads for new phrases people use about jealousy.
- Scores each find on the **Trend Board** against all three gates *before* it's produced. A trend that's hot but unqualifiable (a loyalty-test trend built on spying, say) is marked **INVERT-ONLY**: Dubi may post only the inverted version ("the test, but I ran it on myself") or skip it.
- Finds that score high on all three gates with a shelf life under 72 hours are marked **HOT** and jump the production queue.

### 2. Gap analysis (weekly, Sunday)
Per Metricool's own guidance, gaps matter more than benchmarks. The agent ranks competitor and watchlist posts by interactions, then asks what formats and angles are working for them that Dubi hasn't tried, and where they're absent and Dubi can own the space. The output is 5 ranked ideas for the Strategist.

### 3. Producer (daily)
- Makes **3 variants of each post** for the day's slots from the week's brief, Hook Bank, Comment Bank and HOT trends.
- Renders everything in code from Dubi's templates: dark-mode text threads, Notes lists, "Delulu or valid?" carousels, Draft jail loops, morning-grade reveals from real app screen recordings, and cuts of Conor's monthly B-roll with burned-in captions.
- Each platform gets its own first frame and native export.

### 4. Critic (separate agent that hasn't seen production) — always on, never skipped
Applies the three gates above, in order, picks the winner, and writes the scores and one-line notes to the Post Log. Conor wants this voice **super active**: it reviews every post, every batch and every weekly brief, and it says plainly what's weak.
- **2-second legibility rule:** if slide 1 doesn't make sense to a stranger with no context in two seconds, it's cut, however clever it is. (Origin: the bird-theory and work-friend posts in batch 1, which Conor flagged as not immediately legible.)
- **Punchline held:** any list or Notes post saves its payoff for the last slide.
- The Critic's notes go to Conor alongside every batch for approval.

### 5. Publisher
Schedules via Metricool at best-time slots: new hooks as cold tests (TikTok, or IG Trial Reels after 1K), proven hooks to the main feeds. Cadence is 6–7 TikToks and 5 IG posts a week, plus up to 1 IG Trial Reel a day once eligible.

### 6. Retention doctor (24 h after each post)
Reads the numbers like an editor and prescribes one fix:
| Symptom | Diagnosis | Prescription for the next variant |
|---|---|---|
| High skip rate, decent watch time | First frame or cover is losing people | New first frame; keep the body |
| Low skip rate, low watch time | Hook works, middle sags | Cut the middle by 30%; move the reveal earlier |
| Good watch time, low shares | Entertaining but not sendable | Rewrite toward one specific recipient; sharpen the send line |
| Good shares, few profile visits | Fun, but the brand is invisible | Strengthen the relief beat and the caption search line |
| Good everything, unqualified comments | Wrong audience | Retire the angle, even if it went viral |

Losers are re-cut as new variants, never reposted as duplicates.

### 7. Pulse check and breakout protocol (2 h and 24 h)
- **At 3× the account median in the first 2 hours:** reply videos to the 3 best *qualified* comments within 12 hours, a sequel within 24 hours, two hook variants queued over the next 3 days, and the post flagged for the Spark Ads gate (10K organic views, per the distribution plan).
- Best comments go to the Comment Bank. Posts are never deleted.

### 8. Strategist (weekly, Monday)
- Ranks series by **trials per 1K views**, then share rate, then skip rate. Raw views come last.
- **Split for the coming week:** 60% exploit, 30% iterate (one variable on a winner), 10% explore.
- **Retunes the Critic:** compares predicted gate scores with real results and adjusts the rubric where it was wrong.
- Writes the brief and sends Conor 5 lines: what won, what died, what's being tested, trials from social, anything that needs him.

### 9. Deep research (monthly)
Covers platform algorithm and policy changes, new native formats, and shifts in the jealousy and relationships niche. It updates this playbook and the Critic's rules.

## The scorecard: one number per gate

| Gate | Leading metric | Lagging metric |
|---|---|---|
| Distribution | Skip rate, average watch time %, share rate | Non-follower reach |
| Qualification | % of comments that self-identify ("this is me," tags a partner or friend), profile-visit rate | **Trials per 1K views**, day-0 cancel rate by source |
| Positioning | Brand phrases repeated in comments, "dubi" mentions | Branded App Store searches (Apple Ads brand impressions), follower growth from series posts |

The **Post Log** stores every metric above per post, alongside the Critic's predicted scores, the series, hook type, format, trend used, and the test stage (cold or main).

## Optional lanes (test, don't assume)

- **Comment-keyword DMs.** "Comment RECEIPTS and we'll send you the 2 a.m. checklist." Only people with real intent comment, so it doubles as a qualification filter. Test on 2–3 posts and watch reach closely, since bait-style CTAs can be demoted. Keep it only if trials per 1K rise.
- **Founder lane (Conor's personal account, not @getdubi).** Build-in-public content ("my app didn't feel premium, so…") attracts builders, investors and press, and positions *Conor*. That is useful for PR and fundraising, but it is a different audience from Dubi's. The same engine can draft it with a separate brief, and it never cross-posts to @getdubi.

## What Conor does

| Task | Time | Why it can't be automated |
|---|---|---|
| Monthly B-roll shoot | 1 h/month | Real founder footage can't be faked, and shouldn't be |
| Finishing trending-sound posts | ~20 s each, a few a week | The API limits music |
| Week 1–2 approvals | One tap each morning | Calibrates the Critic to his taste, then switches to full auto |
| Commenting on other creators' videos | Optional, 10 min/day | A bot doing it breaks TikTok's platform-manipulation rules |

## Rollout

1. **Setup (about 30 min for Conor):** a Metricool account (Starter or above) with @getdubi on TikTok and Instagram connected. Add the Metricool MCP as a custom connector in Claude. Add 10–20 competitor and creator accounts in Metricool's Competitors section. Share a Drive folder. Optionally connect vidIQ and add a RevenueCat API key.
2. **Week 0:** templates, a 30-hook bank tagged by gate, the watchlist, and a 2-week evergreen backlog.
3. **Weeks 1–2:** all loops live, TikTok as the cold-test lab, posts go out after Conor's approval.
4. **Week 3 on:** full auto. Conor gets the Monday summary and breakout alerts only.
5. **At 1K IG followers:** switch on the Trial Reels lab.
6. **Day 45:** cut to the 3 series with the most trials. **Day 60+:** winners feed the creator briefs and Spark Ads, per the distribution plan's go/no-go gates.
