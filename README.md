# Campus Stationery Shop Billing App

DBTE7556 Introduction to Python Programming, CA4 project (Symbiosis International University, Dubai).

A cashier starts an order for a student, adds stationery items, sees the bill and saves the receipt to a JSON file that can be reopened later by student ID.

- Students get **15% off** when the subtotal is **AED 80 or more**.
- **5% VAT** is added to the amount after the discount.
- Prices must be numbers greater than zero. Text such as "ten", 0, negative numbers, `inf` and `nan` are rejected.

## Required packages

- Python 3.10 or later
- gradio (listed in `requirements.txt`)

```
python -m pip install -r requirements.txt
```

## Launch the app

```
python stationery_app.py
```

Then open http://127.0.0.1:7860 in your browser.

1. Type a Student ID (for example `S101`) and click **Start order**.
2. Type an item name and price, then click **Add item**. Repeat for each item.
3. Click **Show bill** to see the subtotal, discount, VAT and total.
4. Click **Save receipt**. This creates `S101.json` in the same folder.

## Open a saved record

1. Start the app (`python stationery_app.py`).
2. Type the Student ID, for example `S101`.
3. Click **Load receipt**. The cart and receipt are restored from `S101.json`.

The sample file `S101.json` in this repository loads a Notebook (AED 50) and a Pen set (AED 30): subtotal AED 80.00, discount AED 12.00, VAT AED 3.40, total AED 71.40.

## Run the tests

```
python test_stationery_app.py
```

The seven tests cover a normal item, the AED 80 discount boundary, a price just below it, an invalid price followed by a corrected one, rejected bad prices, and saving and loading a receipt. The latest output is in `test_log.txt`.

## Files

| File | Contents |
| --- | --- |
| `stationery_app.py` | App code: `StationeryOrder` and `StudentOrder` classes, button handlers, Gradio screen |
| `test_stationery_app.py` | Logic tests |
| `test_log.txt` | Test output |
| `S101.json` | Sample saved receipt |
| `screenshots/` | App after saving, and after restarting and loading S101 |
| `docs/` | Requirements sheet, progress-review sheet and final report |
| `requirements.txt` | Required packages |
