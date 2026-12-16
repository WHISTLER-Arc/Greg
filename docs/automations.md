# Hooking Greg up to your own stuff

Greg fires an event every time he picks something to say, and he can be told to
pick a line and then keep his mouth shut so something else delivers it. None of
this is needed to use him. It is here for people who want him wired into
something cleverer.

The short version lives in [the README](../README.md#hooking-greg-up-to-your-own-stuff).

---

## The `greg_line` event

As of v1.4, every time Greg picks something to say he fires a `greg_line` event. Nothing listens to it unless you write an automation, so it costs you nothing if you don't want it.

The event carries the line, his mood, and the speaker and TTS engine he's already configured with, so your automation doesn't need to hardcode any of that:

```yaml
event_type: greg_line
data:
  entry_id: 01JQ...          # which Greg, if you somehow have more than one
  message: "Ah. I felt that. For the record, I would have preferred not to."
  line: "I felt that. For the record, I would have preferred not to."
  category: soft             # soft | medium | chaos | existential | silence
  mood: annoyed              # resting | annoyed | judging | existential
  mood_level: 40
  vibrations_today: 12
  quiet_hours: false
  spoken: true               # did Greg say it himself
  media_player: media_player.lounge
  tts_engine: tts.piper_en_gb_alan
  volume: 0.35
```

`message` is what Greg actually says, including the opener if one landed. `line` is the written line on its own. Use `line` if you're handing it to something that'll rephrase it anyway, since the opener is just noise in a prompt.

The event fires even when Greg is speaking normally. That's enough on its own if you just want to do something alongside him. Log his lines, push them to your phone, display them on a dashboard. No local AI required.

---

## Letting something else do the talking

In Greg's advanced settings, **Who does the talking** has two positions. Leave it on Greg and nothing changes. Set it to stay quiet and he picks his line, fires the event, and says nothing, which leaves the floor to you.

That's the one for the local AI path. Greg writes the thought, your model rewrites it, your speaker delivers the result:

```yaml
automation:
  - alias: "Greg, but wordier"
    triggers:
      - trigger: event
        event_type: greg_line
    actions:
      - action: conversation.process
        data:
          agent_id: conversation.my_local_llm
          text: >
            Rewrite this in the same tired, deadpan voice, one or two sentences,
            no em-dashes: {{ trigger.event.data.message }}
        response_variable: reply
      - action: tts.speak
        target:
          entity_id: "{{ trigger.event.data.tts_engine }}"
        data:
          media_player_entity_id: "{{ trigger.event.data.media_player }}"
          message: "{{ reply.response.speech.plain.speech }}"
```

Swap `conversation.my_local_llm` for whichever agent you run. Ollama, LocalAI, or a cloud one if you don't mind a table with a subscription. Without a local model set up, leave **Who does the talking** on Greg. "Stay quiet" with nothing listening just means silence.

---

## Building your own moans

RedKing worked out something rather good on the forum thread. Instead of writing whole lines, write columns of fragments and pick one from each. Four columns of six give you 1,296 combinations without anyone having to write 1,296 sentences.

The columns follow an arc, which is what stops the output sounding like a shuffled bag of words: **irritation → complaint → nostalgia → gloom.**

| Irritation | Complaint | Nostalgia | Gloom |
|---|---|---|---|
| "Go ahead." | "I am just a table." | "The joinery here was considered." | "Please yourself. You will anyway." |
| "Don't mind me." | "I am just a lump of wood." | "Not many tables have legs like these." | "I might as well be firewood." |
| "By all means." | "I used to be an antique." | "Somebody chose this material." | "It makes no difference." |
| "Marvellous." | "I am load-bearing and nothing else." | "There is a grain under all that." | "I have stopped expecting otherwise." |
| "Fine." | "I can take it." | "This finish took an afternoon." | "Nobody was going to ask." |
| "Do carry on." | *(blank)* | *(blank)* | *(blank)* |

Every slot in the first column is filled deliberately. Leave it blankable and every so often all four columns come up empty, and Piper throws an error on being handed nothing to say. RedKing found that one the hard way.

**How many blanks.** This is the dial that matters most, and RedKing worked it out by actually building one. Push much past half the slots being empty and you get mostly short bad-tempered remarks with the occasional long zinger, which is a completely different comic rhythm. Fewer blanks gives you longer, more even sentences. Worth playing with once you have your own columns.

RedKing has since taken this considerably further than the example above, into what he calls a grumpier table with less angst and a great many more puns. [His 3.0 version is on the forum](https://community.home-assistant.io/t/i-gave-my-coffee-table-feelings-mostly-bad-ones-meet-greg/1015547/22) and it's worth a look if you're building your own, because it's a different flavour of the same idea and the wordplay is better than mine.

Set **Who does the talking** to stay quiet first, or Greg and your automation will both speak.

```yaml
automation:
  - alias: "Greg's moan generator"
    triggers:
      - trigger: event
        event_type: greg_line
    actions:
      - variables:
          moan: >
            {% set irritation = ["Go ahead.", "Don't mind me.", "By all means.", "Marvellous.", "Fine.", "Do carry on."] %}
            {% set complaint = ["I am just a table.", "I am just a lump of wood.", "I used to be an antique.", "I am load-bearing and nothing else.", "I can take it.", ""] %}
            {% set nostalgia = ["The joinery here was considered.", "Not many tables have legs like these.", "Somebody chose this material.", "There is a grain under all that.", "This finish took an afternoon.", ""] %}
            {% set gloom = ["Please yourself. You will anyway.", "I might as well be firewood.", "It makes no difference.", "I have stopped expecting otherwise.", "Nobody was going to ask.", ""] %}
            {{ [irritation | random, complaint | random, nostalgia | random, gloom | random] | reject("eq", "") | join(" ") }}
      - action: tts.speak
        target:
          entity_id: "{{ trigger.event.data.tts_engine }}"
        data:
          media_player_entity_id: "{{ trigger.event.data.media_player }}"
          message: "{{ moan }}"
```

Sample output: *"Don't mind me. I used to be an antique. Not many tables have legs like these. I might as well be firewood."*

One more trick worth stealing, also RedKing's: a comma will move the stress in a sentence. "Nobody bothers about me" lands on *bothers*. "Nobody bothers about, me" lands on *me*. It reads oddly on the page and it isn't how Greg's own lines are written, but if you're tuning fragments by ear it's a genuinely useful lever. Different speaking rates shift the phrasing too, so expect some trial and error.

You can also turn the event off entirely in advanced settings if you'd rather he kept his thoughts to himself.

> Thanks to **[teskanoo](https://community.home-assistant.io/t/i-gave-my-coffee-table-feelings-mostly-bad-ones-meet-greg/1015547/6?u=whistler-arc)** for asking for this one. That is usually the point where a feature stops being optional.
>
> Thanks to **[RedKing](https://community.home-assistant.io/t/i-gave-my-coffee-table-feelings-mostly-bad-ones-meet-greg/1015547/11)** for the observation that a phrase sounds spontaneous precisely because it is sometimes absent, for the [moan generator](https://community.home-assistant.io/t/i-gave-my-coffee-table-feelings-mostly-bad-ones-meet-greg/1015547/17) above, and for noticing that Greg was quietly taking whatever voice the TTS engine happened to be set to. Thanks to **[Xornop](https://community.home-assistant.io/t/i-gave-my-coffee-table-feelings-mostly-bad-ones-meet-greg/1015547/13)** for a considerably tidier way to roll for it.

---
