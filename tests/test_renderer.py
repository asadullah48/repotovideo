"""
Tests for the viral video renderer module.
"""

import pytest
from pathlib import Path
from unittest.mock import patch, MagicMock


class TestRenderError:
    """Tests for RenderError exception."""
    
    def test_render_error_creation(self):
        from apps.api.pipeline.viral_renderer import RenderError
        
        error = RenderError("Test error message")
        assert str(error) == "Test error message"


class TestSanitizeJsString:
    """Tests for JavaScript string sanitization."""
    
    def test_smart_quotes_replaced(self):
        from apps.api.pipeline.viral_renderer import _sanitize_js_string
        
        text = "Hello 'world' with "smart" quotes"
        result = _sanitize_js_string(text)
        assert "'" in result
        assert '"' in result
        assert "\u2018" not in result
        assert "\u2019" not in result
        assert "\u201c" not in result
        assert "\u201d" not in result
    
    def test_dashes_replaced(self):
        from apps.api.pipeline.viral_renderer import _sanitize_js_string
        
        text = "Range: 10–20, or 10—20"
        result = _sanitize_js_string(text)
        assert "–" not in result
        assert "—" not in result
        assert "-" in result
    
    def test_ellipsis_replaced(self):
        from apps.api.pipeline.viral_renderer import _sanitize_js_string
        
        text = "Wait for it…"
        result = _sanitize_js_string(text)
        assert "…" not in result
        assert "..." in result
    
    def test_newlines_removed(self):
        from apps.api.pipeline.viral_renderer import _sanitize_js_string
        
        text = "Line 1\nLine 2\rLine 3"
        result = _sanitize_js_string(text)
        assert "\n" not in result
        assert "\r" not in result
        assert "Line 1 Line 2 Line 3" in result
    
    def test_non_string_unchanged(self):
        from apps.api.pipeline.viral_renderer import _sanitize_js_string
        
        assert _sanitize_js_string(123) == 123
        assert _sanitize_js_string(None) is None


class TestDictToJsObject:
    """Tests for dictionary to JavaScript object conversion."""
    
    def test_simple_dict(self):
        from apps.api.pipeline.viral_renderer import _dict_to_js_object
        
        data = {"name": "test", "stars": 100}
        result = _dict_to_js_object(data)
        assert '"name": "test"' in result
        assert '"stars": 100' in result
    
    def test_nested_dict(self):
        from apps.api.pipeline.viral_renderer import _dict_to_js_object
        
        data = {"repo": {"name": "test", "stars": 100}}
        result = _dict_to_js_object(data)
        assert '"repo"' in result
        assert '"name": "test"' in result
    
    def test_list_in_dict(self):
        from apps.api.pipeline.viral_renderer import _dict_to_js_object
        
        data = {"features": ["fast", "reliable"]}
        result = _dict_to_js_object(data)
        assert '"features"' in result
        assert '"fast"' in result
        assert '"reliable"' in result
    
    def test_special_characters_sanitized(self):
        from apps.api.pipeline.viral_renderer import _dict_to_js_object
        
        data = {"text": "Hello 'world'"}
        result = _dict_to_js_object(data)
        assert "'" in result


class TestGetSceneComponent:
    """Tests for scene component mapping."""
    
    def test_all_scene_types_mapped(self):
        from apps.api.pipeline.viral_renderer import get_scene_component
        
        scene_map = {
            "hook": "HookScene",
            "what": "WhatScene",
            "features": "FeaturesScene",
            "tech": "TechScene",
            "stats": "StatsScene",
            "cta": "CTAScene",
        }
        
        for scene_id, expected_component in scene_map.items():
            assert get_scene_component(scene_id) == expected_component
    
    def test_unknown_scene_returns_default(self):
        from apps.api.pipeline.viral_renderer import get_scene_component
        
        assert get_scene_component("unknown") == "HookScene"


class TestGenerateComposition:
    """Tests for composition generation."""
    
    @patch('apps.api.pipeline.viral_renderer.Path.write_text')
    def test_generates_files(self, mock_write):
        from apps.api.pipeline.viral_renderer import generate_composition
        
        analysis = {
            "scenes": ["hook", "what", "cta"],
            "name": "test-repo",
            "full_name": "user/test-repo",
            "description": "A test repo",
            "stars": 100,
            "forks": 50,
            "language": "Python",
            "hook_style": "counter",
            "hook_text": "100 stars!",
            "tagline": "The best",
            "features": [],
            "tech_stack": [],
        }
        
        durations = {"hook": 5.0, "what": 4.0, "cta": 3.0}
        
        generate_composition(analysis, durations)
        
        # Should write both files
        assert mock_write.call_count >= 2


class TestCleanupChromeProcesses:
    """Tests for Chrome process cleanup."""
    
    @patch('apps.api.pipeline.viral_renderer.subprocess.run')
    def test_cleanup_on_windows(self, mock_run):
        from apps.api.pipeline.viral_renderer import _cleanup_chrome_processes
        import os
        
        # Mock os.name to simulate Windows
        original_os_name = os.name
        os.name = 'nt'
        
        try:
            _cleanup_chrome_processes()
            # Should call taskkill for chrome.exe and chromium.exe
            assert mock_run.call_count == 2
        finally:
            os.name = original_os_name
    
    @patch('apps.api.pipeline.viral_renderer.subprocess.run')
    def test_cleanup_on_unix(self, mock_run):
        from apps.api.pipeline.viral_renderer import _cleanup_chrome_processes
        import os
        
        # Mock os.name to simulate Unix
        original_os_name = os.name
        os.name = 'posix'
        mock_run.side_effect = None
        
        try:
            _cleanup_chrome_processes()
            # Should call pkill for chrome and chromium
            assert mock_run.call_count == 2
        finally:
            os.name = original_os_name
