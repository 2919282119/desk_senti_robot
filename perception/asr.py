import torch
from funasr import AutoModel
from funasr.utils.postprocess_utils import (
    rich_transcription_postprocess
)

import re


class ASR:

    def __init__(self):
        self.device = "cuda:0" if torch.cuda.is_available() else "cpu"

        self.model = AutoModel(
            model="iic/SenseVoiceSmall",
            device=self.device,
            disable_update=True
        )

        print(f"ASR running on {self.device}")

    def recognize(self, audio_path):

        result = self.model.generate(
            input=audio_path,
            cache={},
            language="auto",
            use_itn=True
        )

        text = result[0]["text"]

        text = rich_transcription_postprocess(text)

        # 移除可能残留的特殊标签
        text = re.sub(r"<\|.*?\|>", "", text)

        # 移除模型附加的情绪及事件 Emoji
        text = re.sub(
            r"[\U0001F000-\U0001FAFF\u2600-\u27BF]",
            "",
            text
        )

        return text.strip()