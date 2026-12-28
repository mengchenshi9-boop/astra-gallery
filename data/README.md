# 数据与核对方法

[案例馆](https://mengchenshi9-boop.github.io/astra-gallery/) · [领域目录](../catalog/README.md) · [许可范围](../NOTICE.md)

[案例主表 JSON](cases.json) 是网页、[案例 CSV](cases.csv)、[附片 CSV](supplements.csv) 和领域文档的共同数据源。CSV 使用带 BOM 的 UTF-8 编码，案例编号加“案例”前缀，以保留前导零。日期按北京时间记录。

## 来源与计数

本批次整理于 2026 年 12 月 26 日。398 例来自 X 的 345 个账号，53 例来自哔哩哔哩的 50 个上传账号，1 例来自 [OpenAI 官网](https://openai.com/index/introducing-gpt-6-3-astra/)。署名以原帖或演示的公开信息为依据。

- 452 条案例链接对应 449 个主来源页面。第 71 与 130、113 与 129、131 与 132 分别指向同一帖内不同的作品，链接保留视频序号。另有 7 个案例附带 11 段对照或延伸演示，单独列入附片表。
- 筛选时对照了作者、帖子、媒体标识和视频文件校验值，并抽样检查相似画面。部分完整发布片与独立演示会共享镜头。样本经过编辑挑选，不能用来估计成功率或给模型排名。
- 431 例的发布信息明确写出 Astra，另有 1 例来自官网。19 例只标 GPT-6.3 或版本号，1 例写 6.3A。62、267、389 等条目沿用较早的来源时间，无法据此推断模型上线日或作者权限。
- [30 · 网球回合](https://mengchenshi9-boop.github.io/astra-gallery/#case-30) 的输入为 AI 生成，Alex 分享了官方演示的录屏。[294 · 鹈鹕](https://mengchenshi9-boop.github.io/astra-gallery/#case-294) 采用更早的题目，原题与本次演示分开署名。
- 视频时长、帧数、编码尺寸和 SHA-256 对应整理时核对的版本，仅供比对。原平台转码、剪辑或更新后可能不同，部分原帖或演示也可能要求登录或下线。

## 如何判断原词

| level | 公开信息类型 | 条数 | 阅读方式 |
| --- | --- | ---: | --- |
| Q | 作者原句 | 45 | 直接摘录，可能只是原帖的一部分 |
| P | 公开指令摘要 | 109 | 编辑转述，另列一段对应原文 |
| D | 作者任务描述 | 248 | 可查到任务、输入或效果 |
| V | 教程说明 | 10 | 介绍做法、工具或步骤 |
| F | 作者事后反推 | 1 | 作者在做完后回写了参考词 |
| N | 未见原词 | 39 | 演示公开，尚未找到初始指令 |

[154 段公开短摘](../catalog/excerpts.md)包括 109 段指令原文、10 段片中指令、16 段参考写法、16 段作者描述、各 1 段早期题目、重现画面和作者批注。短摘可能合并了换行，完整语境请查原帖。452 条中文练习均由编辑另写，未逐条实测。

## JSON 字段

| 字段 | 含义 |
| --- | --- |
| `id`、`key`、`case_url` | 案例编号、浏览器收藏使用的稳定标识、案例页链接 |
| `cat`、`title`、`effect`、`limit` | 领域、标题、效果、使用边界或观看提醒 |
| `by`、`author`、`handle`、`profile` | 展示署名、公开名称、账号标识、主页或官方说明 |
| `platform`、`date`、`url`、`evidence` | 平台、发布日期或标注日、作品链接、模型依据 |
| `level`、`tier`、`given` | 信息类型代号、中文标签、披露内容或摘录 |
| `quote_label`、`quote`、`source`、`source_hint` | 摘录类型、短摘、说明出处、原文查找位置 |
| `prompt` | 编辑另写的中文练习 |
| `extras`、`hasTry`、`tryIndex` | 相关链接列表，每项为名称与网址。可体验、演示或源码入口以数组下标表示，无入口为 -1 |
| `supplements` | 同项目附片的编号、名称、署名、出处与参考媒体参数 |
| `star`、`priority`、`tip` | 45 例精选标志、次序、看点。非精选次序为 0 |
| `boom8`、`pickOrder` | 首页推荐标志和次序。推荐 8 例中第 306 例只写了 GPT-6.3 |
| `start`、`end`、`cover`、`length` | 建议片段起止、参考定格和总时长，单位为秒 |
| `cue`、`time` | 建议片段与时长的可读文本 |
| `res`、`display_res`、`frames`、`bytes`、`sha` | 编码尺寸、校正像素比例后的尺寸、视频帧数、字节数、SHA-256 |

## 例子

用 Python 从明确标注 Astra 或来自官网的条目中，选出带指令片段的教育案例。

```python
import json
from pathlib import Path

cases = json.loads(Path("data/cases.json").read_text(encoding="utf-8"))
for case in cases:
    if (case["cat"] == "教育与科普"
            and case["evidence"] in {"明写 Astra", "官网演示"}
            and case["quote_label"] in {"指令原文短摘", "片中指令短摘"}):
        print(case["id"], case["title"], case["by"], case["source"])
```
