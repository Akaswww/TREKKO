
import ollama


class LocalLLM:

    def __init__(self, model="qwen2.5:1.5b"):

        self.model = model

        self.client = ollama.Client(
            host="http://127.0.0.1:11434",
            timeout=120
        )

    def generate(
        self,
        prompt,
        system_prompt=None
    ):

        messages = []

        if system_prompt:

            messages.append({
                "role": "system",
                "content": system_prompt
            })

        messages.append({
            "role": "user",
            "content": prompt
        })

        response = self.client.chat(
            model=self.model,
            messages=messages,
            options={
                "temperature": 0.2,
                "num_ctx": 4096,
                "num_predict": 512
            },
            keep_alive="5m"
        )

        return response.message.content
