import json
import time
from concurrent.futures import ThreadPoolExecutor

from perception.audio import record_audio
from perception.asr import ASR
from perception.ser import SER
from cognition.fusion import EmotionFusion


def main():

    # 初始化模型，只加载一次
    asr = ASR()
    ser = SER()
    fusion = EmotionFusion()

    # 1. 录制音频
    audio_path = record_audio(duration=10)

    start = time.perf_counter()

    # 2. ASR 和 SER 并行推理
    with ThreadPoolExecutor(max_workers=2) as executor:

        asr_future = executor.submit(
            asr.recognize, audio_path
        )

        ser_future = executor.submit(
            ser.recognize, audio_path
        )

        # 获取两个线程的执行结果
        text = asr_future.result()
        audio_emotion = ser_future.result()

    end = time.perf_counter()

    print(f"\nASR + SER 总耗时：{end - start:.3f}s")

    if not text:
        print("未识别到有效语音")
        return

    print("\nASR 结果：")
    print(text)

    print("\nSER 结果：")
    print(audio_emotion)

    # 3. LLM 语义融合
    result = fusion.analyze(
        text=text,
        audio_emotion=audio_emotion
    )

    print("\n综合情感分析结果：")

    print(json.dumps(
        result,
        ensure_ascii=False,
        indent=4
    ))


if __name__ == "__main__":
    main()