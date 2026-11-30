"""
daily_lp.py - 毎日1本、長文レビューLPを自動生成
A: 20商品 × 5切り口 = 100通りの企画 + 長文テンプレート
B: LLM_API_KEY があればOpenAI互換APIで本物のAI生成（なければAに自動フォールバック）
手動実行: CUSTOM_REQUEST を指定すると、そのテーマで今すぐ1本生成
著作権セーフ: 他サイト文章は転載せず、仕様・使用シーンからオリジナル文章を生成
"""
import datetime
import html as html_lib
import json
import os
import re
import time
import urllib.parse
import urllib.request
from string import Template

TAG = "ring01547627-22"
SITE_URL = (os.environ.get("SITE_URL") or "https://autosite-factory.vercel.app").strip().rstrip("/")
GA4_ID = os.environ.get("GA4_ID", "").strip()
CLARITY_ID = os.environ.get("CLARITY_ID", "").strip()
ANGLES = ["徹底比較", "失敗しない選び方", "実使用レビュー", "コスパ診断", "購入前チェック"]

# 20商品。これに5切り口を掛けて100通り
PRODUCTS = [
    {"slug":"car-charger-65w","product":"65W PD車載充電器","keyword":"車載充電器 65W PD","category":"車内充電","price":"¥3,980","target":"スマホ2台持ち・ノートPCを車で使う人","reason":"車内で急速充電する需要が高く、65W以上は付加価値を説明しやすい","specs":{"出力":"USB-C最大65W","ポート":"USB-C×2 / USB-A×1","対応":"12V/24V","保護":"過熱・過電流"},"pros":["ノートPCまで充電できる","複数台同時でも速度が落ちにくい","コンパクトでシガー周りがスッキリ","価格に対して性能が高い"],"cons":["高出力時は発熱する","ケーブル品質で速度が変わる","旧車はソケット形状を確認したい"],"usecases":["移動中にスマホとノートPCを同時充電","家族旅行で後席のタブレットも充電","到着前に撮影機材のバッテリーを回復"],"faq_note":"出力W数だけでなく、使うケーブルがPD対応かも確認すると失敗しにくい"},
    {"slug":"magsafe-car","product":"MagSafe車載ホルダー","keyword":"車載スマホホルダー MagSafe","category":"スマホホルダー","price":"¥3,480","target":"iPhoneでナビを使うドライバー","reason":"ナビ・音楽・充電を1箇所にまとめたい人が増えている","specs":{"固定":"磁気+吸盤/吹出口","充電":"最大15W対応モデル","角度":"360度回転","対応":"MagSafe対応機種"},"pros":["片手で着脱できる","ナビ画面の角度を変えやすい","充電モデルならケーブルが減る","車内がスッキリ見える"],"cons":["非対応ケースだと磁力が弱い","吹出口の形状によっては付かない","夏場はスマホの熱に注意"],"usecases":["通勤でナビを素早くセット","高速道路で充電しながら音楽再生","レンタカーに持ち込んで使う"],"faq_note":"磁力の強さよりも、自分の車の取り付け場所に合うかを先に確認しよう"},
    {"slug":"dashcam-front-rear","product":"前後2カメラ ドライブレコーダー","keyword":"ドライブレコーダー 前後 2K","category":"安全装備","price":"¥14,800","target":"事故・煽り運転に備えたい人","reason":"前後記録は万が一の説明材料になり、防犯需要もある","specs":{"画質":"前2K/後フルHD","機能":"HDR・駐車監視","記録":"microSD別売","取付":"配線必要"},"pros":["前後の状況を残せる","HDRで夜間も見やすいモデルが多い","駐車監視で当て逃げ対策になる","保険や事故対応で役立つ"],"cons":["取り付け配線が必要","SDカードは定期的に確認したい","駐車監視はバッテリー対策が必要"],"usecases":["通勤中の接触事故の記録","駐車場でのいたずら対策","家族の車にも安全装備を追加"],"faq_note":"画素数だけでなく、夜間の見え方と駐車監視の電源方式を比較するのがおすすめ"},
    {"slug":"dashcam-mirror","product":"ミラー型ドライブレコーダー","keyword":"ドライブレコーダー ミラー型","category":"安全装備","price":"¥12,800","target":"純正ミラーをスッキリ見せたい初心者","reason":"画面付きミラーは後方視界と録画を両立できる","specs":{"画面":"10〜12インチ","録画":"前後同時","表示":"デジタルミラー切替","取付":"純正ミラーに固定"},"pros":["後方確認と録画を一体化できる","車内がごちゃつかない","タッチ操作が直感的","後席や荷物で見えにくい車に便利"],"cons":["画面の反射が気になる人もいる","本体価格は標準型より高め","配線は自分でやるか依頼が必要"],"usecases":["荷物を積む車で後方視界を確保","夜間の後続車ライト対策","駐車監視も1台で始める"],"faq_note":"画面サイズが大きいほど見やすい一方、純正ミラーとのサイズ適合は必須チェック"},
    {"slug":"tpms-external","product":"外付けTPMS","keyword":"タイヤ空気圧モニター TPMS 外付け","category":"安全装備","price":"¥6,480","target":"燃費とタイヤ寿命を気にする人","reason":"空気圧の見える化は安全と維持費の両方に効く","specs":{"センサー":"外付け4輪","表示":"太陽電池/USB","通知":"空気圧・温度異常","取付":"バルブに取付"},"pros":["空気圧低下に早く気づける","燃費悪化を防ぎやすい","取り付けが比較的簡単","タイヤ温度も分かるモデルがある"],"cons":["センサー電池は消耗する","外付けは盗難対策が必要","表示機の設置場所を考える"],"usecases":["高速道路に乗る前の確認","冬場の空気圧低下対策","長距離出張前の点検"],"faq_note":"外付けは手軽だが、盗難防止ナット付きか、電池寿命も確認したい"},
    {"slug":"jump-starter","product":"ジャンプスターター","keyword":"ジャンプスターター モバイルバッテリー","category":"緊急用品","price":"¥9,800","target":"冬のバッテリー上がりに備えたい人","reason":"緊急時に自分で対処できる安心感があり、モバイルバッテリー兼用も選べる","specs":{"容量":"10000mAh前後","機能":"12V始動/USB充電/LED","対応":"ガソリン車中心","安全":"逆接続保護"},"pros":["救援を待たずに始動できる","普段はモバイルバッテリーとして使える","LEDライトは夜間作業に便利","1台あると安心感が高い"],"cons":["定期的な充電管理が必要","大型車は対応出力を確認","粗悪品は安全性に注意"],"usecases":["冬の朝にバッテリー上がりへ対応","キャンプでスマホ充電とライトに使う","車載の防災用品として常備"],"faq_note":"容量だけでなく、自分の車の排気量に対応する始動電流を必ず確認しよう"},
    {"slug":"car-fridge","product":"車載冷蔵庫 15L","keyword":"車載冷蔵庫 ポータブル 12V","category":"車中泊","price":"¥24,800","target":"キャンプ・長距離ドライブが好きな人","reason":"高単価で、飲料・食材の保存という具体的な価値を説明しやすい","specs":{"容量":"15L","電源":"12V/24V/AC","温度":"冷却/保温モデルあり","機能":"温度表示"},"pros":["冷たい飲み物をいつでも飲める","食材を保存して旅の自由度が上がる","家でも予備冷蔵庫として使える","保温対応なら冬も使える"],"cons":["積載スペースを取る","価格はそれなりに高い","エンジン停止時の電源に注意"],"usecases":["夏のドライブで飲料を冷やす","キャンプで食材を保存","車中泊で朝食の材料を保管"],"faq_note":"容量は人数だけでなく、車の積載スペースと電源方式から逆算して選ぼう"},
    {"slug":"portable-power","product":"ポータブル電源 500Wh","keyword":"車中泊 ポータブル電源 500Wh","category":"車中泊","price":"¥39,800","target":"車中泊や防災備蓄を本格化したい人","reason":"高単価だが、車中泊と防災の両方に価値を提示できる","specs":{"容量":"500Wh","出力":"AC/USB-C/DC","充電":"AC/車/ソーラー","重量":"10kg前後"},"pros":["電気毛布やPCが使える","災害時の備えにもなる","ソーラー充電対応なら連泊しやすい","家でも使えるので無駄になりにくい"],"cons":["価格と重量は大きめ","使う家電のW数確認が必要","容量だけでなく出力も重要"],"usecases":["冬の車中泊で電気毛布を使う","撮影機材を野外で充電","停電時にスマホや照明を確保"],"faq_note":"容量Whだけでなく、使いたい家電の消費電力Wが出力内かを確認しよう"},
    {"slug":"car-humidifier","product":"車用USB加湿器","keyword":"車用加湿器 USB 小型","category":"快適グッズ","price":"¥2,480","target":"冬の車内乾燥が気になる人","reason":"低価格で悩みが具体的、プレゼント需要もある","specs":{"電源":"USB","容量":"200〜300ml","設置":"ドリンクホルダー","機能":"間欠運転/LED"},"pros":["手軽に乾燥対策できる","ドリンクホルダーに置きやすい","アロマ対応モデルは香りも楽しめる","価格が手頃"],"cons":["こまめな給水が必要","転倒すると水がこぼれる","加湿範囲は限定的"],"usecases":["通勤中の喉・肌の乾燥対策","子どもがいる車の湿度対策","デスクと車で兼用する"],"faq_note":"加湿量よりも、転倒防止と給水のしやすさを重視すると車内では使いやすい"},
    {"slug":"car-purifier","product":"車載空気清浄機","keyword":"車載空気清浄機 USB","category":"快適グッズ","price":"¥5,980","target":"花粉・においが気になる人","reason":"花粉症や車内のにおい対策は季節をまたいで需要がある","specs":{"電源":"USB","機能":"HEPA/イオン","風量":"2〜3段階","設置":"ホルダー/シート"},"pros":["花粉やホコリ対策になる","におい対策モデルもある","USBで手軽に使える","静音モデルなら会話を邪魔しない"],"cons":["フィルター交換費がかかる","広い車内では効果に限界がある","風量を上げると音が気になる"],"usecases":["花粉シーズンの通勤","ペットを乗せた後のにおい対策","タバコではなく食べ物のにおい対策"],"faq_note":"フィルター方式と交換費用を確認すると、購入後のランニングコストで失敗しにくい"},
    {"slug":"seat-heater","product":"後付けシートヒーター","keyword":"車 シートヒーター 後付け USB","category":"冬グッズ","price":"¥4,980","target":"暖気が終わるまで寒いと感じる人","reason":"冬の即暖性という分かりやすい価値があり、12月〜2月に強い","specs":{"電源":"12V/USB","温度":"2〜3段階","固定":"シートに敷く","安全":"自動オフ"},"pros":["エンジン暖気前でも暖かい","後付けで施工不要","温度調整できる","自宅の椅子に使えるモデルもある"],"cons":["配線の取り回しが必要","長時間は電源に注意","座面素材との相性がある"],"usecases":["冬の早朝通勤","雪国で暖気を待たずに出発","キャンプの椅子で使う"],"faq_note":"自動オフ機能と温度調整があるモデルを選ぶと、安全面で安心しやすい"},
    {"slug":"snow-brush","product":"伸縮スノーブラシ","keyword":"車 雪下ろし スノーブラシ 伸縮","category":"冬グッズ","price":"¥1,980","target":"雪国・冬季に雪道へ行く人","reason":"季節需要が明確で、スクレイパー一体型など比較ポイントが多い","specs":{"長さ":"伸縮式","機能":"ブラシ/スクレイパー","材質":"車体を傷つけにくい素材","収納":"分割/コンパクト"},"pros":["ルーフの雪まで届きやすい","ブラシとスクレイパーを兼用できる","収納しやすい","価格が手頃"],"cons":["積雪が多いと本体作業は必要","伸縮部の強度に差がある","手袋と一緒に使いたい"],"usecases":["朝の積雪を下ろす","スキー場へ行く車に常備","アイスバーンの窓を処理"],"faq_note":"最長サイズとブラシ素材を確認すると、車体を傷つけずにルーフまで届きやすい"},
    {"slug":"tire-chain","product":"非金属タイヤチェーン","keyword":"タイヤチェーン 非金属 簡単取付","category":"冬グッズ","price":"¥8,800","target":"雪道や冬の旅行に備える人","reason":"冬のレジャー・帰省需要があり、取り付けやすさを比較できる","specs":{"種類":"非金属","適合":"タイヤサイズ別","取付":"ジャッキアップ不要モデルあり","用途":"緊急雪道"},"pros":["金属より乗り心地が良い傾向","収納しやすい","緊急時の保険になる","取り付け簡単モデルがある"],"cons":["サイズ適合を間違えられない","常用するものではない","練習しないと本番で焦る"],"usecases":["冬のスキー旅行","帰省で突然の降雪に備える","山道を通る前に携行"],"faq_note":"自分のタイヤサイズに合うかが最重要。購入後に一度試し装着しておくと安心"},
    {"slug":"car-vacuum","product":"車載ハンディ掃除機","keyword":"車 掃除機 ハンディ 吸引力","category":"清掃用品","price":"¥6,980","target":"砂・髪の毛・食べこぼしを掃除したい人","reason":"吸引力・ノズル・バッテリーなど比較軸が多く、実用性が高い","specs":{"電源":"充電式","付属":"隙間/ブラシノズル","集塵":"水洗いフィルター","重量":"1kg前後"},"pros":["車内をこまめに掃除できる","家の隙間掃除にも使える","コードレスで取り回しやすい","フィルター水洗いなら経済的"],"cons":["吸引力と運転時間はトレードオフ","細かい砂はノズルが重要","充電管理が必要"],"usecases":["海やキャンプ後の砂を掃除","子どもの食べこぼしを処理","ペットの毛をこまめに吸う"],"faq_note":"吸引力の数値だけでなく、隙間ノズルの形とフィルター掃除のしやすさも見よう"},
    {"slug":"car-wash-set","product":"洗車ブラシ・グローブセット","keyword":"洗車 セット 初心者 ブラシ","category":"洗車用品","price":"¥3,280","target":"洗車を自宅で始めたい人","reason":"初心者向けに必要道具をセットで提案しやすく、消耗品でリピートもある","specs":{"内容":"グローブ/ブラシ/クロス","素材":"傷を抑える繊維","用途":"ボディ/ホイール","お手入れ":"水洗い"},"pros":["必要道具をまとめて揃えられる","部位別に使い分けられる","クロスで拭き取りやすい","コスパが良い"],"cons":["道具だけでは傷ゼロにはならない","洗い方の下準備も必要","収納場所を確保したい"],"usecases":["週末の自宅洗車","ホイールだけを別ブラシで洗う","拭き取り用クロスを分ける"],"faq_note":"セット内容よりも、ボディ用とホイール用を分けられるかが傷防止に重要"},
    {"slug":"coating-spray","product":"簡単コーティングスプレー","keyword":"車 コーティング スプレー 簡単","category":"洗車用品","price":"¥2,680","target":"短時間でツヤと撥水を出したい人","reason":"施工時間の短さと仕上がりの違いを説明しやすい","specs":{"施工":"洗車後に吹きかけ","効果":"撥水/ツヤ","持続":"数週間〜数か月","対応":"ボディ素材を確認"},"pros":["短時間で施工できる","撥水で汚れが落ちやすくなる","見た目の満足度が高い","初心者でも試しやすい"],"cons":["持続期間は製品差が大きい","下地処理で仕上がりが変わる","ムラにならない拭き取りが必要"],"usecases":["洗車後に10分で撥水を追加","旅行前に見た目を整える","雨の季節前に汚れ対策"],"faq_note":"持続期間よりも、施工しやすさと拭き取りやすさを重視すると初心者は失敗しにくい"},
    {"slug":"car-mattress","product":"車中泊エアマット","keyword":"車中泊 マット エアマット 段差","category":"車中泊","price":"¥7,980","target":"後席をフラットにして寝たい人","reason":"段差解消・厚さ・収納サイズなど、快眠に直結する比較ができる","specs":{"厚さ":"8〜12cm","設置":"後席/ラゲッジ","空気":"ポンプ付属モデルあり","収納":"折りたたみ"},"pros":["段差を減らして寝やすくなる","空気量で硬さを調整できる","キャンプにも使える","収納すれば普段の車を邪魔しない"],"cons":["空気入れが必要なモデルがある","車種ごとのサイズ確認が必要","冬は下からの冷え対策も必要"],"usecases":["後席を倒して車中泊","キャンプのテント内で使う","仮眠スペースを作る"],"faq_note":"厚さだけでなく、自分の車のフラット幅と収納サイズを測ってから選ぼう"},
    {"slug":"car-curtain","product":"車中泊サンシェード・カーテン","keyword":"車中泊 カーテン 遮光 サンシェード","category":"車中泊","price":"¥4,480","target":"朝日や外からの視線を遮りたい人","reason":"遮光・目隠し・断熱という3つの価値を説明できる","specs":{"機能":"遮光/目隠し","固定":"吸盤/磁石","対応":"車種別/汎用","収納":"折りたたみ"},"pros":["朝日で起きにくくなる","外からの視線を遮れる","断熱効果を補助できる","着脱が簡単"],"cons":["汎用品は隙間ができやすい","全窓分だと枚数が必要","吸盤の経年劣化に注意"],"usecases":["車中泊で朝まで眠る","休憩中に車内を隠す","夏の駐車で日差しを遮る"],"faq_note":"車種専用はフィット感が高いが、汎用品は窓サイズを測って隙間を確認しよう"},
    {"slug":"led-lantern","product":"充電式LEDランタン","keyword":"LEDランタン 充電式 車中泊","category":"車中泊","price":"¥3,980","target":"車内照明やキャンプ照明が欲しい人","reason":"明るさ・色温度・バッテリーなど、用途別の選び方を書きやすい","specs":{"明るさ":"1000lm級モデルあり","色":"白色/電球色","電源":"USB充電","機能":"無段階調光/防水"},"pros":["車内が明るくなる","電球色ならリラックスできる","モバイルバッテリー兼用モデルもある","災害時にも使える"],"cons":["明るすぎると眩しい","バッテリー容量を確認したい","防水性能は製品差がある"],"usecases":["車中泊で本を読む","キャンプの食事を照らす","停電時の室内灯にする"],"faq_note":"最大明るさだけでなく、電球色への切替と低輝度での点灯時間を見ると使いやすい"},
    {"slug":"hud-display","product":"後付けヘッドアップディスプレイ","keyword":"HUD 車 後付け ヘッドアップディスプレイ","category":"電子装備","price":"¥5,480","target":"速度確認の視線移動を減らしたい人","reason":"OBD/GPS方式の違いや表示項目を比較できる","specs":{"方式":"GPS/OBD","表示":"速度/回転数など","設置":"ダッシュボード","電源":"USB/OBD"},"pros":["視線移動を減らせる","速度表示が見やすい","後付けで導入できる","OBDなら車両情報も表示できる"],"cons":["昼間の反射対策が必要","OBDは車種適合がある","表示が多すぎると煩雑"],"usecases":["高速道路で速度を確認","旧車にデジタル表示を追加","燃費や水温を表示する"],"faq_note":"GPSは適合しやすく、OBDは情報が多い。車種適合と昼間の視認性を優先して選ぼう"},
]

HTML = Template(r"""<!DOCTYPE html><html lang="ja"><head><meta charset="UTF-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>$title</title><meta name="description" content="$reason">
<meta property="og:title" content="$title"><meta property="og:description" content="$reason"><meta property="og:type" content="article"><meta name="robots" content="index,follow">
$analytics
<style>:root{--accent:#06b6d4}*{box-sizing:border-box}body{margin:0;font-family:'Hiragino Kaku Gothic ProN','Meiryo',sans-serif;background:#f8fafc;color:#1e293b;line-height:1.85}header{background:linear-gradient(135deg,#0f172a,#1e3a5f);color:#fff;padding:48px 20px;text-align:center}header h1{font-size:28px;max-width:760px;margin:14px auto;line-height:1.45}.badge{background:var(--accent);color:#0f172a;padding:4px 12px;border-radius:999px;font-size:12px;font-weight:800}.container{max-width:860px;margin:0 auto;padding:20px}.card{background:#fff;border-radius:16px;padding:26px;margin:20px 0;box-shadow:0 6px 18px rgba(0,0,0,.07)}h2{font-size:21px;border-left:4px solid var(--accent);padding-left:10px}h3{font-size:17px}.product{display:flex;gap:22px;align-items:center;flex-wrap:wrap}.img{width:190px;height:150px;border-radius:12px;background:linear-gradient(135deg,#1e3a5f,#06b6d4);display:flex;align-items:center;justify-content:center;color:#fff;font-weight:800;text-align:center;padding:12px;font-size:13px}.price{font-size:26px;font-weight:800}.cta{display:inline-block;background:linear-gradient(135deg,#06b6d4,#3b82f6);color:#fff;text-decoration:none;font-weight:800;padding:13px 24px;border-radius:10px;margin-top:10px}table{width:100%;border-collapse:collapse;font-size:14px}th,td{border-bottom:1px solid #e2e8f0;padding:10px;text-align:left}th{background:#f1f5f9}ul{padding-left:22px}.note{background:#f8fafc;border-radius:10px;padding:12px;font-size:13px;color:#64748b}.faq details{border-bottom:1px solid #e2e8f0;padding:10px 0}.faq summary{font-weight:700;cursor:pointer}footer{text-align:center;color:#64748b;font-size:12px;padding:30px}@media(max-width:640px){header h1{font-size:22px}.card{padding:20px}}</style>$ui_css</head><body>
<header><span class="badge">$angle ｜ $category</span><h1>$title</h1><small>$date ｜ キーワード: $keyword ｜ 想定読者: $target</small></header>
<div class="container">
<div class="card"><b>🤖 AI編集部の企画メモ:</b> $reason。今回は「$angle」の切り口で、購入前に知りたい仕様・使い方・注意点を1ページにまとめました。</div>
<div class="card product"><div class="img">$product<br><small>公式画像はPA-API連携で挿入</small></div><div><h2>$product</h2><p class="price">$price<small> 税込目安</small></p><a class="cta" href="$url" target="_blank" rel="nofollow sponsored">Amazonで最新価格と在庫を見る →</a></div></div>
$toc
<div class="card"><h2 id="conclusion">結論：どんな人に向いている？</h2><p>$product は、特に <b>$target</b> に検討してほしいアイテムです。導入メリットは「$pros0」こと。一方で、$cons0 という点は購入前に確認しておきたいところです。</p><p>価格だけで決めるよりも、自分の車・使う頻度・設置場所に合うかを見ると失敗しにくくなります。以下では、仕様と使用シーンを具体的に整理します。</p></div>
<div class="card"><h2 id="specs">主要スペックと確認ポイント</h2><table>$specrows</table><p class="note">$faq_note</p></div>
<div class="card"><h2 id="reviews">レビュー傾向をAIが要約（オリジナル文章）</h2><p class="note">※他サイトの口コミ本文は転載していません。一般的な使用シーンと仕様から、評価されやすい点・注意点を編集部が整理しています。</p><h3>評価されやすいポイント</h3><ul>$proslist</ul><h3>購入前に注意したいポイント</h3><ul>$conslist</ul></div>
<div class="card"><h2 id="scenes">実際の使用シーン</h2>$usecasehtml</div>
<div class="card"><h2 id="selection">失敗しない選び方：5つのチェック</h2><ol><li><b>適合確認:</b> 自分の車・設置場所・サイズに合うかを最初に確認する。</li><li><b>使う頻度:</b> 毎日使うか、季節・緊急時だけかで性能と価格のバランスを決める。</li><li><b>設置・保管:</b> 配線、固定方法、使わない時の収納場所をイメージする。</li><li><b>ランニングコスト:</b> 電池、フィルター、消耗品、電気代など購入後の費用も見る。</li><li><b>最新情報:</b> 価格と仕様は変わるため、購入直前に販売ページで再確認する。</li></ol></div>
$extrasections
<div class="card"><h2 id="price">価格帯別の考え方</h2><table><tr><th>タイプ</th><th>向いている人</th><th>選び方</th></tr><tr><td>エントリー</td><td>まず試したい</td><td>基本機能と適合を優先</td></tr><tr><td>スタンダード</td><td>日常的に使いたい</td><td>耐久性と使いやすさを追加</td></tr><tr><td>プレミアム</td><td>頻度が高い・こだわりたい</td><td>高出力・高機能・保証を比較</td></tr></table></div>
<div class="card faq"><h2 id="faq">よくある質問</h2><details><summary>購入前に最初に確認することは？</summary><p>$faq_note</p></details><details><summary>高いモデルを選ぶべき？</summary><p>使用頻度が高い、安全に関わる、毎日の時間を短縮できる場合は上位モデルの価値が出やすいです。年数回だけなら基本機能を優先しても構いません。</p></details><details><summary>口コミの評価はどう読めばいい？</summary><p>星の数だけでなく、自分と同じ車種・用途で書かれているかを見るのがおすすめです。低評価の理由が自分の用途に関係ない場合もあります。</p></details><details><summary>設置や使い方が不安な場合は？</summary><p>配線・固定が必要な商品は、説明書の有無や取り付け動画、サポート体制を確認すると安心です。</p></details><details><summary>価格はいつ変わる？</summary><p>セールや在庫状況で変動します。表示価格は目安なので、購入前に最新価格を確認してください。</p></details></div>
<div class="card"><h2 id="summary">まとめ</h2><p>$product を検討するなら、まずは適合と使用シーンを確認し、次に価格と保証を比較する順番がおすすめです。$target にとって、費用対効果の高い選択肢になる可能性があります。</p><a class="cta" href="$url" target="_blank" rel="nofollow sponsored">Amazonで最安値と最新レビューをチェック →</a></div>
<footer>※当サイトはアフィリエイト広告を利用しています。Amazonアソシエイトとして適格販売により収入を得ています。<br>AutoSite Factory 自動生成 $date / $slug</footer></div></body></html>""")

def amazon_url(keyword):
    return f"https://www.amazon.co.jp/s?k={urllib.parse.quote(keyword)}&tag={TAG}"

DEFAULT_UI = {"theme":"light", "accent":"#06b6d4", "layout":"cards", "font_size":"normal", "cta":"normal", "show_toc":False}

def ui_settings(request, candidate=None):
    """自由記述のUI要望を、許可済みのデザイン設定だけに変換する。"""
    settings = DEFAULT_UI.copy()
    text = request.lower()
    if any(k in text for k in ["ダーク", "暗い", "dark"]): settings["theme"] = "dark"
    if any(k in text for k in ["ライト", "明るい", "light"]): settings["theme"] = "light"
    colors = {"オレンジ":"#f97316", "橙":"#f97316", "赤":"#ef4444", "レッド":"#ef4444", "青":"#3b82f6", "ブルー":"#3b82f6", "緑":"#22c55e", "グリーン":"#22c55e", "紫":"#8b5cf6", "ピンク":"#ec4899", "黄":"#eab308", "シアン":"#06b6d4"}
    for keyword, color in colors.items():
        if keyword.lower() in text: settings["accent"] = color
    match = re.search(r"#[0-9a-fA-F]{6}", request)
    if match: settings["accent"] = match.group(0).lower()
    if "シンプル" in request: settings["layout"] = "simple"
    if "カード" in request: settings["layout"] = "cards"
    if "コンパクト" in request: settings["layout"] = "compact"
    if any(k in request for k in ["文字小さ", "文字を小さ", "フォント小さ"]): settings["font_size"] = "small"
    if any(k in request for k in ["文字大き", "文字を大き", "大きい文字", "フォント大き", "文字は大きめ"]): settings["font_size"] = "large"
    if ("ボタン" in request or "cta" in text) and any(k in request for k in ["目立", "大き", "強調"]): settings["cta"] = "large"
    if "目次" in request:
        settings["show_toc"] = not any(k in request for k in ["目次なし", "目次不要", "目次は不要", "目次を消", "目次を削除", "目次を非表示"])
    if isinstance(candidate, dict):
        allowed = {"theme":{"light","dark"}, "layout":{"cards","simple","compact"}, "font_size":{"small","normal","large"}, "cta":{"normal","large"}}
        for key, values in allowed.items():
            value = candidate.get(key)
            if isinstance(value, str) and value in values: settings[key] = value
        accent = candidate.get("accent")
        if isinstance(accent, str) and re.fullmatch(r"#[0-9a-fA-F]{6}", accent): settings["accent"] = accent.lower()
        if isinstance(candidate.get("show_toc"), bool): settings["show_toc"] = candidate["show_toc"]
    return settings

def build_ui_assets(settings, enabled):
    """手動指定時だけCSSと目次を付与。定期生成では両方とも空。"""
    if not enabled: return "", ""
    accent = settings["accent"]
    r, g, b = (int(accent[i:i+2], 16) for i in (1, 3, 5))
    button_text = "#0f172a" if (0.299*r + 0.587*g + 0.114*b) > 150 else "#ffffff"
    rules = [f":root{{--accent:{accent}}}.cta{{background:var(--accent);color:{button_text}}}.badge{{color:{button_text}}}"]
    if settings["theme"] == "dark":
        rules.append("body{background:#0f172a;color:#e2e8f0}.card{background:#1e293b;box-shadow:0 6px 18px rgba(0,0,0,.3)}.note{background:#0f172a;color:#cbd5e1}th{background:#334155}th,td,.faq details{border-bottom-color:#475569}footer{color:#94a3b8}")
    if settings["layout"] == "simple": rules.append(".card{border-radius:6px;box-shadow:none;border:1px solid rgba(148,163,184,.45)}")
    if settings["layout"] == "compact": rules.append(".card{padding:16px;margin:12px 0}")
    if settings["font_size"] == "large": rules.append("body{font-size:18px}")
    if settings["font_size"] == "small": rules.append("body{font-size:15px}")
    if settings["cta"] == "large": rules.append(".cta{font-size:18px;padding:17px 28px;box-shadow:0 5px 14px rgba(0,0,0,.22)}")
    toc = ""
    if settings["show_toc"]:
        toc = '<div class="card toc"><h2 id="toc">目次</h2><ol><li><a href="#conclusion">結論</a></li><li><a href="#specs">主要スペック</a></li><li><a href="#reviews">レビュー傾向</a></li><li><a href="#scenes">使用シーン</a></li><li><a href="#selection">選び方</a></li><li><a href="#price">価格帯</a></li><li><a href="#faq">よくある質問</a></li><li><a href="#summary">まとめ</a></li></ol></div>'
    return "<style>" + "".join(rules) + "</style>", toc

def render_extra_sections(p):
    """文章量指定の追加本文を、HTMLエスケープして安全に挿入する。"""
    sections = p.get("extra_sections", [])
    if not isinstance(sections, list): return ""
    out = []
    for i, section in enumerate(sections[:8], 1):
        if not isinstance(section, dict): continue
        heading = html_lib.escape(str(section.get("heading", ""))[:200]).strip()
        body = html_lib.escape(str(section.get("body", ""))[:12000]).strip()
        if heading and body:
            out.append(f'<div class="card"><h2 id="extra-{i}">{heading}</h2><p>{body}</p></div>')
    return "\n".join(out)

def render(p, angle, date, ui_request=""):
    title = f"【{angle}】{p['product']}のおすすめポイントと注意点｜{p['keyword']}"
    usecasehtml = "".join(f"<h3>シーン{i}: {u}</h3><p>この場面では、{p['pros'][i % len(p['pros'])]}という利点が活きます。ただし{p['cons'][i % len(p['cons'])]}点も踏まえて、事前に使い方を確認しておくと安心です。</p>" for i, u in enumerate(p["usecases"], 1))
    ui_css, toc = build_ui_assets(ui_settings(ui_request, p.get("ui")), bool(ui_request))
    return HTML.substitute(
        ui_css=ui_css, toc=toc, extrasections=render_extra_sections(p),
        title=title, reason=p["reason"], angle=angle, category=p["category"], date=date,
        keyword=p["keyword"], target=p["target"], product=p["product"], price=p["price"],
        url=amazon_url(p["keyword"] + " " + p["product"]), slug=p["slug"] + "-" + angle,
        pros0=p["pros"][0], cons0=p["cons"][0], faq_note=p["faq_note"],
        specrows="".join(f"<tr><th>{k}</th><td>{v}</td></tr>" for k, v in p["specs"].items()),
        proslist="".join(f"<li>{x}</li>" for x in p["pros"]),
        conslist="".join(f"<li>{x}</li>" for x in p["cons"]), usecasehtml=usecasehtml,
        analytics=head_snippets(),
    )

def try_llm(date, custom_request="", ui_request="", length_request=""):
    """Geminiは公式generateContent、OpenAI等はchat/completionsを使用。手動テーマ・UI・文章量に対応。"""
    key = os.environ.get("LLM_API_KEY", "").strip()
    if not key:
        return None
    base = os.environ.get("LLM_API_BASE", "https://api.openai.com/v1").strip()
    model = os.environ.get("LLM_API_MODEL", "gpt-4o-mini").strip()
    prompt = """ガジェット×車のアフィリエイト記事を1本企画してください。著作権のある口コミ転載は禁止。JSONのみで返答。
{"product":"商品名","keyword":"検索キーワード","category":"分類","price":"価格目安","target":"想定読者","reason":"企画理由","specs":{"項目":"値"},"pros":["利点4つ"],"cons":["注意点3つ"],"usecases":["使用シーン3つ"],"faq_note":"選び方の注意","extra_sections":[],"ui":{}}
季節は""" + date + "。重複しにくい具体的な商品ジャンルで。"
    if custom_request:
        prompt += (
            "\n\n今回は以下のユーザー要望を最優先し、指定された商品ジャンル・用途・季節に沿った記事を企画してください。"
            "要望と無関係な商品には替えないでください。\nユーザー要望: " + custom_request[:2000]
        )
    if ui_request:
        prompt += (
            "\n\n手動生成ページへのUI要望を解析し、JSONのuiに反映してください。"
            "themeはlight/dark、layoutはcards/simple/compact、font_sizeはsmall/normal/large、"
            "ctaはnormal/large、accentは#RRGGBB、show_tocはtrue/falseだけを使用。"
            "要望されていない項目は既定値のままにし、CSSやJavaScriptは生成しないでください。\nUI要望: " + ui_request[:1000]
        )
    if length_request:
        prompt += (
            "\n\n文章量の目安: " + length_request[:100] +
            "。長めの指定ではextra_sectionsに既存内容と重複しない解説を2〜6個追加し、"
            "各要素を{\"heading\":\"見出し\",\"body\":\"具体的でオリジナルな本文\"}にしてください。"
            "短めの指定ではextra_sectionsを空にし、各項目を簡潔にしてください。"
        )
    is_gemini = "generativelanguage.googleapis.com" in base or model.startswith("gemini")
    models = [model]
    if is_gemini:
        # 終了した旧モデルがSecretsに残っていても、現在のFlashへ自動で切り替える
        models = [model] if model.startswith("gemini") else []
        models += [m for m in ["gemini-3.8-flash", "gemini-flash-latest"] if m not in models]
    last_error = ""
    max_attempts = 3
    for current_model in models:
        for attempt in range(1, max_attempts + 1):
            retryable = False
            try:
                if is_gemini:
                    url = "https://generativelanguage.googleapis.com/v1beta/models/" + current_model + ":generateContent"
                    payload = json.dumps({"contents":[{"parts":[{"text":prompt}]}],"generationConfig":{"temperature":0.8,"responseMimeType":"application/json"}}).encode()
                    req = urllib.request.Request(url, data=payload, headers={"Content-Type":"application/json","x-goog-api-key":key})
                else:
                    url = base.rstrip("/") + "/chat/completions"
                    payload = json.dumps({"model":current_model,"messages":[{"role":"user","content":prompt}],"temperature":0.8}).encode()
                    req = urllib.request.Request(url, data=payload, headers={"Content-Type":"application/json","Authorization":"Bearer "+key})
                with urllib.request.urlopen(req, timeout=120) as res:
                    data = json.loads(res.read().decode())
                if is_gemini:
                    text = data["candidates"][0]["content"]["parts"][0]["text"]
                else:
                    text = data["choices"][0]["message"]["content"]
                text = text.strip().removeprefix("```json").removeprefix("```").removesuffix("```").strip()
                p = json.loads(text)
                # 手動で同日に複数生成しても既存記事を上書きしない
                p["slug"] = "llm-" + datetime.datetime.now().strftime("%Y%m%d-%H%M%S")
                print("LLM generated with", current_model, ":", p.get("product"))
                return p
            except urllib.error.HTTPError as e:
                last_error = f"HTTP {e.code}: " + e.read().decode(errors="replace")[:500]
                retryable = e.code in (429, 500, 502, 503, 504)
            except Exception as e:
                last_error = str(e)
                retryable = isinstance(e, (TimeoutError, ConnectionError, urllib.error.URLError))
            print("LLM attempt failed:", current_model, f"({attempt}/{max_attempts})", last_error)
            if retryable and attempt < max_attempts:
                wait = 15 * attempt
                print(f"Temporary API error. Retrying in {wait} seconds...")
                time.sleep(wait)
            else:
                break
    print("LLM failed, fallback:", last_error)
    return None

def head_snippets():
    # Vercel Web Analyticsは常時、GA4/ClarityはID設定時だけ有効
    out = '<script>window.va=window.va||function(){(window.vaq=window.vaq||[]).push(arguments)}</script><script defer src="/_vercel/insights/script.js"></script>'
    if GA4_ID:
        out += f'<script async src="https://www.googletagmanager.com/gtag/js?id={GA4_ID}"></script><script>window.dataLayer=window.dataLayer||[];function gtag(){{dataLayer.push(arguments)}}gtag("js",new Date());gtag("config","{GA4_ID}");</script>'
    if CLARITY_ID:
        out += f'<script>(function(c,l,a,r,i,t,y){{c[a]=c[a]||function(){{(c[a].q=c[a].q||[]).push(arguments)}};t=l.createElement(r);t.async=1;t.src="https://www.clarity.ms/tag/"+i;y=l.getElementsByTagName(r)[0];y.parentNode.insertBefore(t,y)}})(window,document,"clarity","script","{CLARITY_ID}");</script>'
    return out

def is_article_filename(name):
    return bool(re.fullmatch(r"\d{4}-\d{2}-\d{2}_.+\.html", name))

def page_url(name):
    return SITE_URL + "/" if name == "index.html" else SITE_URL + "/" + urllib.parse.quote(name)

SITE_NAV = '<nav class="site-nav" aria-label="サイトメニュー"><a class="site-brand" href="/">AutoSite Factory</a><div class="site-links"><a href="/list.html">記事一覧</a><a href="/about.html">サイトについて</a><a href="/editorial.html">編集方針</a><a href="/contact.html">お問い合わせ</a></div></nav>'
SITE_FOOTER_NAV = '<nav class="site-footer-nav" aria-label="フッターメニュー"><a href="/about.html">運営者情報</a><a href="/privacy.html">プライバシーポリシー</a><a href="/editorial.html">編集方針</a><a href="/contact.html">お問い合わせ</a></nav>'
COMMON_STYLE = """<style id="site-common-style">
.site-nav{background:#0f172a;padding:14px 20px;display:flex;align-items:center;justify-content:space-between;gap:16px;flex-wrap:wrap}.site-brand{color:#fff!important;font-weight:800;text-decoration:none}.site-links{display:flex;gap:16px;flex-wrap:wrap}.site-links a{color:#e2e8f0;text-decoration:none;font-size:14px}.site-links a:hover{text-decoration:underline}.site-footer-nav{display:flex;justify-content:center;gap:14px;flex-wrap:wrap;margin-bottom:12px}.site-footer-nav a{color:var(--accent,#06b6d4);text-decoration:none}.container{max-width:860px;margin:0 auto;padding:20px}.related-posts{margin:24px 0;padding:20px 24px;background:rgba(100,116,139,.1);border-radius:14px}.related-posts h2{font-size:20px}.related-posts li{margin:10px 0}.related-posts a{text-decoration:none}.related-posts a:hover{text-decoration:underline}.list-card{background:#fff;border-radius:14px;padding:20px;margin:14px 0;box-shadow:0 4px 14px rgba(0,0,0,.06)}.list-card h2{font-size:19px;border:0;padding:0;margin:6px 0}.list-card a{color:#1e293b;text-decoration:none}.list-card p{color:#64748b;font-size:14px;margin:8px 0}.category-label{color:#0891b2;font-size:12px;font-weight:800}.prose{background:#fff;border-radius:16px;padding:28px;margin-top:24px;margin-bottom:24px;box-shadow:0 5px 18px rgba(0,0,0,.06)}.prose h2{font-size:21px;margin-top:28px}.prose li{margin:8px 0}.contact-button{display:inline-block;background:#0891b2;color:#fff;padding:12px 20px;border-radius:10px;text-decoration:none;font-weight:700}@media(max-width:640px){.site-nav{align-items:flex-start}.site-links{gap:10px}.site-links a{font-size:12px}.prose{padding:20px}}
</style>"""
PAGE_BASE_STYLE = "<style>body{margin:0;background:#f8fafc;color:#1e293b;font-family:'Hiragino Kaku Gothic ProN','Meiryo',sans-serif;line-height:1.85}footer{text-align:center;color:#64748b;font-size:12px;padding:26px}h1{line-height:1.5}</style>"

STATIC_PAGES = {
    "about.html": {
        "title":"このサイトについて・運営者情報",
        "description":"AutoSite Factoryの目的、運営方針、広告掲載についての案内です。",
        "body":"""<h1>このサイトについて</h1><p>AutoSite Factoryは、ガジェットと車用品を中心に、購入前に知りたい仕様・使用シーン・注意点を分かりやすく整理するサイトです。</p><h2>運営者情報</h2><p>運営：AutoSite Factory編集部</p><p>お問い合わせは<a href="/contact.html">お問い合わせページ</a>から受け付けています。</p><h2>記事の制作について</h2><p>企画と本文作成にはAIを使用し、テンプレートと生成された情報を組み合わせて公開しています。全商品を運営者が購入・検証しているわけではなく、実際に使用していない商品を「自分で使った」と紹介することはありません。</p><h2>広告について</h2><p>当サイトはアフィリエイト広告を利用しています。Amazonアソシエイトとして、適格販売により収入を得ています。リンクの遷移先で価格・仕様・在庫を確認してください。</p>"""
    },
    "privacy.html": {
        "title":"プライバシーポリシー",
        "description":"アクセス解析、広告リンク、問い合わせ情報の取り扱いについての方針です。",
        "body":"""<h1>プライバシーポリシー</h1><h2>アクセス解析</h2><p>当サイトはVercel Web Analyticsを利用し、訪問者数・ページビュー・参照元などを確認します。サイト改善のために使用し、個人を特定する目的では使用しません。</p><h2>広告・アフィリエイトリンク</h2><p>Amazonなどの外部サービスへのリンクを設置しています。遷移先での情報の取り扱いは、各サービスのプライバシーポリシーをご確認ください。</p><h2>お問い合わせ</h2><p>お問い合わせはGitHub Issuesで受け付けます。投稿内容は公開されるため、個人情報・パスワード・決済情報などは記載しないでください。</p><h2>ポリシーの更新</h2><p>利用サービスや広告配信の変更に応じて、このページを更新します。新しい広告配信サービスを追加する場合は、その内容を追記します。</p>"""
    },
    "editorial.html": {
        "title":"編集方針・レビューの考え方",
        "description":"AIを使った記事制作、口コミの扱い、商品情報の確認に関する編集方針です。",
        "body":"""<h1>編集方針</h1><h2>読者に伝えること</h2><p>商品の利点だけでなく、適合条件・設置場所・ランニングコスト・注意点も紹介し、購入前の判断材料を整理します。</p><h2>オリジナル文章と口コミ</h2><p>他サイトのレビュー本文を無断転載しません。実際の口コミを収録していない記事では、仕様や使用シーンから分かる傾向として説明します。</p><h2>商品情報の正確性</h2><p>価格・仕様・対応機種は変更される場合があります。AI生成情報には誤りが含まれる可能性があるため、購入前に販売ページやメーカー情報を確認してください。誤りを見つけた場合はお問い合わせください。</p><h2>広告との関係</h2><p>広告収入を得る場合がありますが、商品の適合性や注意点を意図的に隠さない編集を心がけます。</p>"""
    },
    "contact.html": {
        "title":"お問い合わせ",
        "description":"記事の修正依頼やサイトへのお問い合わせ方法です。",
        "body":"""<h1>お問い合わせ</h1><p>記事内容の誤り、リンク切れ、サイトの改善要望などはGitHub Issuesで受け付けています。</p><p><a class="contact-button" href="https://github.com/nsrk112316-arch/autosite-factory/issues/new" target="_blank" rel="noopener">GitHubでお問い合わせを作成</a></p><h2>ご注意</h2><ul><li>GitHubアカウントが必要です。</li><li>投稿内容は公開されます。</li><li>氏名・住所・メールアドレス・パスワードなどの個人情報は書かないでください。</li></ul><p>商品の最終的な仕様・価格・返品条件については、販売元にもご確認ください。</p>"""
    }
}

def create_static_pages():
    for name, page in STATIC_PAGES.items():
        title = html_lib.escape(page["title"])
        description = html_lib.escape(page["description"], quote=True)
        canonical = page_url(name)
        content = (f'<!DOCTYPE html><html lang="ja"><head><meta charset="UTF-8"><meta name="viewport" content="width=device-width,initial-scale=1">'
                   f'<title>{title}</title><meta name="description" content="{description}">'
                   f'<meta property="og:title" content="{title}"><meta property="og:description" content="{description}"><meta property="og:type" content="website">'
                   f'<meta property="og:url" content="{canonical}"><link rel="canonical" href="{canonical}">'
                   + head_snippets() + COMMON_STYLE + PAGE_BASE_STYLE + '</head><body>' + SITE_NAV
                   + f'<main class="container"><article class="prose">{page["body"]}</article></main>'
                   + f'<footer>{SITE_FOOTER_NAV}<p>© {datetime.date.today().year} AutoSite Factory</p></footer></body></html>')
        with open(name, "w", encoding="utf-8") as f: f.write(content)

def article_metadata(name):
    with open(name, encoding="utf-8") as f: content = f.read()
    def extract(pattern):
        match = re.search(pattern, content, re.S)
        return html_lib.unescape(match.group(1)).strip() if match else ""
    title = extract(r"<title>(.*?)</title>") or name
    description = extract(r'<meta name="description" content="(.*?)">')
    badge = extract(r'<span class="badge">(.*?)</span>')
    category = badge.split("｜")[-1].strip() if badge else "その他"
    return {"name":name, "title":title, "description":description, "category":category, "date":name[:10]}

def related_posts_html(current_name, metas):
    current = next((x for x in metas if x["name"] == current_name), None)
    candidates = [x for x in metas if x["name"] != current_name]
    if current:
        candidates = sorted(candidates, key=lambda x: x["category"] != current["category"])
    items = []
    for item in candidates[:3]:
        items.append(f'<li><a href="./{urllib.parse.quote(item["name"])}">{html_lib.escape(item["title"])}</a><br><small>{html_lib.escape(item["category"])} ｜ {item["date"]}</small></li>')
    return '<section class="related-posts"><h2>関連記事</h2><ul>' + "".join(items) + '</ul></section>' if items else ""

def build_list_page(files):
    metas = [article_metadata(name) for name in files]
    groups = {}
    for item in metas: groups.setdefault(item["category"], []).append(item)
    sections = []
    for i, (category, items) in enumerate(groups.items(), 1):
        cards = []
        for item in items:
            cards.append(f'<article class="list-card"><span class="category-label">{html_lib.escape(item["category"])} ｜ {item["date"]}</span><h2><a href="./{urllib.parse.quote(item["name"])}">{html_lib.escape(item["title"])}</a></h2><p>{html_lib.escape(item["description"])}</p></article>')
        sections.append(f'<section id="category-{i}"><h2>{html_lib.escape(category)}</h2>' + "".join(cards) + '</section>')
    canonical = page_url("list.html")
    content = ('<!DOCTYPE html><html lang="ja"><head><meta charset="UTF-8"><meta name="viewport" content="width=device-width,initial-scale=1">'
               '<title>ガジェット＆車用品の記事一覧｜AutoSite Factory</title><meta name="description" content="ガジェットと車用品の比較・選び方・使用シーンをカテゴリ別に掲載しています。">'
               f'<meta property="og:url" content="{canonical}"><link rel="canonical" href="{canonical}">'
               + head_snippets() + COMMON_STYLE + PAGE_BASE_STYLE + '</head><body>' + SITE_NAV
               + f'<main class="container"><h1>記事一覧</h1><p>ガジェット＆車用品の記事をカテゴリ別に掲載。現在 {len(files)} 件。</p><p><a href="/">最新記事を読む →</a></p>' + "".join(sections) + '</main>'
               + f'<footer>{SITE_FOOTER_NAV}<p>毎日09:00 JST頃に自動更新</p></footer></body></html>')
    with open("list.html", "w", encoding="utf-8") as f: f.write(content)

def productionize_site(files, latest_filename=None):
    """全ページに共通導線・計測・正規URLを付与し、SEOファイルを更新。"""
    snippets = head_snippets()
    metas = [article_metadata(name) for name in files]
    today = datetime.date.today().isoformat()
    for name in files + ["index.html", "list.html"] + list(STATIC_PAGES):
        if not os.path.exists(name): continue
        with open(name, encoding="utf-8") as f: h = f.read()
        original = h
        canonical_name = latest_filename if name == "index.html" and latest_filename else name
        canonical = page_url(canonical_name)
        canonical_tag = f'<link rel="canonical" href="{canonical}">'
        og_url_tag = f'<meta property="og:url" content="{canonical}">'
        if 'rel="canonical"' in h:
            h = re.sub(r'<link rel="canonical"[^>]*>', canonical_tag, h, count=1)
        elif "</head>" in h:
            h = h.replace("</head>", canonical_tag + "\n</head>", 1)
        if 'property="og:url"' in h:
            h = re.sub(r'<meta property="og:url"[^>]*>', og_url_tag, h, count=1)
        elif "</head>" in h:
            h = h.replace("</head>", og_url_tag + "\n</head>", 1)
        if "_vercel/insights/script.js" not in h and "</head>" in h:
            h = h.replace("</head>", snippets + "\n</head>", 1)
        if 'id="site-common-style"' not in h and "</head>" in h:
            h = h.replace("</head>", COMMON_STYLE + "\n</head>", 1)
        if 'class="site-nav"' not in h:
            h = re.sub(r"<body[^>]*>", lambda match: match.group(0) + SITE_NAV, h, count=1)
        if 'class="site-footer-nav"' not in h:
            if "</footer>" in h: h = h.replace("</footer>", SITE_FOOTER_NAV + "</footer>", 1)
            elif "</body>" in h: h = h.replace("</body>", SITE_FOOTER_NAV + "</body>", 1)
        if name in files or name == "index.html":
            current_name = latest_filename if name == "index.html" and latest_filename else name
            related = related_posts_html(current_name, metas)
            if 'class="related-posts"' in h:
                h = re.sub(r'<section class="related-posts">.*?</section>', related, h, count=1, flags=re.S)
            elif related and "<footer>" in h:
                h = h.replace("<footer>", related + "<footer>", 1)
        if h != original:
            with open(name, "w", encoding="utf-8") as f: f.write(h)
    sitemap_names = ["list.html"] + list(STATIC_PAGES) + files
    entries = []
    for name in sitemap_names:
        lastmod = name[:10] if is_article_filename(name) else today
        entries.append(f"<url><loc>{page_url(name)}</loc><lastmod>{lastmod}</lastmod></url>")
    with open("sitemap.xml", "w", encoding="utf-8") as f:
        f.write('<?xml version="1.0" encoding="UTF-8"?><urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">' + "\n".join(entries) + "</urlset>")
    with open("robots.txt", "w", encoding="utf-8") as f:
        f.write("User-agent: *\nAllow: /\nSitemap: " + SITE_URL + "/sitemap.xml\n")
    with open("404.html", "w", encoding="utf-8") as f:
        f.write("<!DOCTYPE html><html lang='ja'><head><meta charset='utf-8'><meta name='viewport' content='width=device-width'><meta name='robots' content='noindex'><title>ページが見つかりません</title></head><body style='font-family:sans-serif;text-align:center;padding:60px'><h1>404</h1><p>ページが見つかりませんでした。</p><a href='/'>最新記事へ</a> | <a href='/list.html'>記事一覧へ</a> | <a href='/contact.html'>リンク切れを報告</a></body></html>")

def unique_article_filename(date, slug, angle):
    """同じ秒に複数回生成しても、既存の記事を上書きしないファイル名を返す。"""
    suffix = ANGLES.index(angle) if angle in ANGLES else "ai"
    base = f"{date}_{slug}-{suffix}"
    filename = base + ".html"
    number = 2
    while os.path.exists(filename):
        filename = f"{base}-{number}.html"
        number += 1
    return filename

def main():
    today = datetime.date.today().isoformat()
    custom_request = os.environ.get("CUSTOM_REQUEST", "").strip()[:2000]
    custom_ui_request = os.environ.get("CUSTOM_UI_REQUEST", "").strip()[:1000]
    custom_length_request = os.environ.get("CUSTOM_LENGTH_REQUEST", "").strip()[:100]
    p = try_llm(today, custom_request, custom_ui_request, custom_length_request)
    if (custom_request or custom_length_request) and not p:
        raise RuntimeError("要望記事を生成できませんでした。LLM_API_KEYとGenerate one LPのログを確認してください。無関係なテンプレート記事は公開していません。")
    if p:
        angle = "リクエスト企画" if (custom_request or custom_ui_request or custom_length_request) else "AI企画"
    else:
        # A: 100通りを日替わりで巡回（約3か月は同じ組み合わせが出ない）
        day = datetime.date.today().toordinal()
        idx = day % (len(PRODUCTS) * len(ANGLES))
        p = dict(PRODUCTS[idx // len(ANGLES)])
        angle = ANGLES[idx % len(ANGLES)]
        if custom_ui_request:
            p["slug"] += "-custom-ui-" + datetime.datetime.now().strftime("%Y%m%d-%H%M%S")
        print("Template generated:", p["product"], angle)
    html = render(p, angle, today, custom_ui_request)
    filename = unique_article_filename(today, p["slug"], angle)
    with open(filename, "w", encoding="utf-8") as f: f.write(html)
    with open("index.html", "w", encoding="utf-8") as f: f.write(html)
    # 日付付き記事だけを一覧化。確認ファイル・固定ページは記事として扱わない
    create_static_pages()
    files = sorted((x for x in os.listdir(".") if is_article_filename(x)), reverse=True)
    build_list_page(files)
    productionize_site(files, filename)
    print("Generated:", filename)

if __name__ == "__main__":
    main()
