import json

from agent.system_prompt import SYSTEM_PROMPT
from agent.llm import call_llm


class EmotionFusion:

    def analyze(self, text, audio_emotion):

        observation = {
            "text": text,
            "audio_emotion": audio_emotion
        }

        messages = [
            {
                "role": "system",
                "content": SYSTEM_PROMPT
            },
            {
                "role": "user",
                "content": json.dumps(
                    observation,
                    ensure_ascii=False
                )
            }
        ]

        result = call_llm(messages)

        # 处理部分模型返回的 Markdown 代码块
        result = result.strip()

        if result.startswith("```"):
            result = result.split("\n", 1)[1]
            result = result.rsplit("```", 1)[0]

        return json.loads(result)