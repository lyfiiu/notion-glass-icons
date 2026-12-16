# Changelog / 更新日志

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
