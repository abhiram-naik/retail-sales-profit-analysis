"""A tiny hand-made copy of the source workbook, so unit tests need no download."""
import pandas as pd
import pytest

from retail_analysis import transform


@pytest.fixture
def raw() -> dict[str, pd.DataFrame]:
    sales = pd.DataFrame({
        "SalesOrderLineKey": [1001, 1002, 2001, 3001],
        "ResellerKey": [10, 10, -1, -1],
        "CustomerKey": [-1, -1, 500, 501],
        "ProductKey": [1, 2, 1, 2],
        "OrderDateKey": [20190701, 20190701, 20190815, 20200110],
        "DueDateKey": [20190713, 20190713, 20190827, 20200122],
        "ShipDateKey": [20190708, 20190708, 20190822, None],
        "SalesTerritoryKey": [1, 1, 2, 2],
        "Order Quantity": [2, 1, 1, 3],
        "Unit Price": [600.0, 20.0, 1000.0, 20.0],
        "Extended Amount": [1200.0, 20.0, 1000.0, 60.0],
        "Unit Price Discount Pct": [0, 0, 0, 0],
        "Product Standard Cost": [620.0, 8.0, 620.0, 8.0],
        "Total Product Cost": [1240.0, 8.0, 620.0, 24.0],
        # line 1001 got a $100 discount and is sold below cost
        "Sales Amount": [1100.0, 20.0, 1000.0, 60.0],
    })
    sales_order = pd.DataFrame({
        "Channel": ["Reseller", "Reseller", "Internet", "Internet"],
        "SalesOrderLineKey": [1001, 1002, 2001, 3001],
        "Sales Order": ["SO1", "SO1", "SO2", "SO3"],
        "Sales Order Line": ["SO1 - 1", "SO1 - 2", "SO2 - 1", "SO3 - 1"],
    })
    product = pd.DataFrame({
        "ProductKey": [1, 2], "SKU": ["BK-1", "AC-1"], "Product": ["Road-1 Red", "Bottle"],
        "Standard Cost": [620.0, 8.0], "Color": ["Red", "NA"], "List Price": [1000.0, 20.0],
        "Model": ["Road-1", "Bottle"], "Subcategory": ["Road Bikes", "Bottles and Cages"],
        "Category": ["Bikes", "Accessories"],
    })
    customer = pd.DataFrame({
        "CustomerKey": [-1, 500, 501], "Customer ID": ["[Not Applicable]", "AW500", "AW501"],
        "Customer": ["[Not Applicable]", "Ann", "Bob"], "City": ["x", "Paris", "Berlin"],
        "State-Province": ["x", "IDF", "BE"], "Country-Region": ["x", "France", "Germany"],
        "Postal Code": ["x", "75001", "10115"],
    })
    reseller = pd.DataFrame({
        "ResellerKey": [-1, 10], "Reseller ID": ["[Not Applicable]", "AW10"],
        "Business Type": ["[Not Applicable]", "Warehouse"], "Reseller": ["[Not Applicable]", "Bike Barn"],
        "City": ["x", "Seattle"], "State-Province": ["x", "WA"], "Country-Region": ["x", "United States"],
        "Postal Code": ["x", "98104"],
    })
    territory = pd.DataFrame({
        "SalesTerritoryKey": [1, 2], "Region": ["Northwest", "France"],
        "Country": ["United States", "France"], "Group": ["North America", "Europe"],
    })
    dates = pd.date_range("2019-07-01", "2020-06-30", freq="D")
    date = pd.DataFrame({
        "DateKey": dates.strftime("%Y%m%d").astype(int),
        "Date": dates,
        "Fiscal Year": "FY2020",
        "Fiscal Quarter": ["FY2020 Q" + str((d.month - 7) % 12 // 3 + 1) for d in dates],
        "Month": dates.strftime("%Y %b"),
        "Full Date": dates.strftime("%Y %b, %d"),
        "MonthKey": dates.strftime("%Y%m").astype(int),
    })
    return {"sales": sales, "sales_order": sales_order, "product": product, "customer": customer,
            "reseller": reseller, "territory": territory, "date": date}


@pytest.fixture
def tables(raw):
    return transform.build_star_schema(raw)
