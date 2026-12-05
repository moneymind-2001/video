# AI Social Growth Studio

A self-hostable web app that turns a prompt into a narrated vertical video draft:
- AI writes an original short-form script and scene plan.
- OpenAI generates scene images and a voice-over.
- FFmpeg assembles a 9:16 MP4 with subtitles.
- User downloads/reviews the result before publishing.

## Important reality check
This repository provides a working AI video-*draft* generator. It creates videos from generated still images with motion effects, narration and subtitles. It does **not** generate continuous cinematic video footage. That requires a separate video-generation provider and usually incurs additional usage charges.

Publishing and analytics are deliberately not falsely advertised as turnkey: YouTube, Meta and TikTok require developer applications, OAuth, permissions, review/approval and platform-specific upload flows. Connect those after generation works. Never paste API secrets into the browser or commit `.env`.

## Run locally
1. Install Node.js 20+ and FFmpeg.
2. Copy `.env.example` to `.env.local`.
3. Add your OpenAI API key.
4. Run `npm install` then `npm run dev`.
5. Open http://localhost:3000.

## Deploy
Use a Node hosting service that supports FFmpeg and long-running requests (for example a container service). GitHub Pages is static hosting and cannot run this backend. The included Dockerfile installs FFmpeg. Configure `OPENAI_API_KEY` as a server-side environment secret.

For production, move generation into a background job queue and store outputs in S3-compatible object storage. The local `public/generated` directory is suitable only for testing and ephemeral deployments.

## Cost and safety
Image generation and text-to-speech are API usage and are not guaranteed free. Each video generates multiple images plus one audio file. Start with a short test and monitor OpenAI usage limits. The app validates duration (60–90 seconds), caps scene count, and does not publish automatically.

## Publishing roadmap
- YouTube: implement OAuth 2.0 and YouTube Data API `videos.insert`; request only required scopes.
- Facebook/Instagram: Meta Graph API publishing requires an eligible Page/Professional account, access tokens and app permissions. Reels publishing is a multi-step container/publish workflow.
- TikTok: Content Posting API requires an app, OAuth scopes and often audit/approval; direct posting availability is not guaranteed for an unreviewed app.
- Analytics: use each platform's approved insights APIs; metrics and retention availability differ by platform.

Add an explicit review/approval screen before any public post. Keep OAuth tokens encrypted at rest, provide disconnect/delete controls, and comply with platform policies.

## Project structure
- `app/page.tsx`: user interface
- `app/api/generate/route.ts`: generation endpoint
- `lib/video.ts`: FFmpeg rendering
- `lib/schema.ts`: request validation
