import httpx, base64, uuid, os
class TTSManager:
    def __init__(self, api_keys):
        self.api_keys = api_keys

    async def synthesize(self, text, provider="azure"):
        path = f"/tmp/tts_{uuid.uuid4().hex}.wav"
        if provider == "azure":
            return await self._azure(text, path)
        if provider == "google":
            return await self._google(text, path)
        if provider == "fish":
            return await self._fish(text, path)
        with open(path,"wb") as f:
            f.write(text.encode("utf-8"))
        return path

    async def _azure(self, text, out):
        cfg = self.api_keys.get("azure",{})
        key = cfg.get("key"); region = cfg.get("region")
        if not key or not region:
            raise Exception("Azure TTS not configured")
        url = f"https://{region}.tts.speech.microsoft.com/cognitiveservices/v1"
        ssml = f"""<speak version='1.0' xml:lang='zh-CN'><voice name='zh-CN-XiaoxiaoNeural'>{text}</voice></speak>"""
        async with httpx.AsyncClient(timeout=30) as c:
            r = await c.post(url, content=ssml.encode('utf-8'), headers={
                "Ocp-Apim-Subscription-Key": key,
                "Content-Type":"application/ssml+xml",
                "X-Microsoft-OutputFormat":"riff-16khz-16bit-mono-pcm"
            })
            open(out,"wb").write(r.content)
        return out

    async def _google(self, text, out):
        cfg = self.api_keys.get("google",{})
        key = cfg.get("key")
        if not key:
            raise Exception("Google TTS not configured")
        url = f"https://texttospeech.googleapis.com/v1/text:synthesize?key={key}"
        payload = {"input":{"text":text},"voice":{"languageCode":"zh-CN","name":"cmn-CN-Wavenet-A"},"audioConfig":{"audioEncoding":"LINEAR16"}}
        async with httpx.AsyncClient(timeout=30) as c:
            r = await c.post(url, json=payload)
            j = r.json()
            audio_b64 = j.get("audioContent")
            if not audio_b64:
                raise Exception("Google tts failed")
            open(out,"wb").write(base64.b64decode(audio_b64))
        return out

    async def _fish(self, text, out):
        cfg = self.api_keys.get("fish",{})
        key = cfg.get("key")
        if not key:
            raise Exception("fish key missing")
        url = "https://api.fish.audio/v1/tts"
        async with httpx.AsyncClient(timeout=30) as c:
            r = await c.post(url, json={"text":text}, headers={"Authorization":f"Bearer {key}"})
            open(out,"wb").write(r.content)
        return out
