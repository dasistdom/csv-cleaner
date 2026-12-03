import pandas as pd

from csv_cleaner import clean, main, read_table


def sample():
    return pd.DataFrame(
        {
            " Customer Name ": ["Anna ", "anna", "Ben", "", None],
            "E-Mail": ["anna@x.de", "ANNA@x.de", "ben@x.de", "", None],
            "Order Date": ["03.12.2026", "03.12.2026", "1.2.2026", "", None],
            "Empty": [None, None, None, None, None],
        },
        dtype="string",
    )


def test_clean_removes_duplicates_and_empties():
    df, report = clean(sample(), date_cols=["Order Date"])
    assert list(df.columns) == ["customer_name", "e_mail", "order_date"]
    assert len(df) == 2
    assert report["duplicates_removed"] == 1
    assert report["empty_rows_removed"] == 2
    assert report["empty_columns_removed"] == 1
    assert df.loc[1, "order_date"] == "2026-02-01"


def test_dedupe_on_single_column():
    df, report = clean(sample(), dedupe_on=["E-Mail"])
    assert len(df) == 2
    assert report["duplicates_removed"] == 1


def test_cli_roundtrip_semicolon_csv(tmp_path):
    src = tmp_path / "data.csv"
    src.write_text("Name;City\nAnna; Berlin\nAnna;Berlin\n\n", encoding="cp1252")
    assert main([str(src)]) == 0
    out = read_table(tmp_path / "data_clean.csv")
    assert out.to_dict("records") == [{"name": "Anna", "city": "Berlin"}]
