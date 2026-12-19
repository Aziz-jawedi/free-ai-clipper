# Free AI Clipper: a free skill by MR geez ai

Give it a long stream, video or podcast. It finds the moments people actually share and turns them into ready-to-post vertical clips (1080x1920) with a hook title, word-by-word captions and a post caption with hashtags. Made for clipping campaigns (Content Rewards and others). No subscription, no API key: it runs on your computer with ffmpeg and faster-whisper, and your AI agent picks the moments.

## How it works
1. Takes only the audio, so a long stream stays small.
2. Listens to everything on your computer (faster-whisper) and marks where the streamer got loud.
3. Your AI agent reads the transcript and keeps only the moments people share. It is told to be harsh.
4. Cuts each moment into a vertical clip with captions and a hook title, plus a caption file for posting.

## Install
**Claude Code (paid, best results):** put this folder in `~/.claude/skills/free-ai-clipper`, open Claude Code and say: "hey, set up the clipper". Then: "hey, clip this stream" and give it your file.
**OpenCode (free):** put this folder in `~/.config/opencode/skills/free-ai-clipper`, restart OpenCode, pick a free model and say the same thing. Free models are slower and their picks are rougher.
**Any other agent:** point it at `SKILL.md`.

## Requirements
ffmpeg, Python 3.10+, `pip install faster-whisper numpy`. The first run downloads the speech model.

## Rules for clipping campaigns
Only clip content you are allowed to clip (a campaign's source files or your own videos). Never pay to join a campaign: that is a scam. No bots, no bought views.

## License
MIT.
