import importlib.util
import os
import tempfile

spec = importlib.util.spec_from_file_location("stationery_app", "stationery_app.py")
module = importlib.util.module_from_spec(spec)
spec.loader.exec_module(module)

print("TEST 1: Start an order")
order = module.StudentOrder("S101")
print("Student ID:", order.student_id)
print("PASS")

print("\nTEST 2: Add a normal item")
order.add_item("Notebook", "50")
print("Cart:", order.cart)
print("PASS")

print("\nTEST 3: Discount boundary at AED 80")
order.add_item("Pen set", "30")
bill = order.calculate_bill()
print("Subtotal:", round(bill[0], 2))
print("Discount:", round(bill[1], 2))
print("VAT:", round(bill[2], 2))
print("Total:", round(bill[3], 2))
assert round(bill[0], 2) == 80.00
assert round(bill[1], 2) == 12.00
assert round(bill[2], 2) == 3.40
assert round(bill[3], 2) == 71.40
print("PASS")

print("\nTEST 4: Invalid price followed by corrected price")
old_count = len(order.cart)
try:
    order.add_item("Pencil", "ten")
except ValueError as error:
    print("Error shown:", error)
assert len(order.cart) == old_count
order.add_item("Pencil", "10")
assert len(order.cart) == old_count + 1
print("Corrected price added once")
print("PASS")

print("\nTEST 5: Reject zero and negative prices")
for bad_price in ["0", "-5", "inf", "nan"]:
    try:
        order.add_item("Test item", bad_price)
        raise AssertionError("Invalid price was accepted")
    except ValueError:
        print("Rejected:", bad_price)
print("PASS")

print("\nTEST 6: Save and load receipt")
with tempfile.TemporaryDirectory() as folder:
    old_folder = os.getcwd()
    os.chdir(folder)
    order.save_receipt()
    new_order = module.StudentOrder("S101")
    new_order.load_receipt()
    assert new_order.cart == order.cart
    print("Loaded items:", new_order.cart)
    print("PASS")
    os.chdir(old_folder)

print("\nTEST 7: Just below the discount boundary")
order2 = module.StudentOrder("S102")
order2.add_item("Ruler", "79.99")
bill2 = order2.calculate_bill()
print("Subtotal:", round(bill2[0], 2))
print("Discount:", round(bill2[1], 2))
print("VAT:", round(bill2[2], 2))
print("Total:", round(bill2[3], 2))
assert round(bill2[1], 2) == 0.00
assert round(bill2[3], 2) == 83.99
print("PASS")

print("\nAll logic tests passed.")
