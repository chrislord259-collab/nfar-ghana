"""Farm Business & Profitability Tracker page."""
from __future__ import annotations

import uuid
from datetime import date

import pandas as pd
import plotly.express as px
import streamlit as st

from modules import farm_business
from modules import ui
from modules.agriculture import CROPS


def _crop_names() -> list[str]:
    return [crop.name for crop in CROPS]


def render() -> None:
    farm_business.ensure_schema()
    ui.header(
        "Farm Business & Profitability",
        "Track farm sales and costs, understand your profit or loss, and keep downloadable farm records."
    )

    user = st.session_state.get("portal_user")
    if "nfar_finance_session" not in st.session_state:
        st.session_state["nfar_finance_session"] = uuid.uuid4().hex
    session_key = st.session_state["nfar_finance_session"]

    if user:
        st.caption(f"Records are saved to your farmer account: {user.get('full_name', 'Farmer')}.")
        default_location = user.get("location", "")
    else:
        st.info(
            "You are using guest mode. Your records are saved for this browser session. "
            "Sign in through Farmer Portal to keep records linked to your farmer account."
        )
        default_location = st.session_state.get("location", "")

    with st.expander("＋ Add a farm income or expense record", expanded=True):
        with st.form("nfar_finance_add", clear_on_submit=True):
            left, right = st.columns(2)
            with left:
                record_type = st.selectbox("Record type", ["Income", "Expense"])
                crop_options = ["Not crop-specific"] + _crop_names()
                crop = st.selectbox("Crop", crop_options)
                category_options = (
                    ["Crop sales", "Livestock sales", "Other farm income"]
                    if record_type == "Income"
                    else ["Seeds", "Fertilizer", "Pesticides", "Labour", "Transport",
                          "Equipment", "Irrigation", "Land preparation", "Other expense"]
                )
                category = st.selectbox("Category", category_options)
                amount = st.number_input("Amount (GH₵)", min_value=0.0, step=10.0, format="%.2f")
            with right:
                record_date = st.date_input("Date", value=date.today())
                location = st.text_input("Farm location", value=default_location)
                season = st.selectbox("Farming season", ["Major season", "Minor season", "Dry season", "All year"])
                quantity = st.number_input("Quantity (optional)", min_value=0.0, step=1.0, format="%.2f")
                unit = st.text_input("Quantity unit (e.g. bags, kg, crates)")
            description = st.text_input("Short note (optional)", placeholder="e.g. Sold 8 bags of maize")
            save = st.form_submit_button("Save financial record", type="primary", use_container_width=True)

        if save:
            if amount <= 0:
                st.error("Enter an amount greater than zero.")
            else:
                try:
                    farm_business.add_record(
                        user, session_key, record_type,
                        "" if crop == "Not crop-specific" else crop,
                        category, description, amount,
                        quantity if quantity > 0 else None, unit,
                        location, season, record_date.isoformat()
                    )
                    st.success("Your record has been saved.")
                    st.rerun()
                except Exception as exc:
                    st.error(f"Could not save this record: {exc}")

    records = farm_business.list_records(user, session_key)
    if not records:
        st.markdown("### Your farm financial summary")
        st.write("No records have been added yet. Add your first income or expense above.")
        ui.footer()
        return

    df = pd.DataFrame(records)
    df["amount"] = pd.to_numeric(df["amount"], errors="coerce").fillna(0.0)
    income = float(df.loc[df["record_type"] == "Income", "amount"].sum())
    expenses = float(df.loc[df["record_type"] == "Expense", "amount"].sum())
    profit = income - expenses
    margin = (profit / income * 100) if income else 0.0

    st.markdown("### Your farm financial summary")
    c1, c2, c3, c4 = st.columns(4)
    c1.metric("Total income", f"GH₵ {income:,.2f}")
    c2.metric("Total expenses", f"GH₵ {expenses:,.2f}")
    c3.metric("Net profit / loss", f"GH₵ {profit:,.2f}", delta=f"{margin:.1f}% margin" if income else None)
    c4.metric("Records", f"{len(df):,}")

    st.caption("Net profit/loss = recorded income minus recorded expenses. Results depend on the records you enter.")
    df["record_date"] = pd.to_datetime(df["record_date"], errors="coerce")
    monthly = (
        df.assign(month=df["record_date"].dt.to_period("M").astype(str))
          .groupby(["month", "record_type"], as_index=False)["amount"].sum()
    )
    if not monthly.empty:
        st.markdown("### Monthly income and expenses")
        fig = px.bar(
            monthly, x="month", y="amount", color="record_type", barmode="group",
            labels={"month": "Month", "amount": "Amount (GH₵)", "record_type": "Record type"}
        )
        st.plotly_chart(fig, use_container_width=True)

    crop_df = df[df["crop"].fillna("") != ""].copy()
    if not crop_df.empty:
        st.markdown("### Performance by crop")
        crop_summary = (
            crop_df.pivot_table(index="crop", columns="record_type", values="amount",
                                aggfunc="sum", fill_value=0).reset_index()
        )
        if "Income" not in crop_summary:
            crop_summary["Income"] = 0.0
        if "Expense" not in crop_summary:
            crop_summary["Expense"] = 0.0
        crop_summary["Net"] = crop_summary["Income"] - crop_summary["Expense"]
        st.dataframe(
            crop_summary.rename(columns={
                "Income": "Income (GH₵)", "Expense": "Expenses (GH₵)", "Net": "Net (GH₵)"
            }).style.format({
                "Income (GH₵)": "{:,.2f}", "Expenses (GH₵)": "{:,.2f}", "Net (GH₵)": "{:,.2f}"
            }),
            use_container_width=True, hide_index=True
        )

    st.markdown("### Your financial records")
    display = df.copy()
    display["record_date"] = display["record_date"].dt.strftime("%Y-%m-%d")
    display = display[["record_date", "record_type", "crop", "category", "description",
                       "amount", "quantity", "unit", "location", "season"]]
    display = display.rename(columns={
        "record_date": "Date", "record_type": "Type", "crop": "Crop",
        "category": "Category", "description": "Description", "amount": "Amount (GH₵)",
        "quantity": "Quantity", "unit": "Unit", "location": "Location", "season": "Season"
    })
    st.dataframe(display, use_container_width=True, hide_index=True)
    st.download_button(
        "⬇ Download financial records (CSV)",
        data=display.to_csv(index=False).encode("utf-8-sig"),
        file_name="nfar_farm_financial_records.csv",
        mime="text/csv",
        use_container_width=True
    )

    with st.expander("Delete a financial record"):
        record_choices = {
            f"#{r['id']} · {r['record_date']} · {r['record_type']} · GH₵ {r['amount']:,.2f}": r["id"]
            for r in records
        }
        selected = st.selectbox("Select record to delete", list(record_choices))
        confirm = st.checkbox("I understand this record will be permanently deleted.")
        if st.button("Delete selected record", type="secondary", disabled=not confirm):
            if farm_business.delete_record(user, session_key, record_choices[selected]):
                st.success("Record deleted.")
                st.rerun()
            else:
                st.error("The record could not be deleted.")

    ui.footer()
