from __future__ import annotations

from datetime import date
from pathlib import Path

import pandas as pd
import streamlit as st

from trip_app.excel_writer import write_to_excel
from trip_app.fare_calculator import (
    calculate_lodging_total,
    calculate_total_expense,
    calculate_transport_total,
)
from trip_app.models import TransportDetail, TripApplicationData

st.set_page_config(page_title="出張申請書作成アプリ", layout="wide")
st.title("出張申請書・旅費特例申請書・旅費計算書 作成アプリ")
st.caption("Step 1: 入力フォーム / Step 2: Excel自動転記")

sample_details = pd.DataFrame(
    [
        {
            "日付": date.today(),
            "出発地": "東京",
            "到着地": "大阪",
            "交通機関": "新幹線",
            "区分": "往路",
            "金額": 14500,
            "備考": "のぞみ指定席",
        },
        {
            "日付": date.today(),
            "出発地": "大阪",
            "到着地": "東京",
            "交通機関": "新幹線",
            "区分": "復路",
            "金額": 14500,
            "備考": "のぞみ指定席",
        },
    ]
)

with st.form("trip_form"):
    col1, col2, col3 = st.columns(3)
    with col1:
        applicant_name = st.text_input("1. 申請者氏名", value="山田 太郎")
        department = st.text_input("2. 所属", value="営業部")
        position = st.text_input("3. 職位", value="主任")
        application_date = st.date_input("4. 申請日", value=date.today())
        destination = st.text_input("5. 出張先", value="大阪本社")
        purpose = st.text_area("6. 出張目的", value="営業会議への参加")

    with col2:
        departure_date = st.date_input("7. 出発日", value=date.today())
        return_date = st.date_input("8. 帰着日", value=date.today())
        departure_station = st.text_input("9. 出発駅", value="東京")
        arrival_station = st.text_input("10. 到着駅", value="新大阪")
        via_station = st.text_input("11. 経由駅", value="名古屋")
        trip_type = st.radio("12. 片道・往復", options=["片道", "往復"], horizontal=True)
        use_shinkansen = st.checkbox("13. 新幹線利用", value=True)

    with col3:
        lodging_nights = st.number_input("14. 宿泊数", min_value=0, value=1, step=1)
        per_diem = st.number_input("15. 日当", min_value=0, value=3000, step=500)
        lodging_fee_per_night = st.number_input("16. 宿泊料", min_value=0, value=10000, step=500)

    st.markdown("### 17. 交通費明細")
    edited_details = st.data_editor(
        sample_details,
        num_rows="dynamic",
        use_container_width=True,
        column_config={
            "日付": st.column_config.DateColumn("日付", format="YYYY-MM-DD"),
            "金額": st.column_config.NumberColumn("金額", min_value=0, step=100),
        },
    )

    submitted = st.form_submit_button("Excel作成")

if submitted:
    required_fields = {
        "申請者氏名": applicant_name,
        "所属": department,
        "職位": position,
        "出張先": destination,
        "出張目的": purpose,
        "出発駅": departure_station,
        "到着駅": arrival_station,
    }
    missing = [k for k, v in required_fields.items() if not str(v).strip()]

    if return_date < departure_date:
        missing.append("帰着日は出発日以降にしてください")

    if missing:
        st.error(f"入力不足または不正があります: {', '.join(missing)}")
    else:
        details = []
        for _, row in edited_details.iterrows():
            if pd.isna(row["日付"]) or not str(row["出発地"]).strip() or not str(row["到着地"]).strip():
                continue
            details.append(
                TransportDetail(
                    travel_date=pd.to_datetime(row["日付"]).date(),
                    departure=str(row["出発地"]),
                    arrival=str(row["到着地"]),
                    transport=str(row.get("交通機関", "")),
                    category=str(row.get("区分", "")),
                    amount=int(row.get("金額", 0) or 0),
                    note=str(row.get("備考", "")),
                )
            )

        data = TripApplicationData(
            applicant_name=applicant_name,
            department=department,
            position=position,
            application_date=application_date,
            destination=destination,
            purpose=purpose,
            departure_date=departure_date,
            return_date=return_date,
            departure_station=departure_station,
            arrival_station=arrival_station,
            via_station=via_station,
            trip_type=trip_type,
            use_shinkansen=use_shinkansen,
            lodging_nights=int(lodging_nights),
            per_diem=int(per_diem),
            lodging_fee_per_night=int(lodging_fee_per_night),
            transport_details=details,
        )

        transport_total = calculate_transport_total(data)
        lodging_total = calculate_lodging_total(data)
        total_expense = calculate_total_expense(data)

        st.success("入力内容を集計しました。")
        st.write(f"交通費合計: {transport_total:,}円")
        st.write(f"宿泊費合計: {lodging_total:,}円")
        st.write(f"総旅費: {total_expense:,}円")

        template_path = Path("templates/business_trip_template.xlsx")
        if not template_path.exists():
            st.error("テンプレートファイルが見つかりません: templates/business_trip_template.xlsx")
        else:
            output_bytes = write_to_excel(data, template_path)
            st.download_button(
                label="Excelファイルをダウンロード",
                data=output_bytes,
                file_name=f"business_trip_{date.today().isoformat()}.xlsx",
                mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
            )
