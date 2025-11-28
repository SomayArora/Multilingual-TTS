import os
import tempfile
import time
import subprocess
import asyncio
import re

# Audio playback libraries
try:
    import pygame
    _pygame = pygame
except ImportError:
    _pygame = None

# TTS libraries
try:
    import edge_tts as _edge_tts
except ImportError:
    _edge_tts = None

from gtts import gTTS
from googletrans import Translator

# Configuration
LANG_FILE_PATH = os.path.join(os.path.dirname(__file__), "Lang.data")

# Male voice mappings for Edge TTS
MALE_VOICES = {
    "en": "en-GB-RyanNeural",
    "english": "en-GB-RyanNeural",
    "hi": "hi-IN-MadhurNeural", 
    "hindi": "hi-IN-MadhurNeural",
    "mr": "mr-IN-ManoharNeural",
    "marathi": "mr-IN-ManoharNeural",
    "bn": "bn-IN-BashkarNeural",
    "bengali": "bn-IN-BashkarNeural",
    "gu": "gu-IN-NirajNeural",
    "gujarati": "gu-IN-NirajNeural",
    "pa": "pa-IN-SahilNeural",
    "punjabi": "pa-IN-SahilNeural",
    "ta": "ta-IN-ValluvarNeural",
    "tamil": "ta-IN-ValluvarNeural",
    "te": "te-IN-MohanNeural",
    "telugu": "te-IN-MohanNeural",
    "kn": "kn-IN-SachinNeural",
    "kannada": "kn-IN-SachinNeural",
    "ml": "ml-IN-MidhunNeural",
    "malayalam": "ml-IN-MidhunNeural",
    "de": "de-DE-ConradNeural",
    "german": "de-DE-ConradNeural",
    "es": "es-ES-AlvaroNeural",
    "spanish": "es-ES-AlvaroNeural",
    "fr": "fr-FR-HenriNeural",
    "french": "fr-FR-HenriNeural",
    "ja": "ja-JP-KeitaNeural",
    "japanese": "ja-JP-KeitaNeural",
    "zh": "zh-CN-YunxiNeural",
    "chinese": "zh-CN-YunxiNeural"
}

# Language code mappings
LANG_CODE_MAP = {
    "english": "en", "en": "en",
    "german": "de", "de": "de",
    "punjabi": "pa", "pa": "pa",
    "tamil": "ta", "ta": "ta",
    "telugu": "te", "te": "te",
    "kannada": "kn", "kn": "kn",
    "malayalam": "ml", "ml": "ml",
    "bengali": "bn", "bn": "bn",
    "marathi": "mr", "mr": "mr",
    "spanish": "es", "es": "es",
    "japanese": "ja", "ja": "ja",
    "chinese": "zh-cn", "zh": "zh-cn",
    "french": "fr", "fr": "fr",
    "gujarati": "gu", "gu": "gu",
    "hindi": "hi", "hi": "hi",
}


def get_language_preference() -> str:
    """Read language preference from file."""
    try:
        if os.path.exists(LANG_FILE_PATH):
            with open(LANG_FILE_PATH, "r", encoding="utf-8") as f:
                return f.read().strip().split()[0].lower()
        return ""
    except Exception:
        return ""


def get_male_voice(lang_key: str = None) -> str:
    """Get male voice for the given language."""
    if lang_key is None:
        lang_key = get_language_preference()
    return MALE_VOICES.get(lang_key, "en-GB-RyanNeural")


def get_target_language_code(lang_key: str) -> str:
    """Convert language key to proper language code."""
    return LANG_CODE_MAP.get(lang_key, "en")


async def async_translate(text: str, target_lang: str) -> str:
    """Translate text asynchronously."""
    translator = Translator()
    
    # Detect source language
    try:
        detection_result = translator.detect(text)
        if asyncio.iscoroutine(detection_result):
            detection_result = await detection_result
        src_lang = detection_result.lang.lower() if detection_result and getattr(detection_result, 'lang', None) else "en"
    except Exception:
        src_lang = "en"

    # Skip translation if already in target language
    if src_lang == target_lang:
        return text

    # Perform translation
    try:
        translate_result = translator.translate(text, src=src_lang, dest=target_lang)
        if asyncio.iscoroutine(translate_result):
            translate_result = await translate_result
        
        if hasattr(translate_result, 'text'):
            return translate_result.text
        elif isinstance(translate_result, str):
            return translate_result
    except Exception as e:
        print(f"Translation failed: {e}")
    
    return text


def get_localized_text(base_text: str) -> tuple[str, str]:
    """Return (localized_text, target_lang_code)."""
    lang_key = get_language_preference()
    target_lang = get_target_language_code(lang_key)

    # Return original text if English or no language specified
    if not lang_key or target_lang == "en":
        return base_text, "en"

    # Translate text
    try:
        translated_text = asyncio.run(async_translate(base_text, target_lang))
        if translated_text and translated_text.strip():
            return translated_text, target_lang
    except Exception as e:
        print(f"Translation error: {e}")

    return base_text, "en"


async def async_edge_tts(text: str, voice: str, output_file: str):
    """Generate audio using Edge TTS."""
    communicate = _edge_tts.Communicate(text, voice)
    await communicate.save(output_file)


def generate_audio(text: str, lang_code: str = "en") -> str:
    """Generate audio file using Edge TTS or gTTS fallback."""
    if not text or text.isspace():
        print("❌ Error: Empty text provided for TTS")
        return None

    try:
        with tempfile.NamedTemporaryFile(suffix=".mp3", delete=False) as tmp_file:
            output_file = tmp_file.name

        # Try Edge TTS first for better quality
        if _edge_tts:
            voice = get_male_voice()
            try:
                asyncio.run(async_edge_tts(text, voice, output_file))
                if os.path.exists(output_file) and os.path.getsize(output_file) > 0:
                    return output_file
            except Exception as e:
                print(f"Edge TTS failed: {e}, falling back to gTTS")

        # Fallback to gTTS
        tts = gTTS(text=text, lang=lang_code)
        tts.save(output_file)

        if os.path.exists(output_file) and os.path.getsize(output_file) > 0:
            return output_file
        else:
            os.remove(output_file)
            return None

    except Exception as e:
        print(f"❌ TTS generation error: {e}")
        if 'output_file' in locals() and os.path.exists(output_file):
            os.remove(output_file)
        return None


def play_audio(audio_file: str):
    """Play audio file using available player."""
    if not audio_file or not os.path.exists(audio_file):
        print(f"❌ Error: File {audio_file} not found.")
        return

    try:
        # Try pygame first
        if _pygame:
            if not _pygame.mixer.get_init():
                _pygame.mixer.init()
            
            _pygame.mixer.music.load(audio_file)
            _pygame.mixer.music.play()
            
            while _pygame.mixer.music.get_busy():
                time.sleep(0.1)
            return

        # Fallback to system player
        if os.name == "nt":
            os.startfile(audio_file)
        else:
            subprocess.Popen(["xdg-open", audio_file])
            
        # Wait a bit for playback to start before cleanup
        time.sleep(2)
        
    except Exception as e:
        print(f"❌ Playback error: {e}")
    finally:
        # Cleanup
        if os.path.exists(audio_file):
            try:
                os.remove(audio_file)
            except Exception:
                pass


def TextToSpeech(text: str):
    """Main function: Convert text to speech and play it."""
    if not text or text.isspace():
        print("No text provided for TTS")
        return

    # Get localized text and target language
    localized_text, target_lang = get_localized_text(text)
    
    print(f"[DEBUG] Target language: {target_lang}")
    print(f"[DEBUG] Text to speak: {localized_text}")

    # Generate and play audio
    audio_file = generate_audio(localized_text, target_lang)
    if audio_file:
        play_audio(audio_file)
    else:
        print(f"Failed to generate audio for: {text}")


# Example usage
if __name__ == "__main__":
    TextToSpeech("Hello I am a Multilingual Text to Speech Engine.")