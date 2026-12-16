"""Custom line-art glyphs for GitHub FOSS + LSPosed/Xposed + KernelSU/Root/Proxy apps (192x192, stroke 12)."""
import math
from pathlib import Path

from glyph_prims import P, C, E, D, R, G, T, K, GR  # noqa: F401

OUT = Path(__file__).resolve().parent.parent / "custom"


def _f(v):
    return f"{v:.1f}".rstrip("0").rstrip(".")


def gear(cx, cy, ro, ri, n=8, tooth_frac=0.42, rot=0.0):
    """Closed gear path with n crisp trapezoidal teeth."""
    pts = []
    step = 360.0 / n
    hw_out = step * tooth_frac * 0.38
    hw_in = step * tooth_frac * 0.56
    for k in range(n):
        base = rot + k * step
        for ang, r in [
            (base - hw_in, ri),
            (base - hw_out, ro),
            (base + hw_out, ro),
            (base + hw_in, ri),
        ]:
            a = math.radians(ang)
            pts.append((cx + r * math.cos(a), cy + r * math.sin(a)))
    return "M" + " L".join(f"{_f(x)} {_f(y)}" for x, y in pts) + " Z"


def scallop_gear(cx, cy, ro, ri, n=8):
    """Smooth 8-lobe rounded gear/flower (for IMD)."""
    pts = []
    for k in range(2 * n):
        a = math.radians(-90 + k * 180 / n)
        r = ro if k % 2 == 0 else ri
        pts.append((cx + r * math.cos(a), cy + r * math.sin(a)))
    # Smooth quadratic curve through midpoints
    mids = [((pts[i][0] + pts[(i + 1) % len(pts)][0]) / 2,
             (pts[i][1] + pts[(i + 1) % len(pts)][1]) / 2) for i in range(len(pts))]
    d = f"M{_f(mids[-1][0])} {_f(mids[-1][1])}"
    for i, (px, py) in enumerate(pts):
        mx, my = mids[i]
        d += f" Q{_f(px)} {_f(py)} {_f(mx)} {_f(my)}"
    return d + " Z"


def nova_star(cx, cy, ro, ri, n=6, rot=-90):
    """Concave curved starburst (for Supernova Launcher)."""
    pts = []
    for k in range(2 * n):
        r = ro if k % 2 == 0 else ri
        a = math.radians(rot + k * 180 / n)
        pts.append((cx + r * math.cos(a), cy + r * math.sin(a)))
    d = f"M{_f(pts[0][0])} {_f(pts[0][1])}"
    for i in range(len(pts)):
        p1 = pts[i]
        p2 = pts[(i + 1) % len(pts)]
        # Curve gently inward toward center
        mx = (p1[0] + p2[0]) * 0.5
        my = (p1[1] + p2[1]) * 0.5
        qx = mx + (cx - mx) * 0.22
        qy = my + (cy - my) * 0.22
        d += f" Q{_f(qx)} {_f(qy)} {_f(p2[0])} {_f(p2[1])}"
    return d + " Z"


def spiral_path(cx, cy, r_start, r_end, turns=1.85, steps=48, start_deg=110):
    pts = []
    for i in range(steps + 1):
        t = i / steps
        ang = math.radians(start_deg + t * turns * 360)
        r = r_start + (r_end - r_start) * t
        pts.append((cx + r * math.cos(ang), cy + r * math.sin(ang)))
    return "M" + " L".join(f"{_f(x)} {_f(y)}" for x, y in pts)


I = {
    # ================== BATCH 1: LSPosed / Xposed / Root / KernelSU / Proxy ==================

    # 1. SukiSU Ultra (com.sukisu.nova): centered cute SukiSU catgirl chibi head (cat ears, bangs, cheerful eyes & smile)
    "sukisu_ultra": [
        # Perky cat ears + fluffy anime hair silhouette framing both cheeks
        P("M48 72 L38 26 L78 48 C90 44 102 44 114 48 L154 26 L144 72 "
          "C162 92 164 124 150 154"),
        P("M48 72 C30 92 28 124 42 154"),
        # Clean rounded chibi jawline
        P("M52 96 C52 138 70 160 96 160 C122 160 140 138 140 96", 11),
        # Parted wispy anime bangs
        P("M54 86 L74 64 L90 86 L104 62 L120 86 L138 78", 10),
        # Large cheerful anime eyes + happy smile
        D(74, 114, 8), D(118, 114, 8),
        P("M86 136 Q96 146 106 136", 10),
    ],

    # 2. KnoxPatch (io.mesalabs.knoxpatch): padlock with snapped/cracked top-right shackle + 3 burst sparks
    "knoxpatch": [
        R(44, 86, 104, 78, 18),
        P("M66 86 V62 A30 30 0 0 1 114 38"),
        P("M126 86 V74"),
        P("M122 28 L128 20 M138 40 L148 36 M136 58 L146 62", 10),
        C(96, 118, 11, 10),
        P("M96 129 V144", 10),
    ],

    # 3. IMD - It's My Device (com.soul_99.suIMD): 8-lobe scalloped gear with horizontal key inside
    "su_imd": [
        P(scallop_gear(96, 96, 70, 56, 8)),
        C(120, 96, 14, 10),
        P("M106 96 H62 M70 96 V112 M86 96 V108", 10),
    ],

    # 4. GPS Setter (com.android1500.gpssetter): mechanical gear below with crisp teardrop map pin above
    "gps_setter_xp": [
        # Gear centered lower with clean open ring
        P(gear(96, 122, 48, 35, 8, 0.42, 22.5), 10),
        C(96, 122, 16, 10),
        # Tall prominent map pin rising clearly above the gear
        P("M96 98 C96 98 62 72 62 50 A34 34 0 1 1 130 50 C130 72 96 98 96 98 Z"),
        C(96, 50, 11, 10),
    ],

    # 5. 微博猪手 (com.skyhand.sinahelper): crisp Weibo eye upper-left + unmistakable curved bill/beak trotter right
    "sina_helper": [
        # Sweeping Weibo outer brow/wing framing the upper-left eye
        P("M36 120 C18 92 28 46 68 32 C92 24 110 34 112 48"),
        # Clear tilted Weibo eye + bold pupil
        GR(-18, 66, 76, E(66, 76, 26, 20, 11)),
        D(68, 76, 8),
        # Sharp, sweeping curved bill/trotter silhouette on the right-bottom
        P("M110 56 C138 56 164 78 166 112 C168 140 148 164 118 164 C96 164 78 152 72 134 "
          "L96 116 C106 106 110 88 106 72 Z"),
        # Clean split/ridge curve along the bill
        P("M100 120 C118 122 138 132 152 146", 10),
    ],

    # 6. RvKernel Manager (com.rve.rvkernelmanager): sleek F1 racecar profile with clean RV chassis
    "rvkernel_manager": [
        # Long F1 nose pointing left & bottom floor bar
        P("M20 120 L54 102 M20 120 H36 M70 120 H124 M158 120 H170", 10),
        # Front and rear F1 wheels
        C(52, 122, 16, 10), C(142, 122, 16, 10),
        # Clean, uncrowded italic R and V forming the mid-chassis
        K(-12,
          P("M74 106 V70 H92 A10 10 0 0 1 92 90 H74 M88 90 L98 106", 10),
          P("M108 70 L118 106 L132 70", 10)),
        # Rear spoiler wing on right
        P("M148 102 L168 72 H148", 10),
    ],

    # 7. 隐秘空间 PrivacySpace (cn.geektang.privacyspace): bold geometric |Y| monogram
    "privacy_space": [
        P("M44 36 V156", 14),
        P("M70 36 L96 90 L122 36 M96 90 V156", 14),
        P("M148 36 V156", 14),
    ],

    # 8. 油管助手 (com.wovow.youtubehelper): angry cartoon tomato with leafy calyx crown and jagged grin
    "youtube_helper_xp": [
        E(96, 108, 66, 56),
        # Leafy tomato stem & calyx
        P("M96 52 L92 26 M96 52 L66 40 M96 52 L126 40 M96 52 L78 62 M96 52 L114 62", 10),
        # Furrowed V-eyebrows + eyes
        P("M62 82 L88 94 M130 82 L104 94", 10),
        D(76, 102, 7), D(116, 102, 7),
        # Wide angry jagged-toothed grin
        P("M60 128 Q96 150 132 128 Q96 118 60 128 Z", 10),
        P("M76 126 V136 M96 124 V138 M116 126 V136", 8),
    ],

    # 9. NGA净化 (com.chrxw.purenga): clean 4-toe paw print
    "purenga": [
        P("M96 88 C120 88 148 118 148 142 C148 160 132 164 114 158 C102 154 90 154 78 158 "
          "C60 164 44 160 44 142 C44 118 72 88 96 88 Z"),
        GR(-24, 40, 88, E(40, 88, 12, 18, 10)),
        GR(-8, 76, 52, E(76, 52, 13, 20, 10)),
        GR(8, 116, 52, E(116, 52, 13, 20, 10)),
        GR(24, 152, 88, E(152, 88, 12, 18, 10)),
    ],

    # 10. XQ_Crystal (pansong291.xposed.quickenergy): framed XQ above flowing Crystal emblem
    "xq_crystal": [
        R(28, 28, 136, 136, 16),
        # Bold X and Q on upper half
        P("M52 50 L84 94 M84 50 L52 94", 10),
        C(122, 72, 20, 10),
        P("M130 82 L144 96", 10),
        # Flowing script-style Crystal flourish + gem diamond below
        P("M48 134 C54 116 70 116 74 130 C78 142 94 142 100 126 C106 116 120 118 124 132 C128 140 140 138 146 124", 10),
    ],

    # 11. 模了个块 (lzlnb.cnm.hook): cute chibi bob-haired anime girl face
    "molegekuai": [
        P("M46 154 C32 130 30 92 42 64 C54 36 74 28 96 28 C118 28 138 36 150 64 C162 92 160 130 146 154"),
        P("M52 90 L72 72 L86 92 L100 70 L116 92 L138 82", 10),
        P("M52 96 C52 134 72 158 96 158 C120 158 140 134 140 96", 10),
        C(76, 114, 10, 10), C(116, 114, 10, 10),
        P("M88 138 Q96 144 104 138", 9),
    ],

    # 12. HookForVip (com.wye4.hookforvip): winking anime girl with prominent upper-left ribbon bow
    "hookforvip": [
        # Clear bow ribbon floating at upper-left
        P("M24 44 L54 58 L30 74 Z M72 24 L54 58 L78 46 Z", 9),
        # Wide flowing anime hair silhouette
        P("M82 38 C98 30 120 32 138 46 C158 62 166 96 160 138 C156 152 148 160 140 164"),
        P("M42 82 C34 108 36 140 48 162"),
        # Soft parted bangs + clean chin
        P("M56 86 C76 70 98 72 112 88 C126 74 140 78 148 92", 10),
        P("M56 100 C58 136 78 158 102 158 C124 158 142 136 144 100", 10),
        # Left open sparkling eye + right happy wink arc + tiny smile
        C(80, 116, 9, 10),
        P("M114 116 Q124 104 134 116", 10),
        P("M94 138 Q102 144 110 138", 9),
    ],

    # 13. Hyper Helper (dev.lackluster.mihelper): bold stylized HYPER wordmark
    "hyper_helper": [
        # Tall condensed HYPER with crisp spacing & slight flare on H/R
        P("M22 64 V128 M44 64 V128 M22 96 H44", 9),
        P("M56 64 L68 96 L80 64 M68 96 V128", 9),
        P("M92 128 V64 H106 A12 12 0 0 1 106 96 H92", 9),
        P("M138 64 H122 V128 H138 M122 96 H134", 9),
        P("M150 128 V64 H164 A11 11 0 0 1 164 94 H150 M160 94 L170 128", 9),
    ],

    # 14. CustoMIUIzer (name.mikanoshi.customiuizer): trio of interlocking mechanical gears
    "customiuizer": [
        P(gear(96, 62, 34, 24, 8, 0.44, 0), 9), C(96, 62, 10, 9),
        P(gear(60, 130, 30, 21, 7, 0.44, 15), 9), C(60, 130, 9, 9),
        P(gear(134, 130, 30, 21, 7, 0.44, 30), 9), C(134, 130, 9, 9),
    ],

    # 15. XRadiant (com.leo.xposed.xradiant): futuristic double-chevron X emblem with flat top/bottom bars
    "xradiant": [
        P("M42 38 H148 L96 90"),
        P("M42 64 L78 98 L42 132"),
        P("M150 68 L114 102 L150 154 H116 L88 122 L54 154 H42"),
    ],

    # 16. Karing (com.nebula.karing): horizontal interlocked chain-link with crisp center breaks
    "karing": [
        P("M86 64 H54 A32 32 0 0 0 54 128 H86", 14),
        P("M106 64 H138 A32 32 0 0 1 138 128 H106", 14),
        P("M64 96 H128", 14),
    ],

    # 17. Exclave (com.github.dyhkwong.sagernet): bold spiral inside broken C-arc opening bottom-right + dash & dot
    "exclave": [
        P("M156 112 A62 62 0 1 0 108 158", 13),
        P(spiral_path(94, 96, 8, 40, turns=1.8, steps=44, start_deg=85), 12),
        P("M126 150 H144", 13),
        D(160, 134, 7),
    ],

    # 18. strongSwan (org.strongswan.android): bold padlock containing large iconic curved swan
    "strongswan": [
        P("M62 78 V50 A34 34 0 0 1 130 50 V78"),
        R(34, 78, 124, 88, 16),
        # Large bold strongSwan S-neck swan silhouette inside lock body
        P("M56 144 H114 C128 144 136 132 132 118 C128 106 116 98 126 94 C132 92 138 96 140 102", 11),
        P("M56 144 C60 116 84 106 104 116 C114 122 114 134 102 142", 11),
    ],

    # 19. Open SSTP Client (kittoku.osc): wide bag-style padlock with 2x2 grid of 4 dots lower-right
    "open_sstp": [
        P("M68 72 V54 A28 24 0 0 1 124 54 V72"),
        R(34, 72, 124, 92, 18),
        D(108, 116, 8), D(134, 116, 8),
        D(108, 142, 8), D(134, 142, 8),
    ],

    # 20. bilimiao (com.a10miaomiao.bilimiao): soft rounded chibi mascot head with ahoge, side hair locks, forehead dot & friendly eyes
    "bilimiao": [
        # Soft round hair dome + playful top ahoge curl + flowing side hair locks
        P("M96 42 C94 24 112 20 120 32", 10),
        P("M46 84 C46 52 68 40 96 40 C124 40 146 52 146 84 C154 102 160 118 164 134"),
        P("M46 84 C38 102 32 118 28 134"),
        # Clean rounded chibi cheeks & chin
        P("M52 100 C52 138 70 158 96 158 C122 158 140 138 140 100", 11),
        # Clean parted bangs + signature small forehead circle
        P("M54 88 L76 70 L96 86 L116 70 L138 88", 10),
        C(96, 58, 7, 8),
        # Larger friendly oval eyes + cheerful open smile
        E(74, 110, 9, 12, 10), E(118, 110, 9, 12, 10),
        P("M82 134 Q96 146 110 134", 10),
    ],

    # ================== BATCH 2: FOSS Apps, Tools & Media ==================

    # 21. SKIP (com.android.skip): bold italic SKIP inside a roomy horizontal pill capsule
    "skip_cn": [
        R(18, 50, 156, 92, 46),
        K(-12,
          P("M64 80 C62 74 44 74 42 84 C40 94 64 94 64 106 C64 116 44 116 40 110", 10),
          P("M78 76 V116 M98 76 L78 96 L100 116", 10),
          P("M112 76 V116", 10),
          P("M126 116 V76 H142 A10 10 0 0 1 142 96 H126", 10)),
    ],

    # 22. NovelDokusha (my.noveldokusha): square interlocking Celtic geometric knot lattice
    "noveldokusha": [
        # Four interlocking corner loops arranged squarely with open center weave
        *[G(rot,
            P("M40 76 V48 A14 14 0 0 1 54 34 H82 C96 34 104 48 96 64 C88 80 64 80 54 96", 10))
          for rot in (0, 90, 180, 270)],
    ],

    # 23. Dashchan (com.mishiranu.dashchan): bold lightning bolt inside a circle
    "dashchan": [
        C(96, 96, 70),
        P("M108 42 L66 100 H98 L82 150 L126 90 H96 Z"),
    ],

    # 24. OneBox (com.shifenmiao.app): isometric 3D translucent cube with inner cube edges
    "onebox_ai": [
        P("M96 26 L158 61 V131 L96 166 L34 131 V61 Z"),
        P("M34 61 L96 96 L158 61 M96 96 V166"),
        P("M96 62 L126 79 V113 L96 130 L66 113 V79 Z", 9),
    ],

    # 25. RSSAid (com.gmail.cn.leetao94.rssaid): pair of cherries on curved stems with top leaf
    "rssaid": [
        C(62, 134, 28),
        C(130, 128, 24),
        P("M62 106 C66 72 86 48 110 34"),
        P("M130 104 C130 76 122 54 110 34"),
        P("M110 34 C86 28 62 34 50 52 C72 58 96 52 110 34 Z", 10),
    ],

    # 26. Helio (fm.helio): radial fan of segmented piano-roll track bars radiating from bottom-left (no Wi-Fi dot!)
    "helio_seq": [
        # Three distinct radial ray-bands of staggered piano-roll blocks fanning from bottom-left
        P("M30 56 L62 88 M78 104 L106 132 M122 148 L140 166", 11),
        P("M52 34 L82 64 M98 80 L132 114 M148 130 L166 148", 11),
        P("M92 28 L114 58 M126 76 L152 110", 11),
        P("M132 32 L148 62 M156 80 L168 106", 11),
        # Cross-track curve hint connecting the sequencer wheel
        P("M38 110 A72 72 0 0 1 92 162", 10),
    ],

    # 27. Badge Magic (org.fossasia.badgemagic): rounded LED screen filled with slanted LED dashes
    "badge_magic": [
        R(26, 36, 140, 120, 22),
        *[P(f"M{x} {y + 10} L{x + 10} {y}", 9)
          for y in (58, 86, 114)
          for x in (48, 76, 104, 132)],
    ],

    # 28. Velune (com.nikhil.yt): tall bold V with a signature dot at the bottom vertex
    "velune": [
        P("M44 34 L86 138", 14),
        P("M148 34 L106 138", 14),
        D(96, 154, 10),
    ],

    # 29. Drawpile (net.drawpile): globe sliced diagonally by two distinct parallel opposing styluses
    "drawpile": [
        # Outer globe arcs above and below the diagonal styluses
        P("M36 128 A68 68 0 0 1 136 42"),
        P("M156 64 A68 68 0 0 1 56 150"),
        # Two cleanly separated opposing diagonal styluses protruding slightly past rim
        GR(-30, 96, 96,
           P("M24 80 H148 L168 86 L148 92 H24", 9),
           P("M168 112 H44 L24 106 L44 100 H168", 9)),
    ],

    # 30. PhotonCamera (com.particlesdevs.photoncamera.app): minimalist camera lens rings + top-right flash dot (no outer box!)
    "photon_camera": [
        C(96, 98, 58, 14),
        C(96, 98, 28, 12),
        D(154, 40, 10),
    ],

    # 31. ArrMatey (com.dnfapps.arrmatey): geometric line-art pirate parrot head facing left
    "arrmatey": [
        # Back of head, top crest curving to hooked left beak, and neck
        P("M138 164 V64 C138 36 118 28 96 28 C62 28 42 52 42 92 H80 C62 92 52 104 54 120 H82 V146 L112 164"),
        P("M82 28 V146"),
        C(110, 68, 18, 10),
        D(110, 68, 6),
    ],

    # 32. Supernova Launcher (com.supernova.launcher): 6-point concave starburst with small house inside
    "supernova_launcher": [
        P(nova_star(96, 96, 74, 42, 6, -90)),
        P("M78 100 L96 82 L114 100 V118 H78 Z", 10),
    ],

    # 33. Ciyue 词阅 (org.eu.mumulhl.ciyue): open dictionary book with 3 text lines on right page
    "ciyue": [
        P("M96 50 C76 38 48 38 28 46 V148 C48 140 76 140 96 152 C116 140 144 140 164 148 V46 C144 38 116 38 96 50 Z"),
        P("M96 50 V152"),
        P("M114 74 H146 M114 98 H146 M114 122 H146", 10),
    ],

    # 34. Transmissionic (com.sleroy.transmissionic): Transmission T-handle press with downward arrow
    "transmissionic": [
        P("M52 34 H140"),
        P("M96 34 V120"),
        P("M74 100 L96 124 L118 100"),
        P("M48 76 H74 M118 76 H144 M48 76 L32 154 H160 L144 76"),
        P("M44 134 H148", 10),
    ],

    # 35. Picocrypt-NG (io.github.picocrypt_ng.picocrypt_ng): thick 45-degree diagonal key outline
    "picocrypt_ng": [
        G(-45,
          R(102, 60, 58, 72, 22),
          R(122, 82, 18, 28, 6, 10),
          P("M102 84 H28 V112 H48 V100 H64 V112 H82 V98 H102")),
    ],

    # 36. Ventoid (com.ventoid.app): Android dome head with V forehead mark atop USB plug
    "ventoid": [
        P("M38 96 A58 52 0 0 1 154 96 Z"),
        P("M64 52 L50 28 M128 52 L142 28", 10),
        P("M76 58 L96 86 L116 58", 10),
        D(64, 78, 6), D(128, 78, 6),
        R(54, 108, 84, 58, 8),
        R(72, 126, 14, 18, 2, 9),
        R(106, 126, 14, 18, 2, 9),
    ],

    # 37. Forkgram (org.forkgram.classic): sleek 4-tine fork angled at 45 degrees
    "forkgram": [
        G(45,
          P("M74 26 V68 M88 26 V68 M104 26 V68 M118 26 V68", 9),
          P("M74 68 C74 86 96 88 96 88 C96 88 118 86 118 68", 10),
          P("M96 88 V166", 14)),
    ],

    # 38. Monica (takagi.ru.monica.fdroid): cute smiling padlock with small key bottom-right + 3 sparkles top-left
    "monica_pass": [
        P("M64 78 V56 A26 26 0 0 1 116 56 V78"),
        R(44, 78, 92, 74, 18),
        D(76, 110, 6), D(104, 110, 6),
        P("M82 126 Q90 134 98 126", 9),
        # Small key bottom-right
        C(150, 144, 14, 10),
        P("M136 144 H110 M118 144 V156", 10),
        # 3 sparkle ticks top-left
        P("M30 46 L42 54 M44 28 L50 40 M24 72 L36 74", 9),
    ],

    # 39. Cat Printer (io.github.naitlee.catprinter): kawaii cat face above printer slot & paper receipt
    "cat_printer": [
        P("M42 56 Q60 38 78 56 M114 56 Q132 38 150 56"),
        C(60, 82, 14), C(132, 82, 14),
        D(56, 78, 4), D(128, 78, 4),
        P("M80 106 Q88 116 96 106 Q104 116 112 106", 10),
        P("M30 132 H162"),
        P("M56 132 V166 H136 V132", 10),
    ],

    # ================== BATCH 3: More Xposed/Proxy/FOSS (from refs_sheet_3) ==================

    # 40. ChromeXt (org.matrix.chromext): Chrome aperture wheel — outer ring, center circle, 3 tangential blades
    "chromext": [
        C(96, 96, 68),
        C(96, 96, 26),
        P("M96 70 H160"),
        G(120, P("M96 70 H160")),
        G(240, P("M96 70 H160")),
    ],

    # 41. JsHook (me.jsonet.jshook): crossed pencil (pointing bottom-left) and ruler with ticks
    "jshook": [
        # Pencil pointing bottom-left (rotated 45 deg)
        G(45,
          P("M80 34 A10 10 0 0 1 90 24 H102 A10 10 0 0 1 112 34 V134 L96 164 L80 134 Z", 11),
          P("M80 54 H112 M80 132 H112", 10)),
        # Ruler crossing perpendicular (rotated -45 deg), broken cleanly around pencil center
        G(-45,
          P("M80 68 V34 A8 8 0 0 1 88 26 H104 A8 8 0 0 1 112 34 V68", 11),
          P("M80 124 V158 A8 8 0 0 0 88 166 H104 A8 8 0 0 0 112 158 V124", 11),
          P("M80 46 H94 M80 144 H94", 9)),
    ],

    # 42. Disable-FLAG_SECURE (com.varuns2002.disable_flag_secure): phone outline with slashed padlock inside
    "disable_flag_secure": [
        R(48, 24, 96, 144, 16),
        P("M78 42 H114 M82 150 H110", 10),
        # Padlock inside screen with diagonal slash across it
        R(72, 92, 48, 38, 8, 10),
        P("M82 92 V78 A14 14 0 0 1 110 78 V92", 10),
        P("M64 68 L128 134", 10),
    ],

    # 43. MaxFreeForm (com.yifeplayte.maxfreeform): three overlapping floating phone windows
    "max_freeform": [
        # Back-left phone
        P("M60 124 H40 A10 10 0 0 1 30 114 V44 A10 10 0 0 1 40 34 H80 A10 10 0 0 1 90 44 V60", 10),
        # Back-right phone
        P("M118 62 V50 A10 10 0 0 1 128 40 H152 A10 10 0 0 1 162 50 V126 A10 10 0 0 1 152 136 H132", 10),
        # Front-center hero phone
        R(60, 62, 68, 98, 12, 11),
        P("M82 142 H106", 9),
    ],

    # 44. WooBox For MIUI (com.lt2333.simplicitytools): circular ring of tapering/growing dots
    "woobox_miui": [
        *[D(round(96 + 64 * math.cos(math.radians(-10 + k * 28)), 1),
            round(96 - 64 * math.sin(math.radians(-10 + k * 28)), 1),
            round(r, 1))
          for k, r in enumerate([13.5, 12.2, 11.0, 9.8, 8.6, 7.5, 6.4, 5.4, 4.5, 3.6, 2.8])],
    ],

    # 45. Clash Mi (com.nebula.clashmi): minimalist cat head silhouette with flat eyes and 3 whiskers each side
    "clash_mi": [
        P("M34 156 L46 42 L78 70 H114 L146 42 L158 156 Q96 164 34 156 Z"),
        P("M64 96 H78 M114 96 H128", 11),
        P("M90 110 H102", 10),
        P("M52 110 H72 M50 124 H72 M52 138 H72", 9),
        P("M120 110 H140 M120 124 H142 M120 138 H140", 9),
    ],

    # 46. Husi (fr.husi): sharp upward diamond-leaf floating above a bowl cradling wavy ribbons
    "husi_proxy": [
        # Sharp upward kite/leaf diamond
        P("M96 24 L126 90 L96 108 L66 90 Z"),
        # Shallow curved bowl arc below
        P("M26 108 A70 64 0 0 0 166 108"),
        # Intertwined wavy curves inside bowl
        P("M56 124 C76 112 96 132 126 118", 10),
        P("M64 146 C84 134 108 150 136 136", 10),
    ],

    # 47. LxBox (com.leadaxe.lxbox): geometric X routing arrows with dashed left bar and circular nodes
    "lxbox": [
        C(42, 42, 12, 10),
        C(42, 150, 12, 10),
        C(96, 96, 12, 10),
        # Dashed vertical left edge
        P("M42 64 V80 M42 96 V112 M42 128 V136", 10),
        # Bottom-left -> center -> top-right arrow
        P("M51 141 L87 105 M105 87 L154 38", 12),
        P("M132 38 H154 V60", 12),
        # Top-left -> center -> bottom-right arrow
        P("M51 51 L87 87 M105 105 L154 154", 12),
        P("M132 154 H154 V132", 12),
        # Bottom horizontal bar
        P("M54 150 H96", 12),
    ],

    # 48. SocksTun (hev.sockstun): 3 clear circular concentric tunnel rings + wider crisp shield in front (zero overlap!)
    "sockstun": [
        # Inner ring, middle ring cleanly broken behind shield, outer ring cleanly broken at bottom
        C(96, 86, 16, 10),
        P("M62 108 A40 40 0 1 1 130 108", 10),
        P("M44 124 A64 64 0 1 1 148 124", 11),
        # Wider shield with crisp shoulders centered in front at bottom
        P("M60 112 H132 V136 C132 154 114 164 96 170 C78 164 60 154 60 136 Z", 11),
        P("M78 134 Q96 122 114 134", 9),
        D(96, 148, 5),
    ],

    # 49. Muzza (com.maloy.muzza): classic bold beamed eighth-note pair
    "muzza": [
        P("M78 136 V50 L146 36 V122"),
        P("M78 72 L146 58", 10),
        E(60, 138, 20, 15),
        E(128, 124, 20, 15),
    ],

    # 50. FluxTube (com.fazilvk.fluxtube): dual overlapping rounded play triangles
    "fluxtube": [
        # Back play triangle (offset top-left)
        P("M64 132 H48 A12 12 0 0 1 36 120 V48 A12 12 0 0 1 54 38 L120 76"),
        # Front bold play triangle (offset bottom-right)
        P("M68 62 A12 12 0 0 1 86 52 L152 90 A12 12 0 0 1 152 110 L86 148 A12 12 0 0 1 68 138 Z"),
    ],

    # 51. Levyra (com.luc4n3x.levyra): flowing ribbon music note with twin swirling loops on right
    "levyra": [
        # Note head bottom-left + sweeping curved stem
        C(66, 142, 18),
        P("M84 142 C84 102 82 68 106 48 C122 36 140 34 150 28 C148 54 132 76 106 86"),
        # Flowing lower ribbon wing curving out right and back under
        P("M106 86 C132 86 154 96 154 114 C154 134 128 148 102 156", 11),
        P("M112 110 C128 110 136 118 128 128", 9),
    ],

    # 52. Maid (com.danemadsen.maid): sleek geometric M whose right leg is an i with a floating top dot
    "maid_ai": [
        P("M34 150 L62 48 A4 4 0 0 1 70 48 L96 138 A4 4 0 0 0 104 138 L128 76", 14),
        P("M142 74 V150", 14),
        D(142, 46, 10),
    ],

    # 53. Moodiary (cn.yooss.moodiary): 2x2 grid M [smiley] / [frown] D
    "moodiary": [
        # Top-left: M
        P("M34 86 V36 L58 68 L82 36 V86", 10),
        # Top-right: happy face circle (O)
        C(134, 60, 26, 10),
        D(125, 54, 4), D(143, 54, 4),
        P("M124 66 Q134 74 144 66", 8),
        # Bottom-left: sad face circle (O)
        C(58, 132, 26, 10),
        D(49, 126, 4), D(67, 126, 4),
        P("M48 142 Q58 134 68 142", 8),
        # Bottom-right: D
        P("M112 106 V158 H134 A26 26 0 0 0 134 106 Z", 10),
    ],

    # 54. AndroidMic (io.github.teamclouday.AndroidMic): studio microphone with left grille notches in U-yoke
    "android_mic": [
        R(68, 28, 56, 86, 28),
        P("M68 54 H86 M68 72 H86 M68 90 H86", 9),
        P("M48 86 A48 48 0 0 0 144 86"),
        P("M96 134 V162 M68 162 H124"),
    ],

    # 55. Xime IME (com.kingzcheung.xime): large 3 tilted diamond tiles + right play-triangle tile
    "xime_ime": [
        G(45,
          R(42, 42, 46, 46, 10, 11),
          R(42, 104, 46, 46, 10, 11),
          R(104, 104, 46, 46, 10, 11)),
        P("M128 66 L168 96 L128 126 Z", 11),
    ],

    # 56. Plant-it (com.github.mdeluise.plantit): bold rounded P with a veined leaf on the left stem
    "plant_it": [
        P("M62 162 V34 H108 C138 34 154 52 154 78 C154 104 138 122 108 122 H62", 14),
        # Leaf nestled along the left stem
        P("M62 128 C34 114 32 82 54 64 C76 80 78 112 62 128 Z", 10),
        P("M56 80 L62 124", 8),
    ],

    # 57. Octo4a (com.octo4a): iconic 3D-printing Benchy tugboat silhouette on print bed line
    "octo4a": [
        # Print bed line
        P("M28 150 H164"),
        # Hull + curved bow pointing left
        P("M54 136 L34 104 H76 L86 98 H144 L132 136 Z", 11),
        # Cabin wheelhouse + pitched roof + chimney smokestack
        P("M76 98 V58 H122 V98", 10),
        P("M68 58 L76 48 H128 L122 58", 10),
        P("M86 48 V32 H100 V48", 10),
        # Cabin window cutout
        R(90, 68, 18, 16, 3, 8),
    ],

    # 58. PdfCraft (io.github.artcraftandroid.pdfcraft): regal front-facing lion head with tufted mane
    "pdfcraft": [
        # Tufted spiky/flowing lion mane silhouette (distinctly lion, not bear)
        P("M96 22 L116 32 L138 28 L148 48 L166 64 L160 88 L168 112 L152 134 L138 156 L116 160 L96 170 "
          "L76 160 L54 156 L40 134 L24 112 L32 88 L26 64 L44 48 L54 28 L76 32 Z", 10),
        # Inner lion brow, eyes, broad nose & strong muzzle
        P("M64 76 C64 56 80 50 96 50 C112 50 128 56 128 76 C128 106 114 134 96 138 C78 134 64 106 64 76 Z", 10),
        P("M70 78 L86 84 M122 78 L106 84", 9),
        D(78, 92, 5), D(114, 92, 5),
        P("M86 106 H106 L96 116 Z", 9),
        P("M96 116 V126 M82 128 Q96 134 110 128", 9),
    ],

    # 59. PinePods (com.gooseberrydevelopment.pinepods): geometric stylized pine tree with 5 chevron boughs
    "pinepods": [
        P("M96 28 V164"),
        P("M76 52 L96 34 L116 52", 11),
        P("M64 76 L96 52 L128 76", 11),
        P("M54 102 L96 74 L138 102", 11),
        P("M44 128 L96 98 L148 128", 11),
        P("M36 152 L96 122 L156 152", 11),
    ],

    # 60. Listen1 (com.listen1.app): bold geometric block L + rectangular 1 bar tucked inside
    "listen1": [
        # Outer L-shaped block outline
        P("M52 34 H84 V126 H140 V158 H52 Z"),
        # Bold vertical 1 rectangle nestled in the upper-right of the L
        R(106, 34, 34, 72, 4),
    ],

    # 61. BV (dev.aaa1115910.bv): Bilibili TV-chip mascot — rounded TV with V-antennae, 2 side pins each side, 2 eyes
    "bv_bili": [
        R(46, 60, 100, 86, 20),
        P("M76 60 L58 34 M116 60 L134 34"),
        # 2 short chip pins on left and 2 on right
        P("M24 84 H46 M24 122 H46 M146 84 H168 M146 122 H168"),
        # Two vertical eyes inside TV screen
        P("M78 86 V120 M114 86 V120", 14),
    ],

    # 62. Flying Carpet (dev.spiegl.flyingcarpet): billowing tilted carpet with folded right corner and bold FC
    "flying_carpet": [
        # Wavy flying carpet tilted ~-28 deg with folded-in right corner
        P("M24 114 C44 82 96 76 124 38 L166 78 L150 94 L166 108 C134 134 94 130 70 156 Z"),
        P("M166 78 L166 108", 10),
        # Bold tilted FC letters inside the carpet
        GR(-32, 94, 98,
           P("M64 114 V78 H86 M64 96 H82", 11),
           P("M124 86 A16 16 0 1 0 124 108", 11)),
    ],
}


if __name__ == "__main__":
    import sys
    only = set(sys.argv[1:])
    wrote = 0
    for name, els in I.items():
        if only and name not in only:
            continue
        svg = ('<svg xmlns="http://www.w3.org/2000/svg" width="192" height="192" fill="none" viewBox="0 0 192 192">'
               + "".join(els) + "</svg>\n")
        (OUT / f"{name}.svg").write_text(svg, encoding="utf-8")
        wrote += 1
    print("wrote", wrote)
