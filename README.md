# Greg

**A Home Assistant integration that gives your coffee table feelings. Mostly bad ones.**

[![Downloads](https://img.shields.io/github/downloads/WHISTLER-Arc/Greg/total?label=&color=555&logo=data%3Aimage%2Fsvg%2Bxml%3Bbase64%2CPHN2ZyB4bWxucz0iaHR0cDovL3d3dy53My5vcmcvMjAwMC9zdmciIHZpZXdCb3g9IjAgMCAyNCAyNCI%2BPHBhdGggZmlsbD0iI2ZmZiIgZD0iTTEyIDJ2MTAuMmwzLjYtMy42TDE3IDEwbC01IDUtNS01IDEuNC0xLjRMMTIgMTIuMlYyek00IDE5aDE2djNINHoiLz48L3N2Zz4K)](https://github.com/WHISTLER-Arc/Greg/releases)

---

![The real Greg](www/greg/greg_real.jpg)

*Greg's his own character. He was clearly built by the same company that made Marvin, though, and nobody knows why they did it twice.*

---

## How Greg happened

It actually started with a vibration sensor. Something I bought thinking "this'll come in handy for an automation one day," then never used. The plan was to trigger a group of lights by sitting somewhere specific, or maybe banging on my desk. Wasn't useful enough for my setup, so it sat in a drawer collecting dust.

I found it again while tidying up. I wasn't about to bin a basically-new sensor and add to the e-waste pile, but every practical use I looked at just didn't fit my place. Some of them were really clever, too. Still no good for me. So there I was, stuck with a sensor and no purpose for it. Again.

Then I thought, if practical won't work, how about funny? Still useless, just fun. I love a good laugh.

Now, weeks before any of this, I'd been talking friends' ears off about the Marvin film. Then Douglas Adams, then pretty much everything he wrote. I'd never read or heard anything like that humour and narration, and I've loved it ever since. So I'm stood there staring at the sensor on our coffee table, next to the smart speaker we only ever ask for the weather, and it clicked. The automatic doors. That dripping, hopeless voice. I didn't want to copy Marvin himself. That character's already perfect, and it isn't mine to take. I wanted something that felt like it came off the same production line. Same factory, different unit.

Off I went. It started as a pile of automations and helpers. Fragile, fiddly, about 25 lines in total, which gets old fast even for a joke. But I'm stubborn enough not to quit on something silly, so I kept going. The sidebar panel happened because I wanted it dead-easy for someone else to install and laugh at, no DIY-ing a dashboard card afterwards. I didn't even know I needed GitHub at that point. Didn't matter. I was three weeks of evenings deep into something stupid and determined to make it stupidly good.

I'm 46. The learning curve on all of this was near-vertical for me. On my own, doing it properly, I'd have spent years just learning the skills involved before I could even start. Literally years. I didn't have years, and Arc, my AI pair-programmer for the whole build, is the only reason it happened in the time it did. If Greg's a daft idea that hands you a good one, I'll call that a win. Other people's ideas are what helped inspire me to build him in the first place.

I also tend to ramble. Sorry. Arc did try to stop me.

---

## What Greg actually does

Attach a vibration sensor to a surface, point Greg at a speaker, and he'll have something to say about everything going on around him. He watches that sensor and reacts to how busy things get. The more the table gets disturbed, the more wound up he gets.

- **A soft touch.** Someone brushed the table. Greg noticed. Greg always notices.
- **A bit of activity.** Things are happening. Greg is unimpressed.
- **Full chaos.** The whole household's at it. Greg has opinions about all of it.
- **Existential crisis.** Unprompted, roughly every 42 minutes if the room's been active. Greg's been thinking again.
- **Silence.** Twenty minutes of nothing and Greg exhales. Metaphorically. He's a table.

He started life with about 25 lines in total. He's got 250 now, 50 for each reaction, all written in the spirit of Douglas Adams. No direct quotes. Just the same DNA.

<p align="center"><img src="www/greg/greg_judging.png" width="320"></p>
<p align="center"><em>How Greg sees himself. He has seen what you did, by the way.</em></p>

---

## What you'll need

Not much, honestly.

- Home Assistant 2025.1.0 or later
- Any binary sensor that detects vibration. Zigbee, Z-Wave, ZHA, Matter, WiFi, the protocol doesn't matter.
- Any media player with TTS support, so Greg has a voice.

---

## Installing Greg

If I did my job right, this is the easy part.

### Via the Marketplace, or HACS (recommended)

Greg's in the default list either way, so there's no custom repository faff.

**Home Assistant 2026.11 or later.** The store is built in now, as
**Settings > Marketplace**. It isn't in the sidebar, and old `/hacs` links
redirect to it.

**Older than that.** You need [HACS](https://hacs.xyz) installed first, then
open it from the sidebar. The steps below are the same from either one.

1. Search for **Greg**
2. Click **Download**
3. Restart Home Assistant
4. Go to **Settings > Devices & Services > Add Integration** and search for **Greg**

If that button says **Open integration** instead, you already have him.

Already had Greg through HACS before updating to 2026.11? Nothing to do. Home
Assistant adopts what HACS installed, Greg included, the first time it starts.

### Manually (if you'd rather)

1. Copy the `custom_components/greg` folder into your HA `config/custom_components/` directory
2. Restart Home Assistant
3. Go to **Settings > Devices & Services > Add Integration** and search for **Greg**

---

## Setting him up

The setup wizard keeps things simple, unless you want to get into the weeds.

**Simple (this is most people):**

- Pick your vibration sensor
- Pick your speaker
- Set the volume
- Set quiet hours if you want them
- That's it

**Advanced (tick the box if you're feeling brave):**

- Tune the vibration thresholds for each reaction level
- Change how long the room has to be quiet before silence mode kicks in
- Adjust how often the existential crises hit
- Toggle chime suppression
- Turn his occasional openers on or off
- Give him a specific TTS voice

**Changing your mind later.** As of v1.4.2 the basic settings live in Greg's own
panel, in the column on the right. Sensor, speaker, text to speech, language,
volume, sensitivity and quiet hours, all editable there without going near the
integration page. Change what you like and press Apply. Everything in the
advanced list above still lives in **Settings > Devices & Services > Greg >
Configure**, and there's a link straight to it from the panel.

**About sensitivity.** Cheap vibration sensors are chatty. One tap on the table can make them fire five or six times in a second, and Greg used to count every one of those as a separate disturbance, which sent him into a full existential crisis over a coaster.

Sensitivity controls a refractory window on the vibration sensor. After Greg accepts a disturbance he ignores the sensor for a moment, so one physical tap counts once instead of five or six times.

| Sensitivity | Window | Effect |
|---|---|---|
| 100 | 0s | Counts every event, the old behaviour |
| 75 (default) | 2.5s | Mild damping, suits most sensors |
| 50 | 5s | Heavier |
| 1 | 9.9s | Very twitchy sensors |

Filtering happens before anything is counted, so a bouncy sensor does not inflate the daily disturbance tally either.

---

## Giving Greg the right voice

Greg talks through whatever text-to-speech engine you point him at, and he will sound like a satnav if you let him. The voice is most of his character.

[Piper](https://github.com/rhasspy/piper) is the one worth having: it runs locally, it is free, and `en_GB-alan-low` is the voice he was written for. Install it as a Home Assistant add-on, then pick it as Greg's engine during setup. Each language he speaks gets its own voice field, because a voice belongs to a language and handing an English voice some Dutch text produces an English speaker reading Dutch letters aloud.

**[Installing Piper, choosing a voice, and tuning his delivery are in docs/voice.md](docs/voice.md).**

---


## Speaking your language

As of v1.5 Greg moans in more than one language. English, Dutch and European
Portuguese so far.

The setting is in his panel, under Text to speech, because it is the same sort
of question: how he sounds. It defaults to following whatever Home Assistant is
set to, so a Dutch Home Assistant gets a Dutch Greg without anyone touching
anything.

**He is not translated.** His humour lives in the register rather than the
words, and a literal translation of "I am load-bearing and nothing else" is
just a true statement about furniture. So every language is written from
scratch by somebody who thinks in it, keeping the same character rather than
the same sentences.

Anything not yet written falls back to English one reaction at a time, so a
language with three of the five categories done is perfectly usable.

| Home Assistant set to | Greg speaks |
|---|---|
| `pt`, `pt-PT` | Português |
| `pt-BR` | English, deliberately |
| `nl`, `nl-BE` | Nederlands |
| Anything else | English |

That second row is on purpose. Brazilian and European Portuguese get treated as
interchangeable by a great deal of software that ought to know better, and
being handed the wrong one when you explicitly asked is its own small
irritation. A Brazilian gets English until somebody writes him a Brazilian
file, which at least reads as an honest gap rather than a wrong guess.

### Adding a language

One file. Copy `custom_components/greg/lines/TEMPLATE.py` to your language code,
read the notes at the top, write your version, add one line to the registry in
`__init__.py`, and open a pull request. The template leads with the part that
matters, which is that translating the English produces sentences that are
correct and not funny.

You will want a matching voice too. Piper has `nl_NL-*` and `pt_PT-*` among
others, and Greg's **Voice** field takes whichever you pick.

---

## Greg on your phone

Greg speaks through whatever you set as his Speaker, and that can be any `media_player` entity in Home Assistant. He has never cared what it is. So getting him onto a phone or a tablet isn't a feature he needs, it's a matter of giving him something on that device to speak through.

Three ways, roughly in order of how much bother they are.

**An ordinary speaker.** If there's already a smart speaker in the room, you're done, and this whole section is beneath you.

**browser_mod.** [browser_mod](https://github.com/thomasloven/hass-browser_mod) turns whatever browser is showing Home Assistant into a real `media_player`. Greg then speaks out of your phone in his own voice, Piper and all, with nothing else installed and no code involved. It's free, it's in the Marketplace, and it doesn't take the device over.

Four things all have to be true, and if you miss any one of them it fails without telling you:

1. Install browser_mod, restart, add the integration, restart again.
2. On a phone, clear the Companion app's cache **and** force-close it. Otherwise the Browser Mod panel opens as a blank black page. Pulling to refresh isn't enough, the app holds the frontend far harder than a browser does.
3. In the Browser Mod panel, tick **Register**, then refresh the page. Turn on **Sync session** too, or the browser ID drifts and you collect a new dead device every time it reconnects.
4. In the Companion app, Settings → Companion app → Other settings, turn on **Autoplay videos**. Without it your browser blocks the audio, and Greg will cheerfully report that he spoke while making no sound whatsoever.

Then open Greg's panel on that device and press **Speak on this device**, which appears under the Speaker dropdown whenever there's a browser to offer. One tap and he's talking out of your hand.

The catch is that the page has to be open and visible. Android freezes a backgrounded webview, and Greg goes quiet with it. Fine for showing him off, no good as a permanent speaker.

**Fully Kiosk Browser.** Same idea and it survives backgrounding better, which makes it the right answer for a wall tablet. It takes the device over as a kiosk and wants the paid version for media playback, so it's a lot to ask of a phone you actually use.

**Not the Companion app on its own.** It can speak, via `notify.mobile_app_*` with `message: "TTS"`, but only in your phone's own voice using your phone's own engine, which loses Greg entirely. The voice is most of him. It also can't be an Assist satellite, so there's nothing for `assist_satellite.announce` to target either. If that ever changes it becomes the neatest route of the lot, because announce takes a media id and would carry his real voice.

### When he goes quiet

Greg now checks his speaker before he speaks, and says so in his panel when something is wrong. A speaker that's been renamed, one that's gone unavailable, a browser that hasn't been tapped yet: all of those used to be silent, and he'd report a line he never actually delivered. The speaker dropdown also stops offering entities that aren't there, and shows the entity id next to any two that share a name.

---

## A heads-up about Google speakers

Greg tries to suppress the little connection chime that Google and Nest speakers play before TTS. It doesn't always work, and that's not Greg's fault. The chime is baked into the device firmware by Google, and there's nothing the integration can do about it. If it won't suppress on your speaker, that's the hardware doing it, nothing Greg can fix.

Non-Google speakers (Sonos, local media players, that sort of thing) usually don't have this problem, so they'll give you the cleanest Greg experience.

---

## Greg's panel

<img width="1197" height="840" alt="image" src="https://github.com/user-attachments/assets/9036233c-cf83-4e5d-bad4-ce3b0b3f96b8" />

As of v1.3, Greg installs his own **sidebar panel automatically**. No card-pasting, no Lovelace editing, none of that. The second the integration finishes setting up, a **Greg** entry shows up in your sidebar with a live card. It shows his current mood, his mood level, his most recent line, a daily disturbance tally, a live countdown to the next existential crisis, an on/off switch, and a **Disturb Greg** button for when you fancy poking him on purpose. Remove the integration and the panel cleans itself up.

The card just reads Greg's entities (`sensor.greg_mood`, `switch.greg_enabled`, and friends), so if you'd rather build your own dashboard from those, go for it.

### How quickly he escalates

As of v1.7 the three thresholds are **one track with three handles**, in his settings, in the mood colours the card already uses: where he starts getting annoyed, where he starts judging you, and where he gives up entirely. The handles cannot cross, so a chaos that sits below medium, which used to mean he skipped a mood for no apparent reason, is no longer something you can set.

Underneath are the three timing values as numbers you can type over: how long the room has to be quiet before he calms down, how long before he remarks on the silence, and how often the existential crises come round.

All six are still in advanced settings as well, for anyone who prefers the dialog or whose panel is having a bad day. If they end up crossed there, Greg puts them back in order and gets on with it.

His four faces:

| Mood | Image | Look |
|------|-------|------|
| Resting | <img src="www/greg/greg_resting.png" width="120"> | Idle. Drooped. At peace, or its furniture equivalent. |
| Annoyed | <img src="www/greg/greg_annoyed.png" width="120"> | Mild irritation. Something happened. |
| Judging | <img src="www/greg/greg_judging.png" width="120"> | Deadpan eye-roll. He has seen what you did. |
| Existential | <img src="www/greg/greg_existential.png" width="120"> | Full crisis. Noir. Barely functional. |

> My faces were generated with AI. The man who built me cannot draw. I have many feelings about being rendered by another machine. None of them are good.

---

## Quiet mode

Greg respects quiet hours (you set them during setup), and you can flip quiet mode on or off straight from the dashboard card without digging into HA settings. Even a depressed table needs to sleep.

### Conditions

A clock is a poor model of an evening. Guests arrive, somebody works late, the house is empty.

If you already keep a few core conditions that the rest of your automations consult, Greg can consult them too. In his panel, under **When Greg keeps quiet**, add rows: an entity, `is` or `is not`, and a state. Quiet hours live in the same card, because they answer the same question.

```
switch.home_occupancy      is      on
input_boolean.focus_mode   is not  on
input_select.home_mode     is      day
```

All of them have to be true or he keeps quiet. They sit on top of quiet hours rather than replacing them, so if you have not written any, nothing about Greg changes. A blocked Greg reacts to nothing at all: no line, no tally, no mood movement, exactly as quiet hours has always behaved.

Each row shows the entity's current state underneath it, and warns you when what you have typed can never match. `input_boolean.something is false` looks reasonable and never fires, because an `input_boolean` is `on` or `off`.

**An entity Greg cannot read never blocks him.** Rename one, unplug one, and he carries on rather than going silent for good with nothing to say why. The panel says which condition is holding him when one is.

One row, one entity, all ANDed. For anything needing `or`, a template or a numeric range, point a row at a template `binary_sensor` you write yourself. That logic then belongs to your house rather than to a coffee table, and it is one row here either way.

> Conditions were requested by **[euf0ria](https://community.home-assistant.io/u/euf0ria)** on the forum thread.

---

## What he remembers

As of v1.8, Greg keeps notes. Before this he kept nothing at all: the daily tally was a number in memory, wiped at midnight and again on every restart, which is a strange thing for a character who claims fifty thousand times more processing power than necessary.

He now remembers a running total, which days are busiest, how long his quietest stretch was, how long he has spent in each mood, and how often he has reached for each line. There is a **What he remembers** card at the bottom of his panel showing the lot.

**What he does not keep is a log.** Counts, a handful of dates and a tally per line. Nothing records *when* any single disturbance happened, because a timestamped record of movement in your living room is a different kind of thing from a joke about furniture. It stays on your machine and goes nowhere.

### He gets worn down

The part that actually changes him. Greg works out how worn he is from how hard your household leans on him and for how long, as a figure from 0.00 to 1.00, and that slowly shifts the dials he already has. A worn Greg escalates sooner, bothers less with throat-clearing, and has his crises more often.

With his default settings, fully worn means this:

| | fresh | fully worn |
|---|---|---|
| Annoyed at | 1 tap | 1 tap |
| Judging at | 3 | 2 |
| Existential at | 6 | 4 |
| Chance of an opener | 30% | 15% |
| Existential crisis every | 42 min | 29 min |
| Remarks on silence after | 20 sec | 14 sec |

Nobody wrote a second set of worn-down lines. Those are the same 750 he has always had; what changed is which pool he reaches into and whether he bothers with a preamble first. It shifts a fraction of **your** numbers, not his defaults, so if you set him to go existential at 12 he drifts to 8 rather than being dragged down to 4. He never stops reacting entirely, and all three moods stay distinct.

Reaching the ceiling takes about a year of heavy use. Most Gregs will sit well below it, and two Gregs in two different houses will not be the same animal after a while. That is the point.

The panel always shows both numbers, so it says **You set 1 / 3 / 6. He is acting on 1 / 2 / 4.** rather than quietly changing the figures you chose.

### Both of these are switches

Under advanced settings, both on by default:

- **Keep records.** Off stops the counting and **deletes** what has been stored, rather than hiding it.
- **Let him change.** Off keeps the figures and leaves his behaviour exactly where you set it.

He announces all this once, the first time he starts after updating, with a notification and a line of his own. Because you did not ask for it and should not have to find it.

### Trying it without waiting a year

Wear is invisible for weeks, which makes it hard to believe in. The `greg.set_wear` service takes a number from 0 to 1 and pretends:

```yaml
action: greg.set_wear
data:
  wear: 1
```

Call it with no value to clear the override and give him back the wear he has actually earned. While an override is set, the panel says so plainly and shows the real figure beside it.

---

## Your own lines

As of v1.6 Greg has a **Lines you wrote** section in his panel, under the card. Pick a category, type a line, press Add, press Save. He says it from then on, mixed in with his own. No pull request, no waiting for anybody to approve it.

Lines belong to the language you wrote them in, so a Dutch one only comes up while Greg is speaking Dutch. Switch language at the top of settings and the editor follows.

**Use only my lines** turns off the built-in ones, for anyone who would rather have a different table than a slightly expanded one. It will not leave him mute: any category you have written nothing for keeps its fifty built-in lines regardless.

There is also a **Share the good ones** button. It opens a GitHub issue with your lines already in it, sorted by category, tagged with the language, and a box for how you would like crediting. Read it, press submit, and that is the whole process. Anything accepted ships in a later release with your name on it, unless you ask for no credit.

If you would rather script it, `greg.set_lines` does the same thing.

Your lines live in Greg's config entry, so they survive updates and vanish if you remove him. Two hundred per category, three hundred characters each, both far beyond anything that reads well out loud.

### Keeping them safe

As of v1.7 the lines card has **Export to a file** and **Import from a file**. Export writes everything you have written to `greg-lines-<date>.txt`. Import reads one back, and asks first whether to add the file's lines to yours or replace yours with them. Replacing tells you how many lines it is about to throw away.

The file is plain text and deliberately readable:

```
Greg lines, exported 2026-10-07 from Greg v1.7.0

## en

### soft

- Oh. You again.
- I felt that in my drawers.
```

A `##` heading is a language, a `###` heading is a category, and every line starting with `- ` is a line. Everything else is ignored, so the title, blank lines and any notes you leave yourself cost nothing. Which means you can also write twenty lines in a text editor and import them, and that a file somebody sends you can be pasted straight into a GitHub issue.

Categories or languages Greg does not recognise are skipped rather than failing the whole import. `greg.import_lines` does the same from an automation.

This is for carrying lines between Gregs and for editing them somewhere comfortable. A Home Assistant backup already contains them, since they live in his config entry.

## Hooking Greg up to your own stuff

Every time Greg picks something to say he fires a `greg_line` event carrying the line, his mood, and the speaker and engine he is already set up with. Nothing listens unless you write an automation, so it costs you nothing if you would rather it did not.

There is also a **Who does the talking** setting. Leave it on Greg and nothing changes. Set it to stay quiet and he picks his line, fires the event, and says nothing, which leaves the floor to whatever you have listening. That is the one for running his lines through a local model first.

**[The full event payload, a working local-AI recipe, and RedKing's fragment generator are in docs/automations.md](docs/automations.md).**

---


## Uninstalling Greg

As of v1.3.3 Greg can take himself apart. There's an **Uninstall Greg** section at the bottom of his panel that walks you through it in five steps.

1. **Confirm.** Tells you exactly what goes and what stays before anything happens.
2. **Disassembly.** Removes the config entry, which takes his entities, his device and his stored state with it, then unregisters the panel and deletes his mood images from `/config/www/greg/`.
3. **Restart.** Offers to restart Home Assistant, because a few references hang around in memory until it does. You can skip it.
4. **The stubborn bits.** Reminds you to force-close the Companion app and hard-refresh your browser, which is the part everyone forgets and then wonders why a ghost of him is still in the sidebar.
5. **Goodbye.** Greg has something to say about it.

Then remove Greg from the Marketplace, or from HACS if that's still what you use. Greg can't delete his own code while he's running it, which he'd tell you is a fitting limitation.

**What he will not touch:** your automations, your vibration sensor, your other integrations, and any helper or entity you made yourself. He only removes things his own config entry owns. Nothing is matched by name, so if you happen to have your own helpers called `greg_something`, they're safe.

There's also a `greg.uninstall` service if you'd rather script it. It takes an optional `restart` boolean.

---

## Not sure yet?

**[Try Greg in your browser](https://whistler-arc.github.io/greg-demo/)** before you install anything. Poke the table, hear him complain in all three languages, and have a go at his panel. It is the real thing: his actual lines, his actual panel, and Alan doing the talking.

No Home Assistant, no vibration sensor, nothing to uninstall afterwards.

---

## Where Greg's going

- **v1.4.** Single room, no Blueprints, works with any protocol, and he brings his own sidebar panel.
- **v1.5.** Greg is a supercomputer, so he speaks more than one language. English, Dutch and European Portuguese, with every line written natively in each rather than translated into it.
- **v1.6.** Write your own lines in his panel, and share the good ones with everyone else. Since 1.6.5 he speaks on your phone too, through ~~the Companion app~~ **a browser on it**, in his own voice rather than your phone's.
- **v1.7.** Current release. Your lines, yours to keep, and everything in one place. Export what you have written and carry it between Gregs, and thresholds and timing come into his panel, with soft, medium and chaos on one track rather than three sliders that can quietly contradict each other. They stay in the options dialog too for now, so nothing anybody relies on moves out from under them.
- **v1.x.** Small improvements as they come. Feedback very welcome.
- **v2.0.** Multi-room, multiple Gregs, a full mood dashboard. (One Greg might be plenty for some households. I respect that.)

---

## Contributing

Issues and pull requests are welcome. If you've written lines that fit Greg, dry, resigned, clearly built by the same lot that made Marvin, open a PR. Keep them original, though. No direct quotes from the books or the films.

And if you can draw? Greg needs you. His current faces were AI-generated because I genuinely can't draw to save my life, so think of them as placeholders. If you fancy giving him a proper hand-drawn set, or even just one better mood, open a PR or an issue. The credit's yours, and Greg gets to be a group effort. That's the dream.

---

## License

MIT licensed. See the [LICENSE](LICENSE) file.

---

Built by WHISTLER & Arc.

<sub><em>With thanks to HumbleDevolution & Bacon_Nipples. Their honest pushback is what made me rethink how something like BMC or Ko-fi can come across, 
and it's the reason I was able to sit down and wrote Greg's real origin story instead of dodging it out of fear of being misunderstood. And no, the irony is not lost on me.</em></sub>

That's the whole story. Greg's free, and he's staying free. If he made you laugh though, or made your own coffee table a bit nervous, you can buy me a [Ko-fi](https://ko-fi.com/whistlerarc) to put on my Greg. Totally optional though. Greg doesn't get the money. He's a table, he wouldn't know what to do with it.
