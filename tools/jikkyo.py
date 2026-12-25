#!/usr/bin/env python3
"""米軍基地の開放日の実況タイムラインと表（2026-12-25）。トップ＝短い表と実況／/event/＝基地ごとの詳しい表（同じ文は置かない）。
日付は基地・自治体の公式の発表だけ。build.py が作り直すたびに入れる。公開中のページにだけ入れる時：python tools/jikkyo.py top <index.html> ／ event <event/index.html>"""
import datetime, html, os, re, sys
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DOMAIN = "https://xn--v5zv98a.com"
CHECKED = "2026年12月25日"
S, E = "<!--BGJ:start-->", "<!--BGJ:end-->"
esc = html.escape
W = "月火水木金土日"

def jd(d):
    x = datetime.date.fromisoformat(d)
    return f"{x.year}年{x.month}月{x.day}日（{W[x.weekday()]}）"

IW27 = "https://www.mcasiwakunijp.marines.mil/News/Press-Release-View/Article/4595271/"
IW26 = "https://www.mcasiwakunijp.marines.mil/News/Press-Release-View/Article/4297462/"
YK26 = "https://www.toshiseibi.metro.tokyo.lg.jp/documents/d/toshiseibi/2026-06-04-142416-621"
YK25 = "https://www.city.fussa.tokyo.jp/municipal/yokotabase/request/1018838/1019914.html"
MS26 = "https://www.city.misawa.lg.jp/events/index.cfm/detail.8.56709.html"
YS26 = "https://www.city.yokosuka.kanagawa.jp/2150/nagekomi/2026_spring.html"
SS26 = "https://www.city.sasebo.lg.jp/kichisei/fleetfriendshipday2026.html"
FT26 = "https://www.japan.marines.mil/Event/Futenma/"

# (日付, 札, 題, 文, 出典の名前, 出典, 写真の番号)
ROWS = [
 ("2026-09-20", "開催日", "三沢基地航空祭（2026年）", "三沢市の案内で、2026年の開催日は9月20日（日）8:00〜15:00、最後の入場は14:00でした。航空自衛隊と米軍が使う基地の行事です。2027年の日は、この日付から推し量らないでください。", "三沢市の案内", MS26, None),
 ("2026-09-10", "発表", "岩国が2027年の開催日を発表", "海上自衛隊第31航空群と米海兵隊岩国航空基地が、2027年のフレンドシップデー（第48回）を2027年5月2日（日）に開くと発表しました。くわしい内容は、これから知らせるとしています。", "岩国基地の発表（2026年9月10日）", IW27, None),
 ("2026-05-16", "開催日", "横田基地 日米友好祭（第50回）", "5月16日（土）と17日（日）の2日間。東京都が公表した、横田基地からの情報提供にある日程です。", "東京都の公表資料", YK26, 1),
 ("2026-05-09", "予定", "普天間フライトライン・フェア", "米海兵隊の案内に、5月9日（土）と10日（日）の13時から21時の開催予定として載りました。入場できる人に条件があります（下の注意を見てください）。", "米海兵隊の行事の案内", FT26, None),
 ("2026-05-03", "開催日", "岩国フレンドシップデー（第47回）", "5月3日（日）に開かれました。2026年の内容と身分証の決まりは、岩国のページにまとめています。", "岩国基地の発表", IW26, None),
 ("2026-04-18", "中止", "佐世保フリート・フレンドシップデーは中止", "4月18日（土）に予定されていた米海軍佐世保基地の一般開放は中止になりました。佐世保市は、延期の予定はないと案内しています。", "佐世保市の案内", SS26, None),
 ("2026-03-21", "予定", "よこすかスプリングフェスタ（米海軍横須賀基地）", "横須賀市の案内で、3月21日（土）9:00〜17:00、入場は15:00まで。荒天は中止で順延なし、と書かれていました。", "横須賀市の案内", YS26, None),
 ("2025-09-02", "発表", "岩国が2026年の開催日を発表", "岩国基地は、2026年5月3日の開催を、前の年の9月に発表しました。2027年の発表も同じ9月でした。", "岩国基地の発表", IW26, None),
 ("2025-05-17", "開催日", "横田基地 日米友好祭（2025年）", "5月17日（土）と18日（日）の2日間の日程でした。", "福生市の案内", YK25, None),
 ("2024-05-18", "開催日", "横田基地 日米友好祭（2024年）", "5月18日（土）と19日（日）の日程でした。3年続けて、5月の第3週前後の週末です。", "3年分を数えたページ", "/event/yokotakazu/", None),
 ("2024-05-05", "開催日", "岩国フレンドシップデー（2024年）", "2024年は5月5日（日）に開かれました。この年の発表は、前の年の11月でした。", "岩国のページ", "/event/iwakuni/", None),
]
PHOTOS = [
 ("/assets/photos/thunderbirds-blue-angels-perform-super-delta-210302-f-jv039--a5ac5b.webp", "編隊で飛ぶ米軍の曲技飛行チーム", "アメリカで撮られた写真です。岩国の開放日の様子ではありません。", "米空軍 Staff Sgt. Andrew D. Sarver", "パブリックドメイン", "https://commons.wikimedia.org/wiki/File:Thunderbirds,_Blue_Angels_perform_%27Super_Delta%27_210302-F-JV039-9090.jpg"),
 ("/assets/photos/a-u-s-air-force-c-130-hercules-aircraft-assigned-to-the-36th-f1358a.webp", "飛行中のC-130輸送機", "2014年の撮影です。友好祭の日の写真ではありません。", "米空軍", "パブリックドメイン", "https://commons.wikimedia.org/wiki/File:A_U.S._Air_Force_C-130_Hercules_aircraft_assigned_to_the_36th_Airlift_Squadron_flies_over_Yokota_Air_Base,_Japan,_during_a_routine_sortie_Jan._10,_2014_140110-F-PM645-893.jpg"),
]

def ext(u):
    return "" if u.startswith("/") else ' rel="noopener" target="_blank"'

def photo(n):
    if n is None:
        return ""
    src, alt, note, who, lic, page = PHOTOS[n]
    if not os.path.exists(os.path.join(ROOT, src.lstrip("/"))):
        return ""
    return (f'<figure class="jk-ph"><img src="{src}" alt="{esc(alt)}" loading="lazy" decoding="async">'
            f'<figcaption>イメージ：{alt}。{note}写真：{who}・{lic}・<a href="{page}" rel="noopener" target="_blank">Commons</a></figcaption></figure>')

def li(r):
    d, tag, t, x, un, u, ph = r
    return (f'<li id="bgj-{d}"><time datetime="{d}">{jd(d)}</time><i>{tag}</i><b>{t}</b><span class="bgj-x">{x}</span>{photo(ph)}'
            f'<a class="bgj-s" href="{u}"{ext(u)}>出典：{un}</a></li>')

CSS = """<style>
.bgj{margin:18px 0 28px;text-align:left}.bgj *{box-sizing:border-box}.bgj h2{font-size:1.3rem;line-height:1.45;margin:26px 0 10px}
.bgj-hero{border-radius:26px;padding:20px 16px 22px;background:radial-gradient(120% 90% at 90% 0,#3b6ea8 0,#14305c 50%,#0a1a34 100%);color:#fff;box-shadow:0 18px 40px -24px #0a1a34}
.bgj-hero p,.bgj-hero h2{color:#fff;margin:0}.bgj-hero .bgj-k{color:#ffd87a;font-weight:800;font-size:.95rem}.bgj-hero .bgj-d{font-size:clamp(1.9rem,9vw,3rem);font-weight:900;line-height:1.3}.bgj-hero .bgj-n{font-size:1.15rem;font-weight:800}
.bgj-hero .bgj-c{display:inline-block;margin-top:8px;padding:4px 14px;border-radius:99px;background:#ffd87a;color:#14244a;font-weight:800}
.bgj-go{display:flex;flex-wrap:wrap;gap:8px;margin-top:12px}.bgj-go a{display:inline-flex;align-items:center;min-height:44px;padding:4px 16px;border-radius:99px;background:rgba(255,255,255,.16);box-shadow:inset 0 0 0 1px rgba(255,255,255,.55);color:#fff;font-weight:700;text-decoration:none}
.bgj-cards{display:grid;grid-template-columns:repeat(auto-fit,minmax(260px,1fr));gap:12px}.bgj-card{border-radius:20px;background:#fff;color:#13233f;padding:14px 16px;box-shadow:0 10px 26px -18px rgba(12,37,69,.6),inset 0 0 0 1px #dbe7f4}
.bgj-card h3{margin:0 0 6px;font-size:1.08rem;color:#0c2545}.bgj-card p{margin:0 0 6px;color:#13233f;line-height:1.7}.bgj-card a{display:inline-block;padding:10px 0;margin-right:14px;font-weight:700;color:#12579b}.bgj-card strong{display:block;font-size:1.15rem;color:#8a3b00}
.bgj ol{list-style:none;margin:0;padding:0 0 0 18px;border-left:3px solid #9cc3ea}.bgj ol li{position:relative;list-style:none;margin:0 0 14px;padding:12px 14px;border-radius:18px;background:#fff;color:#13233f;box-shadow:0 10px 26px -18px rgba(12,37,69,.6),inset 0 0 0 1px #dbe7f4}
.bgj ol li:before{content:"";position:absolute;left:-26px;top:18px;width:11px;height:11px;border-radius:50%;background:#1c63b0;box-shadow:0 0 0 3px #dcebfa}
.bgj li time{font-size:.85rem;font-weight:700;color:#3d5474;margin-right:8px}.bgj li i{font-style:normal;font-size:.8rem;font-weight:800;padding:1px 10px;border-radius:99px;background:#fff0c9;color:#5a3d00}.bgj li b{display:block;font-size:1.05rem;color:#0c2545;margin-top:2px}.bgj .bgj-x{display:block;line-height:1.75}.bgj .bgj-s{display:inline-flex;align-items:center;min-height:44px;font-weight:700;color:#12579b}
.bgj figure{margin:8px 0 2px;max-width:420px}.bgj figure img{display:block;width:100%;height:auto;border-radius:14px}.bgj figcaption{font-size:.75rem;line-height:1.5;color:#44546a;margin-top:3px}
.bgj summary{display:flex;align-items:center;justify-content:center;min-height:48px;border-radius:99px;background:#e6f0fb;color:#0c2545;font-weight:800;cursor:pointer;margin:0 0 14px}
.bgj-note{border-radius:20px;background:#fff6dc;color:#3b2c00;padding:12px 16px}.bgj-note p{margin:0 0 8px;color:#3b2c00}.bgj-note p:last-child{margin:0}#bgj-vote{scroll-margin-top:80px}
</style>"""

def card(name, y27, prev, links):
    a = "".join(f'<a href="{u}"{ext(u)}>{t}</a>' for t, u in links)
    return f'<div class="bgj-card"><h3>{name}</h3><p><strong>2027年：{y27}</strong>{prev}</p>{a}</div>'

NONE = "まだ発表なし"

def top_block():
    cards = "".join([
        card("岩国（山口県）", "5月2日（日）", "第48回。去年（2026年）は5月3日（日）", [("2026年9月10日の発表を読む", IW27), ("岩国のページ", "/event/iwakuni/")]),
        card("横田（東京都）", NONE, "去年は5月16日（土）・17日（日）", [("くわしい表", "/event/#bgj-yokota")]),
        card("三沢（青森県）", NONE, "去年は9月20日（日）", [("くわしい表", "/event/#bgj-misawa")]),
        card("横須賀（神奈川県）", NONE, "去年の春は3月21日（土）の案内", [("くわしい表", "/event/#bgj-yokosuka")]),
        card("佐世保（長崎県）", NONE, "去年の4月18日（土）の開放は中止", [("くわしい表", "/event/#bgj-sasebo")]),
        card("沖縄（普天間など）", NONE, "去年の普天間は5月9日（土）・10日（日）の予定", [("沖縄の表", "/event/#bgj-okinawa")]),
    ])
    first, rest = "".join(map(li, ROWS[:10])), "".join(map(li, ROWS[10:]))
    return f"""{S}{CSS}<section class="bgj google-anno-skip" data-jk="bgn-kaiho">
<div class="bgj-hero"><p class="bgj-k">2027年の開放日で、いま日付が発表されているのは</p><p class="bgj-d">5月2日（日）</p><p class="bgj-n">岩国フレンドシップデー（第48回）</p>
<p><span class="bgj-c" data-to="2027-05-02">2027年5月2日（日）開催予定</span></p>
<p class="bgj-go"><a href="#bgj-2027">2027年の開放日の表</a><a href="#bgj-log">実況タイムライン</a><a href="#bgj-vote">投票とコメント</a></p></div>
<script>(function(){{var e=document.querySelector('.bgj-c[data-to]');if(!e)return;var t=new Date(Date.now()+324e5).toISOString().slice(0,10),n=Math.round((Date.parse(e.dataset.to)-Date.parse(t))/864e5);if(n>0)e.textContent='開催まであと'+n+'日';else if(n===0)e.textContent='今日が開催予定の日です';else e.textContent='この回の予定日は過ぎました';}})();</script>
<h2 id="bgj-2027">米軍基地の開放日 2027年の表</h2>
<p>{CHECKED}に、基地と自治体の公式の案内を調べた結果です。「まだ発表なし」は、調べた範囲で見つからなかったという意味で、開かれないという意味ではありません。</p>
<div class="bgj-cards">{cards}</div>
<h2 id="bgj-log">米軍基地の開放日の実況タイムライン（新しい順）</h2>
<ol>{first}</ol>
<details><summary>それより前を開く（あと{len(ROWS) - 10}件）</summary><ol>{rest}</ol></details>
<p><a href="/jikkyo/feed.xml">このタイムラインの更新を受け取る（RSS）</a></p>
<h2>みんなの投票とコメント</h2><p>行ってみたい基地と、開放日で楽しみなことを教えてください。基地の中の施設や警備の話は書かないでください。</p>
<div id="bgj-vote"></div></section><script src="/comments.php?a=js&amp;ev=%2Fjikkyo%2Fbgn-top%2F" defer></script>{E}"""

def place(i, name, when27, last, who, links, extra):
    a = "".join(f'<a href="{u}"{ext(u)}>{t}</a>' for t, u in links)
    return f'<div class="bgj-card" id="bgj-{i}"><h3>{name}</h3><p><strong>2027年：{when27}</strong>前の回：{last}</p><p>入れる人・持ち物：{who}</p><p>{extra}</p>{a}</div>'

def event_block():
    c = "".join([
        place("iwakuni", "岩国航空基地フレンドシップデー", "5月2日（日）と発表", "2026年5月3日（日）・第47回", "2026年は身分証の提示と保安検査がありました。2027年の決まりは、これから出る案内で確かめてください。", [("2027年の発表（2026年9月10日）", IW27), ("2026年の身分証と持ち物", "/event/iwakuni/")], "基地の中に個人用の駐車場はありません（2026年の案内）。発表が前の年の9月に出るのが、ほかの基地との違いです。"),
        place("yokota", "横田基地 日米友好祭", NONE, "2026年5月16日（土）・17日（日）・第50回", "身分証の条件はその年の案内で決まります。当サイトは横田基地のサイトを読んでいません。", [("2026年の東京都の資料", YK26)], "東京都や福生市の公表にも出るので、春になったら自治体のページを見ると早く分かります。"),
        place("misawa", "三沢基地航空祭", NONE, "2026年9月20日（日）8:00〜15:00", "入場の条件は、航空自衛隊三沢基地の案内で確かめてください。", [("三沢市の2026年の案内", MS26)], "秋の行事です。2027年の日は、発表が出るまで分かりません。"),
        place("yokosuka", "米海軍横須賀基地の開放（スプリングフェスタ）", NONE, "2026年3月21日（土）の案内（荒天は中止）", "基地が指定する身分証が必要で、運転免許証だけでは入れないと横須賀市が案内していました。ペット・危険物・ビン・アルコールは持ち込めません（2026年の案内）。", [("横須賀市の2026年の案内", YS26)], "春の開催なら、案内は開催の少し前に市の発表に出ます。"),
        place("sasebo", "米海軍佐世保基地の一般開放", NONE, "2026年4月18日（土）の回は中止", "2027年の条件は出ていません。", [("佐世保市の中止の案内", SS26)], "佐世保市は、今後の行事は米海軍佐世保基地と MWR佐世保の SNS で確かめるよう案内しています。"),
        place("okinawa", "沖縄の基地の開放（普天間・キャンプ・シュワブ・嘉手納）", NONE, "普天間フライトライン・フェアは2026年5月9日（土）・10日（日）の予定。シュワブ・フェスティバルは2026年3月28日（土）の予定", "米海兵隊の案内では、2026年の普天間は日本かアメリカの国籍の人と米軍の関係者が対象で、写真つきの身分証を確かめるとされていました。ほかの国籍の人は入れない条件でした。", [("米海兵隊の行事の案内", FT26)], "嘉手納基地の公式サイトは自動の読み取りを断っているため、当サイトでは嘉手納の日程を確かめていません。"),
    ])
    return f"""{S}{CSS}<section class="bgj google-anno-skip"><h2 id="bgj-kichi">基地ごとの2027年の開放日と入場の条件（{CHECKED}に確認）</h2>
<p>下は基地ごとの詳しい一覧です。身分証の条件は年ごと・基地ごとに変わるので、行く年の公式の案内を読んでから出かけてください。更新の順に追うなら、<a href="/#bgj-log">トップの実況タイムライン</a>が早いです。</p>
<div class="bgj-cards">{c}</div>
<h2>開放日に行く前に確かめること</h2>
<div class="bgj-note"><p><b>身分証は、名前だけで判断しないでください。</b>同じ「写真つきの身分証」でも、基地ごとに使える物が違います。家族に外国籍の人がいる時は、必要な書類を公式の案内で先に確かめてください。</p>
<p><b>荒天と中止。</b>順延しない行事があります。前の日と当日の朝に、主催者の発表を見てください。</p>
<p><b>撮影と飛行。</b>撮ってよい場所は現地の指示に従ってください。基地のまわりでドローンを飛ばさないでください。</p></div></section>{E}"""

def inject(kind, page):
    page = re.sub(re.escape(S) + r".*?" + re.escape(E) + r"\n?", "", page, flags=re.S)
    block = top_block() if kind == "top" else event_block()
    mark = "<!--BGJ-HERE-->"
    if mark in page:
        out = page.replace(mark, block + "\n", 1)
    else:
        if kind == "top":
            m = re.search(r'<section class="tophero[^"]*">.*?</section>\n?', page, re.S)
        else:
            m = re.search(r'<div class="page-hero[^"]*"[^>]*>.*?</div>\n', page, re.S)
        if not m:
            raise SystemExit("jikkyo: 入れる所が無い")
        out = page[:m.end()] + block + "\n" + page[m.end():]
    if kind == "top":
        feed = f'<link rel="alternate" type="application/rss+xml" title="米軍基地の開放日の実況タイムライン" href="{DOMAIN}/jikkyo/feed.xml">'
        if feed not in out:
            out = out.replace("</head>", feed + "\n</head>", 1)
    return out

def feed():
    it = []
    for d, tag, t, x, un, u, ph in ROWS:
        dt = datetime.datetime.fromisoformat(d + "T00:00:00+09:00")
        it.append(f'<item><title>{esc(jd(d) + " " + t)}</title><link>{DOMAIN}/#bgj-{d}</link><guid isPermaLink="false">bgn-{d}</guid>'
                  f'<pubDate>{dt.strftime("%a, %d %b %Y %H:%M:%S +0900")}</pubDate><description>{esc(x)}</description></item>')
    os.makedirs(os.path.join(ROOT, "jikkyo"), exist_ok=True)
    open(os.path.join(ROOT, "jikkyo", "feed.xml"), "w", encoding="utf-8", newline="\n").write(
        '<?xml version="1.0" encoding="UTF-8"?>\n<rss version="2.0"><channel><title>米軍基地の開放日の実況タイムライン｜米軍.com</title>'
        f'<link>{DOMAIN}/</link><description>米軍基地の開放日の公式の発表と開催日</description><language>ja</language>' + "".join(it) + "</channel></rss>\n")

if __name__ == "__main__":
    kind, f = sys.argv[1], sys.argv[2]
    s = open(f, encoding="utf-8", newline="").read()
    s = inject(kind, s)
    open(f, "w", encoding="utf-8", newline="").write(s)
    feed()
    print("jikkyo OK", kind, len(ROWS))
