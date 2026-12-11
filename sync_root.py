"""公開中の Home（https://hoshitobu.github.io/hoshitobu-survey/）を写して、
一番上の住所 https://hoshitobu.github.io/ の index.html を作る。

目的：Google の検索結果のサイト名を「星飛ぶの勉強部屋」にする
（Google はサイト名を一番上のページからしか取らない）。
Home を公開し直したら、これを走らせて index.html を push する。

写すときに変えるのは head の3か所だけ：
- <base href="/hoshitobu-survey/"> を足す（リンク・画像・スクリプトを今のサイトへ向ける）
- canonical と og:url をこの住所にする
- サイト名の印（WebSite の構造化データ）を足す
"""
import re
import sys
import urllib.request
from pathlib import Path

SRC = "https://hoshitobu.github.io/hoshitobu-survey/"
ROOT = "https://hoshitobu.github.io/"
OUT = Path(__file__).with_name("index.html")

WEBSITE = (
    '<script type="application/ld+json">'
    '{"@context":"https://schema.org","@type":"WebSite",'
    '"name":"星飛ぶの勉強部屋","alternateName":["星飛ぶ","hoshitobu"],'
    f'"url":"{ROOT}"}}'
    "</script>"
)

ICONS = "\n".join(
    f'<link rel="icon" href="/icon-{s}.png" sizes="{s}x{s}" type="image/png">' for s in (48, 96, 144)
)


def main() -> None:
    req = urllib.request.Request(SRC, headers={"Cache-Control": "no-cache"})
    html = urllib.request.urlopen(req, timeout=30).read().decode("utf-8")

    if "<base " in html:
        sys.exit("Home にすでに <base> がある。写し方を見直すこと。")

    html, n_head = re.subn(r"(<head[^>]*>)", r'\1\n<base href="/hoshitobu-survey/">', html, count=1)
    html, n_can = re.subn(r'<link rel="canonical" href="[^"]*">',
                          f'<link rel="canonical" href="{ROOT}">', html, count=1)
    html, n_og = re.subn(r'<meta property="og:url" content="[^"]*">',
                         f'<meta property="og:url" content="{ROOT}">', html, count=1)
    html, n_ld = re.subn(r"</head>", WEBSITE + "\n</head>", html, count=1)
    # 検索結果のアイコン（Google は一番上のページのアイコンを使う）：YouTube・X と同じ夕焼けの絵。
    # 48 の倍数の PNG にする。今のサイトのページのアイコン（星の SVG）はそのまま。
    html, n_ic = re.subn(r'<link rel="icon"[^>]*>\n?', "", html)
    html = html.replace('<link rel="apple-touch-icon"', ICONS + '\n<link rel="apple-touch-icon"', 1)

    if (n_head, n_can, n_og, n_ld) != (1, 1, 1, 1) or n_ic == 0 or ICONS not in html:
        sys.exit(f"置きかえの数が合わない：head={n_head} canonical={n_can} og:url={n_og} ld={n_ld} icon={n_ic}")

    OUT.write_text(html, encoding="utf-8", newline="\n")
    print(f"wrote {OUT} ({len(html)} chars)")


if __name__ == "__main__":
    main()
