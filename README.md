# Notion Glass Icons

[中文](#中文) | [English](#english)

![preview](docs/preview.png)

---

## 中文

**Notion Glass Icons** 是一套面向全平台 Android 设备的图标包：Notion 风格的白色手绘线条图标，搭配深色液态玻璃底板。适配主流 Android 系统（One UI、ColorOS / OxygenOS / Realme UI、HyperOS / MIUI、HarmonyOS / EMUI / MagicOS、OriginOS / FuntouchOS、Nothing OS、Pixel / AOSP / LineageOS、ZenUI、Motorola、Sony Xperia、Flyme 等）的系统应用与国内外常用应用、开源软件及玩机工具，兼容所有主流桌面启动器与图标包协议。

- 图标数：**20,929** 个，覆盖组件（activity）**64,501** 个，提供 **方圆（默认）** 与 **圆形** 两套深色液态玻璃底板
- **内置配套应用（中英双语）**：支持 60fps 浏览与搜索全部 20,929 枚图标、实时预览与一键切换方圆 / 圆形背景、自动扫描未适配应用并在提交 GitHub 申请前一键生成并保存原图拼图到相册（或导出原图 ZIP）、以及内置 GitHub Releases 检查更新与下载安装（顶部支持 `中 / EN` 实时切换）
- 支持动态日历图标（覆盖 **282** 个日历组件，在 Lawnchair、Nova、Niagara、Smart Launcher、Apex、ADW 等启动器中按 1–31 日自动更新；Theme Park 等静态主题系统自动显示简洁的无日期日历图标，不会卡在错误日期）
- 线条图标基于 [Lawnicons](https://github.com/LawnchairLauncher/lawnicons)、[Arcticons](https://github.com/Arcticons-Team/Arcticons) 等开源图标项目，并补充了大量自绘图标（完整来源与协议见 [NOTICE](NOTICE)）
- 未收录的应用会自动套上玻璃底板并缩放原图标，保持桌面风格统一
- 要求 Android 8.0 及以上

<details>
<summary>展开查看圆形液态玻璃预览 / Expand Circle liquid-glass preview</summary>

![circle preview](docs/preview_circle.png)

</details>

<details>
<summary>展开查看随机 300 枚图标预览 / Expand 300-icon random preview</summary>

![300 icons preview](docs/preview_300.png)

</details>

### 下载

在 [Releases](../../releases/latest) 页面按需选择背景形状并下载安装（两者包名相同，可直接覆盖切换，也可在应用内「形状」页一键下载切换）：

- **方圆液态玻璃（默认 / Squircle）**：`NotionGlassIcons-v1.2.5-public.apk`
- **圆形液态玻璃（Circle）**：`NotionGlassIcons-v1.2.5-circle-public.apk`

### 应用内功能

安装后直接打开 **Notion Icons** 应用即可使用：

- **首页 / Home**：查看图标统计、内置 **检查更新**（自动匹配当前安装的方圆或圆形版本并支持应用内下载安装），以及三星 Theme Park 快捷入口与各系统应用说明。
- **图标 / Icons**：流畅浏览与实时搜索全部 20,929 枚图标，支持「全部 / 本机已装 / 角色与特色 / 动态日历」筛选、方圆/圆形实时预览及桌面启动器单图标选择（`ACTION_PICK_ICON`）。
- **形状 / Shape**：方圆与圆形双卡对比预览，一键切换应用内预览形状或直接下载切换对应形状的桌面安装包。
- **申请 / Request**：自动扫描本机已装应用并比对当前覆盖列表，一键筛选未适配应用，自动提取应用名、包名、主 Activity、`appfilter.xml` 代码与 192×192 原图；点击 **GitHub 提交** 时自动提醒上传原图标，支持一键将所有已选应用原图拼图保存到相册 `Pictures/NotionIcons` 后打开预填 Issue（亦支持导出含拼图与单图的 ZIP 压缩包或一键复制）。
- **语言切换**：首次启动跟随系统语言，顶部支持 `中 / EN` 随时一键切换。

### 应用图标包

#### 原生支持第三方图标包的系统（无需更换桌面）

- **三星 One UI（Good Lock › Theme Park）**
  1. 从 Galaxy Store 安装 Good Lock，并在其中安装 Theme Park。
  2. 打开 Theme Park，进入「图标」页，点击「新建」（部分版本为右下角 + 号）。
  3. 点击「图标包」选择 **Notion Icons**，按需微调后保存。
  4. 在「我的图标」中选中新生成的主题并点击「应用」。
  > Theme Park 会将图标包编译为系统主题，桌面、抽屉、设置与最近任务均可生效。更新图标包后，请在 Theme Park 中重新生成并应用一次。
  > **关于日历日期**：Theme Park 仅支持静态图标，不会解析第三方图标包的动态日历标签，因此本图标包默认为日历提供**无日期**的玻璃图标（避免停留在固定错误日期）。若希望在三星桌面显示实时日期，可在 Theme Park 编辑该图标主题时点击「日历」› **重置**（仅将日历恢复为系统默认动态图标），或使用 Lawnchair / Nova / Niagara / Smart Launcher 体验完整的玻璃动态日历。
- **OPPO ColorOS / 一加 OxygenOS / 真我 Realme UI**：长按桌面空白处 › 图标（或设置 › 壁纸与个性化 › 图标）› 自定义 / 第三方图标包 › 选择 **Notion Icons** › 应用。（若部分区域版本限制选择第三方 APK 图标包，可搭配 Lawnchair / Nova / Smart Launcher 使用。）
- **Nothing OS**：长按桌面（或设置）› 自定义 › 图标包 › 若列表显示 **Notion Icons** 可直接应用；否则建议使用第三方启动器。
- **华硕 ZenUI / POCO Launcher / Motorola（部分支持版本）**：桌面设置 › 图标包 › 选择 **Notion Icons**。
- **vivo OriginOS**：较新版本可在 设置 › 桌面与图标 › 已下载/第三方图标 中启用；旧版 OriginOS 与 FuntouchOS 请使用第三方启动器。

#### 封闭自带桌面的系统（搭配第三方启动器）

- **小米 HyperOS / MIUI**：自带桌面仅支持 `.mtz` 主题，推荐使用 Lawnchair、Nova、Niagara、Smart Launcher 或 POCO Launcher，也可自行转换为 `.mtz` 或借助 Root 图标模块应用。
- **华为 HarmonyOS / EMUI 与荣耀 MagicOS**：自带桌面仅支持 `.hwt` / `.hnt` 主题，请搭配 Nova、Lawnchair、Niagara、Smart Launcher 等第三方启动器使用。
- **Google Pixel / AOSP / LineageOS / GrapheneOS / CalyxOS / Sony Xperia / 魅族 Flyme / 努比亚 RedMagic / 中兴 MyOS / 联想 ZUI**：原生 Quickstep 桌面默认不加载第三方图标包，建议安装 **Lawnchair**（开源、贴近 Pixel 原生体验）、**Nova Launcher**、**Niagara Launcher**、**Smart Launcher**、**Hyperion**、**Kvaesitso** 或 **KISS Launcher** 后在设置中选择 **Notion Icons**。

#### 常用第三方启动器路径

- **Lawnchair**：设置 › 通用 › 图标包 › Notion Icons
- **Nova Launcher**：设置 › 外观 › 图标样式 › 图标主题 › Notion Icons
- **Niagara / Smart Launcher / Hyperion / Kvaesitso / Apex / ADW**：在启动器的外观或图标包设置中选择 **Notion Icons** 即可。

### 申请图标

推荐直接在手机上打开 **Notion Icons › 申请** 页面：应用会自动扫描未适配软件并提取包名、主 Activity、`appfilter.xml` 条目与原图标 ZIP，支持一键打开预填的 GitHub 申请表或导出压缩包。

也可手动使用 [图标申请模板](../../issues/new?template=icon_request.yml) 提交 issue，并提供：

1. 应用名称与应用商店链接；
2. 包名与启动 activity，格式为 `ComponentInfo{包名/activity}`。获取方式（任选其一）：
   - Nova Launcher：长按图标 › 编辑，可以看到 activity；
   - 电脑上用 adb 执行：`adb shell cmd package resolve-activity --brief -c android.intent.category.LAUNCHER <包名>`，输出的最后一行即是；
   - 使用 App Manager 等应用查看。
3. 原图标截图（我们会保留原图标的关键元素，用线条重绘）。

也欢迎直接提交 Pull Request：在 `custom/` 中添加 192×192、线宽 12、圆头圆角、黑色描边且无填充的 SVG，并在 `custom/overrides.json` 或 `custom/extra_components.json` 中补充映射。

### 自行构建

需要 Python 3.10+（Pillow、lxml、numpy、playwright 及 chromium），以及 Android build-tools（`aapt2`、`d8`、`zipalign`、`apksigner`）和 `android.jar`，放在 `.sdk/` 下（该目录不在仓库中）。

```powershell
pip install pillow lxml numpy playwright
python -m playwright install chromium
python tools\make_glass.py custom\glass 432
python tools\render.py --flavor public --shape both   # 默认使用 .\work 或 $env:NI_SCRATCH
$env:NOTIONICONS_KS_PASS = "<你的密码>"
python tools\build_apk.py --flavor public --shape both   # 输出方圆与圆形 APK 到 dist\
```

签名前先设置 keystore 密码：`$env:NOTIONICONS_KS_PASS = "<你的密码>"`。若 `.sdk/release.keystore` 不存在，`tools/build_apk.py` 会用该密码自动生成一个新的 keystore。仓库里不包含任何签名密钥。

### 许可证

- 图标作品（`custom/*.svg`、渲染出的全部图标和 APK 中的图标资源）：[CC BY-SA 4.0](LICENSE)。由于其中包含以 CC BY-SA 4.0 发布的图标衍生作品，整体图标作品须以相同协议发布；Apache-2.0 / MIT / CC0 等宽松协议允许其衍生内容作为整体的一部分合并分发（前提是保留 [NOTICE](NOTICE) 及相应许可全文）。
- 源代码（`android/` 配套应用源码与 `tools/` 构建脚本）：[Apache License 2.0](LICENSE-APACHE)。
- 全部上游来源、协议与修改说明见 [NOTICE](NOTICE)。

再分发或修改本图标包时，请保留 [NOTICE](NOTICE) 中的全部署名信息，并以 CC BY-SA 4.0 发布图标部分。

### 致谢与声明

- [Lawnicons](https://github.com/LawnchairLauncher/lawnicons)（Apache-2.0）
- [Arcticons](https://github.com/Arcticons-Team/Arcticons)（图标为 CC BY-SA 4.0）
- 更多上游开源来源详见 [NOTICE](NOTICE)
- 玻璃底板由 `tools/make_glass.py` 程序生成，风格参考了液态玻璃图标设计，但不包含任何第三方商业图标包的素材。

各应用的名称与标志归其所有者所有，仅用于标识对应应用。本项目与 Notion Labs、任何手机厂商及各应用开发者均无关联。

---

## English

**Notion Glass Icons** is a cross-platform Android icon pack featuring Notion-style hand-drawn white line glyphs on a dark liquid-glass tile. It covers system apps across major Android OEMs (One UI, ColorOS / OxygenOS / Realme UI, HyperOS / MIUI, HarmonyOS / EMUI / MagicOS, OriginOS / FuntouchOS, Nothing OS, Pixel / AOSP / LineageOS, ZenUI, Motorola, Sony Xperia, Flyme, etc.) alongside global & Chinese apps, FOSS projects and power-user tools, and supports all major launchers and icon-pack protocols.

- **20,929** unique app icons covering **64,501** app components (activities), available in both **Squircle (default)** and **Circle** dark liquid-glass tile styles
- **Built-in Companion App (CN / EN Bilingual)**: browse & search all 20,929 icons at 60fps, preview and switch between Squircle & Circle shapes, scan unthemed installed apps with a pre-submit original-icon upload reminder & one-tap Gallery icon-collage export (plus shareable ZIPs and pre-filled GitHub issues), and check for / install GitHub Releases updates right inside the app (with a live `中 / EN` toggle in the top bar)
- Dynamic calendar support (**282** calendar components automatically display days 1–31 on launchers that support dynamic calendars such as Lawnchair, Nova, Niagara, Smart Launcher, Apex and ADW; static theme engines such as Theme Park fall back to a clean dateless calendar icon rather than a frozen wrong date)
- Line glyphs derived from [Lawnicons](https://github.com/LawnchairLauncher/lawnicons), [Arcticons](https://github.com/Arcticons-Team/Arcticons) and other open-source icon sets, plus original glyphs drawn for this project (full attribution and licenses in [NOTICE](NOTICE))
- Unthemed apps receive the glass tile with a scaled-down original icon to keep the home screen visually unified
- Requires Android 8.0 or later

### Download

Choose your preferred tile shape on [Releases](../../releases/latest) (both share the same package name and can be installed over each other, or switched directly inside the app's **Shape** tab):

- **Squircle Liquid Glass (Default)**: `NotionGlassIcons-v1.2.5-public.apk`
- **Circle Liquid Glass**: `NotionGlassIcons-v1.2.5-circle-public.apk`

### Companion App Features

Open **Notion Icons** after installation to use the built-in dashboard:

- **Home**: Pack stats, built-in **Check for Updates** (automatically matches your installed Squircle or Circle variant with in-app download & install), quick Samsung Theme Park launch shortcut, and per-OS apply instructions.
- **Icons**: Smooth 60fps virtualized browser & instant search over all 20,929 icons with All / Installed / Featured / Calendar filters, live Squircle/Circle preview, and full launcher icon-picker (`ACTION_PICK_ICON`) support.
- **Shape**: Side-by-side Squircle vs Circle cards with real sample icon grids, instant in-app/picker shape switching, and one-tap shape APK download & install.
- **Request**: Automatically scans installed launcher apps against bundled `appfilter.xml`, filters unthemed apps, and extracts app name, package, launcher activity, ready-to-paste `appfilter.xml` lines, and 192×192 original PNGs. Tapping **GitHub Issue** reminds you to attach original icons and offers a 1-tap **Save Icon Sheet & Open GitHub** action that saves a labeled collage of all selected icons directly to `Pictures/NotionIcons` (also bundled in exported ZIPs as `icons_preview.png`).
- **Bilingual UI**: Follows your system language by default with a one-tap live `中 / EN` toggle in the top bar.

### Apply the icon pack

#### OEMs with built-in icon pack support (no third-party launcher needed)

- **Samsung One UI (Good Lock › Theme Park)**
  1. Install Good Lock from the Galaxy Store, then install Theme Park inside Good Lock.
  2. Open Theme Park, go to the **Icon** tab and tap **Create new** (a + button on some versions).
  3. Tap **Iconpack**, choose **Notion Icons**, adjust if desired, and save.
  4. Select the new theme under **My icons** and tap **Apply**.
  > Theme Park compiles the pack into a system theme covering the home screen, app drawer, Settings and Recents. After updating the pack, rebuild and re-apply the theme in Theme Park.
  > **Calendar date note**: Theme Park compiles static icons and does not evaluate `<calendar>` dynamic-date tags, so calendar apps use a clean **dateless** glass icon by default (never a frozen wrong date). To keep One UI's stock live date on Samsung Home, tap **Calendar › Reset** inside Theme Park's icon editor, or use Lawnchair / Nova / Niagara / Smart Launcher for live glass 1–31 calendar icons.
- **OPPO ColorOS / OnePlus OxygenOS / Realme UI**: Long-press the home screen › Icons (or Settings › Wallpapers & style › Icons) › Custom / Third-party icon packs › **Notion Icons** › Apply. (If a regional ROM restricts third-party APK pickers, use Lawnchair, Nova or Smart Launcher.)
- **Nothing OS**: Long-press the home screen (or Settings) › Customisation › Icon pack › select **Notion Icons** if listed under third-party packs, or use a third-party launcher.
- **ASUS ZenUI / POCO Launcher / Motorola (supported versions)**: Home settings / Preferences › Icon pack › **Notion Icons**.
- **vivo OriginOS**: Newer OriginOS versions allow third-party packs under Settings › Desktop/Icons › Downloaded/Third-party; on older OriginOS or FuntouchOS, use a third-party launcher.

#### Closed stock launchers (use a third-party launcher)

- **Xiaomi HyperOS / MIUI**: The stock launcher only loads `.mtz` themes. Use **Lawnchair**, **Nova**, **Niagara**, **Smart Launcher** (or POCO Launcher where available), or convert the APK to `.mtz` / apply via root icon modules.
- **Huawei HarmonyOS / EMUI & Honor MagicOS**: Stock launchers only load `.hwt` / `.hnt` themes. Use a third-party launcher (Nova, Lawnchair, Niagara, Smart Launcher).
- **Google Pixel / AOSP / LineageOS / GrapheneOS / CalyxOS / Sony Xperia / Meizu Flyme / Nubia RedMagic / ZTE MyOS / Lenovo ZUI**: Stock Pixel/AOSP Quickstep does not load third-party icon packs natively. Install **Lawnchair** (Pixel-like, open-source), **Nova Launcher**, **Niagara Launcher**, **Smart Launcher**, **Hyperion**, **Kvaesitso** or **KISS Launcher** and pick **Notion Icons** in its icon pack settings.

#### Popular third-party launchers

- **Lawnchair**: Settings › General › Icon pack › Notion Icons
- **Nova Launcher**: Settings › Look & feel › Icon style › Icon theme › Notion Icons
- **Niagara / Smart Launcher / Hyperion / Kvaesitso / Apex / ADW**: Select **Notion Icons** in the launcher's appearance / icon pack settings.

### Request an icon

The easiest way is right inside the app: open **Notion Icons › Request** to automatically scan unthemed apps and submit a pre-filled GitHub issue or export a ZIP bundle with `appfilter.xml` + original icons.

You can also manually open an issue with the [icon request template](../../issues/new?template=icon_request.yml) and include:

1. The app name and a store link.
2. The package and launcher activity as `ComponentInfo{package/activity}`. Any of these works:
   - Nova Launcher: long-press the icon › Edit shows the activity.
   - With adb on a computer: `adb shell cmd package resolve-activity --brief -c android.intent.category.LAUNCHER <package>`; the last line is the component.
   - An app such as App Manager.
3. A screenshot of the original icon. New icons keep the key elements of the original, redrawn as line art.

Pull requests are welcome: add a 192 × 192 SVG to `custom/` (black stroke, width 12, round caps and joins, no fill) and add a mapping to `custom/overrides.json` or `custom/extra_components.json`.

### Build it yourself

Requires Python 3.10+ (Pillow, lxml, numpy, playwright with chromium) and the Android build-tools (`aapt2`, `d8`, `zipalign`, `apksigner`) plus `android.jar` in `.sdk/` (not part of the repository).

```powershell
pip install pillow lxml numpy playwright
python -m playwright install chromium
python tools\make_glass.py custom\glass 432
python tools\render.py --flavor public --shape both   # uses .\work or $env:NI_SCRATCH by default
$env:NOTIONICONS_KS_PASS = "<your password>"
python tools\build_apk.py --flavor public --shape both   # writes Squircle & Circle APKs to dist\
```

Set the keystore password before building: `$env:NOTIONICONS_KS_PASS = "<your password>"`. If `.sdk/release.keystore` does not exist, `tools/build_apk.py` generates a new one with that password. No signing keys are included in this repository.

### License

- Icon artwork (`custom/*.svg`, every rendered icon and the icon resources in the APK): [CC BY-SA 4.0](LICENSE). Because the pack incorporates icons under CC BY-SA 4.0, the combined icon artwork must be shared under CC BY-SA 4.0; permissive upstream licenses (Apache-2.0, MIT, CC0, etc.) allow inclusion as part of the combined work as long as [NOTICE](NOTICE) and required license texts are preserved.
- Source code (companion app in `android/` and scripts in `tools/`): [Apache License 2.0](LICENSE-APACHE).
- Full upstream credits, licenses and modification notes are listed in [NOTICE](NOTICE).

If you redistribute or modify this icon pack, preserve the attributions in [NOTICE](NOTICE) and release the icon artwork under CC BY-SA 4.0.

### Credits and disclaimer

- [Lawnicons](https://github.com/LawnchairLauncher/lawnicons) (Apache-2.0)
- [Arcticons](https://github.com/Arcticons-Team/Arcticons) (icons CC BY-SA 4.0)
- See [NOTICE](NOTICE) for the complete list of upstream open-source icon packs and data sources
- The glass tile is generated by `tools/make_glass.py`. Its look is inspired by liquid-glass icon aesthetics, and it contains no assets from any third-party commercial icon pack.

App names and logos belong to their respective owners and are used only to identify each app. This project is not affiliated with Notion Labs, any device manufacturer or any app developer.
