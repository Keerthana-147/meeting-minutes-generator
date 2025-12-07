import os
def transcribe_audio(path: str) -> str:
    """Transcribe audio at path. If OPENAI_API_KEY is set, attempt to call OpenAI Speech-to-Text
    Otherwise return a placeholder transcription."""
    openai_key = os.getenv("OPENAI_API_KEY")
    if openai_key:
        try:
            import openai
            openai.api_key = openai_key
            # Uses OpenAI's "whisper-1" model via files - some SDKs provide audio.transcribe helper.
            # For maximum compatibility we use the high-level audio transcription endpoint if available.
            with open(path, "rb") as audio_file:
                transcription = openai.Audio.transcribe("whisper-1", audio_file)
                # transcription may be a dict-like with 'text'
                if isinstance(transcription, dict):
                    return transcription.get('text', '') or str(transcription)
                return str(transcription)
        except Exception as e:
            print("OpenAI transcription failed:", e)
            return f"[transcription failed: {e}]"
    # Placeholder fallback
    return "This is a placeholder transcription. Set OPENAI_API_KEY in your environment to use real transcription."
