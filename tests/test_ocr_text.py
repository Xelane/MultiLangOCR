"""Unit tests for the text logic in ocr.py (no OCR model or screen needed)."""

import numpy as np

import ocr


def box(left, top, right, bottom):
    """A 4-corner box like the ones the OCR detector returns."""
    return np.array([[left, top], [right, top], [right, bottom], [left, bottom]], dtype=float)


class TestDetectUnicodeScript:
    def test_hiragana_is_japanese(self):
        # Arrange
        text = "こんにちは"

        # Act
        lang = ocr.detect_unicode_script(text)

        # Assert
        assert lang == "ja"

    def test_kanji_with_kana_is_japanese(self):
        # Arrange
        text = "日本語です"

        # Act
        lang = ocr.detect_unicode_script(text)

        # Assert
        assert lang == "ja"

    def test_hangul_is_korean(self):
        # Arrange
        text = "안녕하세요"

        # Act
        lang = ocr.detect_unicode_script(text)

        # Assert
        assert lang == "ko"

    def test_hanzi_only_is_chinese(self):
        # Arrange
        text = "你好世界"

        # Act
        lang = ocr.detect_unicode_script(text)

        # Assert
        assert lang == "zh"

    def test_latin_is_english(self):
        # Arrange
        text = "Hello world"

        # Act
        lang = ocr.detect_unicode_script(text)

        # Assert
        assert lang == "en"


class TestScriptChecks:
    def test_kanji_only_text(self):
        # Arrange
        text = "漢字"

        # Act
        result = ocr.is_kanji_only(text)

        # Assert
        assert result is True

    def test_kanji_with_kana_is_not_kanji_only(self):
        # Arrange
        text = "漢字です"

        # Act
        result = ocr.is_kanji_only(text)

        # Assert
        assert result is False

    def test_simplified_hanzi_is_not_japanese(self):
        # Arrange
        text = "这们"

        # Act
        result = ocr.has_non_japanese_hanzi(text)

        # Assert
        assert result is True

    def test_japanese_kanji_is_not_flagged(self):
        # Arrange
        text = "日本"

        # Act
        result = ocr.has_non_japanese_hanzi(text)

        # Assert
        assert result is False

    def test_traditional_chinese_detected(self):
        # Arrange
        text = "這個"

        # Act
        result = ocr.is_traditional_chinese(text)

        # Assert
        assert result is True

    def test_simplified_chinese_is_not_traditional(self):
        # Arrange
        text = "这个"

        # Act
        result = ocr.is_traditional_chinese(text)

        # Assert
        assert result is False


class TestJoinLines:
    def test_english_lines_keep_newlines(self):
        # Arrange
        lines = ["Hello", "world"]

        # Act
        text = ocr.join_lines(lines, "en")

        # Assert
        assert text == "Hello\nworld"

    def test_cjk_lines_join_without_newline(self):
        # Arrange
        lines = ["こんにちは", "世界"]

        # Act
        text = ocr.join_lines(lines, "ja")

        # Assert
        assert text == "こんにちは世界"

    def test_cjk_then_latin_keeps_newline(self):
        # Arrange
        lines = ["日本", "Tokyo"]

        # Act
        text = ocr.join_lines(lines, "ja")

        # Assert
        assert text == "日本\nTokyo"


class TestGroupIntoLines:
    def test_boxes_on_same_line_are_merged_left_to_right(self):
        # Arrange
        pieces = [
            ("world", box(60, 0, 110, 20)),
            ("Hello", box(0, 0, 50, 20)),
            ("Next", box(0, 40, 40, 60)),
        ]

        # Act
        lines = ocr.group_into_lines(pieces)

        # Assert
        assert lines == ["Hello world", "Next"]

    def test_cjk_boxes_on_same_line_join_without_space(self):
        # Arrange
        pieces = [("日本", box(0, 0, 40, 20)), ("語です", box(45, 0, 105, 20))]

        # Act
        lines = ocr.group_into_lines(pieces)

        # Assert
        assert lines == ["日本語です"]

    def test_vertical_columns_read_right_to_left(self):
        # Arrange
        pieces = [("左", box(0, 0, 20, 100)), ("右", box(50, 0, 70, 100))]

        # Act
        lines = ocr.group_into_lines(pieces)

        # Assert
        assert lines == ["右", "左"]

    def test_piece_without_box_is_its_own_line(self):
        # Arrange
        pieces = [("x", None), ("Hello", box(0, 0, 50, 20))]

        # Act
        lines = ocr.group_into_lines(pieces)

        # Assert
        assert lines == ["x", "Hello"]
