# 聊天模型接口选择与接入

## 信息收集语义复核（2026-11-15）

普通服务器通过 `Settings.from_env()` 默认启用 `LLM_INTAKE_REVIEW_ENABLED=true`，复用现有模型配置。每个被识别为当前不适、且未命中优先处理路径的输入，在规则提取后增加一次纯文本语义复核；最多返回 14 个带原话及消息序号的字段修补。程序校验后才合并，不改变已有安全分类。无需微调或第二个模型。配置示例见 `config/intake.env.example`。

设为 `false` 可恢复旧的规则提取和追问策略，供对照实验。无模型或复核失败时保留规则提取，仍采用精简追问；请求超时为 18 秒，不重试。就诊摘要复用校验过的原话，不额外调用模型。开发测试结果见 `evaluation/README.md`；本次未启动本地 GPU，也未验证选定 Qwen 模型的复核效果。临时远端测试入口、凭据和原始结果保留在仓库外的私有测试目录，不进入交付包。

截至 2026 年 11 月 10 日，本机已安装 **Ollama 0.40.16**，默认采用 **Qwen3.8 27B Q4_K_M，关闭思考**。机器为 RTX 3090 24GB 显存、约 64GB 内存。已比较 8B、14B、Gemma 4 12B 和 Qwen3.8 27B 的相关配置，按项目选型决定固定 27B 非思考配置，云端 API 保留为备选。所有试运行均为开发检查，不是临床验证。

## 免费与本地路线

本机已有项目后端 `/api/ask`，但接口本身不会产生语言能力。完整本地流程为：网页 → 项目后端与资料检索 → Ollama 本地模型接口 → 带原文引用的回答。无需从头训练模型，也没有按 token 收取的外部 API 费用；仍会使用本机硬件和电力。

Ollama 官方模型库列出 `qwen3:8b` 下载体积约 5.2GB，`qwen3:14b` 约 9.3GB；下载体积不等于运行显存。本次先测试 8B，再比较 14B 的回答、显存占用和三种文字输出，所有配置均限制上下文及请求并行数。[官方模型页](https://ollama.com/library/qwen3)

本地配置模板为 `config/local-qwen.env.example`，使用 `http://127.0.0.1:11434/v1/chat/completions`、JSON 输出及 `max_tokens`。当前设置 `LLM_MODEL=qwen3.8:27b`、`LLM_REASONING_EFFORT=none`，关闭思考，`LLM_MAX_OUTPUT_TOKENS=2300` 限制最终回答预算；温度固定为 0。[官方兼容文档](https://docs.ollama.com/api/openai-compatibility)

### 本机安装与启动

- 程序：`~/.local/opt/ollama/bin/ollama`，同时创建 `~/.local/bin/ollama` 链接，无需管理员安装。
- 模型：`~/.local/share/ollama/models`，已下载 `qwen3:8b`、`qwen3:14b`、备选 `gemma4:12b` 和当前选定的 `qwen3.8:27b`；不把大文件打包进课程源码。
- 用户服务：`~/.config/systemd/user/comp4431-ollama.service`，可复用模板见 `config/comp4431-ollama.service.example`。已启动，没有设置登录时自动启动。
- 运行设置：本机回环地址、8192 tokens 上下文、单模型、单请求并行、空闲 5 分钟后卸载模型。`OLLAMA_NO_CLOUD=1` 已生效；下载安装需要联网，模型问答在本机运行。[官方设置说明](https://docs.ollama.com/faq)

在本机启动：

```bash
systemctl --user start comp4431-ollama.service
python3 -m app.server --port 8765
```

浏览器打开 <http://127.0.0.1:8765>，应显示“本地模型回答 · qwen3.8:27b”。页面首次回答可能包含模型加载时间。停止网页用 `Ctrl+C`；停止模型服务用 `systemctl --user stop comp4431-ollama.service`。仅释放模型显存可运行 `~/.local/bin/ollama stop qwen3.8:27b`。

在其他机器，按 [Ollama 官方安装说明](https://docs.ollama.com/linux)安装后，先运行本地服务，再在另一终端下载模型：

```bash
OLLAMA_NO_CLOUD=1 OLLAMA_CONTEXT_LENGTH=8192 OLLAMA_NUM_PARALLEL=1 ollama serve
# 另一终端：
ollama pull qwen3.8:27b
```

首次配置且不存在 `.env` 时，将 `config/local-qwen.env.example` 复制为 `.env`。保留现有配置时先查看内容，避免覆盖已配置的其他服务。运行 `python3 scripts/evaluate_local_model.py --output evaluation/local_model_smoke.qwen38-27b.rerun.json` 可重现真实模型开发检查并保留已有基线；它拒绝远程模型地址，只保存虚构案例的输入输出。

早期 8B 和 14B 非推理结果保留在 `evaluation/local_model_smoke.initial.json`、`local_model_smoke.8b.json`、`local_model_smoke.14b.json`；14B 开启思考的基线保留为 `local_model_smoke.json`。当前选定配置的结果为 `local_model_smoke.qwen38-27b.no-thinking.json`。有效引用 ID 不代表对应原文充分支持结论，记录中区分接口检查与答案复核。

较早的 14B 推理配置在 9 个真实生成问题上的中位耗时约 7.54 秒，最长约 18.01 秒；模型在 GPU 上占用约 9.77 GiB。14 个开发问题的接口与路由检查均完成，但其中 7 例在资料对照复核中仍需改进。当前 27B 的速度、资源和剩余问题见下文及 [开发检查记录](evaluation/README.md)，不能据此声称医学回答已经可靠。

### Gemma 4 12B 候选

已下载并实测 `gemma4:12b`（11.9B、Q4_K_M）。关闭思考后，9 个开发知识问答请求（含失败回退）的中位耗时约 2.11 秒，runner 进程显存约 9.10 GiB；三种文字均有实际生成结果。其口罩题仍产生 8 条陈述，超过应用最多 6 条的限制，且部分问题仍有漏答或引用支持不足。没有替换默认 `.env`。候选模板为 `config/local-gemma4.env.example`，报告见 [Gemma 对比记录](evaluation/gemma4_comparison.md)。

保留默认配置并单独试用：`LLM_MODEL=gemma4:12b LLM_REASONING_EFFORT=none python3 -m app.server --port 8766`，浏览器打开 <http://127.0.0.1:8766>。`none` 在此模型关闭思考，`low` 开启思考；两轮实测均留档。模型卡见 [Ollama 官方页面](https://ollama.com/library/gemma4:12b)。

### 已选定：Qwen3.8 27B，关闭思考

已下载并测试 `qwen3.8:27b`（27.3B、Q4_K_M）。相同 14 个开发问题在关闭思考与低强度思考两轮的接口检查均为 14/14；9 个知识问答中位耗时分别为 4.11 秒、6.94 秒，仍有抗生素和口罩题未满足完整开发 rubric。实测主模型 66/66 层在 GPU，runner 约占 17.96 GiB 显存；加载时先前的另一 GPU 任务已结束，没有为本测试停止其他任务。结果不代表医学准确率，详见 [27B 对比记录](evaluation/qwen38_27b_comparison.md)。

现已将根目录 `.env` 与本地默认模板固定为 27B、`LLM_REASONING_EFFORT=none`，主页面为 <http://127.0.0.1:8765>。模型专用模板 `config/local-qwen38-27b.env.example` 与默认模板一致。切换后的主端口三种文字和关闭思考检查见 [启用记录](evaluation/default_model_activation.json)。官方模型页为 [Qwen3.8 27B](https://ollama.com/library/qwen3.8:27b)；本机实际支持关闭思考、`low`、`medium`、`xhigh`，本次只测前两种。

免费云端备选：阿里云的新用户试用说明目前将免费额度限定在新加坡区域、International 部署范围，有效期 90 天；符合条件时可开启 Free Quota Only，用完停止模型调用。它默认关闭，需在调用前开启并确认生效；具体账号资格、模型额度和剩余额度以控制台为准。近期产品公告与帮助页对区域范围的说明存在差异，本项目按具体模型价格页及当前账号控制台确认，不承诺香港区域免费。[当前免费额度说明](https://www.alibabacloud.com/help/en/model-studio/new-free-quota)

**注册地区与模型服务地区需分别选择。** 账号 Country/Region 应与真实注册资料及验证手机号地区一致；使用香港资料及 +852 手机号时，应按香港资料注册，不要为了 Singapore 模型额度把账号登记成新加坡。官方说明注册后不支持直接修改账号地区；完整开通还可能要求付款方式和账单地址，因此“有免费模型额度”不等于“无需付款资料”。[官方注册说明](https://www.alibabacloud.com/help/en/account/step-1-register-an-alibaba-cloud-account)

免费试用的项目配置模板为 `config/qwen-singapore-trial.env.example`，默认不启用模型。若采用此方案，在新加坡控制台确认 `qwen3.8-flash` 的剩余额度，并为该模型开启 Free Quota Only、等待生效，再创建同区域通用 API key 并填写根目录 `.env`。本地配置文件不能替代或核验云端的免费额度开关；Token Plan 或 Coding Plan 专用密钥不用于这套新用户额度。[API key 与试用额度说明](https://www.alibabacloud.com/help/en/model-studio/new-free-quota)

## 云端付费备选

如果采用云端，已准备阿里云 Model Studio 香港区域的 `qwen3.8-flash` 模板；它是备选，不是已启用的服务。

官方提供香港区域的 Chat Completions 兼容端点，现有代码可以复用，账号的 API key 与端点区域应一致。[官方接口文档](https://www.alibabacloud.com/help/en/model-studio/qwen-api-via-openai-chat-completions)

该模型支持 JSON Object 输出，适合返回解释和来源 ID，应用再检查引用结构。先使用非思考模式；这能让首次实验聚焦到检索、解释和引用，不需要把长推理过程展示给用户。[结构化输出](https://docs.modelstudio.console.alibabacloud.com/en/model-studio/qwen-structured-output)

香港部署范围的标准价格为每百万输入 tokens **US$0.15**、每百万输出 tokens **US$0.47**。例如，假设每次输入 3,000 tokens、输出 500 tokens，100 次调用约 US$0.0685；这只是按假设用量计算的模型费用，实际以控制台计费为准，不假定免费额度。[官方价格表](https://www.alibabacloud.com/help/en/model-studio/model-pricing)

备选是 DeepSeek 官方接口，其兼容格式也可以复用现有代码。[DeepSeek 接口说明](https://api-docs.deepseek.com/) 目前先准备一套主接口，避免同时引入多家账号和配置。此处不声称任何供应商的模型已获得临床验证。

OpenAI 官方 API 的当前支持地区清单没有列出香港，因此不将它作为香港课堂项目的默认直接接入路径。[OpenAI 官方支持地区](https://developers.openai.com/api/docs/supported-countries)

## 云端备选需要的配置

1. 登录阿里云国际站的 [Model Studio 控制台](https://modelstudio.console.alibabacloud.com/)，选择香港区域并查看账号可开通的模型服务。
2. 根据[官方说明创建 API key](https://www.alibabacloud.com/help/en/model-studio/get-api-key)，复制该工作空间的完整兼容接口地址。当前未创建或保存云端 API key，也未充值或发起云端模型调用。
3. 复制项目中的 `config/qwen-hk.env.example` 为根目录 `.env`，填写工作空间地址和 API key；不要把密钥发送到聊天或写入前端。
4. 保留模板中的 JSON 模式及 `LLM_REASONING_EFFORT=none`。官方接口将 `none` 映射为关闭思考模式；`max_completion_tokens` 限制整次输出。[参数说明](https://www.alibabacloud.com/help/en/model-studio/qwen-api-via-openai-chat-completions)
5. 重启 `python3 -m app.server --port 8765`。页面应显示“模型回答已启用”，再分别测试简体中文、繁體中文、English。

启用后，当前问题和检索片段会发送给所配置的模型服务；本地程序仍不持久保存会话。只有完成真实请求后，才能判断账号权限、端点连接、延迟和回答质量是否满足演示需要。

## 本次原型修复

截图中没有回答的根因是未配置真实模型。离线模式现已直接在聊天区展开第一份相关原文，并在来源栏自动展开首个片段，不再只显示一句空泛提示。

“嗓子”归入咽喉概念，只有声音嘶哑、耳语等表述才按声音护理检索；新增已有咽喉痛资料中的就诊提示片段。截图原问题现会优先检索 `nhs-throat-en:seek-care`，这些资料仍不等于对某个学生是否需要就诊的个人判断。
