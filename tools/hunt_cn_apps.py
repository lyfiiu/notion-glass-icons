"""Hunt, audit, and fetch original icon refs for popular CN App Store + top global apps.

Usage:
  python tools/hunt_cn_apps.py audit          # Verify zero collisions & resolve ComponentInfo entries
  python tools/hunt_cn_apps.py fetch-refs     # Fetch original App Store icons into build/queue_refs/<pkg>.png
  python tools/hunt_cn_apps.py emit-json      # Write verified custom/cn_mass.json
  python tools/hunt_cn_apps.py zh-reqs        # List uncovered Chinese-named apps in arcticons_requests.xml
  python tools/hunt_cn_apps.py cn-packs       # List uncovered CN apps from scratch lookup appfilters
  python tools/hunt_cn_apps.py search <q...>  # Search catalog + appfilters
"""
import io
import json
import os
import re
import sys
import time
import urllib.parse
import urllib.request
from pathlib import Path

from PIL import Image

ROOT = Path(__file__).resolve().parent.parent
BUILD = ROOT / "build"
CUSTOM = ROOT / "custom"
APPFILTERS = ROOT / "third_party" / "appfilters"
SCRATCH = Path(os.environ.get("NI_SCRATCH", ROOT / "work"))
REFS = BUILD / "queue_refs"
REFS.mkdir(parents=True, exist_ok=True)

GENERIC_DRAWABLES = {
    "bank", "bank_1", "bank_2", "chat", "ai", "tv", "music", "video", "book",
    "books", "game", "games", "shopping", "shopping_bag", "food", "bus", "train",
    "subway", "metro", "cloud", "cloud_1", "weather", "news", "comic", "manga",
    "browser", "mail", "email", "notes", "calendar", "clock", "camera", "gallery",
    "calculator", "phone", "contacts", "messages", "settings", "files", "folder",
    "generic_app", "generic_player", "money", "wallet", "finance", "stock",
    "stocks", "delivery", "package", "express", "travel", "flight", "hotel",
    "taxi", "car", "bike", "fitness", "health", "sport", "running", "ticket",
    "movie", "radio", "podcast", "audio", "dictionary", "translate", "education",
    "study", "keyboard", "download", "store", "shop", "market", "coffee", "tea",
    "letter_uppercase_circle_k", "letter_uppercase_square_a",
}

# 96 high-frequency uncovered (or generic-placeholder-only) mainstream apps in 4 batches of 24.
# Format: (batch, glyph_name, display_name, [packages], itunes_country, itunes_term, match_hint)
TARGET_APPS = [
    # ---- Batch 1: Chinese Banks, Finance & Government Services (24) ----
    (1, "bankcomm_cn", "交通银行", ["com.bankcomm.Bankcomm"], "cn", "交通银行", "交通银行"),
    (1, "psbc_cn", "邮储银行", ["com.yitong.mbank.psbc"], "cn", "邮储银行", "邮储银行"),
    (1, "citic_bank_cn", "中信银行", ["com.ecitic.bank.mobile"], "cn", "中信银行", "中信银行"),
    (1, "ceb_bank_cn", "中国光大银行", ["com.cebbank.mobile.cemb"], "cn", "光大银行", "光大银行"),
    (1, "cmbc_bank_cn", "民生银行", ["cn.com.cmbc.newmbank"], "cn", "民生银行", "民生银行"),
    (1, "pingan_bank_cn", "平安口袋银行", ["com.pingan.paces.ccms"], "cn", "平安口袋银行", "平安口袋银行"),
    (1, "cgb_bank_cn", "广发银行", ["com.cgbchina.xpt"], "cn", "广发银行", "广发银行"),
    (1, "hxb_bank_cn", "华夏银行", ["com.hxb.mobile.client"], "cn", "华夏银行", "华夏银行"),
    (1, "nbcb_bank_cn", "宁波银行", ["com.nbbank"], "cn", "宁波银行", "宁波银行"),
    (1, "ccb_life_cn", "建行生活", ["com.ccb.longjiLife"], "cn", "建行生活", "建行生活"),
    (1, "maidanba_cn", "买单吧", ["com.bankcomm.maidanba"], "cn", "买单吧", "买单吧"),
    (1, "spdbccc_cn", "浦大喜奔", ["com.spdbccc.app"], "cn", "浦大喜奔", "浦大喜奔"),
    (1, "cib_xyk_cn", "兴业生活", ["com.cib.xyk"], "cn", "兴业生活", "兴业生活"),
    (1, "faxian_jingcai", "发现精彩", ["com.cs_credit_bank"], "cn", "发现精彩", "发现精彩"),
    (1, "xueqiu_cn", "雪球", ["com.xueqiu.android"], "cn", "雪球", "雪球"),
    (1, "futu_niuniu", "富途牛牛", ["cn.futu.trader", "com.moomoo.trade"], "hk", "富途牛牛", "富途牛牛"),
    (1, "citics_cn", "中信证券", ["com.zxscnew"], "cn", "中信证券信e投", "中信证券"),
    (1, "pingan_stock_cn", "平安证券", ["com.hundsun.winner.pazq"], "cn", "平安证券", "平安证券"),
    (1, "ant_fortune_cn", "蚂蚁财富", ["com.antfortune.wealth"], "cn", "蚂蚁财富", "蚂蚁财富"),
    (1, "yimu_bill", "一木记账", ["com.wangc.bill"], "cn", "一木记账", "一木记账"),
    (1, "shark_jizhang", "鲨鱼记账", ["com.shark.jizhang"], "cn", "鲨鱼记账", "鲨鱼记账"),
    (1, "china_nhsa", "国家医保服务平台", ["cn.hsa.app"], "cn", "国家医保服务平台", "国家医保"),
    (1, "china_zwfw", "国家政务服务平台", ["com.service.android.gov.cn"], "cn", "国家政务服务平台", "国家政务"),
    (1, "suishenban_sh", "随申办", ["mobi.w3studio.apps.android.shsmy.phone"], "cn", "随申办", "随申办"),

    # ---- Batch 2: Chinese AI, Productivity, Cloud, Community & News (24) ----
    (2, "tencent_yuanbao", "腾讯元宝", ["com.tencent.hunyuan.app.chat"], "cn", "腾讯元宝", "元宝"),
    (2, "metaso_ai", "秘塔AI搜索", ["com.metaso"], "cn", "秘塔AI搜索", "秘塔"),
    (2, "jimeng_ai", "即梦AI", ["com.bytedance.dreamina", "com.lemon.dreamina"], "cn", "即梦AI", "即梦"),
    (2, "hailuo_ai", "海螺AI", ["ai.hailuo.video"], "cn", "海螺AI", "海螺"),
    (2, "maoxiang_ai", "猫箱", ["com.parallel.odyssey"], "cn", "猫箱", "猫箱"),
    (2, "tomato_todo_cn", "番茄ToDo", ["com.plan.kot32.tomatotime"], "cn", "番茄ToDo", "番茄ToDo"),
    (2, "mubu_cn", "幕布", ["com.mubu.app"], "cn", "幕布", "幕布"),
    (2, "netdisk_115", "115", ["com.ylmf.androidclient", "com.yyw.wangpan"], "cn", "115生活", "115"),
    (2, "wo_cloud_cn", "联通云盘", ["com.chinaunicom.bol.cloudapp"], "cn", "联通云盘", "联通云盘"),
    (2, "yike_photo", "一刻相册", ["com.baidu.youavideo"], "cn", "一刻相册", "一刻相册"),
    (2, "aliyun_cn", "阿里云", ["com.alibaba.aliyun"], "cn", "阿里云", "阿里云"),
    (2, "feiniu_fnos", "飞牛", ["com.trim.app"], "cn", "飞牛私有云", "飞牛"),
    (2, "juejin_cn", "稀土掘金", ["com.daimajia.gold"], "cn", "稀土掘金", "稀土掘金"),
    (2, "jike_cn", "即刻", ["com.ruguoapp.jike"], "cn", "即刻", "即刻"),
    (2, "zsxq_cn", "知识星球", ["com.unnoo.quan"], "cn", "知识星球", "知识星球"),
    (2, "maimai_cn", "脉脉", ["com.taou.maimai"], "cn", "脉脉", "脉脉"),
    (2, "youdao_trans_cn", "有道翻译官", ["com.youdao.translator"], "cn", "有道翻译官", "有道翻译官"),
    (2, "baidu_trans_cn", "百度翻译", ["com.baidu.baidutranslate"], "cn", "百度翻译", "百度翻译"),
    (2, "people_daily_cn", "人民日报", ["com.peopledailychina.activity"], "cn", "人民日报", "人民日报"),
    (2, "thepaper_cn", "澎湃新闻", ["com.wondertek.paper"], "cn", "澎湃新闻", "澎湃新闻"),
    (2, "tencent_news_cn", "腾讯新闻", ["com.tencent.news"], "cn", "腾讯新闻", "腾讯新闻"),
    (2, "netease_news_cn", "网易新闻", ["com.netease.newsreader.activity"], "cn", "网易新闻", "网易新闻"),
    (2, "xinhua_news_cn", "新华社", ["net.xinhuamm.mainclient"], "cn", "新华社", "新华社"),
    (2, "gaoding_design", "稿定设计", ["com.hlg.daydaytobusiness"], "cn", "稿定设计", "稿定"),

    # ---- Batch 3: Shopping, Logistics, Transit, Real Estate & Auto (24) ----
    (3, "xiaomi_youpin", "小米有品", ["com.xiaomi.youpin"], "cn", "小米有品", "小米有品"),
    (3, "netease_yanxuan", "网易严选", ["com.netease.yanxuan"], "cn", "网易严选", "网易严选"),
    (3, "duozhuayu", "多抓鱼", ["com.duozhuayu.dejavu"], "cn", "多抓鱼", "多抓鱼"),
    (3, "kongfz_book", "孔夫子旧书网", ["com.kongfz.app"], "cn", "孔夫子旧书网", "孔夫子"),
    (3, "weidian_cn", "微店", ["com.koudai.weidian.buyer"], "cn", "微店", "微店"),
    (3, "watsons_cn", "屈臣氏", ["com.watsons.mobile"], "cn", "屈臣氏", "屈臣氏"),
    (3, "imaotai_cn", "i茅台", ["com.moutai.mall"], "cn", "i茅台", "i茅台"),
    (3, "sevenfresh_cn", "七鲜", ["com.xstore.sevenfresh"], "cn", "京东七鲜", "七鲜"),
    (3, "yonghui_cn", "永辉生活", ["cn.yonghui.hyd"], "cn", "永辉生活", "永辉"),
    (3, "jd_express_cn", "京东快递", ["com.jd.jdlogistic"], "cn", "京东快递", "京东快递"),
    (3, "hivebox_fc", "丰巢", ["com.fcbox.hiveconsumer"], "cn", "丰巢", "丰巢"),
    (3, "chelaile_cn", "车来了", ["com.ygkj.chelaile.standard"], "cn", "车来了", "车来了"),
    (3, "zhangshang_bus", "掌上公交", ["com.mygolbs.mybus"], "cn", "掌上公交", "掌上公交"),
    (3, "fenwandao_cn", "纷玩岛", ["cn.com.livelab"], "cn", "纷玩岛", "纷玩岛"),
    (3, "showstart_cn", "秀动", ["com.showstartfans.activity"], "cn", "秀动", "秀动"),
    (3, "lianjia_cn", "链家", ["com.homelink.android"], "cn", "链家", "链家"),
    (3, "ziroom_cn", "自如", ["com.ziroom.ziroomcustomer"], "cn", "自如", "自如"),
    (3, "autohome_cn", "汽车之家", ["com.cubic.autohome"], "cn", "汽车之家", "汽车之家"),
    (3, "yiche_cn", "易车", ["com.yiche.autoeasy"], "cn", "易车", "易车"),
    (3, "tuhu_car_cn", "途虎养车", ["cn.TuHu.android"], "cn", "途虎养车", "途虎养车"),
    (3, "jiakao_baodian", "驾考宝典", ["com.handsgo.jiakao.android"], "cn", "驾考宝典", "驾考宝典"),
    (3, "pingan_carowner", "平安好车主", ["com.pingan.carowner"], "cn", "平安好车主", "平安好车主"),
    (3, "nio_auto_cn", "蔚来", ["cn.com.weilaihui3"], "cn", "蔚来", "蔚来"),
    (3, "lixiang_auto_cn", "理想汽车", ["com.chehejia.oc.m01"], "cn", "理想汽车", "理想汽车"),

    # ---- Batch 4: Video, Music, Reading, Games, Fitness & Top Global Missing (24) ----
    (4, "mango_tv_cn", "芒果TV", ["com.hunantv.imgo.activity", "com.hunantv.imgo.samsung"], "cn", "芒果TV", "芒果TV"),
    (4, "yangshipin_cn", "央视频", ["com.cctv.yangshipin.app.androidp"], "cn", "央视频", "央视频"),
    (4, "qishui_music", "汽水音乐", ["com.luna.music"], "cn", "汽水音乐", "汽水音乐"),
    (4, "migu_music_cn", "咪咕音乐", ["cmccwm.mobilemusic"], "cn", "咪咕音乐", "咪咕音乐"),
    (4, "wesing_karaoke", "全民K歌", ["com.tencent.karaoke"], "cn", "全民K歌", "全民K歌"),
    (4, "changba_cn", "唱吧", ["com.changba"], "cn", "唱吧", "唱吧"),
    (4, "lanren_tingshu", "懒人听书", ["bubei.tingshu"], "cn", "懒人听书", "懒人听书"),
    (4, "qingting_fm_cn", "蜻蜓FM", ["fm.qingting.qtradio"], "cn", "蜻蜓FM", "蜻蜓FM"),
    (4, "missevan_fm", "猫耳FM", ["cn.missevan"], "cn", "猫耳FM", "猫耳FM"),
    (4, "jjwxc_reader", "晋江小说阅读", ["com.jjwxc.reader"], "cn", "晋江小说阅读", "晋江"),
    (4, "ciweimao_novel", "刺猬猫阅读", ["com.kuangxiangciweimao.novel"], "cn", "刺猬猫阅读", "刺猬猫"),
    (4, "skland_cn", "森空岛", ["com.hypergryph.skland"], "cn", "森空岛", "森空岛"),
    (4, "afdian_cn", "爱发电", ["net.afdian.afdian"], "cn", "爱发电", "爱发电"),
    (4, "mihuashi_cn", "米画师", ["com.qixin.mihuas"], "cn", "米画师", "米画师"),
    (4, "cf_helper_cn", "掌上穿越火线", ["com.tencent.qt.sns"], "cn", "掌上穿越火线", "掌上穿越火线"),
    (4, "val_helper_cn", "掌上无畏契约", ["com.tencent.apps.valorant"], "cn", "掌上无畏契约", "无畏契约"),
    (4, "beli_app", "Beli", ["com.beliapp.myapp"], "us", "Beli", "Beli"),
    (4, "anipop_cn", "开心消消乐", ["com.happyelements.AndroidAnimal"], "cn", "开心消消乐", "开心消消乐"),
    (4, "codoon_fit", "咕咚", ["com.codoon.gps"], "cn", "咕咚", "咕咚"),
    (4, "boohee_health", "薄荷健康", ["com.boohee.one"], "cn", "薄荷健康", "薄荷健康"),
    (4, "linear_app", "Linear", ["app.linear"], "us", "Linear", "Linear"),
    (4, "superhuman_mail", "Superhuman", ["com.superhuman.mail"], "us", "Superhuman Mail", "Superhuman"),
    (4, "kalshi_app", "Kalshi", ["com.kalshi.mobile"], "us", "Kalshi", "Kalshi"),
    (4, "resy_app", "Resy", ["com.resy.android.prod"], "us", "Resy", "Resy"),
]

# Verified CN/regional package aliases pointing to EXISTING matching catalog drawables
# Format: (pkg, existing_catalog_drawable, label)
CATALOG_ALIASES = [
    ("com.kwai.kling", "kling_ai", "可灵AI"),
    ("com.intsig.camscanner_cn", "camscanner_2", "扫描全能王CN"),
    ("com.yek.android.uniqlo", "uniqlo", "优衣库CN"),
    ("cn.hilton.android.hhonors", "hilton_honors", "希尔顿荣誉客会CN"),
    ("com.netease.cloudmusic.lite", "netease_music", "网易云音乐极速版"),
    ("com.tencent.mf.uam", "arena_breakout", "暗区突围"),
    ("com.tencent.tmgp.cod", "call_of_duty", "使命召唤手游"),
    ("com.qiyi.video.lite", "iqiyi_2", "爱奇艺极速版"),
    ("com.qiyi.video.pad", "iqiyi_2", "爱奇艺Pad"),
    ("com.tencent.videolite.android", "tencent_video", "腾讯视频极速版"),
    ("com.tencent.qqlivei18n.tw", "tencent_video", "WeTV"),
    ("com.ximalaya.ting.lite", "ting", "喜马拉雅极速版"),
    ("com.taobao.fleamarket", "xianyu", "闲鱼旧包"),
    ("com.kurogame.haru.vivo", "pgr", "战双帕弥什vivo"),
    ("com.kurogame.haru.bilibili", "pgr", "战双帕弥什B服"),
    ("com.tencent.tmgp.supercell.clashroyale", "clash_royale", "皇室战争国服"),
    ("com.gotokeep.keep.intl", "keep", "Keep国际版"),
    ("com.qidian.QDReader.cps", "qidian_reader", "起点读书渠道版"),
    ("com.hexin.plat.android.supremacy", "tonghuashun", "同花顺至尊版"),
    ("com.okinc.okex", "okx", "OKX"),
    ("com.baidu.netdisk.xiaomi.appunion", "baidu_netdisk", "百度网盘小米渠道"),
    ("com.baidu.netdisk.youth", "baidu_netdisk", "百度网盘青春版"),
    ("org.dayup.stocks.uk", "webull", "Webull UK"),
    ("org.dayup.stocks.br", "webull", "Webull BR"),
]


def load_json(p: Path, default):
    return json.loads(p.read_text(encoding="utf-8")) if p.exists() else default


def load_context():
    cat = load_json(BUILD / "catalog.json", {"icons": {}, "components": {}})
    dq = load_json(BUILD / "design_queue.json", [])
    ov = load_json(CUSTOM / "overrides.json", {})
    priv = set(load_json(CUSTOM / "overrides_private.json", {}).keys())
    ex = load_json(CUSTOM / "extra_components.json", {})
    queues = {}
    for qf in sorted(CUSTOM.glob("queue_*.json")):
        queues.update(load_json(qf, {}))
    for k, v in ex.items():
        queues[k] = v

    cat_pkgs = {}
    for comp, d in cat["components"].items():
        m = re.match(r"ComponentInfo\{([^/]+)/([^}]+)\}", comp)
        if m:
            cat_pkgs.setdefault(m.group(1), []).append((comp, d))

    q_pkgs = {}
    for comp, d in queues.items():
        m = re.match(r"ComponentInfo\{([^/]+)/([^}]+)\}", comp)
        if m:
            q_pkgs.setdefault(m.group(1), []).append((comp, d))

    dq_pkgs = {x["package"]: x["name"] for x in dq}
    custom_svgs = {p.stem for p in CUSTOM.glob("*.svg")}
    return {
        "cat": cat,
        "cat_pkgs": cat_pkgs,
        "dq_pkgs": dq_pkgs,
        "ov": ov,
        "priv": priv,
        "q_pkgs": q_pkgs,
        "custom_svgs": custom_svgs,
    }


def load_appfilters():
    """Return pkg -> list of (component, name, drawable, source)."""
    out = {}
    sources = [
        (APPFILTERS / "arcticons_requests.xml", "arcticons_requests.xml"),
        (APPFILTERS / "arcticons_combined.xml", "arcticons_combined.xml"),
        (APPFILTERS / "delta.xml", "delta.xml"),
        (SCRATCH / "oneseries_appfilter.xml", "oneseries"),
        (SCRATCH / "meta_appfilter.xml", "meta"),
    ]
    for p, fname in sources:
        if not p.exists():
            continue
        txt = p.read_text(encoding="utf-8", errors="replace")
        for m in re.finditer(r'<item\b[^>]*?component="(ComponentInfo\{([A-Za-z0-9_.]+)/([A-Za-z0-9_.$]+)\})"([^>]*?)/?>', txt, re.S):
            comp, pkg, act, rest = m.group(1), m.group(2), m.group(3), m.group(4)
            if "114514" in act or "." not in pkg:
                continue
            nm = re.search(r'name="([^"]+)"', rest)
            dr = re.search(r'drawable="([^"]+)"', rest)
            label = nm.group(1) if nm else ""
            out.setdefault(pkg, []).append((
                comp,
                label,
                dr.group(1) if dr else "",
                fname,
            ))
    return out


# Packages where catalog mixes real CN app with unrelated clone activities
EXPLICIT_COMPONENTS = {
    "com.luna.music": [
        "ComponentInfo{com.luna.music/com.luna.biz.main.main.MainActivity}",
    ],
}


def collect_components(pkg, ctx, af):
    """Collect deduplicated verified ComponentInfo strings for pkg from catalog + all appfilters."""
    if pkg in EXPLICIT_COMPONENTS:
        return list(EXPLICIT_COMPONENTS[pkg])
    seen = []
    seen_set = set()
    # First from catalog (important when overriding generic placeholders!)
    for comp, _ in ctx["cat_pkgs"].get(pkg, []):
        if comp not in seen_set:
            seen_set.add(comp)
            seen.append(comp)
    # Then from all appfilters
    for comp, _, _, _ in af.get(pkg, []):
        if comp not in seen_set:
            seen_set.add(comp)
            seen.append(comp)
    return seen


def cmd_audit():
    ctx = load_context()
    af = load_appfilters()
    errors = []
    seen_glyphs = set()
    print(f"Auditing {len(TARGET_APPS)} target apps + {len(CATALOG_ALIASES)} catalog aliases...")
    for batch, g, name, pkgs, country, term, hint in TARGET_APPS:
        if g in seen_glyphs:
            errors.append(f"DUPLICATE glyph in TARGET_APPS: {g}")
        seen_glyphs.add(g)
        if g in ctx["cat"]["icons"]:
            errors.append(f"CATALOG ICON COLLISION: {g}")
        # Note: custom_svgs may already include our own once generated, so only warn if not ours
        all_comps = []
        for pkg in pkgs:
            if pkg in ctx["priv"]:
                errors.append(f"PRIVATE PKG FORBIDDEN: {pkg}")
            if pkg in ctx["dq_pkgs"]:
                errors.append(f"DESIGN QUEUE DUPLICATE: {pkg} ({ctx['dq_pkgs'][pkg]})")
            if pkg in ctx["ov"]:
                errors.append(f"OVERRIDES DUPLICATE: {pkg} -> {ctx['ov'][pkg]}")
            if pkg in ctx["q_pkgs"]:
                errors.append(f"QUEUE DUPLICATE: {pkg} -> {ctx['q_pkgs'][pkg]}")
            if pkg in ctx["cat_pkgs"] and pkg not in EXPLICIT_COMPONENTS:
                drs = {d for _, d in ctx["cat_pkgs"][pkg]}
                if not (drs <= GENERIC_DRAWABLES):
                    errors.append(f"ALREADY COVERED NON-GENERIC IN CATALOG: {pkg} -> {drs}")
            comps = collect_components(pkg, ctx, af)
            all_comps.extend(comps)
        if not all_comps:
            errors.append(f"NO VERIFIED COMPONENT FOUND: {g} ({pkgs})")
        print(f"  B{batch} | {g:18s} | {name:12s} | comps={len(all_comps):2d} | {all_comps[0] if all_comps else 'NONE'}")

    print("\nAuditing catalog aliases:")
    for pkg, dr, label in CATALOG_ALIASES:
        if pkg in ctx["priv"] or pkg in ctx["dq_pkgs"] or pkg in ctx["ov"] or pkg in ctx["q_pkgs"]:
            errors.append(f"ALIAS CONFLICT: {pkg}")
        if dr not in ctx["cat"]["icons"]:
            errors.append(f"ALIAS DRAWABLE NOT IN CATALOG: {pkg} -> {dr}")
        comps = collect_components(pkg, ctx, af)
        if not comps:
            errors.append(f"ALIAS NO COMPONENT FOUND: {pkg}")
        print(f"  ALIAS | {dr:22s} | {label:14s} | comps={len(comps):2d} | {comps[0] if comps else 'NONE'}")

    if errors:
        print("\n!!! AUDIT ERRORS:")
        for e in errors:
            print("  ERROR:", e)
        sys.exit(1)
    else:
        print(f"\nAUDIT PASSED cleanly! {len(TARGET_APPS)} custom glyphs + {len(CATALOG_ALIASES)} aliases, ZERO collisions.")


def itunes_fetch(term, country, hint, out_path: Path):
    q = urllib.parse.urlencode({"term": term, "country": country, "entity": "software", "limit": 8})
    url = f"https://itunes.apple.com/search?{q}"
    req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"})
    with urllib.request.urlopen(req, timeout=12) as resp:
        data = json.loads(resp.read().decode("utf-8"))
    results = data.get("results", [])
    if not results:
        return None
    picked = None
    hl = hint.lower()
    for r in results:
        tn = (r.get("trackName") or "").lower()
        sn = (r.get("sellerName") or "").lower()
        if hl in tn or hl in sn:
            picked = r
            break
    if picked is None:
        picked = results[0]
    art = picked.get("artworkUrl512") or picked.get("artworkUrl100") or ""
    if not art:
        return None
    art = re.sub(r"/\d+x\d+bb\.", "/512x512bb.", art)
    req2 = urllib.request.Request(art, headers={"User-Agent": "Mozilla/5.0"})
    with urllib.request.urlopen(req2, timeout=12) as resp2:
        raw = resp2.read()
    im = Image.open(io.BytesIO(raw)).convert("RGBA").resize((256, 256), Image.LANCZOS)
    im.save(out_path, "PNG")
    return picked.get("trackName", ""), picked.get("sellerName", "")


def cmd_fetch_refs(only_batch=None, force=False):
    from concurrent.futures import ThreadPoolExecutor, as_completed
    todo = [x for x in TARGET_APPS if not only_batch or x[0] == only_batch]
    ok, fail = 0, []

    def work(item):
        batch, g, name, pkgs, country, term, hint = item
        pkg = pkgs[0]
        out = REFS / f"{pkg}.png"
        if out.exists() and not force:
            return ("skip", batch, g, pkg, "exists")
        for attempt in range(2):
            try:
                res = itunes_fetch(term, country, hint, out)
                if res:
                    return ("ok", batch, g, pkg, f"{res[0]} | {res[1]}")
                return ("miss", batch, g, pkg, f"term={term} ({country})")
            except Exception as e:
                if attempt == 0:
                    time.sleep(0.8)
                    continue
                return ("err", batch, g, pkg, str(e))

    with ThreadPoolExecutor(max_workers=8) as ex:
        futs = [ex.submit(work, item) for item in todo]
        for fut in as_completed(futs):
            st, batch, g, pkg, msg = fut.result()
            print(f"  [{st.upper():4s}] B{batch} {g:18s} ({pkg}) -> {msg}", flush=True)
            if st in ("ok", "skip"):
                ok += 1
            else:
                fail.append((g, pkg, msg))
    print(f"\nFetched: {ok}/{len(todo)}, Failed: {len(fail)}", flush=True)
    for f in fail:
        print("  FAIL:", f, flush=True)


def cmd_emit_json():
    ctx = load_context()
    af = load_appfilters()
    out = {}
    for _, g, _, pkgs, _, _, _ in TARGET_APPS:
        for pkg in pkgs:
            for comp in collect_components(pkg, ctx, af):
                out[comp] = g
    for pkg, dr, _ in CATALOG_ALIASES:
        for comp in collect_components(pkg, ctx, af):
            out[comp] = dr
    dest = CUSTOM / "cn_mass.json"
    dest.write_text(json.dumps(out, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    print(f"Wrote {dest} with {len(out)} ComponentInfo entries.")


def cmd_zh_reqs():
    ctx = load_context()
    af = load_appfilters()
    zh = []
    for pkg, entries in af.items():
        if pkg in ctx["priv"] or pkg in ctx["dq_pkgs"] or pkg in ctx["ov"] or pkg in ctx["q_pkgs"]:
            continue
        status = "MISSING"
        if pkg in ctx["cat_pkgs"]:
            drawables = {d for _, d in ctx["cat_pkgs"][pkg]}
            if drawables <= GENERIC_DRAWABLES:
                status = f"GENERIC({','.join(sorted(drawables))})"
            else:
                continue
        names = [n for _, n, _, s in entries if n and re.search(r"[\u4e00-\u9fff]", n)]
        if names:
            zh.append((status, names[0], pkg, entries[0][0]))
    print(f"Total uncovered/generic ZH apps in arcticons_requests.xml: {len(zh)}")
    for st, n, pkg, comp in sorted(zh, key=lambda x: (x[0], x[1])):
        print(f"  {st:20s} | {n:20s} | {pkg:38s} | {comp}")


def cmd_cn_packs():
    ctx = load_context()
    af = load_appfilters()
    rows = []
    for pkg, ents in sorted(af.items()):
        if pkg in ctx["priv"] or pkg in ctx["dq_pkgs"] or pkg in ctx["ov"] or pkg in ctx["q_pkgs"]:
            continue
        cn_ents = [e for e in ents if e[3] in ("oneseries", "meta")]
        if not cn_ents:
            continue
        st = "MISS"
        if pkg in ctx["cat_pkgs"]:
            drs = {d for _, d in ctx["cat_pkgs"][pkg]}
            if drs <= GENERIC_DRAWABLES:
                st = f"GEN({','.join(sorted(drs))})"
            else:
                continue
        lbl = next((e[1] for e in cn_ents if e[1]), "")
        dr = cn_ents[0][2]
        rows.append((st, lbl, dr, pkg, cn_ents[0][0]))
    print(f"Uncovered/generic in oneseries+meta: {len(rows)}")
    for st, lbl, dr, pkg, comp in rows:
        print(f"  {st:14s} | {lbl[:18]:18s} | {dr[:24]:24s} | {pkg}")


def cmd_search(terms):
    ctx = load_context()
    af = load_appfilters()
    for q in terms:
        ql = q.lower()
        print(f"\n=== SEARCH: {q} ===")
        ic_hits = [k for k in ctx["cat"]["icons"] if ql in k.lower()][:15]
        if ic_hits:
            print("  catalog icons:", ", ".join(ic_hits))
        cp_hits = [(p, v[0][1], len(v)) for p, v in ctx["cat_pkgs"].items() if ql in p.lower()][:15]
        for p, d, cnt in cp_hits:
            if p not in ctx["priv"]:
                print(f"  CAT pkg: {p} -> {d} ({cnt} acts)")
        af_hits = []
        for p, ents in af.items():
            if p in ctx["priv"]:
                continue
            if ql in p.lower() or any(ql in e[1].lower() for e in ents):
                af_hits.append((p, ents[0][1], ents[0][0], ents[0][3]))
        for p, nm, comp, src in af_hits[:20]:
            print(f"  AF [{src}]: {nm:18s} | {comp}")


def cmd_ref_sheets():
    """Render 4x6 contact sheets of downloaded original refs so we can inspect every real icon before drawing."""
    from PIL import ImageDraw, ImageFont
    try:
        F = ImageFont.truetype("msyh.ttc", 14)
        F2 = ImageFont.truetype("arial.ttf", 11)
    except Exception:
        F = F2 = ImageFont.load_default()
    out_dir = SCRATCH / "ref_sheets"
    out_dir.mkdir(parents=True, exist_ok=True)
    for b in (1, 2, 3, 4):
        items = [x for x in TARGET_APPS if x[0] == b]
        cols, cw, ch, ic = 6, 170, 200, 140
        rows = (len(items) + cols - 1) // cols
        img = Image.new("RGB", (cols * cw, rows * ch), "#1E2126")
        d = ImageDraw.Draw(img)
        for i, (_, g, name, pkgs, _, _, _) in enumerate(items):
            x, y = (i % cols) * cw, (i // cols) * ch
            d.rectangle([x, y, x + cw - 1, y + ch - 1], outline="#3B4048")
            p = REFS / f"{pkgs[0]}.png"
            if p.exists():
                im = Image.open(p).convert("RGBA").resize((ic, ic), Image.LANCZOS)
                img.paste(im, (x + 15, y + 8), im)
            else:
                d.text((x + cw // 2, y + 80), "MISSING", fill="#F66", font=F, anchor="mm")
            d.text((x + 6, y + 154), f"{i+1}. {name}"[:16], fill="#FFF", font=F)
            d.text((x + 6, y + 176), g[:22], fill="#9AD", font=F2)
        out = out_dir / f"refs_b{b}.png"
        img.save(out)
        print("wrote", out)


def cmd_compare(batches):
    """Run tools/compare_sheet.py for each requested batch (1..4) -> build/compare/cn_mass_<b_>_1.png."""
    import subprocess
    for b in batches:
        items = [x for x in TARGET_APPS if x[0] == b]
        pairs = [f"{pkgs[0]}={g}" for _, g, _, pkgs, _, _, _ in items]
        cmd = [sys.executable, str(ROOT / "tools" / "compare_sheet.py"), *pairs, "--tag", f"cn_mass_{b}", "--per", "24"]
        print("Running:", " ".join(cmd[:4]), f"({len(pairs)} pairs) --tag cn_mass_{b}", flush=True)
        subprocess.run(cmd, check=True)


def cmd_validate():
    """Validate all 96 SVGs (valid XML, stroke-width >= 8) and zero cross-worker/catalog/private collisions."""
    from lxml import etree
    sys.path.insert(0, str(Path(__file__).resolve().parent))
    from glyphs_cn_mass import I

    cn_json = load_json(CUSTOM / "cn_mass.json", {})
    other_json_files = [p for p in sorted(CUSTOM.glob("*.json"))
                        if p.name not in ("cn_mass.json", "overrides_private.json")]
    other_drawables = set()
    other_comps = {}
    for p in other_json_files:
        d = load_json(p, {})
        if isinstance(d, dict):
            for k, v in d.items():
                if isinstance(v, str):
                    other_drawables.add(v)
                    if k.startswith("ComponentInfo{"):
                        other_comps[k] = (p.name, v)

    cat = load_json(BUILD / "catalog.json", {"icons": {}, "components": {}})
    priv = set(load_json(CUSTOM / "overrides_private.json", {}).keys())

    bad_xml, bad_sw, col_cat, col_other, col_comp, priv_hit, missing_svg = [], [], [], [], [], [], []
    for name in I:
        svg_p = CUSTOM / f"{name}.svg"
        if not svg_p.exists():
            missing_svg.append(name)
            continue
        txt = svg_p.read_text(encoding="utf-8")
        try:
            etree.fromstring(txt.encode("utf-8"))
        except Exception as e:
            bad_xml.append((name, str(e)))
        for sw in re.findall(r'stroke-width="([0-9.]+)"', txt):
            if float(sw) < 8.0:
                bad_sw.append((name, sw))
        if name in cat["icons"]:
            col_cat.append(name)
        if name in other_drawables:
            col_other.append(name)

    for comp, g in cn_json.items():
        m = re.match(r"ComponentInfo\{([^/]+)/", comp)
        if m and m.group(1) in priv:
            priv_hit.append(comp)
        if comp in other_comps:
            col_comp.append((comp, other_comps[comp]))
        if g not in I and g not in cat["icons"]:
            missing_svg.append(f"json->{g}")

    print(f"SVGs={len(I)} | cn_mass.json comps={len(cn_json)} | other_jsons={[p.name for p in other_json_files]}")
    print(f"missing_svg={missing_svg} bad_xml={bad_xml} bad_sw<8={bad_sw}")
    print(f"col_cat={col_cat} col_other={col_other} col_comp={col_comp} priv_hit={priv_hit}")
    if any((missing_svg, bad_xml, bad_sw, col_cat, col_other, col_comp, priv_hit)):
        sys.exit(1)
    print("VALIDATION PASSED 100%!")


if __name__ == "__main__":
    cmd = sys.argv[1] if len(sys.argv) > 1 else "audit"
    if cmd == "audit":
        cmd_audit()
    elif cmd == "validate":
        cmd_validate()
    elif cmd == "fetch-refs":
        b = int(sys.argv[2]) if len(sys.argv) > 2 and sys.argv[2].isdigit() else None
        force = "--force" in sys.argv
        cmd_fetch_refs(only_batch=b, force=force)
    elif cmd == "ref-sheets":
        cmd_ref_sheets()
    elif cmd == "compare":
        bs = [int(x) for x in sys.argv[2:]] if len(sys.argv) > 2 else [1, 2, 3, 4]
        cmd_compare(bs)
    elif cmd == "emit-json":
        cmd_emit_json()
    elif cmd == "zh-reqs":
        cmd_zh_reqs()
    elif cmd == "cn-packs":
        cmd_cn_packs()
    elif cmd == "search":
        cmd_search(sys.argv[2:])
    else:
        print("unknown command:", cmd)
