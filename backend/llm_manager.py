import httpx
class LLMManager:
    def __init__(self, api_keys):
        self.api_keys = api_keys
        self.contexts = {}

    async def query(self, role, user_text):
        model_key = role.get("model")
        role_id = role.get("id")
        ctx = self.contexts.setdefault(role_id, [])
        ctx.append({"role":"user","content":user_text})
        if len(ctx) > role.get("context_size",20):
            ctx.pop(0)
        if model_key.startswith("azure"):
            return await self._call_azure(role, user_text)
        if model_key.startswith("grok"):
            return await self._call_grok(role, user_text)
        if model_key.startswith("gemini") or model_key.startswith("google"):
            return await self._call_gemini(role, user_text)
        return f"[echo] {user_text}"

    async def _call_azure(self, role, user_text):
        azure = self.api_keys.get("azure", {})
        endpoint = azure.get("endpoint"); key = azure.get("key"); deployment = azure.get("deployment","gpt")
        if not endpoint or not key:
            return "[Azure not configured]"
        url = f"{endpoint}/openai/deployments/{deployment}/chat/completions?api-version=2024-02-01"
        payload = {"messages":[{"role":"system","content":role.get("prompt","")},{"role":"user","content":user_text}], "max_tokens":512}
        async with httpx.AsyncClient(timeout=30) as c:
            r = await c.post(url, headers={"api-key": key}, json=payload)
            j = r.json()
            return j.get("choices",[{}])[0].get("message",{}).get("content","[no reply]")

    async def _call_grok(self, role, user_text):
        grok = self.api_keys.get("grok", {})
        key = grok.get("key")
        if not key:
            return "[Grok not configured]"
        url = "https://api.x.ai/v1/chat/completions"
        payload = {"messages":[{"role":"system","content":role.get("prompt","")},{"role":"user","content":user_text}], "max_tokens":512}
        async with httpx.AsyncClient(timeout=30) as c:
            r = await c.post(url, headers={"Authorization":f"Bearer {key}"}, json=payload)
            j = r.json()
            return j.get("choices",[{}])[0].get("message",{}).get("content","[no reply]")

    async def _call_gemini(self, role, user_text):
        google = self.api_keys.get("google", {})
        key = google.get("key")
        if not key:
            return "[Gemini not configured]"
        url = f"https://generativelanguage.googleapis.com/v1beta/models/gemini-pro:generateContent?key={key}"
        payload = {"prompt":{"messages":[{"role":"system","content":role.get("prompt","")},{"role":"user","content":user_text}]}}
        async with httpx.AsyncClient(timeout=30) as c:
            r = await c.post(url, json=payload)
            j = r.json()
            try:
                return j["candidates"][0]["content"][0]["text"]
            except Exception:
                return str(j)
