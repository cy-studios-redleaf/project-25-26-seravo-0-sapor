# Jenny, the voice of the fleet

**Jenny** is how you talk to the system. You ask out loud, and she answers out loud. She runs entirely on machines in the house. She looks things up, and she can do **two** things: [switch lights, and reconnect a household device](#the-two-things-she-can-do). She cannot change a system setting, restart a machine or approve anything.

Her name comes from her voice, "Jenny", a free British English voice for the [Piper](https://github.com/OHF-Voice/piper1-gpl) speech program. [Seravo-0](seravo-0.md) watches the network. Jenny is the one who speaks for it.

## What happens when you ask

![One question to Jenny, from the wake phrase to the answer](diagrams/jenny-turn.svg)

1. **She wakes.** A laptop with a microphone listens for the wake phrase and nothing else. Until it hears that phrase, or Jenny has just asked you a question, no sound leaves the laptop. A chime tells you she is listening.
2. **She listens** until you pause for about a second, then sends the sound to the Windows hub.
3. **The hub turns speech into text** with Whisper, a speech program that runs offline.
4. **She confirms and gives a time.** She repeats a short question back, so you know she heard it right, and says how long it should take: *"You asked: how is the fleet. Checking live now, about 5 seconds."* The work has already started while she says it.
5. **She finds the answer**, in one of two ways:
   - **A live check** for questions she recognises, such as the state of the fleet or the network. No AI is involved, so nothing can be made up.
   - **Seravo-0/2** for everything else, together with the matching pages from the fleet's reviewed notes.
6. **She speaks.** Say the wake phrase again to interrupt her.

If something goes wrong after she has promised an answer, she says so instead of going quiet.

## Exact facts, and "Which one?"

An early test showed a weakness. Asked for the model of the network switch, she gave a general summary of the network instead. Equipment questions now have their own path, and the language model is not part of it.

![Several units fit, so Jenny lists them and waits for a choice](diagrams/which-one.svg)

- **She reads the live record:** model, hardware version, serial number, firmware and its date, address, and whether the unit is online.
- **If several units fit, she lists them and asks which one.** The microphone opens again for your reply, so you do not repeat the wake phrase. Say the number, the name, or "all". The offer lasts one minute.
- **If you name the unit in your question,** she skips the list.
- **If a unit is offline,** she says the details are the last recorded ones.
- **If she cannot read the records, she says so and does not guess.**

For the project's Linux computers she gives the model and BIOS version. Their serial numbers need administrator rights, which she does not have. She cannot yet read the Windows machines this way.

## Who is using the internet?

She measures these when you ask. The language model is not involved.

| Ask | You hear |
|---|---|
| "Who is hogging the bandwidth?" | The three busiest devices right now, and the largest total |
| "How is the TV connected?" | Cable or Wi-Fi, which access point, the channel, the signal, and for how long |
| "What is the latency of the thermostat?" | How long it takes to answer, if it does |
| "What's the TV's download rate?" | What it is using now, and what its link could carry |
| "How is Starlink?" | Delay, loss, blocked sky, faults and the last speed test |
| "How has Starlink been today?" | The same, plus the last 15 minutes and the last six speed tests |
| "Is the TV online?" | Yes or no, and how it is connected |
| "Which lights are on?" | Each light Home Assistant knows, on or off |

The numbers count traffic inside the house as well as the internet. She sees devices, not apps, and she says so.

## The two things she can do

### Switch the lights

![You ask, Jenny matches the words to a light, the orchestrator allows lights only, and Home Assistant sets it](diagrams/lights.svg)

Say "Turn off the kitchen light", "Turn on the outdoor lights" or "Dim the living room light to 30 percent".

- **Every word has to fit.** "Turn off the lights except the kitchen" and "in ten minutes" change nothing, and she says so. Obeying half of a request is worse than asking again.
- **If several lights fit,** she lists them and asks which one.
- **She reads the light back** and tells you what she saw. If Home Assistant does not show the change, she says that instead.
- **Lights only.** The orchestrator refuses anything else, and stops after 40 requests in ten minutes.
- **Asking first is a setting.** This house has it off for lights, because a wrong light is easy to put right. Leave it on if you prefer to say yes each time.

### Reconnect a device

![You ask, Jenny finds the device and asks first, and two routes can reconnect it](diagrams/reconnect.svg)

Say "Reconnect the TV". She finds it, tells you how it is connected now, and asks "Shall I go ahead?". Only a clear "yes" starts it.

| Route | What it does | Good for |
|---|---|---|
| **The network controller** | Drops the device's Wi-Fi so that it joins again, in about 20 seconds | Any Wi-Fi device in the house |
| **Home Assistant** | Reloads its own link to the device, and to others on the same service | Lights and speakers it can no longer reach |

**She checks the result.** If the device ignores the first request, the orchestrator sends it once more. If it does not come back in time, she says that she has not seen it.

**She cannot reconnect** something that is switched off or already gone from the network. Some things are never offered: computers, servers, network equipment and cameras. There is a two-minute wait before the same device can be done again, and a limit of ten an hour.

In its first test, on 25 December 2026, the Home Assistant route brought back seven lights that it had lost.

## How long she takes

Measured over 60 real turns in December 2026, from the end of your question to the end of her answer:

| Kind of question | Typical | Slowest |
|---|---|---|
| Live check | 5 seconds | 11 seconds |
| Answered by the model | 13 seconds | 41 seconds |

Her estimate comes from her own recent turns: three out of four finished within the time she gives. If the model has to be loaded first, she says she needs a moment to wake it. The estimate can still be wrong when other work is using the graphics card.

## What she can answer today

| Ask about | Where the answer comes from |
|---|---|
| Equipment: model, serial number, firmware, address, status | Live, exact |
| Who is using the network, how a device is connected, its signal, delay and speed | Live, measured when you ask |
| The satellite link, now and recently | Live, from the dish |
| The fleet: who is online, load, temperature, services | Live |
| The network: devices, access points, number of clients, internet links | Live |
| Recent alerts, containers, smart-device segments, the local models | Live |
| Why something was done, how something works, past decisions | Reviewed notes, through Seravo-0/2 |
| General questions | Seravo-0/2 alone, so check anything important |

If the Windows hub's model is down, a small backup model answers general questions, and says that it cannot see the fleet's records. If the hub itself is off, Jenny is off too. Alerts to the phone do not depend on her.

## What keeps her safe

- **Two actions, each with its own rule.** Reconnecting always needs a spoken "yes". Lights do not in this house. Requests to restart, lock or shut something down are refused. The language model cannot start either action: fixed code matches your words.
- **Known devices only.** Each microphone device proves who it is before it connects. Each action must also be switched on for that device. She does not recognise voices, so anyone in the room can ask.
- **Notes are information.** Nothing written in a note or an alert can give her an order.
- **She can be wrong.** The model may misread a note or invent a reason. A live check says where its answer came from and when.

## What comes next

- **Two names.** Today she wakes to "Hey Jarvis", because that is the ready-made phrase in the listening program. The plan is for her to answer to **"Jenny"** or **"Seravo"**, whichever you say. Each name needs its own trained listening model, tested against ordinary conversation so she does not wake by accident.
- **More live questions,** such as the busiest program on one of the project's computers. [Asking for live data](future-integrations.md#asking-for-live-data) lists what is left.
- **More home actions,** such as speakers and music, each with its own rule about when to ask first.
- **More places to talk.** A page for the phone and tablet exists but has not been confirmed in daily use. She is now also an assistant inside the home hub, so its phone app can reach her with the same rules: lights are allowed, a reconnect needs a yes, and restarts are refused.
- **Spoken requests that change something.** Not built. Any such request would need approval on a trusted device, never by voice alone.

The voice service is not in the starter kit. The parts it uses are all free: openWakeWord, Whisper, Ollama and Piper.
