# Astra 案例馆

[**打开在线案例馆**](https://mengchenshi9-boop.github.io/astra-gallery/)　·　[下载完整开源包](https://github.com/mengchenshi9-boop/astra-gallery/releases/latest)　·　[按领域查找](catalog/README.md)　·　[读文章](articles/README.md)　·　[查原文短摘](catalog/excerpts.md)

[![GPT-6.3 Astra 案例馆，452 个案例、15 个领域，附中文提示词](assets/cover-452-wide.png)](https://mengchenshi9-boop.github.io/astra-gallery/)

一只跑起来才看得见的霸王龙，一扇能算出阴影落点的百叶窗，一张能边看图边作答的试卷。想知道这些作品是怎么做出来的，可以从下面几条开始。

| 案例 | 先看哪里 | 能查到什么 |
| --- | --- | --- |
| [01 · 暂停后消失的霸王龙](https://mengchenshi9-boop.github.io/astra-gallery/#case-01) | 连续看三秒，再暂停 | [作者的英文要求](https://x.com/AnkanXplorer/status/2132201169212850413)，包括如何抽帧检查 |
| [02 · 百叶窗要放下多少](https://mengchenshi9-boop.github.io/astra-gallery/#case-02) | 窗帘下移时，桌上最亮的地方有没有跟着挪 | 作者给了房间扫描和七张照片，想保住桌面阳光 |
| [04 · 一张试卷变成互动课堂](https://mengchenshi9-boop.github.io/astra-gallery/#case-04) | 在辅助线出现前停一下 | 怎样把一道题拆成学生可以参与的步骤 |
| [267 · 戳一下河豚](https://mengchenshi9-boop.github.io/astra-gallery/#case-267) | 点一下，观察软刺、眼睛和尾巴的变化 | [作者互动页](https://cute.finiyang.com/#puffer-jelly)右上角能看提示词 |
| [321 · 用手机拍出输送机点云](https://mengchenshi9-boop.github.io/astra-gallery/#case-321) | 看滚筒和架体能否对上 CAD 轮廓 | 作者怎么用已知尺寸校准比例 |

## 在案例馆里看视频

打开 [一剑山海 · 第 306 例](https://mengchenshi9-boop.github.io/astra-gallery/#watch-306)、[暂停后消失的霸王龙 · 第 01 例](https://mengchenshi9-boop.github.io/astra-gallery/#watch-01) 或 [河豚 · 第 267 例](https://mengchenshi9-boop.github.io/astra-gallery/#watch-267)，在播放器中点播放即可。首页点击「看推荐 8 例」后，用「上一条」「下一条」连续浏览。点卡片的「看效果」打开单条演示，点「提示词」只读文字。

- **哔哩哔哩**　播放器会请求从建议起点播放。可点「从头看」回到片头，建议区间的终点需要手动暂停。
- **X**　加载带署名的原帖。多视频帖按提示选择对应片段，若只显示首段，可点「分段原帖」。[第 30 例](https://mengchenshi9-boop.github.io/astra-gallery/#watch-30) 可切换 Alex 录屏和 ChatGPT 官方版，官网链接也保留在详情中。
- **分享**　网址末尾的 #watch-01 直接打开第 01 例的播放器，#case-01 只打开图文详情。浏览目录时不会预载数百个播放器。网络、登录状态和发布者的嵌入设置可能影响播放，请按需重试或打开原帖。

## 选择一种用法

- **找灵感**　读[16 例精读](articles/closeups-16.md)、[45 例精选](articles/picks-45.md)或[452 例长文](articles/all-452.md)。[五篇专题](articles/README.md)也覆盖全部案例。
- **找演示**　在[案例馆](https://mengchenshi9-boop.github.io/astra-gallery/)输入作者、关键词或精确编号 `#267`。41 例带体验、演示页或源码链接。可收藏并导出 Markdown，收藏保存在当前浏览器。
- **找提示词**　[154 条原文短摘](catalog/excerpts.md)中，119 条是指令原文或片中指令，35 条是描述、参考写法等。另有 **452 条编辑撰写的中文练习**，未逐条运行，复现效果可能不同。
- **整理数据**　下载 [CSV 表格](data/cases.csv) 或 [JSON 全量数据](data/cases.json)，按[字段说明](data/README.md)筛选。另有 [11 段附片的出处](data/supplements.csv)，不重复计入案例总数。
- **离线使用**　下载解压后双击 `index.html` 即可浏览文字和筛选，嵌入播放和原帖需要联网。有自己的视频时，可用[离线选片台](tools/README.md)按编号播放、跳转到建议区间。
- **改封面**　[封面模板](assets/covers.html)只用 HTML 与 CSS 绘制。仓库附 [452 例横版](assets/cover-452-wide.png)、[方形](assets/cover-452-square.png)、[45 例横版](assets/cover-45-wide.png)和[方形](assets/cover-45-square.png)。

## 收录范围

资料整理于 2026 年 12 月。398 例来自 X，53 例来自哔哩哔哩，1 例来自 OpenAI 官网。每条保留署名或发布账号、原帖、效果说明、指令来源、观看区间与注意事项。

**432 例**明确标注 Astra 或来自官网。另有 19 例原帖只写 GPT-6.3，1 例简写 6.3A。需要严格区分型号时，在案例馆选择“明确标注 Astra 或官网”。45 例精选和 16 例精读都从这 432 例中选取。

## 维护与复用

网页可独立运行。需要修改时，用 Python 3.9+ 和标准库即可。编辑 [案例数据](data/cases.json)、[页面模板](src/index.template.html) 或 [播放器代码](src/players.js)，在仓库根目录运行以下命令。

```sh
python scripts/build.py
python scripts/build.py --check
```

第一条命令生成网页、两份 CSV 和领域文档。第二条检查数据、链接格式和生成结果是否一致。文章和封面单独维护。提交更正时请附案例编号和可核对的公开来源。

## 许可与署名

代码、索引编排、原创说明、中文练习及封面使用 [MIT 许可](LICENSE)。第三方原文、作品与外链项目保留各自权利，详见[使用与署名说明](NOTICE.md)。站内播放器由原平台提供，开源包不含第三方媒体文件。

署名更正、失效链接或移除请求可通过 [Issues](https://github.com/mengchenshi9-boop/astra-gallery/issues) 提交，请勿公开个人联系方式或未授权材料。
