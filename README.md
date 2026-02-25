# 🎬 RepoToViralVideo

> Turn any GitHub repository into a viral promo video in just one-click.

**RepoToViralVideo** analyzes any GitHub repository and generates a short, high-energy promo video designed to go viral on X/LinkedIn with AI voiceover, kinetic typography, animated stats, and background music.

<p align="left">
  <img src="app_demo.png" width="100%" alt="RepoToViralVideo">
</p>

> ⚡ **Powered by Gemini 3.1 Pro (`gemini-3.1-pro-preview`)** — Google's latest model for deep repo analysis, feature extraction, and engaging script generation.

No video editing skills needed. Just point it at a repo and get a ready-to-share video.

---

## ✨ Features

- 🔥 **Kinetic Typography:** Words slam in from all directions with spring physics
- 📊 **Animated Counters:** Star counts and fork counts animate from 0 to their final number
- 🎤 **AI Voiceover:** Gemini TTS or Qwen TTS generates natural, conversational narration
- 🎵 **Background Music:** 4 bundled royalty-free tracks (chill, upbeat, tech, hype) or use your own
- ⚡ **Fast Cuts:** Slide transitions between scenes, nothing stays static
- 🧠 **Smart Analysis:** Gemini 3.1 Pro or Qwen-Max reads the repo page directly and extracts impressive stats
- 🎯 **Adaptive Scenes:** Automatically selects different video styles based on repo maturity (4–6 scenes)
- 🖥️ **Web UI:** Modern frontend to generate videos right from your browser
- 🤖 **Dual AI Support:** Choose between **Gemini** (Google) or **Qwen** (Alibaba) for analysis

---

## 🎥 Demo

Here's a viral video generated for [awesome-llm-apps](https://github.com/Shubhamsaboo/awesome-llm-apps) (95K+ ⭐):

[![Awesome LLM Apps](https://img.youtube.com/vi/C6mMseavn8Q/maxresdefault.jpg)](https://youtu.be/C6mMseavn8Q)

---

## 🚀 Getting Started

### Prerequisites

- **Python 3.10+**
- **Node.js 18+**
- **FFmpeg:** `brew install ffmpeg` on macOS or `apt install ffmpeg` on Ubuntu
- **Gemini API key:** Get your API from [Vertex AI Studio](https://vertexai.google.com) or [Google AI Studio](https://aistudio.google.com).

### Installation

**Option 1: Quick Install (Make)**
```bash
# Install all dependencies with one command
make install-all
```

**Option 2: Manual Install**
```bash
# 1. Clone the repo
git clone https://github.com/Shubhamsaboo/repotovideo.git
cd repotovideo

# 2. Install all dependencies (Python + Node)
npm run install:all

# 3. Set your Gemini API key
export GEMINI_API_KEY="your-key-here"
```

**Option 3: Docker**
```bash
# Copy environment template
cp .env.example .env

# Edit .env and add your GEMINI_API_KEY

# Build and run with Docker Compose
docker-compose up -d
```

### Generate a Video (CLI)

**Using Gemini (default):**
```bash
python generate.py https://github.com/user/cool-repo
```

**Using Qwen:**
```bash
python generate.py https://github.com/user/cool-repo --provider qwen
```

**Customize with flags:**
```bash
python generate.py https://github.com/user/repo --provider gemini --music hype --voice Puck
python generate.py https://github.com/user/repo --provider qwen --music chill --voice warm
```

**Music moods:** `tech` (default), `hype`, `chill`, `upbeat`

**Voices:**
- **Gemini:** `Puck` (energetic), `Kore` (confident), `Aoede` (warm), `Charon` (deep)
- **Qwen:** `energetic`, `warm`, `confident`, `deep`, `friendly`

### Run the Web UI

**Option 1: Using Make (Recommended)**
```bash
# Start both servers with one command
make dev
```

**Option 2: Manual**
```bash
# Terminal 1 — Start the API server (from project root)
cd apps/api
python3 server.py

# Terminal 2 — Start the web frontend (from project root)
npm run dev:web
```

**Option 3: Docker**
```bash
docker-compose up -d
```

Open [http://localhost:3000](http://localhost:3000), enter your Gemini API key and a GitHub URL, pick your music and voice, and hit Generate. The API runs on port 8000 and the frontend on port 3000.

---

## 🏗️ How It Works

The pipeline runs in **3 steps**:

1. **AI Analysis & Script:** Gemini 3.1 Pro reads the repo page directly (via URL context), extracts stars, forks, features, and tech stack, then writes a punchy Fireship-style voiceover script with scene selection
2. **Generate Voiceover:** Gemini 2.5 Pro TTS creates natural narration with per-scene tone guidance ("say this with building excitement")
3. **Render Video:** Remotion renders dynamic React components into a 1080p MP4 with spring animations, transitions, and background music

The AI adapts the video based on repo maturity:

| Repo Size | Stars | Scenes | Hook Style |
|-----------|-------|--------|------------|
| 🚀 Viral | 10K+ | 6 | Animated star counter |
| 📈 Growing | 100–10K | 5 | Momentum ("X K+ and climbing") |
| 💡 New | <100 | 4 | Problem-focused |

---

## 🎤 Voice Options

All voices use Gemini 2.5 Pro TTS with conversational tone prompting:

| Voice | Style |
|-------|-------|
| **Puck** ⭐ | Playful, energetic: great for hype videos |
| **Kore** | Warm, confident |
| **Aoede** | Smooth, warm |
| **Charon** | Deep, authoritative |

---

## 📁 Project Structure

```
repotovideo/
├── generate.py                  # CLI entry point
├── Makefile                     # Common commands
├── docker-compose.yml           # Docker Compose configuration
├── Dockerfile.api               # API Docker image
├── Dockerfile.web               # Web Docker image
├── .env.example                 # Environment variables template
├── pytest.ini                   # Pytest configuration
├── .github/
│   └── workflows/
│       └── ci.yml               # GitHub Actions CI/CD
├── tests/
│   ├── test_analyzer.py         # Analyzer tests
│   ├── test_tts.py              # TTS tests
│   └── test_renderer.py         # Renderer tests
├── apps/
│   ├── api/                     # Python FastAPI backend
│   │   ├── server.py               # API server (port 8000)
│   │   ├── requirements.txt
│   │   └── pipeline/
│   │       ├── viral_analyzer.py    # Gemini 3.1 Pro repo analysis + URL context
│   │       ├── viral_tts.py         # Gemini 2.5 Pro TTS voiceover
│   │       └── viral_renderer.py    # Dynamic Remotion composition generator
│   ├── video/                   # Remotion video renderer
│   │   ├── src/
│   │   │   ├── TutorialVideo.tsx    # Main composition (auto-generated)
│   │   │   ├── Root.tsx             # Remotion root (auto-generated)
│   │   │   ├── types.ts             # RepoData interface
│   │   │   └── scenes/              # Scene components
│   │   │       ├── HookScene.tsx    # Star counter / momentum / problem hook
│   │   │       ├── WhatScene.tsx    # Kinetic title animation
│   │   │       ├── FeaturesScene.tsx
│   │   │       ├── TechScene.tsx
│   │   │       ├── StatsScene.tsx
│   │   │       └── CTAScene.tsx
│   │   └── public/music/           # Bundled royalty-free tracks
│   └── web/                     # Next.js frontend
│       ├── src/app/page.tsx         # Landing page + generate UI
│       └── public/assets/           # Visual assets + demo video
```

---

## 🛠️ Tech Stack

- **AI:** Gemini 3.1 Pro / Qwen-Max (analysis) + Gemini TTS / Edge TTS (voiceover)
- **Video:** [Remotion](https://remotion.dev) (React → MP4)
- **Backend:** FastAPI (Python)
- **Frontend:** Next.js + Framer Motion
- **Audio:** FFmpeg (WAV → MP3 conversion)
- **Testing:** pytest + pytest-cov
- **Deployment:** Docker + Docker Compose

---

## 🧪 Testing

```bash
# Run all tests
make test

# Run tests with coverage report
make test-cov

# Run linter
make lint
```

---

## 🐳 Docker

```bash
# Build images
make docker-build

# Start containers
make docker-up

# View logs
make docker-logs

# Stop containers
make docker-down
```

---

## 📄 License

MIT - fork it, customize it, make it yours.
