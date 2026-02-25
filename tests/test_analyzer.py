"""
Tests for the viral video analyzer module.
"""

import pytest
import json
from apps.api.pipeline.viral_analyzer import (
    _parse_stars,
    _strip_json_fences,
    _fix_empty_values,
    _sanitize_nulls,
    _robust_parse_json,
)


class TestParseStars:
    """Tests for star count parsing."""
    
    def test_integer_input(self):
        assert _parse_stars(1000) == 1000
        assert _parse_stars(0) == 0
    
    def test_float_input(self):
        assert _parse_stars(1.5) == 1
    
    def test_string_plain_number(self):
        assert _parse_stars("1000") == 1000
        assert _parse_stars("1,000,000") == 1000000
    
    def test_string_with_k(self):
        assert _parse_stars("10K") == 10000
        assert _parse_stars("10k") == 10000
        assert _parse_stars("10.5K") == 10500
        assert _parse_stars("10K+") == 10000
    
    def test_string_with_m(self):
        assert _parse_stars("1M") == 1000000
        assert _parse_stars("1.5M") == 1500000
    
    def test_invalid_string(self):
        assert _parse_stars("invalid") == 0
        assert _parse_stars("") == 0
    
    def test_none_input(self):
        assert _parse_stars(None) == 0


class TestStripJsonFences:
    """Tests for JSON fence stripping."""
    
    def test_no_fences(self):
        text = '{"key": "value"}'
        assert _strip_json_fences(text) == text
    
    def test_with_backtick_fences(self):
        text = '```json\n{"key": "value"}\n```'
        result = _strip_json_fences(text)
        assert result == '{"key": "value"}'
    
    def test_with_only_opening_fence(self):
        text = '```\n{"key": "value"}'
        result = _strip_json_fences(text)
        assert result == '{"key": "value"}'
    
    def test_with_only_closing_fence(self):
        text = '{"key": "value"}\n```'
        result = _strip_json_fences(text)
        assert result == '{"key": "value"}'


class TestFixEmptyValues:
    """Tests for fixing empty JSON values."""
    
    def test_empty_value_before_comma(self):
        text = '{"key":, "other": "value"}'
        result = _fix_empty_values(text)
        assert result == '{"key": null, "other": "value"}'
    
    def test_empty_value_before_brace(self):
        text = '{"key":}'
        result = _fix_empty_values(text)
        assert result == '{"key": null}'
    
    def test_empty_value_with_newline(self):
        text = '{"key":\n}'
        result = _fix_empty_values(text)
        assert result == '{"key":\n}'  # This pattern isn't handled
    
    def test_valid_json_unchanged(self):
        text = '{"key": "value"}'
        result = _fix_empty_values(text)
        assert result == text


class TestSanitizeNulls:
    """Tests for null value sanitization."""
    
    def test_list_fields(self):
        data = {"features": None, "tech_stack": None}
        result = _sanitize_nulls(data)
        assert result["features"] == []
        assert result["tech_stack"] == []
    
    def test_dict_fields(self):
        data = {"voiceover_scripts": None}
        result = _sanitize_nulls(data)
        assert result["voiceover_scripts"] == {}
    
    def test_numeric_fields(self):
        data = {"stars": None, "forks": None}
        result = _sanitize_nulls(data)
        assert result["stars"] == 0
        assert result["forks"] == 0
    
    def test_string_fields(self):
        data = {"name": None, "description": None}
        result = _sanitize_nulls(data)
        assert result["name"] == ""
        assert result["description"] == ""
    
    def test_valid_values_unchanged(self):
        data = {"features": ["feat1"], "stars": 100, "name": "test"}
        result = _sanitize_nulls(data)
        assert result["features"] == ["feat1"]
        assert result["stars"] == 100
        assert result["name"] == "test"


class TestRobustParseJson:
    """Tests for robust JSON parsing."""
    
    def test_valid_json(self):
        text = '{"name": "test", "stars": 100}'
        result = _robust_parse_json(text)
        assert result["name"] == "test"
        assert result["stars"] == 100
    
    def test_json_with_fences(self):
        text = '```json\n{"name": "test"}\n```'
        result = _robust_parse_json(text)
        assert result["name"] == "test"
    
    def test_json_with_comments(self):
        text = '{"name": "test" // comment\n}'
        result = _robust_parse_json(text)
        assert result["name"] == "test"
    
    def test_json_with_trailing_comma(self):
        text = '{"name": "test",}'
        result = _robust_parse_json(text)
        assert result["name"] == "test"
    
    def test_json_with_empty_values(self):
        text = '{"name":, "stars": 100}'
        result = _robust_parse_json(text)
        assert result["name"] == ""
        assert result["stars"] == 100
    
    def test_empty_string_raises(self):
        with pytest.raises(ValueError):
            _robust_parse_json("")
    
    def test_invalid_json_raises(self):
        with pytest.raises(ValueError):
            _robust_parse_json("not valid json")


class TestRepoAnalysisDataclass:
    """Tests for RepoAnalysis dataclass."""
    
    def test_create_valid_analysis(self):
        from apps.api.pipeline.viral_analyzer import RepoAnalysis
        
        analysis = RepoAnalysis(
            name="test-repo",
            full_name="user/test-repo",
            description="A test repo",
            stars=100,
            forks=50,
            language="Python",
            topics=["test", "demo"],
            frameworks=["FastAPI"],
            features=[{"emoji": "🚀", "title": "Fast", "desc": "Very fast"}],
            tech_stack=[{"emoji": "🐍", "name": "Python"}],
            hook_style="counter",
            hook_text="100+ stars!",
            tagline="The best repo",
            scenes=["hook", "what", "features", "cta"],
            voiceover_scripts={"hook": "Check this out", "cta": "Star now"},
            music_mood="hype",
        )
        
        assert analysis.name == "test-repo"
        assert analysis.stars == 100
        assert len(analysis.scenes) == 4
        assert "hook" in analysis.scenes
