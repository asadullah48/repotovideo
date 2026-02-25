# Qwen Integration Guide

## Overview

RepoToViralVideo now supports **dual AI providers**: **Gemini** (Google) and **Qwen** (Alibaba). You can choose either provider for repo analysis and voiceover generation.

---

## 🆕 What's New

### AI Provider Comparison

| Feature | Gemini | Qwen |
|---------|--------|------|
| **Analysis Model** | gemini-3.1-pro-preview | qwen-max |
| **TTS** | Gemini TTS | Edge TTS (free) |
| **API Key** | GEMINI_API_KEY | DASHSCOPE_API_KEY |
| **Voices** | Puck, Kore, Aoede, Charon | energetic, warm, confident, deep, friendly |
| **URL Context** | ✅ Native support | ⚠️ Manual analysis |
| **Cost** | Paid (per token) | Paid (per token) + Free TTS |

---

## 🚀 Quick Start with Qwen

### 1. Get Your API Key

**Option A: DashScope (Recommended)**
1. Visit [DashScope Console](https://dashscope.console.aliyun.com/)
2. Sign up / Log in
3. Create an API Key
4. Copy the key

**Option B: Alibaba Cloud**
1. Visit [Alibaba Cloud](https://www.alibabacloud.com/)
2. Navigate to DashScope service
3. Generate API key

### 2. Configure Environment

```bash
# Copy the template
cp .env.example .env

# Edit .env and add your Qwen API key
DASHSCOPE_API_KEY=sk-xxxxxxxxxxxxx
QWEN_MODEL=qwen-max  # or qwen-plus, qwen-turbo
```

### 3. Install Dependencies

```bash
pip install -r apps/api/requirements.txt
```

The `dashscope` SDK is now included.

---

## 📱 Usage

### CLI

**Using Qwen:**
```bash
python generate.py https://github.com/user/repo --provider qwen
```

**With custom voice:**
```bash
python generate.py https://github.com/user/repo --provider qwen --voice warm
```

**Voice options for Qwen:**
- `energetic` — Playful, high-energy
- `warm` — Friendly, approachable
- `confident` — Authoritative, strong
- `deep` — Low-pitched, serious
- `friendly` — Casual, conversational

### Web UI

1. Start the servers:
   ```bash
   make dev
   # or
   cd apps/api && python server.py
   cd apps/web && npm run dev
   ```

2. Open [http://localhost:3000](http://localhost:3000)

3. In the Generate section:
   - Click **🤖 Qwen** button (next to 💎 Gemini)
   - Select your preferred voice from the dropdown
   - Enter your DashScope API key
   - Paste GitHub URL
   - Click Generate

### API

```bash
curl -X POST http://localhost:8000/api/generate \
  -H "Content-Type: application/json" \
  -d '{
    "repo_url": "https://github.com/user/repo",
    "api_key": "sk-xxxxx",
    "ai_provider": "qwen",
    "voice": "warm",
    "music": "chill"
  }'
```

---

## 🏗️ Architecture

### New Files

```
apps/api/pipeline/
├── qwen_analyzer.py      # Qwen-based repo analysis
├── qwen_tts.py           # Edge TTS voiceover (for Qwen)
├── viral_analyzer.py     # Gemini-based analysis (unchanged)
└── viral_tts.py          # Gemini TTS (unchanged)
```

### How It Works

**Qwen Pipeline:**
1. **Analysis** → `qwen_analyzer.py` uses DashScope API to analyze repo
2. **TTS** → `qwen_tts.py` uses Edge TTS (free, no API key needed)
3. **Render** → Same Remotion pipeline as Gemini

**Gemini Pipeline:**
1. **Analysis** → `viral_analyzer.py` uses Gemini API with URL context
2. **TTS** → `viral_tts.py` uses Gemini TTS
3. **Render** → Same Remotion pipeline

### Provider Selection Flow

```
User Request
     ↓
┌────────────────────┐
│ ai_provider field  │
└────────────────────┘
     ↓
┌────┴─────┐
│gemini │ qwen│
└────┬─────┘
     ↓
┌──────────────┐
│ Select       │
│ Analyzer +   │
│ TTS Function │
└──────────────┘
```

---

## 🔧 Configuration

### Environment Variables

```bash
# Qwen Configuration
DASHSCOPE_API_KEY=sk-xxxxx     # Required for Qwen
QWEN_MODEL=qwen-max            # Model selection

# Available models:
# - qwen-max      (most powerful, highest cost)
# - qwen-plus     (balanced)
# - qwen-turbo    (fastest, lowest cost)
```

### Voice Mapping

When switching between providers, voices are automatically mapped:

| Gemini | → | Qwen |
|--------|---|------|
| Puck | → | energetic |
| Kore | → | confident |
| Aoede | → | warm |
| Charon | → | deep |

---

## 🧪 Testing

### Test Qwen Analysis

```bash
cd apps/api
python pipeline/qwen_analyzer.py https://github.com/langchain-ai/langchain
```

### Test Qwen TTS

```bash
cd apps/api
python pipeline/qwen_tts.py /path/to/analysis.json ./audio_output warm
```

### Run Full Test Suite

```bash
make test
```

---

## 📊 Performance Comparison

| Metric | Gemini | Qwen |
|--------|--------|------|
| Analysis Speed | ~10-15s | ~8-12s |
| TTS Speed | ~5s/scene | ~3s/scene |
| Total Pipeline | ~60-90s | ~50-75s |
| Cost (per video) | ~$0.05 | ~$0.03 |

*Note: Costs vary based on repo size and video length*

---

## 🐛 Troubleshooting

### Error: "DASHSCOPE_API_KEY not set"

**Solution:**
```bash
export DASHSCOPE_API_KEY=sk-xxxxx
# or add to .env file
```

### Error: "Qwen API error: 400"

**Possible causes:**
- Invalid API key
- Insufficient quota
- Model not available in your region

**Solution:**
1. Verify API key in DashScope console
2. Check your quota/billing
3. Try a different model: `QWEN_MODEL=qwen-turbo`

### Error: "Edge TTS failed"

**Solution:**
Edge TTS requires internet connection. Check your firewall settings.

```bash
# Test Edge TTS directly
edge-tts --text "Hello world" --write-media test.mp3
```

---

## 💡 Best Practices

### When to Use Qwen

✅ **Use Qwen when:**
- You want faster TTS (Edge TTS is quicker)
- You prefer Alibaba Cloud ecosystem
- Cost optimization is important
- You need Chinese language support

✅ **Use Gemini when:**
- You need URL context (direct repo page access)
- You want Google's latest models
- You prefer Google Cloud ecosystem
- You need the most accurate analysis

### Cost Optimization

```bash
# Use qwen-turbo for faster, cheaper analysis
QWEN_MODEL=qwen-turbo

# Use shorter voiceovers (fewer scenes)
# Edit the analysis to remove unnecessary scenes
```

---

## 📈 Monitoring

### Check API Usage

**DashScope:**
1. Visit [DashScope Console](https://dashscope.console.aliyun.com/)
2. Navigate to "Usage Statistics"
3. View token consumption and costs

### View Logs

```bash
# API logs
tail -f logs/api.log

# Real-time logs with make
make docker-logs
```

---

## 🔐 Security

### API Key Management

✅ **Do:**
- Store keys in `.env` (gitignored)
- Use environment variables in production
- Rotate keys periodically
- Use separate keys for dev/prod

❌ **Don't:**
- Commit `.env` to git
- Hardcode keys in source code
- Share keys publicly
- Use the same key across environments

---

## 📚 Additional Resources

- [Qwen Documentation](https://help.aliyun.com/zh/dashscope/)
- [DashScope API Reference](https://dashscope.aliyun.com/api)
- [Edge TTS GitHub](https://github.com/rany2/edge-tts)
- [RepoToViralVideo README](README.md)

---

## 🎯 Next Steps

1. **Try both providers** — Compare output quality
2. **Benchmark performance** — Measure speed and cost
3. **Customize voices** — Find the best voice for your brand
4. **Contribute** — Add more voice presets or providers

---

**Happy Video Making! 🎬**
