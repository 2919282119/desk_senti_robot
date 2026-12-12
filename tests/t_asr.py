from perception.asr import ASR

asr = ASR()

text = asr.recognize("./../data/audio.wav")

print(text)