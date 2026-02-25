# 🎬 RepoToViralVideo

> Turn any GitHub repository into a viral promo video in just one click.

**RepoToViralVideo** analyzes any GitHub repository and generates a short, high-energy promo video designed to go viral on X/LinkedIn with AI voiceover, kinetic typography, animated stats, and background music.

<p align="left">
  <img src="app_demo.png" width="100%" alt="RepoToViralVideo">
</p>

> ⚡ **Triple AI Support:** Choose between **Gemini 3.1 Pro** (Google), **Qwen-Max** (Alibaba), or **Claude 3.5 Sonnet** (Anthropic) for analysis + **Gemini TTS** or **Edge TTS** (free) for voiceover.

No video editing skills needed. Just point it at a repo and get a ready-to-share video.

---

## ✨ Features

- 🤖 **Triple AI Providers:** Switch between Gemini (Google), Qwen (Alibaba), or Claude (Anthropic) for analysis
- 🔥 **Kinetic Typography:** Words slam in from all directions with spring physics
- 📊 **Animated Counters:** Star counts and fork counts animate from 0 to final number
- 🎤 **AI Voiceover:** Natural, conversational narration with tone guidance
- 🎵 **Background Music:** 4 bundled royalty-free tracks (chill, upbeat, tech, hype)
- ⚡ **Fast Cuts:** Slide transitions between scenes, nothing stays static
- 🧠 **Smart Analysis:** AI extracts impressive stats, features, and selling points
- 🎯 **Adaptive Scenes:** Auto-selects video style based on repo maturity (4–6 scenes)
- 🖥️ **Web UI:** Modern frontend to generate videos from your browser
- 🐳 **Docker Ready:** One-command deployment with Docker Compose
- 🧪 **Tested:** Comprehensive test suite with pytest
- 🚀 **CI/CD:** GitHub Actions for automated testing and builds

---

## 🎥 Demo

Here's a viral video generated for [awesome-llm-apps](https://github.com/Shubhamsaboo/awesome-llm-apps) (95K+ ⭐):

[![Awesome LLM Apps](https://img.youtube.com/vi/C6mMseavn8Q/maxresdefault.jpg)](https://youtu.be/C6mMseavn8Q)

---

## 🚀 Quick Start

### 1-Minute Setup

```bash
# Clone the repo
git clone https://github.com/Shubhamsaboo/repotovideo.git
cd repotovideo

# Install all dependencies
make install-all

# Set your API key (Gemini or Qwen)
export GEMINI_API_KEY="your-key-here"
# OR
export DASHSCOPE_API_KEY="your-key-here"

# Generate your first video!
python generate.py https://github.com/langchain-ai/langchain
```

---

## 📋 Prerequisites

| Requirement | Version | Install |
|-------------|---------|---------|
| Python | 3.10+ | [python.org](https://python.org) |
| Node.js | 18+ | [nodejs.org](https://nodejs.org) |
| FFmpeg | Latest | `brew install ffmpeg` (macOS) / `apt install ffmpeg` (Ubuntu) |

### API Keys (Choose One)

| Provider | Get Key | Cost |
|----------|---------|------|
| **Gemini** | [Google AI Studio](https://aistudio.google.com/apikey) | ~$0.05/video |
| **Qwen** | [DashScope Console](https://dashscope.console.aliyun.com/) | ~$0.03/video + Free TTS |
| **Claude** | [Anthropic Console](https://console.anthropic.com/) | ~$0.04/video + Free TTS |

---

## 💻 Usage

### CLI (Command Line)

**Generate with Gemini (default):**
```bash
python generate.py https://github.com/user/repo
```

**Generate with Qwen:**
```bash
python generate.py https://github.com/user/repo --provider qwen
```

**Generate with Claude:**
```bash
python generate.py https://github.com/user/repo --provider claude
```

**Customize options:**
```bash
python generate.py https://github.com/user/repo \
  --provider gemini \
  --music hype \
  --voice Puck \
  --music-volume 0.25
```

**Available options:**
| Flag | Values | Default |
|------|--------|---------|
| `--provider` | `gemini`, `qwen`, `claude` | `gemini` |
| `--music` | `tech`, `hype`, `chill`, `upbeat` | `tech` |
| `--voice` (Gemini) | `Puck`, `Kore`, `Aoede`, `Charon` | `Puck` |
| `--voice` (Qwen/Claude) | `energetic`, `warm`, `confident`, `deep`, `friendly` | `energetic` |
| `--music-volume` | `0.0` – `1.0` | `0.22` |
| `--output` | Custom filename | `viral-<repo>.mp4` |
| `--skip-render` | Flag only | — |

### Web UI

**Option 1: Using Make**
```bash
make dev
```

**Option 2: Manual**
```bash
# Terminal 1 — API server
cd apps/api && python3 server.py

# Terminal 2 — Web frontend
cd apps/web && npm run dev
```

**Option 3: Docker**
```bash
docker-compose up -d
```

Open [http://localhost:3000](http://localhost:3000) and:
1. Select AI provider (💎 Gemini or 🤖 Qwen)
2. Enter your API key
3. Paste GitHub URL
4. Choose music and voice
5. Click **Generate Viral Video**

---

## 🏗️ How It Works

```
┌─────────────────┐     ┌──────────────────┐     ┌─────────────────┐
│   AI Analysis   │────▶│  Voiceover (TTS) │────▶│  Video Render   │
│ (Gemini/Qwen/   │     │ (Gemini/Edge)    │     │   (Remotion)    │
│    Claude)      │     │                  │     │                 │
└─────────────────┘     └──────────────────┘     └─────────────────┘
       15-20s                   10-15s                  30-60s
```

### Step-by-Step Pipeline

1. **AI Analysis & Script** (15-20s)
   - Reads GitHub repo page directly
   - Extracts stars, forks, features, tech stack
   - Writes punchy Fireship-style voiceover script
   - Selects appropriate scenes based on repo maturity

2. **Generate Voiceover** (10-15s)
   - Creates natural narration with tone guidance
   - Per-scene voice direction (excitement, confidence, etc.)
   - Outputs MP3 files for each scene

3. **Render Video** (30-60s)
   - Remotion renders React components to 1080p MP4
   - Spring animations, slide transitions
   - Background music mixed at configurable volume

### Adaptive Scene Selection

| Repo Size | Stars | Scenes | Hook Style |
|-----------|-------|--------|------------|
| 🚀 Viral | 10K+ | 6 | Animated star counter |
| 📈 Growing | 100–10K | 5 | Momentum ("X K+ and climbing") |
| 💡 New | <100 | 4 | Problem-focused |

---

## 🎤 Voice Options

### Gemini TTS Voices
| Voice | Style | Best For |
|-------|-------|----------|
| **Puck** ⭐ | Playful, energetic | Hype videos, tech demos |
| **Kore** | Warm, confident | Professional content |
| **Aoede** | Smooth, warm | Tutorials, explainers |
| **Charon** | Deep, authoritative | Serious topics |

### Qwen TTS Voices (Edge TTS)
| Voice | Style | Best For |
|-------|-------|----------|
| **energetic** ⭐ | Upbeat, lively | Promo videos |
| **warm** | Friendly, approachable | Community projects |
| **confident** | Strong, authoritative | Enterprise tools |
| **deep** | Low-pitched, serious | Advanced tech |
| **friendly** | Casual, conversational | Open source |

### Claude TTS Voices (Edge TTS)
*Same as Qwen — uses Edge TTS for free, high-quality voiceover*

---

## 📁 Project Structure

```
repotovideo/
├── 📄 generate.py                 # CLI entry point
├── 📋 Makefile                    # Common commands
├── 🐳 docker-compose.yml          # Docker orchestration
├── 📦 Dockerfile.api              # API container
├── 📦 Dockerfile.web              # Web container
├── 🔧 .env.example                # Environment template
├── 🧪 pytest.ini                  # Test configuration
├── 📚 README.md                   # This file
├── 📚 QWEN_GUIDE.md               # Qwen setup guide
├── 📚 POLISH_SUMMARY.md           # Technical improvements
├── .github/
│   └── workflows/
│       └── ci.yml                 # GitHub Actions CI/CD
├── tests/
│   ├── test_analyzer.py           # Analyzer unit tests
│   ├── test_tts.py                # TTS unit tests
│   └── test_renderer.py           # Renderer unit tests
├── apps/
│   ├── api/                       # FastAPI backend
│   │   ├── server.py              # API server (port 8000)
│   │   ├── requirements.txt       # Python dependencies
│   │   └── pipeline/
│   │       ├── viral_analyzer.py  # Gemini analysis
│   │       ├── viral_tts.py       # Gemini TTS
│   │       ├── qwen_analyzer.py   # Qwen analysis
│   │       ├── qwen_tts.py        # Edge TTS
│   │       ├── claude_analyzer.py # Claude analysis
│   │       └── viral_renderer.py  # Video composition
│   ├── video/                     # Remotion renderer
│   │   ├── src/
│   │   │   ├── TutorialVideo.tsx  # Main composition
│   │   │   ├── Root.tsx           # Remotion root
│   │   │   ├── types.ts           # TypeScript types
│   │   │   └── scenes/            # Scene components
│   │   │       ├── HookScene.tsx  # Opening hook
│   │   │       ├── WhatScene.tsx  # What is it
│   │   │       ├── FeaturesScene.tsx
│   │   │       ├── TechScene.tsx
│   │   │       ├── StatsScene.tsx
│   │   │       └── CTAScene.tsx   # Call to action
│   │   └── public/music/          # Background tracks
│   └── web/                       # Next.js frontend
│       ├── src/app/page.tsx       # Main UI
│       └── public/assets/         # Static assets
```

---

## 🛠️ Tech Stack

| Layer | Technology |
|-------|------------|
| **AI Analysis** | Gemini 3.1 Pro / Qwen-Max / Claude 3.5 Sonnet |
| **AI Voiceover** | Gemini TTS / Edge TTS (free) |
| **Video Engine** | Remotion 4.0 (React → MP4) |
| **Backend** | FastAPI (Python 3.11) |
| **Frontend** | Next.js 15 + Framer Motion |
| **Styling** | Tailwind CSS v4 |
| **Audio** | FFmpeg (WAV → MP3) |
| **Testing** | pytest + pytest-cov |
| **Deployment** | Docker + Docker Compose |
| **CI/CD** | GitHub Actions |

---

## 🧪 Testing

```bash
# Run all tests
make test

# Run with coverage report
make test-cov

# Run linter
make lint
```

Coverage report generated at `htmlcov/index.html`

---

## 🐳 Docker

```bash
# Build images
make docker-build

# Start all services
make docker-up

# View logs
make docker-logs

# Stop services
make docker-down

# Rebuild from scratch
make docker-rebuild
```

---

## 📚 Documentation

| File | Description |
|------|-------------|
| [README.md](README.md) | Main documentation (this file) |
| [QWEN_GUIDE.md](QWEN_GUIDE.md) | Complete Qwen setup and usage guide |
| [POLISH_SUMMARY.md](POLISH_SUMMARY.md) | Technical improvements and architecture |

---

## 🤝 Contributing

Contributions welcome! Please:

1. Fork the repository
2. Create a feature branch (`git checkout -b feature/amazing-feature`)
3. Run tests (`make test`)
4. Commit your changes (`git commit -m 'feat: add amazing feature'`)
5. Push to the branch (`git push origin feature/amazing-feature`)
6. Open a Pull Request

---

## 📄 License

MIT License — fork it, customize it, make it yours.

---

## 🙏 Acknowledgments

- [Remotion](https://remotion.dev) for the video rendering engine
- [Google Gemini](https://ai.google.dev) for AI analysis and TTS
- [Alibaba Qwen](https://www.aliyun.com/product/dashscope) for alternative AI
- [Anthropic Claude](https://www.anthropic.com/) for advanced reasoning
- [Edge TTS](https://github.com/rany2/edge-tts) for free voiceover
- [Framer Motion](https://www.framer.com/motion/) for smooth animations

---

<p align="center">
  <strong>Made with ❤️ for the open source community</strong>
</p>
#   r e p o t o v i d e o  
 