# KOKORO LOTTERY — Japan Lottery Analytics

「おもしろい ＝ たのしい ＝ こころおどる ＝ あたり！」

日本の宝くじを楽しみながら分析する、Streamlit製のダッシュボードです。

## 主な機能
- ロト7・ロト6・ミニロト・ビンゴ5・ナンバーズ3・ナンバーズ4の履歴CSV読込
- 数字別出現頻度、奇数・偶数の構成グラフ
- ランダム／過去頻度を参考にした予想候補生成（各1〜20口）
- 予想番号と当せん番号の照合
- 高額当せん売り場CSVの検索・地図表示
- CSVテンプレートのダウンロード

## 起動方法

```bash
python -m venv .venv
# Windows: .venv\Scripts\activate
# macOS/Linux:
source .venv/bin/activate

pip install -r requirements.txt
streamlit run app.py
```

## GitHubへ登録
1. GitHubで新しい空のリポジトリ `kokoro-lottery` を作成
2. このフォルダのファイルをアップロード、または次を実行

```bash
git init
git add .
git commit -m "Initial KOKORO LOTTERY app"
git branch -M main
git remote add origin https://github.com/YOUR-USERNAME/kokoro-lottery.git
git push -u origin main
```

## Streamlit Community Cloudで公開
GitHubにpush後、Streamlit Community Cloudでリポジトリを選び、Main file pathを `app.py` にしてDeployします。

## CSV形式

### draws.csv
必須列:
`lottery_type,draw_no,draw_date,numbers`

例:
```csv
lottery_type,draw_no,draw_date,numbers,bonus_numbers
ロト6,1,2000-10-05,3 11 18 26 34 41,7
```

### shops.csv
推奨列:
`shop_name,prefecture,address,lottery_name,prize,draw_date,latitude,longitude,source_url`

出典URL・取得日を管理し、公式発表と照合したデータを登録してください。

## 現時点の制約
- 当せん履歴・売り場データは自動収集しません。CSVで読み込む設計です。
- 公式サイトの自動取得は、利用規約・アクセス制限・データ形式を確認して別途実装が必要です。
- ジャンボ、普通くじ、スクラッチ、クイックワン等は商品ごとに方式が異なり、ロトの数字頻度分析には混ぜません。
- ビンゴ5の数字枠ルールは公式仕様を確認して、枠別データモデルへ拡張してください。
- 予想候補は娯楽目的です。過去頻度による重み付けは次回当せん確率を上げません。
