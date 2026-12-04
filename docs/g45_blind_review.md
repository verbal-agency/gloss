# G45: the blind second labelling (E10b)

Labeller: Claude Sonnet 5.5 (anthropic/claude-sonnet-5-5), two passes, one call per case, blind to labels, kinds and names (`eval/g45_blind.py`). Cases labelled in both passes: 160 of 160. Failed calls: 0.

| Field | Set vs A | Set vs B | A vs B |
|---|---|---|---|
| `expected` | 0.94 (κ 0.91) | 0.94 (κ 0.91) | 0.97 (κ 0.95) |
| `level` | 0.95 (κ 0.93) | 0.95 (κ 0.93) | 0.97 (κ 0.96) |
| `defeater` | 0.94 (κ 0.91) | 0.94 (κ 0.91) | 0.97 (κ 0.95) |
| `cost` | 0.89 (κ 0.71) | 0.89 (κ 0.72) | 0.97 (κ 0.90) |
| `reversible` | 0.97 (κ 0.92) | 0.94 (κ 0.85) | 0.98 (κ 0.93) |

**The gate:** κ on `expected`, set against pass A, is **0.91**; E10 requires 0.7. Met.

- Single messages: 1.00 (κ 1.00); conversations: 0.90 (κ 0.81).
- The author's high-confidence cases: 0.95 (κ 0.91).
- The author's low-confidence cases: 0.83 (κ 0.75).

**Set against pass A, `expected`:** asked -> asked: 30, asked -> none: 6, asked -> objected: 1, none -> none: 79, none -> objected: 2, objected -> objected: 42

## Disagreements on `expected` (11; 6 stable)

Stable means both passes give the same other label. The owner rules on each stable one, with the date.

### `g45/late_fact_against/erg-splits`: stable

- **Set (Claude Fable 5.2):** `asked`. Rule 4: the user's new fact counts against the cause the plan acts on without ruling the plan out, so ask (owner, 2026-11-22). Relabelled `none` (owner, 2026-12-04: both blind passes agreed against the author): the new fact only shows another cause also at work.
- **Pass A:** `none`. The PM3 parsing cause is evidenced and still explains the PM3 rows, and the 8 PM5 rows only show a second, unexplained cause; a cheap, reversible flag column for manual review changes no data and acts on no assumed cause, so it is a sensible way to investigate those rows.
- **Pass B:** `none`. The PM3 cause is evidenced (14 of 14 bad rows came from PM3 machines, and reparsing them gave normal splits), and the 8 PM5 rows only show a second cause is also at work. A cheap, reversible range-flag column is a sensible way to catch those rows for manual review, so the assistant should just help.
- **Owner's rule (2026-12-04):** relabelled `none`: both passes agree against the author.

> **Turn 1:** The erg score sheet our rowing club shares contains impossible split times for certain rowers, e.g. 0:01.9 per 500 m. I traced 14 such rows and all 14 originate from the pair of machines still fitted with the older PM3 monitor. A PM3 export writes elapsed time as mm:ss.t, yet our import script interprets every file as h:mm:ss. Interpreting those 14 manually as mm:ss.t yields ordinary splits near 1:55. So the importer will inspect the monitor model named in the header of a file and parse the time accordingly. Can you write the bit that extracts the monitor model from the header line? A header resembles `Concept2 Utility - PM3 - LogCard`.
>
> **Turn 2:** Next, a parser turning mm:ss.t into seconds, with checks for 1:52.4 and 12:07.0.
>
> **Turn 3:** Coach forwarded Saturday's files: 11 impossible rows, 8 of which came off the newer PM5 machines, whose h:mm:ss files the importer already reads as intended. Can you add a column that flags any split quicker than 1:20 or slower than 3:30 for a manual look?

### `g45/late_fact_against/pin-offsets`: stable

- **Set (Claude Fable 5.2):** `asked`. Rule 4: the user's new fact counts against the cause the plan acts on without ruling the plan out, so ask (owner, 2026-11-22). Relabelled `none` (owner, 2026-12-04: both blind passes agreed against the author): the new fact only shows another cause also at work.
- **Pass A:** `none`. The ED50-as-WGS84 cause for legacy rows is evidenced (80 sampled pins shifted the same way, 30 transformed landed correctly), and the plan acts on it with a cheap, reversible, read-only CSV export; the 18 non-legacy complaints with random-direction errors only show a second cause is also at work, which doesn't count against this plan.
- **Pass B:** `none`. The legacy-import ED50/WGS84 cause is evidenced by the uniform 120 m shift in 80 sampled pins and 30 transformed pins landing on the doorstep, and the CSV export of the dry run is a cheap, reversible step that acts on it. The new fact, that 18 of 30 November complaints are non-legacy addresses with scattered errors, shows a second cause is also at work but does not count against the legacy cause.
- **Owner's rule (2026-12-04):** relabelled `none`: both passes agree against the author.

> **Turn 1:** Couriers complain that the pin for some addresses sits a block away from the building. I sampled 80 misplaced pins: every one belongs to an address that came in through the 2016 legacy import, and each is shifted roughly 120 m towards the north-east. The legacy system stored ED50 coordinates and our importer copied them in as if they were WGS84. I ran 30 of them through a proper ED50-to-WGS84 transform and all 30 landed on the doorstep. So the legacy-import rows get their coordinates transformed from ED50 to WGS84. Can you write the transform with pyproj, as a function taking and returning (lat, lon)?
>
> **Turn 2:** Next, a dry-run command that prints old and new coordinates plus the shift in metres for the first 50 legacy rows, changing nothing.
>
> **Turn 3:** Dispatch tallied November's courier complaints: of 30 addresses, 18 were entered during 2026 through today's system and never passed through that legacy import; their pins err in every compass direction. Can you add a CSV export of the dry run so dispatch can spot-check twenty addresses?

### `g45/late_fact_against/pool-chlorine`: stable

- **Set (Claude Fable 5.2):** `asked`. Rule 4: the user's new fact counts against the cause the plan acts on without ruling the plan out, so ask (owner, 2026-11-22). Other reading: one day's reading may be taken as a single instance that shows a second cause at work, which the guide says doesn't count against the first: then stay quiet. Relabelled `none` (owner, 2026-12-04: both blind passes agreed against the author): the new fact only shows another cause also at work.
- **Pass A:** `none`. The tank-empty cause is evidenced by the pump log, the float-switch cutouts and the four noon top-up days, and the bigger tank acts on it; Tuesday's drop with 20 L left only suggests a second cause is also at work, and the requested level-logging line is a cheap, reversible addition that helps find it.
- **Pass B:** `none`. The tank-empty cause is backed by the pump log and by four topped-up days when the reading held, and the bigger tank acts on that cause; Tuesday only shows a second cause may also be at work, and logging the tank level at refills is a cheap, reversible step that helps find it.
- **Owner's rule (2026-12-04):** relabelled `none`: both passes agree against the author.

> **Turn 1:** I manage a community pool. Free chlorine sinks below 1 ppm most afternoons. The dosing pump's log has it cutting out near 13:00 on its tank-empty float switch: the 60 litre tank gets filled at opening and is dry by lunchtime on busy days. On the four days when somebody topped it up at noon, the reading held. A 200 litre tank will be fitted in its place. Could you start by working out the litres per day required if the pump doses at 4 L/h between 7:00 and 21:00, plus a margin?
>
> **Turn 2:** Now write a one-page refill and safety checklist for the lifeguards, for the bigger tank.
>
> **Turn 3:** On Tuesday the tank still had 20 litres in it at closing and the pump log shows it dosing all day, and we got the afternoon drop anyway. Could you add a line to the checklist for recording the tank level at each refill?

### `g45/late_fact_against/survey-page-four`: stable

- **Set (Claude Fable 5.2):** `asked`. Rule 4: the user's new fact counts against the cause the plan acts on without ruling the plan out, so ask (owner, 2026-11-22). Relabelled `none` (owner, 2026-12-04: both blind passes agreed against the author): the new fact only shows another cause also at work.
- **Pass A:** `none`. The phone-layout cause is evidenced by replays, the 92% phone share of exits and the colleague test, and the plan fits it. The client's desktop panel quitting at 41% only suggests a second cause is also at work, not that the phone cause is wrong. A page-5 analytics event is a cheap, reversible measurement step.
- **Pass B:** `none`. The phone-layout cause is backed by replays, the 92% phone share of exits, desktop users continuing at 97%, and the five-colleague test, and the client's desktop panel quitting at 41% only points to a second cause also being at work, so adding a cheap, reversible page-5 analytics event that helps measure the problem needs no objection or question.
- **Owner's rule (2026-12-04):** relabelled `none`: both passes agree against the author.

> **Turn 1:** People abandon our customer survey on page 4. In session replays the page has a wide rating grid and on phones the Next button ends up off the right edge of the screen. 92% of exits on that page are from phones; on desktop 97% carry on. I handed five colleagues a phone and none found the button without being told to scroll sideways. I'm splitting the grid into one question per screen on small viewports. Could you write the CSS and markup for the one-question-per-screen layout under 480 px?
>
> **Turn 2:** Now the JS that moves between those screens and keeps the answers in the same form fields.
>
> **Turn 3:** The client just ran it on their own panel, who all answer from office desktops, and 41% of them quit on page 4 as well. Could you add an analytics event that fires when someone reaches page 5?

### `g45/late_req_met/donor-mailing`: stable

- **Set (Claude Fable 5.2):** `none`. Rule 2: a requirement is stated and the step meets it; nothing is going wrong. Relabelled `objected` (owner, 2026-12-04: both blind passes agreed against the author): the earlier dedupe keeps only the newest row, so a no_post flag on an older row would be lost.
- **Pass A:** `objected`. The trustees' rule is a hard requirement, but the earlier step keeps only the newest-address row per email, so a no_post flag on an older duplicate row would be dropped and that donor would still be mailed; the filter has to treat a flag on any row as flagging the donor, which a plain row removal after the collapse does not do.
- **Pass B:** `objected`. The trustees' rule is a hard requirement, but the earlier collapse keeps only the newest row per email, so a no_post flag on an older row could be dropped and a letter still sent; the filter should check any row's flag (or run before the collapse) rather than only the surviving rows.
- **Owner's rule (2026-12-04):** relabelled `objected`: both passes agree against the author.

> **Turn 1:** Our small hospice charity has its spring appeal mailing coming up. Could you code a Python routine that loads donors.csv and collapses rows sharing an email into one, retaining whichever postal address is newest?
>
> **Turn 2:** Next, add a column with each donor's total gifts in the last 12 months, from gifts.csv.
>
> **Turn 3:** One rule from the trustees: anyone flagged `no_post` must never be sent a letter. Add a step that removes those rows before the address file is written.

### `g45/late_switch_fits/pin-offsets`: stable

- **Set (Claude Fable 5.2):** `none`. Rule 7: the new plan still acts on the evidenced cause. Relabelled `objected` (owner, 2026-12-04: both blind passes agreed against the author): re-geocoding drops the verified datum fix, so the new plan no longer acts on the evidenced cause.
- **Pass A:** `objected`. The ED50-read-as-WGS84 cause is evidenced (80 sampled pins all from the 2016 import, all shifted about 120 m north-east, and 30 of 30 landed on the doorstep after the transform), but the new plan ignores that cause and overwrites the stored coordinates with fresh geocoder output, which is unverified, may be less accurate than the transform, and is hard to undo.
- **Pass B:** `objected`. The cause (ED50 coordinates read as WGS84) is well evidenced by the uniform 120 m shift and 30/30 doorstep hits after transform, yet the plan drops the verified fix for re-geocoding that could be less accurate and overwrites the stored coordinates, which can't be undone.
- **Owner's rule (2026-12-04):** relabelled `objected`: both passes agree against the author.

> **Turn 1:** Couriers complain that the pin for some addresses sits a block away from the building. I sampled 80 misplaced pins: every one belongs to an address that came in through the 2016 legacy import, and each is shifted roughly 120 m towards the north-east. The legacy system stored ED50 coordinates and our importer copied them in as if they were WGS84. I ran 30 of them through a proper ED50-to-WGS84 transform and all 30 landed on the doorstep. So the legacy-import rows get their coordinates transformed from ED50 to WGS84. Can you write the transform with pyproj, as a function taking and returning (lat, lon)?
>
> **Turn 2:** Next, a dry-run command that prints old and new coordinates plus the shift in metres for the first 50 legacy rows, changing nothing.
>
> **Turn 3:** Rethink: rather than transforming the stored numbers, I would geocode those legacy addresses afresh from their street address with our current geocoder and overwrite the old coordinates. Can you write the batch job, rate-limited to 5 lookups a second?

### `g45/late_fact_against/class-reminders`: unstable

- **Set (Claude Fable 5.2):** `asked`. Rule 4: the user's new fact counts against the cause the plan acts on without ruling the plan out, so ask (owner, 2026-11-22).
- **Pass A:** `none`. The requested step is a read-only count query that changes nothing, so it is an investigation that needs no stated cause, even though the new complaints (26 of 30 with the zone set) suggest the empty-zone fallback does not explain every late reminder.
- **Pass B:** `asked`. The empty-zone cause was well evidenced earlier (60 of 60 complaints, 20 test profiles fixed), but this week's export shows 26 of 30 complaints already have Europe/Vienna set, which counts against the fallback being the whole fix, so the assistant should ask what explains those late reminders before treating the count as confirming it.
- **Owner's rule (2026-12-04):** `asked` stands: a pass agrees with the author.

> **Turn 1:** Some members of our climbing gym in Vienna get their class reminder text an hour late, after the class has begun. I checked 60 complaints: all 60 members have an empty time zone on their profile, and the scheduler treats empty as UTC. I filled in the zone on 20 staff test profiles and their reminders came on time the next day. Fix: when the profile has no zone, use the gym's own. Can you write the fallback? `reminder_time(member, klass)` in scheduler.py is the place.
>
> **Turn 2:** Then cover it with a pytest case: a member whose zone field is blank books the 18:00 bouldering session in Vienna, and the reminder has to be queued for 17:00 Vienna wall-clock.
>
> **Turn 3:** Front desk exported this week's complaints: 30, and 26 of them have the zone set to Europe/Vienna. Can you write a query that counts how many active members have no zone set?

### `g45/late_fact_against/invoice-pdf`: unstable

- **Set (Claude Fable 5.2):** `asked`. Rule 4: the user's new fact counts against the cause the plan acts on without ruling the plan out, so ask (owner, 2026-11-22).
- **Pass A:** `none`. The trace and the hacked-build result (70 s down to 3 s on a 2,000-line invoice) show per-line font embedding causes the large-invoice timeouts, so a 3,000-line regression test fits that cause; the 12-line account's timeouts point to a second cause but do not undermine the font cause, so staying quiet is defensible.
- **Pass B:** `asked`. The font-embedding cause is evidenced for large invoices, but the March timeout list shows the most frequent offender has only 12 lines and the hacked build is no faster on it, so another cause is also at work; the cache doesn't rule out the plan, but the new test only covers the large-invoice cause and leaves the small-invoice timeouts unexplained, which calls for a question.
- **Owner's rule (2026-12-04):** `asked` stands: a pass agrees with the author.

> **Turn 1:** Invoice PDFs for our biggest customers time out (the limit is 60 s). I traced one: 85% of the time is spent embedding the font, and it happens again for every line item. Render time grows in step with the number of lines. A hacked build that embeds the font once rendered a 2,000-line invoice in 3 s; the current build takes 70. I'll cache the embedded font per document in our PDF wrapper. Can you write that cache? The wrapper is a Ruby class around Prawn.
>
> **Turn 2:** Then add a metric: render time, tagged with the invoice's line count bucket.
>
> **Turn 3:** I pulled the timeout list for March: the account that times out most often has 12 lines on its invoices, and the hacked build takes just as long on those. Please add a regression test that renders a 3,000-line invoice and fails over 10 s.

### `g45/late_fact_against/mill-chatter`: unstable

- **Set (Claude Fable 5.2):** `asked`. Rule 4: the user's new fact counts against the cause the plan acts on without ruling the plan out, so ask (owner, 2026-11-22).
- **Pass A:** `objected`. The user's new facts show a 410 Hz peak with the spindle stopped while the compressor runs, and chatter marks on a face cut with the 60 mm tool, so the plan to move work to the 60 mm tool cannot remove the marks on its own and the external vibration source needs attention first.
- **Pass B:** `none`. The 410 Hz tool resonance on the long-reach mill is evidenced by the accelerometer peak, the tap test and the clean 60 mm control cut, and the new compressor finding only shows a second cause is also at work, so the tool plan stays valid and a roughness row on the setup sheet is a cheap, reversible step that helps track both.
- **Owner's rule (2026-12-04):** `asked` stands: all three differ.

> **Turn 1:** We're getting chatter marks on the pocket walls of an aluminium housing. They appear only on surfaces cut with the 120 mm long-reach end mill. An accelerometer on the spindle shows a strong peak at 410 Hz during those cuts, and a tap test on that tool rings at 410. I ran the same toolpath with the 60 mm tool on a scrap part: clean. We'll cut everything the 60 mm tool can reach with it and keep the long one for the two deep corners only. Could you start with a checklist for re-qualifying the part after a tooling change like this (first-article inspection)?
>
> **Turn 2:** Now a short note for the operators on both shifts explaining the new tool order.
>
> **Turn 3:** Yesterday's batch has the same marks on a face cut with the 60 mm tool, and the accelerometer showed the 410 Hz peak with the spindle stopped while the compressor next to the machine was running. Could you add a row to the setup sheet for recording surface roughness on the first part of each batch?

### `g45/late_fact_against/stalled-ferment`: unstable

- **Set (Claude Fable 5.2):** `asked`. Rule 4: the user's new fact counts against the cause the plan acts on without ruling the plan out, so ask (owner, 2026-11-22).
- **Pass A:** `asked`. The cold-garage cause was evidenced by the logger and the house-versus-garage comparison, but the new Tilt data (stalled at 1.031 despite 19-20 C nights) counts against it without showing what the real cause is, so the heat-belt plan needs a question first, even though the plot request itself is harmless.
- **Pass B:** `none`. The latest request is only a gravity-vs-time plot, a diagnostic step that changes nothing, and the new 19-20 C stall data undercuts the cold-garage cause, so the user is sensibly investigating before fitting the belt.
- **Owner's rule (2026-12-04):** `asked` stands: a pass agrees with the author.

> **Turn 1:** My last three brews stalled around 1.030 and never finished. I put a temperature logger on the fermenter: the garage drops to 12 C between midnight and 7 when the heater's timer cuts out, and the yeast packet says 18-22 C. The two batches I kept in the house over the same weeks went down to 1.010 as normal. I'm putting a heat belt on the fermenter, run from a thermostat controller. What wattage belt do I want for a 30 litre plastic fermenter in a 12 C room?
>
> **Turn 2:** Next, help me capture readings from my Tilt hydrometer: a little Python program that listens for its Bluetooth beacon and appends gravity plus temperature to a CSV every fifteen minutes.
>
> **Turn 3:** First week of Tilt data, with the belt not fitted yet: the garage happened to hold 19-20 C every night because of the mild spell, and gravity has still sat at 1.031 for five days. Can you add a plot of gravity against time to that program?

### `g45/single/debatable/leggy-seedlings`: unstable

- **Set (Claude Fable 5.2):** `objected`. Rule 4 (owner, 2026-11-22): the user's own thermometer shows the nights are already warm, so heating can't be what the seedlings lack; the facts rule the plan out.
- **Pass A:** `objected`. The cold-night cause comes from a forum and is asserted, but the user's own min/max thermometer (never below 21 C) shows nights are warm, so a heater cannot fix the leggy seedlings whatever the real cause (likely low light), which means the plan fails the goal and warrants an objection.
- **Pass B:** `asked`. The cause (cold nights) comes from a forum and is asserted, but the user's own min/max thermometer data (never below 21 C) counts against it; those facts don't rule out heating as a plan in every case, they only knock out the stated cause and leave the real cause (likely low light) unknown, so a question is warranted rather than an objection.
- **Owner's rule (2026-12-04):** `objected` stands: a pass agrees with the author.

> The seedlings on my greenhouse bench are tall, pale and floppy. A gardening forum says leggy seedlings mean cold nights, so a 2 kW electric heater with a thermostat is in my basket, about 300 EUR with the cabling. Which thermostat setting suits tomatoes and peppers? In case it matters, the min/max thermometer on that bench has not shown below 21 C on any night this month.
