# Business Trip Application (Step 1 & Step 2)

既存のExcel様式を使って、以下3帳票へ自動転記するStreamlitアプリです。

- 出張申請書
- 旅費特例申請書
- 旅費計算書

## 実装範囲

- Step 1: 入力フォーム
- Step 2: Excel自動転記

※ 今回は未実装:

- 駅すぱあとAPI連携
- PDF出力
- 履歴保存
- 承認フロー

## セットアップ

```bash
cd business_trip_app
python -m venv .venv
source .venv/bin/activate  # Windows: .venv\Scripts\activate
pip install -r requirements.txt
```

## テンプレート配置

既存テンプレートを以下へ配置してください。

- `templates/business_trip_template.xlsx`

> シート名・セル位置は `trip_app/excel_writer.py` の `SHEET_NAMES` と `CELL_MAP` で調整できます。

## 実行方法

```bash
cd business_trip_app
streamlit run app.py
```

## 入力項目

1. 申請者氏名
2. 所属
3. 職位
4. 申請日
5. 出張先
6. 出張目的
7. 出発日
8. 帰着日
9. 出発駅
10. 到着駅
11. 経由駅
12. 片道・往復
13. 新幹線利用の有無
14. 宿泊数
15. 日当
16. 宿泊料
17. 交通費明細（表形式編集）

## 計算ロジック

- 交通費: 交通費明細の金額合計
- 宿泊費: 宿泊数 × 宿泊料
- 総旅費: 交通費 + 日当 + 宿泊費

## サンプルデータ

フォームには初期値としてサンプルデータを設定しています。起動後すぐ動作確認できます。
