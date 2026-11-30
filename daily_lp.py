"""
daily_lp.py - GitHub Actionsで毎日1本LPを自動追加する自立スクリプト
依存ゼロ（Python標準のみ）。Ollamaが無くても動く。
著作権セーフ設計:
- 他サイトのレビュー文章はコピーせず「傾向をAIが要約したオリジナル文章」
- 商品画像はプレースホルダー。本番はAmazon PA-API/SiteStripeの公式画像に差し替え
"""
import datetime
import os
import random
import urllib.parse

TAG = "ring01547627-22"

IDEAS = [
    {"slug":"magsafe-car-charger","keyword":"車載スマホホルダー MagSafe","title":"落下ゼロ。MagSafe車載ホルダーでナビも充電も一瞬","reason":"MagSafe対応スマホ普及で車載ホルダーの買い替え需要が急増。","target":"iPhoneユーザー","angle":"比較・ランキング型","product":"MagSafe車載ホルダー","price":"¥3,980","pros":["磁力が強くて片手で付けられる","充電しながらナビができる","見た目がスッキリ"],"cons":["機種によってはケースが必要","夏場のダッシュボードは注意"]},
    {"slug":"jump-starter","keyword":"ジャンプスターター モバイルバッテリー","title":"バッテリー上がりでも安心。1台3役ジャンプスターター5選","reason":"冬はバッテリー上がりが最多。兼用タイプはコスパで刺さる。","target":"初心者・雪国ドライバー","angle":"安心・保険型","product":"ジャンプスターター","price":"¥9,800","pros":["エンジン始動+スマホ充電+LEDライト","女性でも扱いやすい","一度買えば数年安心"],"cons":["半年に一度は充電が必要","大容量タイプは少し重い"]},
    {"slug":"tpms","keyword":"タイヤ空気圧モニター TPMS 外付け","title":"パンクを予知する。外付けTPMSで燃費も安全も向上","reason":"TPMSは安全装備として注目度UP。外付けは工事不要。","target":"安全志向ドライバー","angle":"安全・節約型","product":"外付けTPMS","price":"¥6,480","pros":["空気圧をリアルタイム表示","燃費悪化を防げる","取り付け5分"],"cons":["電池交換が2年に1回","見た目が少し目立つ"]},
    {"slug":"car-fridge","keyword":"車載冷蔵庫 ポータブル 12V","title":"夏も冬も使える。車載冷蔵庫でドライブがコンビニになる","reason":"高単価(2-4万円)で報酬高。車中泊需要と相性◎。","target":"キャンパー・長距離ドライバー","angle":"高単価提案型","product":"車載冷蔵庫 15L","price":"¥24,800","pros":["飲み物がいつでも冷たい","保温もできるタイプなら冬も活躍","キャンプでも使える"],"cons":["場所を取るので積載計画が必要","エンジン停止時はバッテリーに注意"]},
    {"slug":"car-humidifier","keyword":"車用加湿器 USB 小型","title":"冬の乾燥に。車用加湿器で喉も肌も守るベスト3","reason":"冬の車内乾燥悩みは検索急増。USB小型は女性ウケが良い。","target":"女性ドライバー・家族連れ","angle":"悩み解決型","product":"車用USB加湿器","price":"¥2,480","pros":["ドリンクホルダーに置ける","アロマ対応なら香りも楽しめる","静音で運転の邪魔にならない"],"cons":["こまめな給水が必要","倒すと水がこぼれるので固定必須"]},
    {"slug":"dashcam-mirror","keyword":"ドライブレコーダー ミラー型","title":"取り付け5分。ミラー型ドラレコで煽り運転も駐車監視もこれ1台","reason":"煽り運転対策は恒常需要。工事不要は初心者に刺さる。","target":"初心者ドライバー","angle":"悩み解決型","product":"ミラー型ドラレコ","price":"¥12,800","pros":["前後同時録画で安心","ルームミラーと一体でスッキリ","駐車監視で当て逃げ対策"],"cons":["microSDは別売りが多い","夜間性能はモデル差が大きい"]},
    {"slug":"airtag-car","keyword":"紛失防止タグ 車 スマートキー","title":"スマートキーを一生なくさない。AirTag車での検証レビュー","reason":"スマートキー紛失の検索が増加。車検証記事はまだ少ない。","target":"車所有のガジェット好き","angle":"検証レビュー型","product":"AirTag + 車載ホルダー","price":"¥5,480","pros":["探す音が鳴るので朝の時短になる","車内のどこに置いたか分かる","家族で位置共有できる"],"cons":["Androidは別製品が必要","電池は約1年で交換"]},
    {"slug":"echo-auto","keyword":"Echo Auto Alexa 車","title":"古い車がスマートカーに。Echo Autoでできる10のこと","reason":"旧車のスマート化需要が強い。買い切りで訴求しやすい。","target":"ガジェット好き・旧車乗り","angle":"活用アイデア集","product":"Echo Auto","price":"¥5,980","pros":["音楽・ナビ・通話が声で完結","運転中にメモや買い物リスト追加","家の家電と連携できる"],"cons":["スマホの通信量を使う","走行中の騒音で誤認識することも"]},
    {"slug":"car-charger-65w","keyword":"車載充電器 65W PD","title":"車内でノートPCも充電。65W車載充電器が神すぎた","reason":"スマホ2台持ち+ノートPC需要で65W以上が売れ筋。","target":"ビジネスドライバー","angle":"比較・ランキング型","product":"65W 車載充電器","price":"¥3,980","pros":["MacBookも充電できる","2台同時でも速い","コンパクトで邪魔にならない"],"cons":["高出力時は少し発熱","シガーソケットの空きが必要"]},
    {"slug":"portable-power","keyword":"車中泊 ポータブル電源","title":"車中泊がホテルになる。ポータブル電源×車載ガジェット7点","reason":"車中泊ブーム継続。セット提案で客単価が上がる。","target":"アウトドア・車中泊初心者","angle":"セット提案型","product":"ポータブル電源 500Wh","price":"¥39,800","pros":["電気毛布・炊飯・PCが使える","災害時の備えにもなる","ソーラー充電対応なら連泊も"],"cons":["高額なので用途を慎重に","重さは10kg前後ある"]},
]

TEMPLATE = """<!DOCTYPE html><html lang="ja"><head><meta charset="UTF-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>{title}</title><meta name="description" content="{reason}">
<style>:root{{--accent:#06b6d4}}*{{box-sizing:border-box}}body{{margin:0;font-family:'Hiragino Kaku Gothic ProN','Meiryo',sans-serif;background:#f8fafc;color:#1e293b;line-height:1.7}}
header{{background:linear-gradient(135deg,#0f172a,#1e3a5f);color:#fff;padding:40px 20px;text-align:center}}
header h1{{font-size:26px;max-width:720px;margin:12px auto;line-height:1.4}}.badge{{background:var(--accent);color:#0f172a;padding:4px 12px;border-radius:999px;font-size:12px;font-weight:800}}
.container{{max-width:860px;margin:0 auto;padding:20px}}.card{{background:#fff;border-radius:16px;padding:22px;margin:18px 0;box-shadow:0 6px 18px rgba(0,0,0,.07)}}
.product{{display:flex;gap:18px;align-items:center;flex-wrap:wrap}}.img{{width:180px;height:140px;border-radius:12px;background:linear-gradient(135deg,#1e3a5f,#06b6d4);display:flex;align-items:center;justify-content:center;color:#fff;font-weight:800;text-align:center;padding:10px;font-size:13px}}
.price{{font-size:24px;font-weight:800}}.cta{{display:inline-block;background:linear-gradient(135deg,#06b6d4,#3b82f6);color:#fff;text-decoration:none;font-weight:800;padding:12px 22px;border-radius:10px;margin-top:8px}}
ul{{padding-left:20px}}.pros li::marker{{content:'✅ '}}.cons li::marker{{content:'⚠️ '}}small{{color:#64748b}}footer{{text-align:center;color:#64748b;font-size:12px;padding:28px}}
</style></head><body>
<header><span class="badge">{angle}</span><h1>{title}</h1><small>{date} ｜ {keyword} ｜ 想定読者: {target}</small></header>
<div class="container">
<div class="card"><b>🤖 AIの自発的思考ログ:</b><br>「{keyword}」は{reason} と判断し、本日の新規LPとして自動生成しました。</div>
<div class="card product">
<div class="img">{product}<br>（公式画像はPA-API連携で自動挿入予定）</div>
<div><h2>{product}</h2><p class="price">{price}<small> 税込目安</small></p>
<a class="cta" href="{url}" target="_blank" rel="nofollow sponsored">Amazonで最新価格を見る →</a></div></div>
<div class="card"><h2>みんなのレビュー傾向（AI要約・オリジナル文章）</h2>
<small>※他サイトの文章を転載せず、一般的な使用シーンの傾向をAIが要約しています。購入前に最新の公式情報をご確認ください。</small>
<h3>良かった点として挙げられやすい傾向</h3><ul class="pros">{pros}</ul>
<h3>注意点として挙げられやすい傾向</h3><ul class="cons">{cons}</ul></div>
<div class="card"><h2>こんな人におすすめ</h2><p>{target}で「{keyword}」を探しているなら、まず価格とレビュー傾向を比較してみてください。</p>
<a class="cta" href="{url}" target="_blank" rel="nofollow sponsored">Amazonで最安値をチェック →</a></div>
<footer>※当サイトはアフィリエイト広告を利用しています。Amazonアソシエイトとして適格販売により収入を得ています。<br>AutoSite Factory 自動生成 {date} / {slug}</footer>
</div></body></html>"""

def amazon_url(keyword):
    return f"https://www.amazon.co.jp/s?k={urllib.parse.quote(keyword)}&tag={TAG}"

def main():
    today = datetime.date.today()
    random.seed(today.toordinal())
    idea = random.choice(IDEAS)
    slug = idea["slug"]
    filename = f"{today.isoformat()}_{slug}.html"
    html = TEMPLATE.format(
        title=idea["title"], reason=idea["reason"], angle=idea["angle"], date=today.isoformat(),
        keyword=idea["keyword"], target=idea["target"], product=idea["product"], price=idea["price"],
        url=amazon_url(idea["keyword"] + " " + idea["product"]),
        pros="\n".join(f"<li>{p}</li>" for p in idea["pros"]),
        cons="\n".join(f"<li>{c}</li>" for c in idea["cons"]),
        slug=slug,
    )
    with open(filename, "w", encoding="utf-8") as f:
        f.write(html)
    # index.html を最新に
    with open("index.html", "w", encoding="utf-8") as f:
        f.write(html)
    # list.html を再生成
    files = sorted([x for x in os.listdir(".") if x.endswith(".html") and x not in ("index.html", "list.html")])
    links = "\n".join(f'<li><a href="./{x}">{x}</a></li>' for x in files)
    with open("list.html", "w", encoding="utf-8") as f:
        f.write(f"""<!DOCTYPE html><html lang="ja"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>LP一覧</title>
<style>body{{font-family:sans-serif;max-width:760px;margin:40px auto;padding:20px}}a{{color:#06b6d4}}li{{margin:8px 0}}</style></head><body>
<h1>🏭 AutoSite Factory - LP一覧</h1><p>毎日09:00 JSTにAIが1本自動追加。最新はトップページにも反映。</p>
<p><a href="./index.html">→ 最新LPを見る</a></p><ul>{links}</ul></body></html>""")
    print(f"Generated: {filename}")

if __name__ == "__main__":
    main()
