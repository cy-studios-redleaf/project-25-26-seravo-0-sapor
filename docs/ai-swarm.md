# Sharing the thinking: a small AI swarm

A home rarely has one powerful computer. It has several modest ones, and each is good at something different. A **swarm** here means several AI models on your own machines, each given the work it does best, with a person still in charge.

![Jobs shared between machines, with a second model checking the answer](diagrams/swarm.svg)

## Why bother

An AI model does two things: it **reads** your question and any notes with it, then it **writes** an answer. A graphics card makes the reading far faster. It helps the writing much less when the card is small.

These are measurements from two machines in the private deployment, in December 2026:

| | Orchestrator, no graphics card | Windows hub, 4 GB graphics card |
|---|---|---|
| Reading | about 16 tokens a second | about 500 to 1,900 tokens a second |
| Reading a 4-page note (3,000 tokens) | about 3 minutes | 2 to 6 seconds |
| Writing | under 10 tokens a second | about 11 to 14 tokens a second |

A token is roughly three quarters of a word. Speeds change with the model, the length of the text and what else the machine is doing, so the kit measures yours.

So long reading goes to the graphics card, and short jobs can stay where they are. That is why the private system has [Seravo-0/2](seravo-0.md#seravo-02-a-second-pair-of-hands).

## Try it

This needs no AI at all. It plans one evening of work for two pretend machines:

```sh
cd starter-kit
python3 swarm.py demo
```

With the pretend speeds, five jobs take the hub about 10.7 minutes alone and the pair about 1.5 minutes.

On the private pair, a real question with a second-model check took 57 seconds. The checker had a doubt, so it came back to a person, as intended.

## Use your own machines

Two is enough, and you can add more. A machine needs memory for a small model; a graphics card helps but is optional. Two machines are tested; more are supported but untried.

1. Install [Ollama](https://ollama.com) on two or more machines, and download a model on each.
2. In your [workbook](../starter-kit/README.md#set-it-up-for-real), write each machine's model in the **AI model** column, then run `python3 workbook.py build my-fleet.xlsx`.
3. Measure them: `python3 swarm.py check`
4. Ask something: `python3 swarm.py ask "Why might my Wi-Fi drop at night?" --file notes.txt --review`
5. Or share out a list, one question on each line: `python3 swarm.py batch jobs.txt`

**Keep it private.** Ollama has no password. By default it answers only on its own machine, so the hub needs a way in. Allow it over your private mesh, or through a firewall rule for the hub alone. Never open it to the internet.

## What it does and does not do

- **Shares.** Each job goes to the machine expected to finish it first, counting the work already waiting there.
- **Covers.** If a machine does not answer, another one takes the job. Slow machines get more time.
- **Checks.** With `--review`, a different model looks at the answer. If it disagrees, is unsure or replies badly, the result is marked for you to look at.
- **Stays home.** Models that run online are refused. It contacts only the machines in your settings.
- **Never acts.** Answers are text. Nothing a model says is run.
- **Does not join machines into one big model.** Each model must fit on its own machine. Two small models agreeing is not proof, because they can share the same mistake.

## The wider idea

The private design describes a larger team. This is what it says, and what exists today:

| Part | Role in the design | Today |
|---|---|---|
| Seravo-0 | Coordinates live work and keeps the record | Running |
| Seravo-0/2 | Takes the heavy reading | Running |
| Seravo-0/2 | Reviews Seravo-0's decisions, looks for contradictions, and takes over coordination if Seravo-0 is down | Planned |
| Cloud assistants | Design review, code and tests | Used by hand, advice only |
| Coding model | Small, checked repairs | Running, tightly limited |

One rule matters most: no model may accept another model's conclusion without the evidence, and none may give itself more authority. [The AI team](ai-team.md) has the full list of who may do what.
