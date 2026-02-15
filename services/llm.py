import aiohttp

import config


async def chat(system_prompt: str, user_message: str) -> str:
    """Ollama APIにチャットリクエストを送り、レスポンステキストを返す。"""
    payload = {
        "model": config.OLLAMA_MODEL,
        "messages": [
            {"role": "system", "content": system_prompt},
            {"role": "user", "content": user_message},
        ],
        "stream": False,
    }
    try:
        async with aiohttp.ClientSession() as session:
            async with session.post(
                f"{config.OLLAMA_BASE_URL}/api/chat", json=payload
            ) as resp:
                if resp.status != 200:
                    return "エラー: LLMからの応答を取得できませんでした。"
                data = await resp.json()
                return data["message"]["content"]
    except aiohttp.ClientError:
        return "エラー: LLMサーバーに接続できませんでした。Ollamaが起動しているか確認してください。"
