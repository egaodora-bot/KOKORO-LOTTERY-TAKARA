import streamlit as st
import pandas as pd
import plotly.express as px
from pathlib import Path
from lottery_core import (
    LOTTERY_CONFIG, load_draws, normalize_draws, frequency_table,
    make_predictions, compare_prediction, load_shops
)

st.set_page_config(page_title="KOKORO LOTTERY", page_icon="🎯", layout="wide")
st.markdown("""
<style>
.block-container {padding-top: 1.4rem; max-width: 1400px;}
.hero {padding: 1.5rem; border-radius: 18px; background: linear-gradient(120deg,#101c2c,#183b4b); color:white;}
.hero h1 {color:#72e5b5; margin:0;}
.hero p {color:#d4e4ed; margin:.4rem 0 0;}
.small-note {color:#778; font-size:.85rem;}
</style>
""", unsafe_allow_html=True)

st.markdown('<div class="hero"><h1>心おどる KOKORO LOTTERY</h1><p>おもしろい ＝ たのしい ＝ こころおどる ＝ あたり！</p><p>Japan Lottery Analytics</p></div>', unsafe_allow_html=True)
st.caption("統計を楽しむための分析ツールです。過去の出現傾向は次回の当せんを保証せず、抽せん確率を高めるものではありません。")

with st.sidebar:
    st.header("⚙️ データ設定")
    uploaded = st.file_uploader("当せん履歴CSVを読み込む", type=["csv"])
    if uploaded:
        draws_raw = pd.read_csv(uploaded)
    else:
        draws_raw = load_draws()
    draws = normalize_draws(draws_raw)
    shops_file = st.file_uploader("売り場実績CSV（任意）", type=["csv"], key="shops")
    shops = load_shops(pd.read_csv(shops_file)) if shops_file else load_shops()
    st.divider()
    page = st.radio("メニュー", [
        "総合ダッシュボード", "数字統計分析", "予想番号メーカー",
        "当せん結果の照合", "高額当せん売り場", "データ管理・使い方"
    ])

st.title(page)

if page == "総合ダッシュボード":
    c1,c2,c3 = st.columns(3)
    c1.metric("読み込み抽せん数", f"{len(draws):,}")
    c2.metric("売り場データ件数", f"{len(shops):,}")
    c3.metric("分析対象", f"{draws['lottery_type'].nunique() if not draws.empty else 0} 種類")
    st.subheader("宝くじラインアップ")
    lineup = pd.DataFrame([
        ["ロト7","数字選択式","1〜37から7個"],["ロト6","数字選択式","1〜43から6個"],
        ["ミニロト","数字選択式","1〜31から5個"],["ビンゴ5","数字選択式","8マス"],
        ["ナンバーズ3","数字選択式","3桁"],["ナンバーズ4","数字選択式","4桁"],
        ["ジャンボ","普通くじ","組・番号・等級"],["通常宝くじ","普通くじ","商品ごとの方式"],
        ["地域自治宝くじ","普通くじ","商品ごとの方式"],["スクラッチ","削るくじ","商品ごとの当せん設計"],
        ["クイックワン","インターネット専用","ゲームごとの当せん設計"],
    ], columns=["種類","分類","方式"])
    st.dataframe(lineup, use_container_width=True, hide_index=True)
    if draws.empty:
        st.info("まだ抽せん履歴がありません。サンプルCSVの形式に合わせて公式結果などを読み込んでください。")

elif page == "数字統計分析":
    if draws.empty:
        st.warning("分析データがありません。サイドバーからCSVを読み込むか、データ管理ページのテンプレートを利用してください。")
    else:
        kinds = sorted(draws.lottery_type.dropna().unique())
        kind = st.selectbox("宝くじ種類", kinds)
        period = st.selectbox("集計期間", ["全期間","直近300回","直近100回","直近50回","直近30回"])
        subset = draws[draws.lottery_type == kind].copy()
        if period != "全期間":
            n = int(period.replace("直近","").replace("回",""))
            subset = subset.tail(n)
        freq = frequency_table(subset)
        if freq.empty:
            st.info("この種類の数字データを集計できません。CSVのnumbers列を確認してください。")
        else:
            st.subheader(f"{kind}｜{period}の出現頻度")
            st.plotly_chart(px.bar(freq, x="number", y="count", title="数字別 出現回数"), use_container_width=True)
            st.dataframe(freq, use_container_width=True, hide_index=True)
            st.caption("各回の抽せん数字を同じ重みで数えています。ボーナス数字は含めていません。")
            # Distribution across draws
            parity = []
            for _, row in subset.iterrows():
                nums = row["number_list"]
                if nums:
                    parity.append({"奇数":sum(x%2 for x in nums),"偶数":sum(x%2==0 for x in nums)})
            if parity:
                p = pd.DataFrame(parity).sum().rename_axis("区分").reset_index(name="出現数")
                st.plotly_chart(px.pie(p, names="区分", values="出現数", title="奇数・偶数の構成"), use_container_width=True)

elif page == "予想番号メーカー":
    kind = st.selectbox("種類", list(LOTTERY_CONFIG.keys()))
    count = st.slider("作成口数", 1, 20, 10)
    mode = st.selectbox("作成方法", ["ランダム（公平な組合せ）","過去頻度を参考に重み付け"])
    history = draws[draws.lottery_type == kind] if not draws.empty else pd.DataFrame()
    if st.button("✨ 予想番号を作成", type="primary"):
        result = make_predictions(kind, count, history if mode.startswith("過去頻度") else None)
        st.session_state["predictions"] = result
        st.session_state["prediction_kind"] = kind
    if "predictions" in st.session_state and st.session_state.get("prediction_kind") == kind:
        result = st.session_state["predictions"]
        st.dataframe(pd.DataFrame({"口":range(1,len(result)+1),"予想番号":[" - ".join(map(str,x)) for x in result]}), use_container_width=True, hide_index=True)
        st.download_button("予想をCSV保存", pd.DataFrame({"numbers":[" ".join(map(str,x)) for x in result]}).to_csv(index=False).encode("utf-8-sig"), f"{kind}_predictions.csv", "text/csv")
    st.caption("頻度重み付けは選び方を変えるだけで、当せん確率を高めるものではありません。ナンバーズのストレート・ボックス別確率も別途確認してください。")

elif page == "当せん結果の照合":
    st.subheader("予想番号と当せん番号を照合")
    kind = st.selectbox("種類", list(LOTTERY_CONFIG.keys()), key="checkkind")
    pred_text = st.text_input("予想番号（数字をスペース区切り）", "3 11 18 26 34 41")
    win_text = st.text_input("当せん番号（数字をスペース区切り）", "")
    if st.button("照合する"):
        try:
            pred = [int(x) for x in pred_text.replace(","," ").split()]
            win = [int(x) for x in win_text.replace(","," ").split()]
            matched = sorted(set(pred) & set(win))
            st.metric("一致した数字", len(matched))
            st.success("一致: " + ("・".join(map(str,matched)) if matched else "なし"))
        except ValueError:
            st.error("数字をスペース区切りで入力してください。")

elif page == "高額当せん売り場":
    st.subheader("全国・高額当せん売り場データベース")
    if shops.empty:
        st.info("売り場データCSVを読み込むと検索できます。公式発表の売り場名・住所・当せん情報を登録してください。")
    else:
        if "prefecture" in shops:
            pref = st.selectbox("都道府県", ["すべて"] + sorted(shops.prefecture.dropna().unique().tolist()))
            if pref != "すべて": shops = shops[shops.prefecture == pref]
        if "shop_name" in shops:
            query = st.text_input("売り場名で検索")
            if query: shops = shops[shops.shop_name.astype(str).str.contains(query, case=False, na=False)]
        st.dataframe(shops, use_container_width=True, hide_index=True)
        if {"latitude","longitude"}.issubset(shops.columns):
            mapdata = shops.dropna(subset=["latitude","longitude"])
            if not mapdata.empty:
                st.map(mapdata.rename(columns={"latitude":"lat","longitude":"lon"}))
    st.caption("掲載実績は過去の結果です。売り場ごとの将来の当せん確率を示すものではありません。販売枚数が不明な場合、当せん率比較はできません。")

else:
    st.subheader("データ形式")
    st.markdown("""
**抽せん履歴CSV（draws.csv）**

必須列：`lottery_type, draw_no, draw_date, numbers`

- `lottery_type`：ロト6、ロト7、ミニロト、ナンバーズ3、ナンバーズ4、ビンゴ5
- `draw_no`：回号
- `draw_date`：抽せん日（YYYY-MM-DD）
- `numbers`：数字を空白区切り（例：`3 11 18 26 34 41`）
- `bonus_numbers`：ボーナス数字（任意）

**売り場実績CSV（shops.csv）**

推奨列：`shop_name, prefecture, address, lottery_name, prize, draw_date, latitude, longitude, source_url`

**注意：** 公式データの自動取得機能は未接続です。出典・取得日を記録し、利用条件を確認したデータをインポートしてください。普通くじ・スクラッチ等は商品ごとに抽せん方式が異なるため、ロトと同じ数字頻度分析には混ぜません。
""")
    st.download_button("抽せん履歴CSVテンプレート", "lottery_type,draw_no,draw_date,numbers,bonus_numbers\nロト6,1,2000-10-05,3 11 18 26 34 41,7\n", "draws_template.csv", "text/csv")
    st.download_button("売り場CSVテンプレート", "shop_name,prefecture,address,lottery_name,prize,draw_date,latitude,longitude,source_url\n", "shops_template.csv", "text/csv")
