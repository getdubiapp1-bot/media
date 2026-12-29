# App footage (Dubi v2.42, Dec 29)

Screen captures of the real app code (v2.42.0, the build resubmitted to Apple on Dec 29), rendered at iPhone size. They are not iPhone screen recordings: they were captured from the same code that ships to TestFlight, so every word and screen matches the app. There is no status bar.

**Use them only after Conor confirms the app is live** (RUNBOOK). Until then they're for planning and drafting launch posts in `launch/ready/`.

**Demo data is fictional.** The user is "Maya" and the partner is "Jordan". Never present Maya as a real user, never add a face, and never imply a testimonial. The numbers on screen (10 fears you got through, 0 of 5) are Maya's demo history, never a stat about Dubi's users: don't put them in a caption as a claim.

**Formats**
- `c*.mp4`: 1170x2532, 30 fps, H.264, no audio.
- `916/c*.mp4`: the same clips at 1080x1920 for Reels and TikTok, with the screen's own background extended at the sides. Use these for posting.
- `s*.png`: 1170x2532 stills of key frames, for E12 slides and carousels.

**Rules that still apply:** the crisis-adjacent clips (I'm Spiraling, Just Breathe, Hold the Urge) are shown sincerely, never as a joke. Never show checking as paying off. "(dramatized)" stays on scripted posts. No store line until live.

## Clips

| File | Length | What it shows |
|---|---|---|
| c01_write_it_down.mp4 | 18.6 s | 1:45 AM. Today → Write It Down → the fear typed out ("Jordan stopped texting at 9:40. I think he's into someone at the party.") → what you actually know ("He said the party goes till midnight.") → the split: "Here's what's real right now." / "The first is fact. The second is a story." |
| c02_seal_till_morning.mp4 | 6.3 s | From the split: Seal it till morning → "Sealed. Goodnight. At 9:00 AM, see if it's still this loud." |
| c03_morning_check_in.mp4 | 14.3 s | 8:45 AM. "Check in on last night's fear" → How strong is it now? Smaller → Did you check up on them? No → "As far as you know, did it happen?" No → "As far as you know, it was fine." and the proof count (fears you got through) ticking to 10. The best E12 clip. |
| c04_im_spiraling.mp4 | 14.8 s | I'm Spiraling → How loud is it? 8 → "For you, right now: Just Breathe. At 8, your body needs to come down before your thoughts can." → the breathing bubble. |
| c05_hold_the_urge.mp4 | 16.7 s | "I want to check up on them" → Hold the Urge → "open their location" → "Log it. Don't do it." → "Logged. Not acted on." → the 10-minute timer ("Put the phone face down for a minute."). |
| c06_lock_up_a_text.mp4 | 13.7 s | "I want to text them" → "Write it here. Not to Jordan. It's 1:38 AM. Nothing good gets sent at 1:38 AM." → the text typed out → Lock it up → "Locked up. It's released at 9:00 AM." |
| c07_work_through_it.mp4 | 29.0 s | Work Through It, the night version (5 steps): what you're feeling (Scared, Jealous, 8) → what doesn't fit, in your own words → what else could be true → what you'd tell a friend → Now: how sure 60% → 35%, how strong 8 → 4 → "Say it to yourself" and "You don't have to know tonight." |

## Stills

| File | Screen |
|---|---|
| s00_today_night.png | Today at night: "Hey, Maya.", a "New about you" card, your proof (9 fears you got through), Write It Down / I'm Spiraling |
| s01_welcome.png | Welcome: "Trust issues?" / "Dubi is for jealousy, overthinking and the 2 AM spiral. And ultimately, fewer of them." / Private by design |
| s03_split.png | The split: what you actually know vs. the story your brain told you |
| s04_sealed.png | "Sealed." |
| s05_today_morning.png | Today in the morning: "Ready now · sealed last night" |
| s06_checkin_questions.png | The morning check-in questions |
| s07_checkin_answered.png | The check-in, answered (Smaller / No / No) |
| s08_it_was_fine.png | "As far as you know, it was fine." 10 fears you got through |
| s09_today_proof.png | Today after the check-in: your proof, 10 |
| s10_im_spiraling.png | I'm Spiraling: "What's happening?" How loud is it? and the list |
| s11_for_you_8.png | At 8: "For you, right now: Just Breathe" |
| s12_breathe.png | "Breathe with me." |
| s13_hold_the_urge.png | Hold the Urge: "I'm having an urge to…" |
| s14_urge_logged.png | "Logged. Not acted on." |
| s14b_urge_timer.png | The 10-minute timer, 9:54 |
| s15_lock_up_a_text.png | "Write it here. Not to Jordan." with the draft |
| s16_locked.png | "Locked up." |
| s17_work_through_it.png | Work Through It, step 1: "What are you feeling?" |
| s18_you_dont_have_to_know.png | Work Through It, done: 60% → 35%, 8 → 4, "You don't have to know tonight." |

Note: the Lock Up a Text screen's own title still reads "Text Draft Jail". Call the tool "Lock Up a Text" in posts; the app side knows.

Recorder: `audit/rec242.js` in the app chat's workspace (not in this repo). Ask the app chat for new footage when the app changes.
