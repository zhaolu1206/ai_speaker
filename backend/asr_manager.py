class ASRManager:
    def __init__(self, api_keys):
        self.api_keys = api_keys

    async def transcribe(self, audio_path, provider="whisper"):
        if provider == "whisper":
            return "[whisper placeholder]"
        if provider == "azure":
            return "[azure stt placeholder]"
        return "[unknown]"
