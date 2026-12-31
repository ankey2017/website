# 项目长期约定 — webHome（林子软件官网）

## 站点结构
- 静态站，纯 HTML + 内联 CSS/JS，无构建流程。根目录 `index.html`、`about.html`（售后与授权说明）、`about-us.html`（关于我们），产品页在 `products/<产品名>/index.html`。
- 图片资源统一放 `assets/img/<产品名>/`。

## 产品排序约定（重要）
- **新产品一律排最前**（用户 2026-11-28 明确要求）。首页 `product-grid` 的卡片顺序与全站导航中的产品顺序保持一致，均按「新 → 旧」。
- 当前顺序（16 款，新→旧）：**民宿通 innPilot** → 颐养通 carePilot → 配送通 deliverPilot → 渔管通 aquaPilot → 幼管通 kindyPilot → 飞租通 droneRent → 播销通 liveSell → 物管通 estatePilot → 资管易 assetKeeper → 客销管家 autoCRM → 广告工程管家 adProManager → 仓管通 stockKeeper → 码小匠 codeCraft → 租管通 rentKeeper → 货物销售管理系统 saleSystem → 企档通 qidantong。
- 导航已到 18 项（首页 + 16 产品 + 售后与授权；about 页多「关于我们」共 19 项）：产品页 nav 字号统一 **13.5px / margin 6px**（13 款时是 14.5px/8px），再加产品要继续压或改横向滚动。
- 新版产品页模板（carePilot / deliverPilot / aquaPilot 等，2026-11 之后）：`body` 底色 `#f5f7fa`、文字 `#303133`；`h2` 用 `#0b4bb3`、`h3` 左边框 `#1677ff`、正文 `#4b5563`；下载按钮 `#52c41a`、购买按钮 `#ff4d4f`；页头为 渐变 `#2563eb→#1e40af` + `h1`(中文名) + `.en`(英文名) + `.sub` + `.kv` + `.hero-cta`；组件已扩展出 `.flow`(流程条)、`.shot-grid.two/.three`、`table.cmp td small`。老页面（codeCraft/rentKeeper/saleSystem 等）仍是 `#f8fafc` + `#2563eb/#10b981` 一套，新建页请照 `products/deliverPilot/index.html` 抄。

- 新增产品时：① 建 `products/<slug>/index.html`；② 在 `index.html` 的 `product-grid` **最前面**插入 pcard，并把后续卡片注释序号 +1；③ 重建所有页面 `<nav>`（产品页前缀 `../`，about.html / about-us.html 前缀 `products/`）。**注意 about-us.html 的 nav 常被漏掉**，它用 `class="current"` 标记当前页。
- 首页 `pick-grid`（怎么选）同样把新产品放在最前。

## 硬性口径
- **购买渠道：只用爱发电**（商品链接 `https://ifdian.net/item/...`，主页 `https://ifdian.net/a/lin1030`）。禁止出现「极速卖码」等第三方发卡平台表述。
- **联系方式：18929748802**（林子，微信同号）。新增页面如需电话，必须与之一致；JSON-LD 内为 `+86-18929748802`。
- 授权模式统一表述为「买断制、一机一码、本地离线校验、1 次免费换机补发」。
- 未激活状态的表述差异：飞租通/播销通/客销管家/物管通/幼管通只能「查看界面」，资管易可试录 10 项，其余为「试用版限额」。按钮文案随之区分「下载 Windows 版」与「下载 Windows 试用版」。
- 民宿通 innPilot（2026-12 新增）：**首次安装可试用 90 天**，试用期内全部功能开放，到期后只能查看历史数据与备份；激活需「授权码 + 授权串」两项同时提供（Ed25519 离线验签）。产品标识 `innpilot`（注意不是旧名 staypilot）。不接 OTA 官方 API（手动接单 + Excel 导入 + 房量半自动推送）。

## 注意
- 产品页购买按钮若仍是 `【替换成...】` 占位，说明该商品链接未填写，属待补项。
- 全站通用模块：每个产品页「适合哪些人用」区块内的蓝色提示框（定制开发 + 网络版已上线提醒）、`about.html#custom` 定制节、结尾 CTA 追加「支持定制修改开发」。

## 产品手册（docx）出片流程
- 结构：`output/<slug>-manual/`，下含 `working/`（模板+构建脚本）、`stage2/images/`（截图与 logo）、`stage3/`（成品 docx/pdf）。参考实现：`output/estatePilot-manual`（物管通）、`output/aquaPilot-manual`（渔管通）。
- 四步：
  1. 写 `working/manual_simple.tpl.html`（A4、`--fs-body:10.5pt`、主色 `#0b4bb3`、封面 + `{{TOC}}` + 正文，插图用 `{{FIG:文件名.png|图 N　说明}}`）。
  2. `python working/build_simple.py -o "../stage2/formatted-xxx.html"` —— 替换 TOC / 内联 base64 图片。
  3. 转 docx：`cd <tencent-docx>/skills/html-to-docx/scripts && C:/Users/41810/.venv-html-to-docx/Scripts/python.exe -m html_to_docx convert <html> -o <docx>`。
  4. 两遍编译：先用 Word COM 取各标题页码（PowerShell 脚本 `page_probe.ps1`，按 `标题|Heading` 样式抓 `Range.Information(3)`，**要减 1** 才是显示页码），写入 `page_map.json` 后重跑第 2、3 步。
- 坑：bash 里调 `powershell -File xxx.ps1` 会失败（中文路径/编码），改用 PowerShell 工具内联执行；Word COM 导出 PDF 用 `$doc.SaveAs([ref]$pdf,[ref]17)`。
- 成品同时复制到仓库根目录（`.docx` 与 `(预览).pdf`），与物管通手册的存放方式一致。

## 宣传视频
- 已有脚本化出片流程：`_video/build_audio.py`（TTS+混音→timeline.json）→ `_video/vrender.py`（PIL 逐帧→ffmpeg）。
- 配置驱动：每个产品一个 `_video/project_<slug>.py`，用环境变量 `VP` 选择，产物为 `promo_<slug>.mp4` + `关键帧_<slug>/`。已有 estate / crm / ad / asset / assetxhs / livesell / stock / code / drone / kindy60 / aqua / deliver / care，另有 `_video/vrender_story.py` 走小红书经验分享风（adstory）。
- **新增分支要同时改三处**：① `build_broll()` 里加 `if P.BROLL == "<key>": return build_broll_<key>()`（漏了会静默回退到广告那套道具，画面全错）；② 写 `build_broll_<key>()`；③ `vdraw.py` 加道具。这次颐养通就漏了 ①，渲出来是「广告工程报价单」。
- **可选第五段（EXTRA）**：项目里定义 `EXTRA = {...}` + `TEXT["s5"]`，`build_audio.py` 的 `_keys()` 会把 s5 插在 s3 与 s4 之间并多算一个 GAP；`vrender.py` 读 timeline 的 `s5` 得到 `T5`，`render_frame` 在适配段之后插 `scene_extra()`。不定义 EXTRA 的项目完全不受影响。
- **同一产品出多版必须用不同 slug**（如幼管通纪实版走 `vrender_kindy.py` 占 `kindy`，60s 商务版是 `project_kindy60.py`），否则 `master_<slug>.wav` 会互相覆盖。
- 功能段屏数不固定：`vrender.py` 已改成读 `len(SCREENS)`，要几屏给几屏（截图少的产品就给 5~7 屏）。
- BGM 预设见 `build_audio.py` 的 `BGM_PRESETS`：a=90BPM 明快、b=78BPM 暖、c=102BPM 轻快、d=86BPM 朴实、e=96BPM 轻巧、f=92BPM 科技、g=84BPM 温和明亮（教育类）、h=80BPM 开阔（农业/水产）；项目里写 `BGM="h"` 切换。
- 痛点段 B-roll 的 `TAGS` 顺序必须与 `build_broll_*()` 里镜头的顺序一一对应，否则标签文案和画面内容对不上。
- 道具图（`vdraw.py` 的 make_*）画完后若下方留白过多，直接 `im.crop(0,0,w,内容底部)` 裁掉，否则在画面里会撑出一大片空白。表格的列竖线也不能画到 `h`，要画到内容底部，否则裁剪后仍留空格子。
- 竖屏 1080 宽的画面里，横版表格类道具宽度控制在 **950~1010px**（配合旋转后不超 1200）；超过 1050 就会被左右裁掉表头列。位置 y 从 560~700 起最稳，避开顶部标签条（y≈300）。
- **痛点段的表格 y 至少 720 起**，否则顶部绿色标题栏会被上方标签压暗带盖住、表头看不清。
- `scene_suit` 的适配 chip 入场节奏已按段长自适应（`chip_step = min(0.62, max(0.30, span*0.38/n))`），T3 段短于 12 秒时也能让所有 chip 出场，不用手调。
- **`scene_suit` 的对比表行入场同样改成自适应**（`row_step = min(0.72, max(0.30, span*0.30/n))`，起点 `span*0.34+0.18`）。原来固定 0.72s 一行，T3 只有 8 秒时第 4 行永远出不来，画面里是空表格。
- 片尾三枚角标读 `END_CHIPS`（默认「一次付费永久使用 / 本地保存数据 / 断网离线可用」）；若片子里讲了网络版，要把「断网离线可用」换掉，否则自相矛盾。
- 改片长/改分镜只改项目配置或 `timeline`，无需重做画面；成片统一 9:16 / 30fps / H.264 / 60~62s。
- 出片前用 `_video/check_proj.py`、`widths_proj.py` 自检；edge-tts 需绕过沙箱代理（`dangerouslyDisableSandbox`）才能连通。
- 发小红书要用 `POSTER_MODE="xhs"` 的专版（片尾去掉官网/电话，换评论区引导），参考 `project_assetxhs.py`。
- **纪实风另有独立流水线**：`_video/vrender_kindy.py` + `_video/build_audio_kindy.py`（不走 project_/VP 机制）。4K 2160×3840、写实照片 + 缓运镜、奶油底截图卡片、时间点写死的旁白、女声 Xiaoxiao。新增同类片复制这两个文件改常量即可。
- 出 4K 成片时 `-crf` 用 22~23（颗粒会让 crf18 飙到 700MB+），并同时出一版 1080p 供上传。

