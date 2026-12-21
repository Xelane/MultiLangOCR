"""Unit tests for the voice-choosing helpers in tts.py (no speech engine needed)."""

import tts


class FakeWindowsVoice:
    def __init__(self, name, voice_id):
        self.name = name
        self.id = voice_id


class TestParseSayVoices:
    def test_parses_name_and_locale_and_skips_other_lines(self):
        # Arrange
        output = (
            "Kyoko               ja_JP    # こんにちは\n"
            "Samantha            en_US    # Hello\n"
            "not a voice line\n"
        )

        # Act
        voices = tts.parse_say_voices(output)

        # Assert
        assert voices == [("Kyoko", "ja_JP"), ("Samantha", "en_US")]


class TestChooseVoice:
    def test_prefers_known_good_voice(self):
        # Arrange
        voices = [("Albert", "en_US"), ("Samantha", "en_US")]

        # Act
        name = tts.choose_voice(voices, "en")

        # Assert
        assert name == "Samantha"

    def test_skips_novelty_voices(self):
        # Arrange
        voices = [("Albert", "en_US"), ("Bob", "en_US")]

        # Act
        name = tts.choose_voice(voices, "en")

        # Assert
        assert name == "Bob"

    def test_falls_back_to_any_region_of_the_language(self):
        # Arrange
        voices = [("Moira", "en_IE")]

        # Act
        name = tts.choose_voice(voices, "en")

        # Assert
        assert name == "Moira"

    def test_no_matching_voice_returns_none(self):
        # Arrange
        voices = [("Samantha", "en_US")]

        # Act
        name = tts.choose_voice(voices, "ja")

        # Assert
        assert name is None


class TestFindWindowsVoice:
    def test_finds_voice_by_name_hint(self):
        # Arrange
        voices = [FakeWindowsVoice("Microsoft Zira", "en-id"), FakeWindowsVoice("Microsoft Haruka", "ja-id")]

        # Act
        voice_id = tts.find_windows_voice(voices, "ja")

        # Assert
        assert voice_id == "ja-id"

    def test_no_matching_voice_returns_none(self):
        # Arrange
        voices = [FakeWindowsVoice("Microsoft Zira", "en-id")]

        # Act
        voice_id = tts.find_windows_voice(voices, "ko")

        # Assert
        assert voice_id is None
