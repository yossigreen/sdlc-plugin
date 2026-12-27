# sdlc

A Claude Code plugin that takes a coding assignment from the first read to code you can explain and defend yourself. Claude runs the process and writes the code. You make the decisions.

It works for an interview exercise in a 2-hour time box, a feature in an existing repo, a bug fix, or a project from scratch. The input can be a document, a meeting recording, a GitHub repo or pasted text.

## The stages

1. **Intake:** reads every input, transcribes recordings locally, and lists the requirements with their source, contradictions and gaps.
2. **Intent:** you say the problem in your own words, and Claude corrects it.
3. **Spec:** one question at a time, with a recommendation for each. Business rules go to whoever owns the problem.
4. **Design:** the stack, the data model, a status table if anything has states, and the main flow. You explain it back before any code.
5. **Plan:** 2-3 thin slices, each working end to end, with a line budget so you can read everything in the time.
6. **Build:** test first, then the code. After each slice, one concrete question about what the code does, checked by running it.
7. **Review:** a separate agent tries to break the rules, and the README gets written.
8. **Defend:** a short self-check, and a cheat sheet to keep open while you're questioned.

With a time box, a clock tracks the time and plans around your reading, not Claude's writing.

## Install

In Claude Code:

```
/plugin marketplace add yossigreen/sdlc-plugin
/plugin install sdlc@sdlc-plugin
```

To get updates later: `/plugin marketplace update sdlc-plugin`.

## Use

From the project folder, a new and empty one for a new assignment:

```
/sdlc <brief.pdf> <recording.mov> 2h
```

Give it any mix of files, links or text, and an optional time box. If the command name clashes with something else you have, use `/sdlc:sdlc`.

Claude keeps its notes in `.sdlc/` in the project. They are never committed.

## What you need

- [Claude Code](https://claude.com/claude-code)
- Python 3 (for the clock)
- For recordings: [uv](https://docs.astral.sh/uv/) and [ffmpeg](https://ffmpeg.org/) (`brew install uv ffmpeg` on a Mac)
- For the web app starter: Node 24 and Docker

## Recording a meeting

Transcription runs on your machine. The first run downloads the speech model (about 1.6 GB), and after that nothing leaves your computer. It is tuned for Hebrew mixed with English by default; for other languages Claude passes `--language`, such as `en`.

It runs on Apple Silicon by default. On other machines it uses the CPU, which is slower.

For speaker labels (ME and THEM), record with [OBS](https://obsproject.com/) on three audio tracks:

1. **Settings → Output:** tick Audio Tracks 1, 2 and 3.
2. **Audio Mixer → gear icon (Advanced Audio Properties):** put the microphone on tracks 1 and 2, and the screen or desktop audio on tracks 1 and 3.
3. Wear headphones, and record the screen too: what's shown is often never said aloud.

Tell the other side that you're recording.

## Your profile (optional)

After the first run, Claude offers to start `~/.claude/sdlc-profile.md`: your strengths and weak areas, with evidence. Later runs use it to keep the weak areas from costing you. It stays on your machine and isn't part of the plugin.

## The web app starter

For a web app built from scratch with no stack required, the skill can start from a template: NestJS, Drizzle on Postgres, Zod, React with Vite and TanStack Query, and Vitest, with linting and real-database tests already working. It's in `plugins/sdlc/skills/sdlc/starter`.
