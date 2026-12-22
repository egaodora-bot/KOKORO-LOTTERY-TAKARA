# KOKORO LOTTERY: 公式データ自動チェック（安全な初期版）

## この追加機能で行うこと
- GitHub Actionsを毎日1回実行し、みずほ銀行の公式当せん番号ページ6種類にアクセスできるか確認
- 公式ページのタイトル・結果関連ラベルを確認
- `data/official_sync_status.json` に確認日時と各ページの状態を保存
- 結果データは未検証のまま取り込まない（誤った数字を統計に混ぜない）

## 追加方法
リポジトリのルートに、ZIP内の以下をそのままアップロードしてください。
- `.github/workflows/official-lottery-sync.yml`
- `scripts/check_official_results.py`
- `scripts/requirements.txt`
- `data/official_draws.json`
- `data/official_sync_status.json`

既存ファイルを削除・上書きしないでください。`data/` が既にある場合は、中の既存CSVを残してJSONファイルだけ追加してください。

## 初回実行
1. GitHubリポジトリの Actions タブを開く
2. 左側の `Check official lottery results` を選ぶ
3. `Run workflow` → `Run workflow` を押す
4. 実行ログを確認する
5. 成功したら `data/official_sync_status.json` が更新されます

毎日の自動実行はUTC 12:00（日本時間21:00）です。GitHub Actionsのスケジュール実行は混雑等で遅延する場合があります。

## 重要：これはまだ「当せん番号の自動取り込み」ではありません
公式ページは確認できますが、HTMLの実際の構造・過去月ページの仕様・利用条件を検証せずに数字を抜き出すと、誤った数字を登録する危険があります。この初期版はページの到達性と構造確認だけを行い、当せん番号を推測して保存しません。

次の段階では、GitHub Actionsのログと公式ページの実際のHTML構造を確認し、各くじの回号・抽せん日・本数字・ボーナス数字を検証する専用パーサーを追加します。普通くじ（ジャンボ等）は数字選択式とは別形式なので別工程です。

## 公式情報
- みずほ銀行 当せん番号案内: https://www.mizuhobank.co.jp/takarakuji/check/index.html
- 宝くじ公式サイト 当せん番号の確認方法: https://www.takarakuji-official.jp/check/howto.html

公式サイトの利用条件・アクセスルールを確認し、アクセス頻度を増やさないでください。
