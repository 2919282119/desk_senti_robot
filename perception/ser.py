import torch
from funasr import AutoModel


class SER:

    def __init__(self):
        self.device = "cuda:0" if torch.cuda.is_available() else "cpu"

        self.model = AutoModel(
            model="iic/emotion2vec_plus_base",
            device=self.device,
            disable_update=True
        )

        print(f"SER running on {self.device}")

    def recognize(self, audio_path):

        result = self.model.generate(
            input=audio_path,
            granularity="utterance",
            extract_embedding=False
        )

        labels = result[0]["labels"]
        scores = result[0]["scores"]

        emotions = {
            label: float(score)
            for label, score in zip(labels, scores)
        }

        return emotions