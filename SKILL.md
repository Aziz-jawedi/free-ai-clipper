---
name: free-ai-clipper
description: Turn a long video, stream or podcast into ready-to-post vertical Shorts/TikToks/Reels for clipping campaigns, for free. Use when the user wants to clip a stream, make Shorts from a long video, or do clipping (Content Rewards / Whop) work.
---

# Free AI Clipper

Everything runs on the user's computer: ffmpeg cuts the video, faster-whisper listens, and YOU (the AI agent) pick the moments. No API key, no paid service.

## Setup (once)
1. Check `ffmpeg -version` and `python --version` (3.10+). Install what is missing (ffmpeg from ffmpeg.org or winget, Python from python.org).
2. `pip install faster-whisper numpy`
3. Tell the user: ready.

## Clip a video
1. Get the video file path from the user. Only clip content the user is allowed to clip (their own video, or a campaign's source content). Never download content they have no rights to.
2. Run `python scripts/clip.py find "<video>"`. It writes `<video>_clips/transcript.txt` (every sentence with times, 🔥 where the voice got loud) and `candidates.md`.
3. Read `transcript.txt` and pick 3-8 moments people would share: a big reaction, a surprise, a funny fail, a hot take, a clear useful tip.
   - 15-60 seconds each. Start ON the moment (the first 2 seconds decide everything), end right after the payoff.
   - Be harsh: reject anything that needs earlier context, or starts with "so, yeah".
   - Write a hook title (max 7 words) and a post caption with 3 hashtags for each.
4. Save them to `<video>_clips/picks.json`: `[{"start": 812.4, "end": 841.0, "title": "...", "caption": "..."}]`
5. Run `python scripts/clip.py make "<video>"`. Each clip becomes `clip_01.mp4` (1080x1920, blurred fill, word-by-word captions, hook title) plus `clip_01_caption.txt`.
6. Show the user the list of clips with their titles.

## Clipping campaigns (tell the user once)
- Join only free campaigns. A campaign that asks for money to join is a scam.
- Never use bots or bought views: clips get rejected even after approval.
- Check each campaign's rate, remaining budget, allowed platforms and minimum payout before posting.
