# Giving Greg the right voice

Greg will talk through whatever text-to-speech engine you point him at, and he
will sound like a satnav if you let him. The voice is most of his character, so
this is the one bit of setup worth taking slowly.

The short version lives in [the README](../README.md#giving-greg-the-right-voice).
This is the long one.

---

## Installing Piper in Home Assistant

Piper is a fast text-to-speech engine that runs fully local on your own hardware. No cloud account, and nobody bills you per character, which suits a table with no income.

1. Go to **Settings → Add-ons → Add-on Store**.
2. Search for **Piper** and click it. (If it isn't listed, the **Wyoming** integration and the official add-on repo ship with HA by default. Just make sure **Advanced Mode** is on in your user profile.)
3. Click **Install**, then **Start**. Turn on **Start on boot** and **Watchdog**.
4. Go to **Settings → Devices & Services**. HA should auto-discover the Piper Wyoming service, so click **Configure** to add it. If it doesn't show up, add the **Wyoming Protocol** integration manually and point it at `localhost:10200`.
5. Piper now appears as a `tts.*` entity. You'll pick it as Greg's TTS engine in the next step.

---

## Telling Greg which voice to use

Greg has his own voice fields in advanced settings, **one per language he speaks**. Put the exact voice name in each and he asks for that voice on every line in that language.

Do this rather than changing Piper's default. The add-on has a single **Voice** setting that applies to everything on your system, so pointing it at Alan means your voice assistant starts drawling like a depressed table too, which is funny exactly once. It also cannot switch per line, so it is no use at all once Greg speaks more than one language.

1. Open **Settings → Devices & Services → Greg → Configure**
2. Set **Text-to-speech engine** to your Piper entity
3. Tick **Show advanced settings**
4. Fill in the voice for each language you use

| Field | For the full effect |
|---|---|
| **Voice for English** | `en_GB-alan-medium` |
| **Voice for Nederlands** | `nl_NL-pim-medium` |
| **Voice for Português (Portugal)** | `pt_PT-tugão-medium` |

Copy the names from your engine's own voice list. They are matched character for character, so get the accents right. As of v1.7 Greg is forgiving about exactly that: a name that matches apart from its accents or its capitals is corrected to the engine's own spelling, so `pt_PT-tugao-medium` reaches `pt_PT-tugão-medium` rather than being thrown away.

**Voices you installed yourself work too.** A `.onnx` you dropped into Piper's share folder is not in the list Wyoming advertises, and before v1.7 Greg refused anything he could not see in that list, which meant a custom voice never played. He now asks for the name you gave him either way, and notes in the log that he did not recognise it. If he goes quiet after you set one, that log line is the first place to look: the name is still matched character for character at Piper's end.

A voice also decides which locale Greg asks for. Name an `en_US` voice and he speaks `en_US`, rather than picking whichever English locale sorted first and then not recognising your voice. Found by [rujelus22](https://community.home-assistant.io/u/rujelus22) on the forum thread.

A voice belongs to one language. An English voice handed a Dutch line does not give you accented Dutch, it gives you an English voice reading Dutch letters aloud, which is why there is a field per language rather than one for all of them.

Leave a field empty and Greg uses whatever the engine defaults to for that language. Engines that don't take a voice option at all, Google Translate TTS among them, will reject it, so leave them empty for those.

The older single **Voice** field is still there and now applies to English only. It predates Greg speaking anything else, so anyone who set it set an English voice.

---

## Tuning the delivery

The voice gets you Alan. These get you the *defeated* Alan, and they live in the Piper add-on config:

- **Quality:** `Medium` or `High`, depending on your hardware
- **Length Scale:** `1.3` to `1.5`. Slows speech right down for that dragging delivery.
- **Speaking Cadence / sentence pause:** `0.7` to `0.8`. Adds pauses between clauses to really sell the misery.

Length Scale is the big one. It's what turns a neutral British voice into something that sounds like it's given up. Start at `1.4` and adjust to taste.

These are add-on-wide, so they do affect anything else using Piper. If that's a problem, run a second Piper add-on instance just for Greg. He'd say that was excessive, and he'd be right, but it works.

> **Credit:** these settings come from the Home Assistant community's "Marvin the depressed voice assistant" thread and the Piper/Rhasspy voice docs:
> - [r/homeassistant, Marvin the depressed voice assistant](https://www.reddit.com/r/homeassistant/comments/1djh5bw/marvin_the_depressed_voice_assistant/)
> - [HA Community, Piper add-on configuration options](https://community.home-assistant.io/t/piper-add-on-configuration-options-per-voice-or-at-runtime/850302)
> - [Piper voice samples](https://rhasspy.github.io/piper-samples/)
> - [Piper VOICES.md](https://github.com/rhasspy/piper/blob/master/VOICES.md)

---
