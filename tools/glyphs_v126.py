"""v1.2.6 custom glyphs: GitHub Issues #23, #24 & #25 (32 new icons + 6 catalog reuses = 38 components, 192x192 Notion line style).

Run: python tools/glyphs_v126.py
"""
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent))
from glyph_prims import P, C, E, D, R, G, T, K, GR  # noqa: F401

OUT = Path(__file__).resolve().parent.parent / "custom"

I = {
    # =========================================================================
    # Issue #23 (@ruguanzhang-afk) — 7 new SVGs (+ jmcomicx reuse)
    # =========================================================================

    # 1. 广轻智慧校园3.0 (com.zhycapp): soaring dove-in-crescent + 3 dynamic wing shards
    "gdqy_campus": [
        # Right crescent enclosing negative-space soaring dove head facing right
        P(
            "M94 52 C116 44 146 52 158 76 C170 100 162 132 138 148 "
            "C116 162 84 156 68 136 C90 144 114 136 126 118 "
            "C134 106 134 88 144 76 C134 66 120 70 112 80 C106 66 102 58 94 52 Z",
            9,
        ),
        # Top wing shard
        P("M64 36 L98 80 L68 68 Z", 8.5),
        # Middle sweeping wing shard
        P("M24 68 L88 94 L46 98 Z", 8.5),
        # Bottom lightning-zigzag wing shard
        P("M30 112 L56 108 L66 122 L96 112 L68 138 L54 126 L40 128 Z", 8.5),
    ],

    # 2. 鹿谷社区 (com.zykj.wlmp.xl): unmistakable graceful antlered deer silhouette over valley peak + floating chat bubble
    "lugu_community": [
        # Cute detached speech bubble floating cleanly above upper-left with clear whitespace gap
        R(32, 24, 48, 28, 8, 8),
        D(46, 38, 3.5),
        D(56, 38, 3.5),
        D(66, 38, 3.5),
        # Unmistakable deer head facing left (pointed muzzle + ear + graceful arched neck)
        P("M38 82 L64 74 C76 74 86 82 88 94 C86 112 96 122 118 122 C132 122 142 130 146 144", 9.5),
        P("M38 82 L58 96 C52 112 52 130 62 146", 9.5),
        # Sweeping majestic branching deer antler rising clearly to upper-right
        P("M82 76 C106 72 132 60 150 38", 9.5),
        P("M106 68 L108 44 M126 58 L130 36", 8.5),
        # Bold valley mountain peak underneath
        P("M28 160 L96 130 L164 160", 10),
    ],

    # 3. 小元 (com.tencent.yuanbaoassistant): adorable fluffy round hood + swooping cowlick + twin vertical pill eyes
    "xiaoyuan_ai": [
        # Plump outer hood silhouette
        C(96, 96, 66, 10.5),
        # Inner face outline with signature swooping forehead cowlick curl on upper-left
        P(
            "M52 104 C44 82 54 62 72 54 C80 48 90 42 96 42 C88 54 90 66 106 70 "
            "C130 76 144 92 142 114 C140 136 120 150 96 150 C68 150 50 132 52 104 Z",
            9.5,
        ),
        # Twin adorable bold vertical pill eyes
        P("M82 98 V118", 12),
        P("M112 98 V118", 12),
    ],

    # 4. Agent-VScreen (com.kilon.agentvscreen): phone body + cleanly foregrounded PiP virtual display card
    "agent_vscreen": [
        # Main upright phone outline cleanly broken behind the foreground PiP card
        P(
            "M110 52 V46 C110 36 102 30 92 30 H52 C42 30 34 36 34 46 V146 "
            "C34 156 42 162 52 162 H92 C102 162 110 156 110 146 V144",
            10,
        ),
        P("M62 146 H82", 8.5),
        # Foreground PiP virtual display card on upper-right (zero crossing lines inside!)
        R(82, 52, 76, 92, 14, 10),
        # Crisp UI bars + mini home bar inside PiP virtual screen
        P("M98 76 H142", 9),
        P("M98 96 H128", 8.5),
        P("M98 114 H136", 8.5),
        P("M110 130 H130", 7.5),
    ],

    # 5. AuvFun (com.auvfun): airy Kazumi-style winking chibi girl w/ twin ahoge tufts, right hair bow & sweet expression
    "auvfun": [
        # Twin playful ahoge hair sprouts on crown
        P("M96 46 C86 26 64 24 56 36 M96 46 C104 26 126 24 134 36", 8.5),
        # Open airy bob hair silhouette (clean bold strokes, matching jmcomicx proportions)
        P("M42 142 C34 94 50 46 96 46 C142 46 158 94 150 142", 9.5),
        # Cute simplified side-parted bangs framing forehead cleanly
        P("M56 96 C66 72 82 68 92 86 C102 70 118 74 136 96", 8.5),
        # Cute bow hairclip perched on right hair
        P("M134 56 L156 46 L152 70 L134 56 Z", 8),
        # Open soft chin curve
        P("M56 118 C62 148 130 148 136 118", 9),
        # Bright open left eye + happy winking right eye + cute open smile
        P("M70 106 C70 98 84 98 84 106 C84 116 70 116 70 106 Z", 8),
        P("M106 110 Q118 98 130 110", 9),
        P("M90 124 Q96 134 102 124", 8),
    ],

    # 6. HANi (com.yenaly.han1meviewer.ech): iconic bold Ha1 monogram (H + distinct circled a + serif 1)
    "han1me_viewer": [
        # Bold H on left
        P("M28 48 V144 M74 48 V144 M28 94 H74", 11.5),
        # Distinct open lowercase 'a' badge nestled cleanly at lower-center
        C(102, 122, 22, 8),
        P("M94 114 C104 110 110 114 110 122 V130 M110 122 C96 120 94 132 108 130", 7.2),
        # Bold serif '1' on right
        P("M134 62 L150 48 V144 M132 144 H166", 11.5),
    ],

    # 7. SIM Air (com.simair.app): chamfered SIM card with clean 3D Saturn-orbit air ring wrapping in front
    "sim_air": [
        # Upright chamfered SIM card
        P(
            "M66 40 H108 L130 62 V140 C130 148 124 154 116 154 H74 "
            "C66 154 60 148 60 140 V54 C60 46 66 40 66 40 Z",
            10,
        ),
        # Clean 3D tilted orbital air ring sweeping across front (bottom) and tucking cleanly behind card (top)
        GR(-26, 96, 102, P("M132 82 C156 84 170 92 170 102 C170 118 136 132 96 132 C56 132 22 118 22 102 C22 92 36 84 60 82", 10.5)),
        # Subtle secondary outer speed trail arc on lower-right
        GR(-26, 96, 102, P("M148 118 C134 132 114 142 90 144", 8)),
    ],

    # =========================================================================
    # Issue #24 (@GZX467) — 6 new SVGs (all from uploaded collage)
    # =========================================================================

    # 8. 游龙工具 (com.youlong.tool): bold artistic brush calligraphy 龍
    "youlong_tool": [
        # Left side of 龍: 立 (top) + 月 (bottom)
        P("M56 32 V44 M34 46 H78 M44 52 L48 66 M68 50 L62 66 M30 70 H82", 8.5),
        P("M42 86 V156 M42 86 H72 V154 L64 148 M42 108 H72 M42 130 H72", 8.5),
        # Right side of 龍: iconic curved dragon spine + upper hooks + 3 horizontal scales
        P("M98 44 H140 M98 34 V66 H144", 8.5),
        P("M98 84 V146 C98 156 108 160 128 160 H148 C156 160 158 152 158 140", 9),
        P("M98 92 H144 M98 114 H142 M98 136 H144", 8.5),
    ],

    # 9. 云·异环 (com.pwrd.cloud.yh.laohu): Kazumi-grade cute anime girl w/ cat-ear hood charm & bottom-right cloud badge
    "yihuan_cloud": [
        # Fluffy bob hair outline framing face (open bottom-right for cloud badge)
        P("M42 140 C30 96 46 42 94 40 C138 38 158 80 150 116", 9.5),
        # Cute little cat-ear headband/beret perched on top-right of head
        P("M108 42 L118 24 L132 40 L146 32 L144 50", 8.5),
        # Graceful simplified twin-sweeping anime bangs
        P("M52 94 C66 72 82 68 92 88 C102 70 120 72 136 92", 8.5),
        # Soft anime chin & jaw line
        P("M56 112 C58 140 76 152 96 150 C104 150 112 146 116 142", 8.8),
        # Cute slanted anime upper lashes + expressive dark pupil dots (no owl goggles!)
        P("M64 104 Q76 96 86 104 M102 104 Q112 96 124 104", 8.5),
        D(76, 112, 5.2),
        D(112, 112, 5.2),
        # Tiny cute smile
        P("M88 130 Q94 136 100 130", 7.8),
        # Clean cloud-gaming badge at bottom-right (云·异环)
        P(
            "M124 158 H156 C164 158 168 150 164 144 C162 138 154 136 150 138 "
            "C148 128 134 126 128 136 C120 136 116 144 118 150 C120 156 122 158 124 158 Z",
            8,
        ),
    ],

    # 10. Folia (top.izuna.foliamajor): ultra-clean plump pill-rounded geometric F
    "folia_app": [
        # Bold plump pill-shaped F silhouette
        P(
            "M62 48 C62 38 70 32 80 32 H126 C138 32 146 40 146 50 C146 60 138 68 126 68 "
            "H98 V84 H120 C132 84 140 92 140 102 C140 112 132 120 120 120 H98 V142 "
            "C98 152 90 160 80 160 C70 160 62 152 62 142 Z",
            10.5,
        ),
    ],

    # 11. Hoshivetw (com.xxyxxdmc.hoshivetw): retro geometric viewfinder frame + diagonal corner pips + inner screen
    "hoshivetw": [
        # Outer L-bracket corner arcs (top-right & bottom-left)
        P("M78 36 H148 C154 36 156 38 156 44 V114", 9.5),
        P("M36 78 V148 C36 154 38 156 44 156 H114", 9.5),
        # Signature diagonal corner pips at top-left & bottom-right
        P("M36 36 L52 52 M140 140 L156 156", 12),
        # Centered inner viewfinder box with crisp retro horizontal bars
        R(60, 60, 72, 72, 8, 9.5),
        P("M78 84 H114 M78 108 H102", 9),
        D(112, 108, 5),
    ],

    # 12. KK键盘 (im.weshine.keyboard): overlapping twin speech bubbles each containing bold K
    "kk_keyboard": [
        # Upper-left larger speech bubble + tail
        P(
            "M44 36 H114 C122 36 128 42 128 50 V84 M82 118 H64 L48 134 V118 H44 "
            "C36 118 30 112 30 104 V50 C30 42 36 36 44 36 Z",
            9.5,
        ),
        # Lower-right overlapping smaller speech bubble + tail
        P(
            "M96 84 H152 C158 84 162 88 162 94 V134 C162 140 158 144 152 144 "
            "H144 V158 L130 144 H96 C90 144 86 140 86 134 V94 C86 88 90 84 96 84 Z",
            9.5,
        ),
        # Bold K in upper-left bubble
        P("M56 54 V98 M86 56 L58 78 L88 98", 9.5),
        # Bold K in lower-right bubble
        P("M110 98 V130 M136 98 L112 114 L138 130", 8.5),
    ],

    # 13. Mineradio (com.mineradio.app): clean bold geometric MR monogram
    "mineradio": [
        # Bold M on left
        P("M28 136 V56 L58 108 L88 56 V136", 12),
        # Bold R on right
        P("M112 136 V56 H144 C162 56 162 96 144 96 H112 M138 96 L160 136", 12),
    ],

    # =========================================================================
    # Issue #25 (@llleeeggg) — 19 new SVGs (+ 5 catalog reuses)
    # =========================================================================

    # 14. 百分网游戏盒子 (com.byfen.market): cheerful smiling orb framed externally by 3 sweeping flame/petal crescents
    "byfen_market": [
        # Main clean round smiling orb right-of-center
        C(108, 98, 46, 10),
        # Cheerful bright smiling expression inside (clean uncluttered face)
        D(96, 86, 5.5),
        D(122, 86, 5.5),
        P("M86 106 C96 126 122 126 132 106", 9.5),
        # 3 dynamic flame/petal arcs sweeping cleanly outside the left rim
        P("M94 52 C74 30 48 38 46 64", 9.5),
        P("M64 68 C32 68 24 98 46 118", 9.5),
        P("M56 124 C46 146 72 162 98 148", 9.5),
    ],

    # 15. 壁纸蓝盒 (com.bizhilanhe.cjd): crisp rounded photo frame with sun dot & twin mountain peaks
    "bizhi_lanhe": [
        R(34, 40, 124, 112, 20, 11),
        D(72, 76, 9),
        P("M52 128 L82 98 L104 118 L124 96 L142 124", 11),
    ],

    # 16. 大连交通e出行 (com.dlmetro.app): bold brush-style 2x2 大连 / 交通 calligraphy emblem
    "dalian_metro": [
        # Top-left: 大
        P("M34 52 H84 M58 32 C58 58 48 74 32 86 M58 56 C66 70 76 78 86 86", 8),
        # Top-right: 连
        P("M120 44 H158 M124 62 H158 M140 34 V82 M108 42 L114 48 M104 60 H114 V78 L106 84 M114 78 C126 84 142 84 160 84", 7.8),
        # Bottom-left: 交
        P("M58 102 V112 M34 114 H84 M48 122 L36 134 M70 122 L82 134 M72 132 C62 146 48 154 34 160 M46 132 C56 146 70 154 84 160", 7.8),
        # Bottom-right: 通
        P("M124 106 H156 L140 118 M126 122 V150 M126 122 H156 V148 M126 134 H156 M141 122 V148 M108 112 L114 118 M104 130 H114 V148 L106 154 M114 148 C126 156 142 158 160 158", 7.5),
    ],

    # 17. 懂球帝 (com.dongqiudi.news): bold classic soccer ball framed beneath a clean football goal arch
    "dongqiudi": [
        # Football goal crossbar & posts framing the top
        P("M34 72 V42 C34 36 40 32 46 32 H146 C152 32 158 36 158 42 V72", 10),
        # Classic bold soccer ball centered below
        C(96, 114, 46, 10),
        # Center pentagon + 5 clean seams to outer ring
        P("M96 96 L112 108 L106 128 H86 L80 108 Z", 8.5),
        P("M96 96 V68 M112 108 L140 98 M106 128 L124 150 M86 128 L68 150 M80 108 L52 98", 8),
    ],

    # 18. 钢琴块 3 (game.piano.black.tiles.music): 2x2 checkered piano tile grid w/ bold '3' in top-left
    "piano_tiles_3": [
        # Outer 2x2 rounded square board + cross divider
        R(32, 32, 128, 128, 22, 10),
        P("M96 32 V160 M32 96 H160", 9.5),
        # Bold '3' in top-left tile
        P("M52 50 H76 L62 64 C76 64 78 82 62 82 C54 82 50 78 48 76", 8.5),
        # Clean bold 2-stripe dark-tile shading in top-right & bottom-left tiles (airier at 72px)
        P("M110 56 L138 84 M124 44 L148 68", 9.5),
        P("M46 120 L74 148 M60 108 L84 132", 9.5),
    ],

    # 19. 蓝河工具箱 (com.bluestudiocjd.app): classic clean toolbox briefcase w/ top handle & twin latches
    "lanhe_toolbox": [
        # Top carry handle
        P("M70 60 V48 C70 40 76 36 84 36 H108 C116 36 122 40 122 48 V60", 10.5),
        # Main rounded toolbox body
        R(28, 60, 136, 94, 16, 10.5),
        # Center lid seam + twin crisp metal clasp buckles
        P("M28 102 H164", 9.5),
        P("M64 94 V112 M128 94 V112", 11),
    ],

    # 20. 联想 (com.lenovo.club.app): bold clean Chinese logotype 联想
    "lenovo_club": [
        # Left: 联 (耳 + 关)
        P("M24 58 H54 M30 58 V124 M48 58 V136 M30 80 H48 M30 100 H48 M22 126 L54 116", 8.2),
        P("M62 56 L68 68 M84 54 L76 68 M58 76 H88 M56 98 H90 M73 76 C72 108 64 126 52 138 M74 102 C80 118 86 128 94 136", 8.2),
        # Right: 想 (木 + 目 over 心)
        P("M106 64 H130 M118 48 V100 M118 66 L104 92 M118 72 L130 86", 8),
        R(138, 52, 24, 46, 3, 7.8),
        P("M138 68 H162 M138 82 H162", 7.2),
        P("M108 118 L104 134 M120 114 C120 134 128 138 148 138 C154 138 156 134 156 128 M134 110 L140 120 M158 114 L166 128", 8.2),
    ],

    # 21. 外星仔加速器 (com.etalien.booster): sleek slanted alien-eye comet silhouette split by lightning bolt
    "etalien_booster": [
        # Slanted rounded alien-eye / comet shape
        P(
            "M34 102 C38 82 114 48 146 50 C162 52 162 84 146 112 "
            "C126 144 68 146 34 102 Z",
            10.5,
        ),
        # Signature sharp lightning bolt carving down through the center
        P("M108 58 L82 96 H104 L88 136", 10),
    ],

    # 22. 希沃品课 (com.seewo.pinco.student): iconic infinity-W bowtie ribbon + floating rounded play triangle
    "seewo_pinco": [
        # Floating rounded play triangle perched in the top center notch
        P("M86 40 C86 34 92 32 98 36 L118 48 C124 52 124 58 118 62 L98 74 C92 78 86 74 86 68 Z", 9.5),
        # Iconic continuous rounded W-infinity bowtie loop below
        P(
            "M44 76 V134 C44 146 56 150 66 142 L130 92 C140 84 152 90 152 102 V134 "
            "C152 146 140 150 130 142 L66 92 C56 84 44 90 44 102",
            11,
        ),
    ],

    # 23. 小鸡模拟器 (com.xiaoji.emulator): cute round chick with eggshell cap cleanly paired beside retro gamepad
    "xiaoji_emulator": [
        # Cute round chick on left (clean generous whitespace around face)
        C(68, 108, 38, 9.5),
        # Simple 2-notch cracked eggshell cap across forehead
        P("M34 94 L54 82 L72 96 L98 84", 8.5),
        # Cute dot eye & tiny beak pointing right
        D(74, 112, 5.5),
        P("M90 112 L102 116 L90 122", 8),
        # Sleek upright rounded retro gamepad capsule cleanly separated on right
        R(116, 48, 44, 100, 22, 9.5),
        # Clean D-pad cross on upper half & twin action buttons on lower half
        P("M138 68 V88 M128 78 H148", 8.5),
        D(132, 122, 5),
        D(144, 110, 5),
    ],

    # 24. 星野 (com.xingye.app): iconic twin plump tilted 4-point stars + 2 tiny sparkle dots
    "xingye": [
        # Larger plump tilted 4-point star on right
        GR(12, 124, 102, P("M124 58 Q130 96 164 102 Q130 108 124 146 Q118 108 84 102 Q118 96 124 58 Z", 9.5)),
        # Medium plump tilted 4-point star on left
        GR(-10, 58, 114, P("M58 84 Q62 110 84 114 Q62 118 58 144 Q54 118 32 114 Q54 110 58 84 Z", 9)),
        # Two cute little sparkle dots floating above
        D(68, 66, 6.5),
        D(98, 52, 5.5),
    ],

    # 25. 音乐剪辑 (www.imxiaoyu.com.musiceditor): crisp circle framing a bold centered musical eighth note
    "imxiaoyu_musiceditor": [
        C(96, 96, 64, 10.5),
        C(82, 122, 16, 10.5),
        P("M98 122 V62 L130 56 V76", 10.5),
    ],

    # 26. 掌上道聚城 (com.tencent.djcity): bold shopping cart w/ unmistakable lightning-bolt notch, twin wheels & sparkle
    "tencent_djcity": [
        # Bold cart push handle + basket with dramatic lightning-bolt notch along left edge
        P("M28 48 H56 L40 84 H68 L48 118 H138 L156 58 H74", 10.5),
        # Twin round cart wheels well-spaced below
        C(72, 146, 10, 9.5),
        C(120, 146, 10, 9.5),
        # Crisp 4-point sparkle burst clearly separated at lower-right
        P("M154 124 Q155 138 168 140 Q155 142 154 156 Q153 142 140 140 Q153 138 154 124 Z", 7.2),
    ],

    # 27. 自动精灵 (com.zdanjian.zdanjian): concentric radar/target hemisphere arch above bold ZD
    "zdanjian": [
        # Outer & inner radar hemisphere arches
        P("M38 102 A58 58 0 0 1 154 102", 10),
        P("M60 102 A36 36 0 0 1 132 102", 9),
        # Crosshair lines inside radar dome
        P("M96 44 V102 M38 102 H154 M66 78 H126", 8.5),
        # Bold blocky ZD beneath radar dome
        P("M46 122 H84 L48 154 H86", 9.5),
        P("M106 122 V154 H126 C144 154 144 122 126 122 Z", 9.5),
    ],

    # 28. iTEST爱考试 (cn.unipus.itest.student): slanted orbit swoosh oval wrapping bold italic iTEST
    "unipus_itest": [
        # Dynamic slanted orbit swoosh framing the logo
        GR(-16, 96, 96, E(96, 96, 70, 44, 9.5)),
        # Crisp bold italic iTEST wordmark centered inside
        K(-10,
          # i
          D(46, 78, 4.5),
          P("M46 90 V114", 8),
          # T
          P("M60 80 H82 M71 80 V114", 8),
          # E
          P("M104 80 H88 V114 H104 M88 97 H102", 8),
          # S
          P("M128 84 C124 78 112 78 112 88 C112 96 128 96 128 106 C128 116 114 116 110 110", 8),
          # T
          P("M134 80 H156 M145 80 V114", 8),
        ),
    ],

    # 29. Kbattery (com.example.kbattery): smooth 6-lobe scalloped gear/flower ring w/ central circular dot
    "kbattery": [
        # Smooth 6-lobe rounded gear/flower outer contour
        P(
            "M96 34 C108 34 114 44 122 48 C132 52 144 48 150 58 C156 68 148 80 150 96 "
            "C148 112 156 124 150 134 C144 144 132 140 122 144 C114 148 108 158 96 158 "
            "C84 158 78 148 70 144 C60 140 48 144 42 134 C36 124 44 112 42 96 "
            "C44 80 36 68 42 58 C48 48 60 52 70 48 C78 44 84 34 96 34 Z",
            10.5,
        ),
        # Bold centered circular core
        C(96, 96, 22, 10.5),
    ],

    # 30. OrbitV (com.yyh.orbitv): bold geometric V centered inside a sleek circular orbital ring
    "orbitv": [
        # Sleek orbital outer ring + subtle inner crescent arc
        C(96, 96, 62, 10),
        P("M138 72 A46 46 0 0 1 118 136", 7.8),
        # Bold geometric V centered inside
        P("M64 66 L96 130 L128 66", 13),
    ],

    # 31. Shadowrocket (com.v2cross.proxy): iconic upright minimalist rocket w/ porthole, fins & exhaust flame
    "shadowrocket_cn": [
        # Pointed curved rocket fuselage
        P("M96 30 C118 52 126 84 122 124 H70 C66 84 74 52 96 30 Z", 10),
        # Twin side stabilizer fins
        P("M70 96 L46 122 L68 124 M122 96 L146 122 L124 124", 9.5),
        # Circular center porthole window
        C(96, 84, 13, 9),
        # Cute teardrop exhaust flame beneath
        P("M96 140 C104 150 102 162 96 166 C90 162 88 150 96 140 Z", 8.5),
    ],

    # 32. Tofai (com.agtechltd.tofai): bold playful blocky TOFAi wordmark
    "tofai": [
        # T
        P("M24 72 H52 M38 72 V120", 10.5),
        # O
        E(70, 96, 14, 24, 10),
        # F
        P("M118 72 H98 V120 M98 96 H116", 10),
        # A
        P("M126 120 L140 72 L154 120 M131 104 H149", 9.5),
        # Playful lowercase i with crisp dot
        D(166, 74, 5.5),
        P("M166 90 V120", 9.5),
    ],
}


def main():
    only = set(sys.argv[1:])
    wrote = 0
    for name, els in I.items():
        if only and name not in only:
            continue
        svg = (
            '<svg xmlns="http://www.w3.org/2000/svg" width="192" height="192" fill="none" viewBox="0 0 192 192">'
            + "".join(els)
            + "</svg>\n"
        )
        (OUT / f"{name}.svg").write_text(svg, encoding="utf-8")
        wrote += 1
    print(f"wrote {wrote} SVGs to {OUT}")


if __name__ == "__main__":
    main()
