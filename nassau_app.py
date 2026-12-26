import streamlit as st
import pandas as pd
import plotly.express as px

st.set_page_config(page_title="Nassau Candy Profitability", layout="wide")
st.title("🍬 Nassau Candy Distributor")
st.subheader("Product Line Profitability & Margin Performance Analysis")

df = pd.read_csv("Nassau Candy Distributor.csv")
df["Order Date"] = pd.to_datetime(df["Order Date"], errors="coerce")
df["Gross Margin %"] = df["Gross Profit"] / df["Sales"] * 100
df["Profit per Unit"] = df["Gross Profit"] / df["Units"]

# Filters
st.sidebar.header("Filters")
divisions = st.sidebar.multiselect("Division", df["Division"].unique(), default=df["Division"].unique())
margin = st.sidebar.slider("Minimum Gross Margin %", 0, 100, 0)
search = st.sidebar.text_input("Search Product")
start = st.sidebar.date_input("Start Date", df["Order Date"].min())
end = st.sidebar.date_input("End Date", df["Order Date"].max())

f = df[df["Division"].isin(divisions)]
f = f[(f["Order Date"] >= pd.to_datetime(start)) & (f["Order Date"] <= pd.to_datetime(end))]
f = f[f["Gross Margin %"] >= margin]
if search:
    f = f[f["Product Name"].str.contains(search, case=False, na=False)]

# KPIs
c1, c2, c3, c4 = st.columns(4)
c1.metric("Total Sales", f"${f['Sales'].sum():,.0f}")
c2.metric("Gross Profit", f"${f['Gross Profit'].sum():,.0f}")
c3.metric("Gross Margin %", f"{f['Gross Profit'].sum()/f['Sales'].sum()*100:.1f}%")
c4.metric("Total Units", f"{f['Units'].sum():,.0f}")

product = f.groupby(["Product Name", "Division"], as_index=False).agg(
    Sales=("Sales", "sum"), Gross_Profit=("Gross Profit", "sum"),
    Units=("Units", "sum"), Cost=("Cost", "sum"))
product["Gross Margin %"] = product["Gross_Profit"] / product["Sales"] * 100
product["Profit per Unit"] = product["Gross_Profit"] / product["Units"]
product["Profit Contribution %"] = product["Gross_Profit"] / product["Gross_Profit"].sum() * 100
product = product.sort_values("Gross_Profit", ascending=False)

st.header("1. Product Profitability Overview")
st.dataframe(product, use_container_width=True)
st.plotly_chart(px.bar(product, x="Product Name", y="Profit Contribution %", color="Division"), use_container_width=True)

st.header("2. Division Performance")
division = f.groupby("Division", as_index=False).agg(Sales=("Sales", "sum"), Gross_Profit=("Gross Profit", "sum"))
division["Gross Margin %"] = division["Gross_Profit"] / division["Sales"] * 100
st.dataframe(division, use_container_width=True)
st.plotly_chart(px.bar(division, x="Division", y=["Sales", "Gross_Profit"], barmode="group"), use_container_width=True)
st.plotly_chart(px.bar(division, x="Division", y="Gross Margin %", color="Division"), use_container_width=True)

st.header("3. Cost vs Margin Diagnostics")
st.plotly_chart(px.scatter(product, x="Cost", y="Gross Margin %", size="Sales", color="Division", hover_name="Product Name"), use_container_width=True)
risk = product[product["Gross Margin %"] < product["Gross Margin %"].mean()]
st.warning("Margin Risk Products: low margin compared to average. Consider repricing or cost reduction.")
st.dataframe(risk, use_container_width=True)

st.header("4. Profit Concentration (Pareto)")
pareto = product.copy()
pareto["Cumulative Profit %"] = pareto["Profit Contribution %"].cumsum()
st.plotly_chart(px.bar(pareto, x="Product Name", y="Gross_Profit"), use_container_width=True)
st.plotly_chart(px.line(pareto,x="Product Name",y="Cumulative Profit %",markers=True),use_container_width=True)
st.header("Recommendations")
st.write("- Protect high-margin, high-profit products and increase their promotion.")
st.write("- Reprice or reduce cost for low-margin products with high sales.")
st.write("- Review weak divisions and focus on products contributing most profit.")