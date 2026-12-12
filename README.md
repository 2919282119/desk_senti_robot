# 桌面情感支持机器人 · Embodied Affective Agent

一个能结合说话内容和语气生成陪伴回复的桌面机器人原型。项目使用本地预训练模型处理感知任务，由外部大语言模型理解语义，后续将通过 Agent 决定何时回应，以及如何用声音、表情和动作表达。

**当前阶段**：已实现单轮音频情感理解。在电脑上接入麦克风即可体验，暂时无需 ESP32。程序在终端输出文字回复，尚未接入连续监听、语音播放或物理动作。

## 当前工作流程

```mermaid
flowchart TD
    Mic[麦克风录音 10 秒] --> WAV[data/audio.wav]
    WAV --> ASR[SenseVoiceSmall 语音转写]
    WAV --> SER[emotion2vec+ 语音情感识别]
    ASR -->|转写文本| LLM[DeepSeek Flash 文本情感分析与融合]
    SER -->|各类情绪分数| LLM
    LLM --> Result[JSON 情感分析与陪伴回复]
```

例如，用户说“我没事”时，语气可能和字面含义不一致。融合模块会检查两类线索是否冲突，说明判断依据，并在证据不足时允许输出 `unknown`。语音分类分数不能直接解释为用户真实情绪的概率。

## 快速开始

以下命令适用于 Windows PowerShell。请先安装 Python 和 Git，并允许终端使用麦克风。

### 1. 获取代码并准备环境

```powershell
git clone https://github.com/2919282119/desk_senti_robot.git
cd desk_senti_robot
python -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install torch torchaudio funasr modelscope sounddevice soundfile openai python-dotenv
```

如需 GPU 推理，请安装与本机 CUDA 环境匹配的 PyTorch 和 torchaudio。两个感知模型都会在启动时检查 CUDA，可用时选择 `cuda:0`，否则使用 CPU。

### 2. 配置模型服务

在项目根目录创建 `.env`，将下面两项替换成实际值。服务需兼容 OpenAI Chat Completions 接口，并支持 [agent/llm.py](agent/llm.py) 中配置的模型名 `deepseek-flash`。

```dotenv
DEEPSEEK_API_KEY=你的密钥
DEEPSEEK_BASE_URL=服务商提供的接口基础地址
```

**数据与隐私**：每次录音会覆盖本地的 `data/audio.wav`。当前代码向外部模型发送转写文本和语音情绪分数，原始音频保留在本机。`.env` 和 `data/` 下的 WAV 录音已加入 Git 忽略规则。

### 3. 运行并检查结果

```powershell
python main.py
```

首次加载可能需要联网下载 `iic/SenseVoiceSmall` 和 `iic/emotion2vec_plus_base`。看到“开始录音...”后说一句话。程序以 16 kHz 单声道录音 10 秒，然后通过两个线程并行执行 ASR 和 SER。

成功时，终端依次显示并行推理耗时、转写文本、语音情绪分数和综合分析 JSON。若提示“未识别到有效语音”，程序会跳过外部模型调用，可检查默认输入设备和录音文件后重试。

| JSON 字段 | 含义 |
| --- | --- |
| `text_emotion`、`audio_emotion` | 分别从文本和语音推断出的情绪 |
| `modal_conflict` | 两类线索是否冲突 |
| `estimated_emotion`、`uncertainty` | 综合判断及其不确定程度 |
| `evidence` | 判断依据 |
| `response` | 给用户的陪伴回复 |

终端打印的 ASR + SER 耗时仅覆盖并行推理阶段，不包含模型初始化、录音和外部请求。情感识别准确率、GPU 和并发带来的加速幅度均待量化评测。

## 代码导航

| 路径 | 职责 |
| --- | --- |
| [main.py](main.py) | 组织单轮录音、并发推理和结果输出 |
| [perception/](perception/) | 音频采集、语音转写和语音情感识别 |
| [cognition/fusion.py](cognition/fusion.py) | 组装观测数据，解析模型返回的 JSON |
| [agent/](agent/) | 模型服务调用和情感分析提示词 |
| [tests/](tests/) | 手动录音和转写脚本，音频路径相对于运行目录 |

## 开发路线

| 阶段 | 目标 | 状态 |
| --- | --- | --- |
| 1. 音频情感理解 | ASR、SER、文本情感分析与语义融合 | 已实现，待评测 |
| 2. 自然语音交互 | Silero VAD 与状态机切分语音，接入情感 TTS 和流式交互 | VAD 待集成验证，其他待实现 |
| 3. 多模态情感理解 | OpenCV 与 VLM 提取视觉线索，进行音视频时间对齐和情感融合 | 规划中 |
| 4. 具身认知 | 事件驱动的 Agent、效价与唤醒度模型、长短期记忆和人格系统 | 规划中 |
| 5. 自主情感交互 | 本地规则快速响应，LLM 处理复杂决策，根据用户反馈调整策略 | 规划中 |
| 6. 物理具身化 | 屏幕表情、舵机动作与触觉感知 | 规划中 |

## 硬件规划

电脑负责模型推理与 Agent 运行，ESP32-S3 负责物理控制。计划使用摄像头、麦克风、TTP223 触摸传感器、FSR402 压力传感器和 MPU6050 感知用户与设备状态，通过扬声器、5 英寸 IPS 屏幕和双舵机二自由度云台表达反馈，配合 3D 打印外壳组装。

原型硬件预算约 **350～800 元**，不含现有电脑，实际成本取决于屏幕、机械结构和传感器选型。
