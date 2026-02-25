"""
Tests for the viral video TTS module.
"""

import pytest
import os
from pathlib import Path
from unittest.mock import patch, MagicMock


class TestTTSError:
    """Tests for TTSError exception."""
    
    def test_tts_error_creation(self):
        from apps.api.pipeline.viral_tts import TTSError
        
        error = TTSError("Test error message")
        assert str(error) == "Test error message"


class TestGenerateVoiceover:
    """Tests for voiceover generation."""
    
    @patch('apps.api.pipeline.viral_tts.genai.Client')
    @patch('apps.api.pipeline.viral_tts.subprocess.run')
    def test_empty_scripts_raises_error(self, mock_run, mock_client):
        from apps.api.pipeline.viral_tts import generate_voiceover, TTSError
        
        with pytest.raises(TTSError, match="No voiceover scripts provided"):
            generate_voiceover({}, "/tmp/test_output")
    
    @patch('apps.api.pipeline.viral_tts.genai.Client')
    @patch('apps.api.pipeline.viral_tts.subprocess.run')
    def test_empty_script_skipped(self, mock_run, mock_client):
        from apps.api.pipeline.viral_tts import generate_voiceover
        
        # Mock subprocess for ffprobe
        mock_run.return_value = MagicMock(stdout="5.0", returncode=0)
        
        # Mock TTS client
        mock_response = MagicMock()
        mock_response.candidates = [MagicMock()]
        mock_response.candidates[0].content.parts = [
            MagicMock(inline_data=MagicMock(data=b"audio_data"))
        ]
        mock_client.return_value.models.generate_content.return_value = mock_response
        
        # Test with one empty and one valid script
        scripts = {"hook": "", "what": "This is valid"}
        result = generate_voiceover(scripts, "/tmp/test_output")
        
        # Only the valid script should be in results
        assert "what" in result
        assert "hook" not in result


class TestToneHints:
    """Tests for tone hints configuration."""
    
    def test_all_scene_types_have_tone_hints(self):
        from apps.api.pipeline.viral_tts import TONE_HINTS
        
        expected_scenes = ["hook", "what", "features", "tech", "stats", "cta"]
        for scene in expected_scenes:
            assert scene in TONE_HINTS
            assert len(TONE_HINTS[scene]) > 0


class TestVoiceConfiguration:
    """Tests for voice configuration."""
    
    def test_default_voice(self):
        from apps.api.pipeline.viral_tts import VOICE
        assert VOICE == "Puck"
    
    def test_default_model(self):
        from apps.api.pipeline.viral_tts import MODEL
        assert MODEL == "gemini-2.5-pro-preview-tts"
