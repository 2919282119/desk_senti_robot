import sounddevice as sd
import soundfile as sf
from pathlib import Path


def record_audio(
    duration=6,
    sample_rate=16000,
    output_path="./../data/audio.wav"
):
    Path(output_path).parent.mkdir(
        parents=True,
        exist_ok=True
    )

    print("开始录音...")

    audio = sd.rec(
        int(duration * sample_rate),
        samplerate=sample_rate,
        channels=1,
        dtype="float32"
    )

    sd.wait()

    sf.write(
        output_path,
        audio,
        sample_rate,
        subtype="PCM_16"
    )

    print("录音结束")

    return output_path

if __name__ == "__main__":
    record_audio()