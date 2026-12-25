# Changelog / 更新日志

## v1.1.4 (2026-12-25)

Community icon request batch & GitHub Mobile App prefill fix — thanks to [@famwf](https://github.com/famwf) (#8) and [@cabellcheng](https://github.com/cabellcheng) (#9)! 社区图标适配批次与 GitHub 客户端预填修复，感谢 [@famwf](https://github.com/famwf)（#8）与 [@cabellcheng](https://github.com/cabellcheng)（#9）提交申请！

- **新增 15 款手绘图标适配 / Added 15 new hand-drawn custom icons**，全套现包含 **20,762** 个独立图标、**64,325** 个组件与 **282** 个动态日历：
  - **新增应用**：Google Antigravity
  - **Issue #8（12 款）**：超实惠加速、东东电竞、动漫共和国、界环、网飞猫、星黎、雪豹速清、Amalor、Aurora（橘猫）、Hide Thanox、NoActive、Xyner
  - **Issue #9（2 款）**：灯塔专业版、bdFun
- **彻底修复 GitHub 安卓客户端提交适配申请正文为空的问题 / Fixed blank issue body when submitting from GitHub Android App**：改用通用的 `?labels=icon+request&title=...&body=...` 标准 Markdown 预填参数（保留 3 段式超长自适应回退），同时兼容桌面网页版、手机浏览器与 GitHub 安卓客户端 / Switched from YAML form query parameters (which the GitHub Android app ignores) to standard `?labels=icon+request&title=...&body=...` Markdown prefill with 3-tier length fallback, fixing empty issue bodies across desktop web, mobile browsers, and the GitHub Android app

## v1.1.3 (2026-12-23)

Community icon request batch & companion app fix — thanks to [@rjohnnyzw-hub](https://github.com/rjohnnyzw-hub) (#4)! 社区图标适配批次与配套应用修复，感谢 [@rjohnnyzw-hub](https://github.com/rjohnnyzw-hub)（#4）提交申请！

- **新增 27 款社区申请应用适配（26 枚全新手绘图标 + 1 项现有图标精确映射）/ Added 27 community-requested apps (26 new custom hand-drawn icons + 1 catalog activity mapping)**，全套现包含 **20,747** 个独立图标、**64,310** 个组件与 **282** 个动态日历：
  - **Issue #4（28 款，其中补全计划One II 已于 v1.1.2 适配）**：79GHz道闸雷达调试软件、豆包无水印解析、海康停车管家、恒信办公、快抖去水印、取件婆婆、锐捷睿易（复用 `ruijie_reyee`）、润月石图标、三星功能扩展、三星净化、什锦铺、实时窗、实时窗增强、遥测组件清理、翼支付、AnimTune 设置、Aura Player、BeaconSET、FaceID企业版、iOS26·免费、KeyLinker、Liquid Glass、MarsLinkProxy、One Widgets、Root My Galaxy、Veilo、YuePanel
- **优化大批量 GitHub 申请预填 / Improved large-batch GitHub issue request prefill**：修复一次勾选约 18 个以上应用时预填 URL 超长回退为空白表单的问题——改为三段式自适应预填（约 60+ 款应用可直接自动填入 GitHub 表单，超大批量则弹出中英双语粘贴引导弹窗后再打开浏览器）/ Fixed URL-length overflow causing blank GitHub forms when requesting ~18+ apps at once: now uses 3-tier prefill (auto-prefilling ~60+ apps directly) with a clear bilingual clipboard-paste guidance dialog for ultra-large batches

## v1.1.2 (2026-12-20)

Community icon request batch — thanks to [@gyk13787101722](https://github.com/gyk13787101722) (#1) and [@GreatSolar](https://github.com/GreatSolar) (#2)! 社区图标适配批次，感谢 [@gyk13787101722](https://github.com/gyk13787101722)（#1）与 [@GreatSolar](https://github.com/GreatSolar)（#2）提交申请！

- **新增 32 款社区申请应用适配（30 枚全新手绘图标 + 2 项现有图标精确映射）/ Added 32 community-requested apps (30 new custom hand-drawn icons + 2 catalog activity mappings)**，全套现包含 **20,721** 个独立图标、**64,283** 个组件与 **282** 个动态日历：
  - **Issue #1（13 款）**：补全计划One II、光影边框、小天才（含国内/海外版）、星调、云析、AEGIS 模块冲突检测、CFreezer、Doula、DSH Go、MeiloX、OnePower、WeBox，以及红果短剧（海外版映射）
  - **Issue #2（19 款）**：奥维互动地图、布丁扫描、德施曼智能、电建通、丁香妈妈、慧生活Life、数字尾巴、完美世界电竞、完美校园、一码贵州、一淘、一应黔行、优e家、CAD快速看图、Max+、Yamaha SoundBar、WorkBuddy、ZAKER，以及 70迈（精确映射）

## v1.1.1 (2026-12-18)

Hotfix release verified on real Samsung One UI hardware. 实机验证热修复版本。

- **修复配套应用启动闪退 / Fixed companion app launch crash**：修复 `IconRequestView` / `IconBrowserView` 构造函数字段初始化顺序导致的空指针异常（`Context.getPackageManager()` NPE），并为第三方应用图标/标签加载与异步界面回调补充安全保护 / Fixed startup `NullPointerException` caused by field-initializer order in `IconRequestView` & `IconBrowserView`, and hardened third-party app icon/label loading plus async Activity lifecycle guards
- **修复「形状」页卡片折叠显示异常 / Fixed Shape tab card layout collapse**：修复方圆与圆形双卡在 `ScrollView` 内高度折叠为 1px 的布局问题，同时微调「申请」页底部提示文案与 Android 15+ 系统栏深色适配 / Fixed side-by-side Squircle & Circle option cards collapsing to 1px height inside `ScrollView`, polished Request bottom-bar copy, and tightened Android 15+ system-bar dark appearance

## v1.1.0 (2026-12-18)

- **全新内置液态玻璃配套应用（中英双语）/ New Built-in Dark Liquid Glass Companion App (CN / EN)**:
  - **内置图标查看 / Icon Browser**：60fps 虚拟化网格流畅浏览与实时搜索全部 **20,691** 枚图标，支持「全部 / 本机已装 / 角色与特色 / 动态日历」筛选、实时方圆/圆形预览、详情弹窗及启动器单图标选择（`ACTION_PICK_ICON`）
  - **内置背景形状选择 / Shape Selector**：新增 **圆形液态玻璃底板**（`NotionGlassIcons-v1.1.0-circle-public.apk`），与默认 **方圆液态玻璃**（`NotionGlassIcons-v1.1.0-public.apk`）双卡对比展示，支持实时切换应用内预览形状与一键下载切换对应形状 APK
  - **内置图标适配申请 / Icon Adaptation Request**：自动扫描本机已装应用并比对 `appfilter.xml`，一键筛选未适配应用并提取应用名、包名、Activity、`appfilter.xml` 代码与 192×192 原图，支持 GitHub 预填提交、导出 ZIP 压缩包与一键复制
  - **内置检查更新 / Check for Updates**：接入 GitHub Releases API 自动/手动检测更新，自动匹配当前已装形状（方圆或圆形）并支持应用内断点下载与安装
  - **完整中英双语 & Android 15 沉浸适配 / Full Bilingual & Edge-to-Edge**：跟随系统语言，顶部支持 `中 / EN` 一键实时切换，适配 Android 8–15 刘海屏与手势导航栏
- **51 枚人物与动物图标 Kazumi 风格精修 / Kazumi-style Refinement of 51 Character & Animal Mascot Icons**：全面重绘 11 枚主力设备吉祥物（`huifeiya`、`dandan_lib`、`haha_travel_esim`、`bili_antifraud`、`arcteryx`、`duckusb`、`starryblu`、`tmall`、`ghostsam`、`hookvip`、`httpcanary`）以及 40 枚热门目录人物与动物图标，统一采用精简流畅的纯矢量贝塞尔描边，在手机 72px 桌面尺寸与方圆/圆形底板下均清晰可爱

## v1.0.10 (2026-12-18)

- **Kazumi 风格二次元人物与可罗达重绘 / Kazumi-style redesign of Kuroda42 & anime character icons**：参考 Lawnicons 中 `kazumi` 的清爽手绘比例与层次刘海，全面重绘 **可罗达（`gogh`）** 及 **7 枚二次元人物图标**（`anich`、`laqoo`、`picacg_girl`、`ppcat`、`shidai_lib`、`xiyu`、`qq_comic_cn`）。全部采用精简纯矢量贝塞尔描边路径（12–22 条干净路径，圆润线条，为眼睛与发丝保留充足呼吸空间），在桌面小尺寸下依然清晰可爱、与全套图标风格高度统一 / Redesigned **Kuroda42 (`gogh`)** and **7 anime character icons** (`anich`, `laqoo`, `picacg_girl`, `ppcat`, `shidai_lib`, `xiyu`, `qq_comic_cn`) in a cohesive Kazumi-inspired chibi line-art style with layered pointed bangs, expressive eyes, and clean pure-vector Bézier strokes (12–22 uncluttered paths per icon) tuned for crisp legibility at phone home-screen size (`20,691` unique icons, `64,250` components, `282` dynamic calendars, `113.94 MB`)

## v1.0.9 (2026-12-17)

- **修复包名首条匹配劫持与图标回归 / Fixed package first-match hijacks & icon regressions**：同包名组件统一优先归并为 Lawnicons 主图标，并在 `appfilter.xml` / `theme_resources.xml` / `appmap.xml` 中按规范主图标优先排序（次级别名与 `ReactivateActivity` 排后），修复 Samsung Theme Park 下微信、QQ、SD Maid、网易云音乐、Spotify、YouTube、X、Telegram、小红书等上千款应用被次级细线图标覆盖的问题；同时精简 1,224 枚冗余重复图标，APK 缩减 6.6 MB（113.93 MB，**20,691** 图标 / **64,250** 组件，零组件损失）/ Enforced package-level Lawnicons priority and canonical-first per-package ordering across `appfilter.xml`, `theme_resources.xml` and `appmap.xml`, fixing Samsung Theme Park first-match hijacks on WeChat, QQ, SD Maid, NetEase Cloud Music, Spotify, YouTube, X, Telegram, Xiaohongshu and 1,000+ other apps; removed 1,224 redundant duplicate drawables while keeping all **64,250** components, shrinking the public APK by 6.6 MB to 113.93 MB (**20,691** unique icons)
- **线条粗细与视觉一致性升级 / Bolder, unified line weight**：Arcticons 回退图标自适应线宽提升至 `11 / 9 / 7.5`，并将大批自绘图标简化重绘为统一的粗壮 `stroke 11–12` Notion 手绘线条风格（摒弃细线描边），同时将 `gogh` 重绘为可罗达（Kuroda）/ Bumped Arcticons adaptive stroke weights to `11 / 9 / 7.5` to match Lawnicons, simplified custom glyphs across the board to bold uniform `11–12` Notion line art, and redrew `gogh` as Kuroda
- **日历静态回退优化 / Dateless static calendar fallback**：保留全部 **282** 个动态 `<calendar>` 配置（Lawnchair / Nova / Niagara / Smart Launcher 仍自动更新 1–31 日），同时将静态回退图标更换为无日期的 `calendar_static`，解决 Theme Park 下日历卡在固定错误日期「31」的问题 / Kept all **282** dynamic 1–31 `<calendar>` mappings for third-party launchers while replacing the frozen "31" static fallback with a clean dateless `calendar_static` glyph for static theme engines like Theme Park

## v1.0.8 (2026-12-16)

First public release. 首个公开版本。

- **海量图标覆盖 / Massive coverage**：整合 Lawnicons、Arcticons 与多套开源图标包，新增数百枚按原图标关键元素重绘的国内外热门应用、系统应用及 GitHub 开源 / LSPosed / Root 工具自绘图标，覆盖 **21,913** 个独立图标与 **64,250** 个组件 / Combined Lawnicons, Arcticons, and additional open-source packs with hundreds of original-faithful custom glyphs covering global & Chinese apps, OEM system apps, and FOSS / LSPosed / root tools (**21,913** unique icons, **64,250** components)
- **全系统与全启动器适配 / Cross-OS & all-launcher support**：完整适配 One UI、ColorOS / OxygenOS / Realme UI、HyperOS / MIUI、HarmonyOS / EMUI / MagicOS、OriginOS / FuntouchOS、Nothing OS、Pixel / AOSP / LineageOS、Motorola、Sony、ASUS、Flyme、ZUI 等系统应用，并支持 26 项主流启动器与图标包协议 / Full OEM system-app coverage across 14 Android OEM/ROM ecosystems plus broad launcher manifest & XML support (`appfilter`, `drawable`, `appmap`, `theme_resources`, `themecfg`, `icon_pack`)
- **动态日历图标 / Dynamic calendar icons**：支持 **282** 个日历组件的 1–31 日动态图标，不支持动态日历的桌面自动回退为静态图标 / Dynamic 1–31 calendar support across **282** calendar components with static fallbacks
- **自绘液态玻璃底板 / Original liquid-glass tile**：公开版使用 `tools/make_glass.py` 程序生成的深色液态玻璃底板，不含任何第三方商业图标包素材 / Public build uses a procedurally drawn dark glass tile with zero third-party commercial assets
- **体积与性能优化 / Size & performance**：采用 192 px WebP 图标（标准 xxxhdpi 尺寸），显著降低启动器与 Theme Park 的内存占用与安装包体积 / 192 px WebP drawables (standard xxxhdpi) for fast decoding and a compact APK
- **未收录应用兜底 / Unthemed fallback**：未收录应用自动套用玻璃底板并缩放原图标，保持桌面风格统一 / Unthemed apps automatically receive the glass tile with a scaled original icon

## v1.0.1 – v1.0.7

Private test builds (Notion light style, then the dark glass style). 内部测试版本。
