import math
import pandas as pd
import streamlit as st

# ページ設定（モバイルでも使いやすく）
st.set_page_config(page_title="分量スケーラー", page_icon="🥄", layout="centered")

# iOSホーム画面アイコン対応（任意のアイコンURLに差し替え）
st.markdown("""
<head>
<link rel="apple-touch-icon" href="https://your-domain.example/icon-180.png">
<meta name="apple-mobile-web-app-capable" content="yes">
<meta name="apple-mobile-web-app-status-bar-style" content="default">
<meta name="apple-mobile-web-app-title" content="分量スケーラー">
</head>
""", unsafe_allow_html=True)

st.title("🥄 料理の分量スケーラー（単位変換付き）")

sample = """たまねぎ, 0.5, 個
小麦粉, 200, g
牛乳, 150, ml
卵, 1, 個
砂糖, 2, 大さじ
塩, 1, 小さじ"""

col1, col2, col3 = st.columns(3)
with col1:
    base_serv = st.number_input("元の人数", min_value=0.1, value=2.0, step=0.5)
with col2:
    target_serv = st.number_input("目標人数", min_value=0.1, value=5.0, step=0.5)
with col3:
    rounding = st.selectbox(
        "丸め方",
        ["しない", "小数1桁", "小数2桁", "整数に四捨五入", "切上げ(整数)", "切捨て(整数)"],
        index=1
    )

do_convert_units = st.checkbox("単位も自動変換する", value=True)
text = st.text_area("材料リスト（材料, 量, 単位）", value=sample, height=220)

# 単位変換表
unit_table = {
    "g": ("kg", 1000),
    "kg": ("g", 1/1000),
    "ml": ("L", 1000),
    "L": ("ml", 1/1000),
    "cc": ("ml", 1),
    "大さじ": ("小さじ", 3),
    "小さじ": ("大さじ", 1/3),
}

def parse_lines(txt):
    rows = []
    for i, line in enumerate(txt.splitlines(), start=1):
        if not line.strip():
            continue
        parts = [p.strip() for p in line.split(",")]
        if len(parts) < 2:
            continue
        name = parts[0]
        try:
            amount = float(parts[1])
        except ValueError:
            continue
        unit = parts[2] if len(parts) >= 3 else ""
        rows.append({"材料": name, "量": amount, "単位": unit})
    return pd.DataFrame(rows)

def apply_round(v, mode):
    if mode == "しない":
        return v
    if mode == "小数1桁":
        return round(v, 1)
    if mode == "小数2桁":
        return round(v, 2)
    if mode == "整数に四捨五入":
        return int(round(v))
    if mode == "切上げ(整数)":
        return int(math.ceil(v))
    if mode == "切捨て(整数)":
        return int(math.floor(v))
    return v

def convert_units(amount, unit):
    if unit in unit_table:
        target_unit, factor = unit_table[unit]
        if factor > 1 and amount >= factor:
            return amount / factor, target_unit
        if factor < 1 and amount >= 1/factor:
            return amount / (1/factor), target_unit
    return amount, unit

if st.button("換算する", type="primary"):
    df = parse_lines(text)
    if df.empty:
        st.stop()

    factor = target_serv / base_serv
    new_amounts, new_units = [], []
    for _, row in df.iterrows():
        amt = row["量"] * factor
        amt = apply_round(amt, rounding)
        unit = row["単位"]
        if do_convert_units and unit:
            amt, unit = convert_units(amt, unit)
        new_amounts.append(amt)
        new_units.append(unit)

    out_df = pd.DataFrame({
        "材料": df["材料"],
        "換算後の量": new_amounts,
        "単位": new_units
    })

    st.dataframe(out_df, use_container_width=True)
    csv = out_df.to_csv(index=False).encode("utf-8-sig")
    st.download_button("CSVをダウンロード", data=csv, file_name="scaled_ingredients_with_units.csv", mime="text/csv")