# 🎙️ Multilingual Text-to-Speech Engine (Edge TTS + gTTS Fallback)

A powerful and flexible **multilingual text-to-speech (TTS)** engine
built in Python.\
Supports **Microsoft Edge TTS**, **Google gTTS fallback**, **automatic
translation**, and **audio playback** via **Pygame** or system players.

This script is ideal for **AI assistants**, **Jarvis-like systems**,
**chatbots**, and **voice automation**.

------------------------------------------------------------------------

## ✨ Features

### 🔊 **High-Quality Voices**

-   Uses **Microsoft Edge TTS** (if installed)
-   Automatically falls back to **Google gTTS** when Edge TTS fails

### 🌍 **Multilingual Translation**

Automatically: 1. Detects the input language\
2. Translates it to your preferred target language\
3. Speaks the translated text

### 👨‍🦱 Male Voice Selection (Edge TTS)

Supports male voices across major languages.

### 🎧 **Audio Playback**

-   Primary: Pygame mixer\
-   Fallback: OS-level audio player\
-   Auto-cleanup of temporary audio files

### 📁 Configurable Language Preference

Stores preferred language in:

    Lang.data

------------------------------------------------------------------------

## 📦 Installation

``` bash
pip install pygame edge-tts gtts googletrans==4.0.0-rc1
```

------------------------------------------------------------------------

## 🚀 Usage

``` python
from TextToSpeech import TextToSpeech
TextToSpeech("Hello, this is a multilingual TTS engine.")
```

------------------------------------------------------------------------

## 🧠 How It Works

1.  Reads language preference\
2.  Detects & translates text\
3.  Generates speech (Edge TTS → gTTS fallback)\
4.  Plays audio\
5.  Deletes temporary files

------------------------------------------------------------------------

## 📝 Supported Languages

Includes English, Hindi, Marathi, Gujarati, Punjabi, Tamil, Telugu,
Kannada, Malayalam, Bengali, French, German, Spanish, Japanese, Chinese,
and more.

------------------------------------------------------------------------

## 🛠️ Requirements

-   Python 3.8+
-   Internet connection

------------------------------------------------------------------------

## 📜 License

MIT License
