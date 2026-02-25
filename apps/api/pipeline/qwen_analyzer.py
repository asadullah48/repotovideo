"""
🔥 Viral Video Analyzer — Qwen

Analyzes a GitHub repo using Qwen (Alibaba's LLM) and produces
everything needed for a viral promo video.

Uses DashScope API for Qwen models.
"""

import json
import os
import asyncio
import sys
import re
from dataclasses import dataclass
from typing import Optional

import dashscope
from dashscope import Generation
from loguru import logger


MAX_RETRIES = 3
DEFAULT_MODEL = "qwen-max"


def _parse_stars(value) -> int:
    """Parse star/fork count that may be a string like '17.8K', '95K+', or '1.2M'."""
    if isinstance(value, (int, float)):
        return int(value)
    if not isinstance(value, str):
        return 0
    s = value.strip().replace(",", "").replace("+", "")
    multiplier = 1
    if s.upper().endswith("K"):
        multiplier = 1000
        s = s[:-1]
    elif s.upper().endswith("M"):
        multiplier = 1_000_000
        s = s[:-1]
    try:
        return int(float(s) * multiplier)
    except ValueError:
        return 0


def _strip_json_fences(text: str) -> str:
    """Strip markdown code fences if Qwen wrapped the JSON response."""
    text = text.strip()
    if text.startswith("```"):
        text = text.split("\n", 1)[1] if "\n" in text else text[3:]
    if text.endswith("```"):
        text = text[:-3]
    return text.strip()


def _clean_json_string(text: str) -> str:
    """Remove JS-style comments and fix common JSON quirks."""
    lines = text.split("\n")
    cleaned = []
    for line in lines:
        in_string = False
        escape = False
        comment_start = None
        for i, ch in enumerate(line):
            if escape:
                escape = False
                continue
            if ch == '\\':
                escape = True
                continue
            if ch == '"':
                in_string = not in_string
            elif ch == '/' and not in_string and i + 1 < len(line) and line[i + 1] == '/':
                comment_start = i
                break
        if comment_start is not None:
            line = line[:comment_start].rstrip()
        cleaned.append(line)
    text = "\n".join(cleaned)
    text = re.sub(r',\s*([}\]])', r'\1', text)
    return text


def _fix_empty_values(text: str) -> str:
    """Fix JSON with empty values like \"key\":, instead of \"key\": null,"""
    text = re.sub(r':\s*,', ': null,', text)
    text = re.sub(r':\s*}', ': null}', text)
    return text


def _robust_parse_json(raw: str) -> dict:
    """Parse JSON from Qwen with multiple fallback strategies."""
    if not raw or not raw.strip():
        raise ValueError("Qwen returned an empty response.")

    text = _strip_json_fences(raw)
    text = _fix_empty_values(text)

    # Attempt 1: direct parse
    try:
        data = json.loads(text)
        return _sanitize_nulls(data)
    except json.JSONDecodeError:
        pass

    # Attempt 2: clean comments + trailing commas
    cleaned = _clean_json_string(text)
    cleaned = _fix_empty_values(cleaned)
    try:
        data = json.loads(cleaned)
        return _sanitize_nulls(data)
    except json.JSONDecodeError:
        pass

    # Attempt 3: fix invalid escape sequences
    fixed = re.sub(r'\\(?!["\\/bfnrtu])', r'\\\\', cleaned)
    try:
        data = json.loads(fixed)
        return _sanitize_nulls(data)
    except json.JSONDecodeError as e:
        logger.error(f"All JSON parse attempts failed. Raw ({len(raw)} chars):\n{raw[:1500]}")
        raise ValueError(f"Could not parse Qwen response as JSON: {e}") from e


_LIST_FIELDS = {"topics", "frameworks", "features", "tech_stack", "scenes"}
_DICT_FIELDS = {"voiceover_scripts"}


def _sanitize_nulls(data: dict) -> dict:
    """Convert null values to appropriate empty defaults."""
    for key, val in data.items():
        if val is None:
            if key in _LIST_FIELDS:
                data[key] = []
            elif key in _DICT_FIELDS:
                data[key] = {}
            elif key in ("stars", "forks"):
                data[key] = 0
            else:
                data[key] = ""
    return data


@dataclass
class RepoAnalysis:
    name: str
    full_name: str
    description: str
    stars: int
    forks: int
    language: str
    topics: list[str]
    frameworks: list[str]
    features: list[dict]
    tech_stack: list[dict]
    hook_style: str
    hook_text: str
    tagline: str
    scenes: list[str]
    voiceover_scripts: dict[str, str]
    music_mood: str


SYSTEM_PROMPT = """You are a viral video producer analyzing GitHub repos. Your job is to extract the most impressive, shareable aspects and write punchy voiceover scripts.

I'm giving you a GitHub repo URL. Analyze the repo and extract impressive stats, features, and selling points.

RULES:
- Write like Fireship — punchy, opinionated, no filler
- Stars and forks must be actual numbers from the repo page, not made up
- Voiceover must sound conversational, not robotic
- Keep everything SHORT. 30-45 second video.
- Return 3-4 features max, up to 8 tech_stack items
- tagline: 8 words max
- hook_text: opening hook to grab attention in 3 seconds
- hook_style: choose "counter" if the repo has massive stars (>10K), "momentum" if growing (>100 stars), or "problem" if newer/smaller — focus on the problem it solves
- scenes: choose which scenes to include from [hook, what, features, tech, stats, cta]. Always include hook, what, features, cta. Only include "tech" if the tech stack is interesting enough to feature. Only include "stats" if the numbers are impressive.
- voiceover_scripts: write a script for EVERY key (hook, what, features, tech, stats, cta) regardless of scenes chosen
- If <100 stars, focus voiceovers on WHAT IT DOES, not vanity metrics
- If >10K stars, lead with impressive numbers in the hook

Return ONLY valid JSON with this exact structure:
{
    "name": "repo-name",
    "full_name": "owner/repo-name",
    "description": "short description",
    "stars": 12345,
    "forks": 1234,
    "language": "Python",
    "topics": ["topic1", "topic2"],
    "frameworks": ["framework1"],
    "features": [{"emoji": "🚀", "title": "Fast", "desc": "Very fast"}],
    "tech_stack": [{"emoji": "🐍", "name": "Python"}],
    "hook_style": "counter",
    "hook_text": "12K+ stars!",
    "tagline": "The best repo ever",
    "scenes": ["hook", "what", "features", "cta"],
    "voiceover_scripts": {
        "hook": "script here",
        "what": "script here",
        "features": "script here",
        "tech": "script here",
        "stats": "script here",
        "cta": "script here"
    },
    "music_mood": "hype"
}"""


async def analyze_repo_for_viral(repo_url: str) -> RepoAnalysis:
    """Analyze a repo using Qwen for viral video generation.

    Retries up to MAX_RETRIES times on failure.
    """
    api_key = os.environ.get("DASHSCOPE_API_KEY") or os.environ.get("QWEN_API_KEY")
    if not api_key:
        raise ValueError("DASHSCOPE_API_KEY or QWEN_API_KEY not set")
    
    dashscope.api_key = api_key
    
    model = os.environ.get("QWEN_MODEL", DEFAULT_MODEL)
    last_error = None

    for attempt in range(1, MAX_RETRIES + 1):
        try:
            logger.info(f"Qwen attempt {attempt}/{MAX_RETRIES}: Analyzing {repo_url}...")

            # Build prompt with URL context
            prompt = f"""Analyze this GitHub repository for creating a viral promo video: {repo_url}

Visit the repository page and extract:
1. Star count and fork count
2. Main programming language
3. Key features and selling points
4. Tech stack
5. Topics and frameworks

Then write a punchy, Fireship-style voiceover script for a 30-45 second promo video."""

            response = Generation.call(
                model=model,
                messages=[
                    {"role": "system", "content": SYSTEM_PROMPT},
                    {"role": "user", "content": prompt}
                ],
                result_format='message',
            )

            if response.status_code != 200:
                raise ValueError(f"Qwen API error: {response.code} - {response.message}")

            raw = response.output.choices[0].message.content
            logger.info(f"Qwen got response ({len(raw) if raw else 0} chars)")

            data = _robust_parse_json(raw)
            return _build_analysis(data)

        except Exception as e:
            last_error = e
            logger.warning(f"Qwen attempt {attempt} failed: {e}")
            if attempt < MAX_RETRIES:
                wait = attempt * 2
                logger.info(f"Retrying in {wait}s...")
                await asyncio.sleep(wait)

    raise ValueError(f"Failed after {MAX_RETRIES} attempts. Last error: {last_error}")


def _build_analysis(data: dict) -> RepoAnalysis:
    """Build a RepoAnalysis from parsed JSON data."""
    stars = _parse_stars(data.get("stars", 0))
    forks = _parse_stars(data.get("forks", 0))

    scenes = data.get("scenes") or ["hook", "what", "features", "cta"]
    features = (data.get("features") or [])[:4]
    tech_stack = (data.get("tech_stack") or [])[:8]

    # Drop scenes that have no data to display
    if not features and "features" in scenes:
        scenes = [s for s in scenes if s != "features"]
    if not tech_stack and "tech" in scenes:
        scenes = [s for s in scenes if s != "tech"]
    if stars < 100 and "stats" in scenes:
        scenes = [s for s in scenes if s != "stats"]

    voiceover = data.get("voiceover_scripts") or {}
    voiceover = {k: v for k, v in voiceover.items() if k in scenes and v}

    # Safety: ensure every chosen scene has a voiceover
    repo_name = data.get("name", "this repo")
    for scene_id in scenes:
        if scene_id not in voiceover:
            voiceover[scene_id] = f"Check out {repo_name} on GitHub."

    return RepoAnalysis(
        name=data.get("name", ""),
        full_name=data.get("full_name", ""),
        description=data.get("description", ""),
        stars=stars,
        forks=forks,
        language=data.get("language", ""),
        topics=data.get("topics") or [],
        frameworks=data.get("frameworks") or [],
        features=features,
        tech_stack=tech_stack,
        hook_style=data.get("hook_style") or "problem",
        hook_text=data.get("hook_text", ""),
        tagline=data.get("tagline", ""),
        scenes=scenes,
        voiceover_scripts=voiceover,
        music_mood=data.get("music_mood") or "tech",
    )


if __name__ == "__main__":
    from dataclasses import asdict

    if len(sys.argv) < 2:
        print("Usage: python qwen_analyzer.py <github-url>")
        sys.exit(1)

    async def main():
        url = sys.argv[1]
        analysis = await analyze_repo_for_viral(url)
        print(json.dumps(asdict(analysis), indent=2))

    asyncio.run(main())
