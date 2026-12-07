"""Campus Stationery Shop Billing App.

A cashier starts an order for a student, adds items, sees the bill with the
student discount and 5% VAT, and saves or reloads the receipt as a JSON file.
Run: python stationery_app.py, then open http://127.0.0.1:7860
"""

import gradio as gr
import json
import math


# Base class: one order with a student ID and a cart (list of item dictionaries).
class StationeryOrder:
    def __init__(self, student_id):
        self.student_id = student_id.strip()
        self.cart = []

    # Validate the item and price, then append one dictionary to the cart list.
    def add_item(self, item_name, price):
        item_name = item_name.strip()

        if item_name == "":
            raise ValueError("Enter the item name")

        try:
            price = float(price)
        except ValueError:
            raise ValueError("Enter a valid price greater than zero")

        if price <= 0 or not math.isfinite(price):
            raise ValueError("Enter a valid price greater than zero")

        item = {"item": item_name, "price": price}
        self.cart.append(item)

    # No discount for a general order; StudentOrder overrides this.
    def discount(self, subtotal):
        return 0

    # Loop through the cart for the subtotal, apply the discount, then add 5% VAT.
    def calculate_bill(self):
        subtotal = 0

        for item in self.cart:
            subtotal = subtotal + item["price"]

        discount = self.discount(subtotal)
        amount_after_discount = subtotal - discount
        vat = amount_after_discount * 0.05
        total = amount_after_discount + vat

        # A tuple keeps the four bill amounts together.
        return (subtotal, discount, vat, total)

    # Build the receipt as Markdown text with amounts to two decimal places.
    def display_receipt(self):
        subtotal, discount, vat, total = self.calculate_bill()

        receipt = "## Receipt for " + self.student_id + "\n\n"

        for item in self.cart:
            receipt = receipt + "- " + item["item"] + ": AED " + format(item["price"], ".2f") + "\n"

        receipt = receipt + "\n**Subtotal:** AED " + format(subtotal, ".2f")
        receipt = receipt + "\n\n**Discount:** AED " + format(discount, ".2f")
        receipt = receipt + "\n\n**VAT (5%):** AED " + format(vat, ".2f")
        receipt = receipt + "\n\n**Total:** AED " + format(total, ".2f")

        return receipt

    # Write the student ID, cart and totals to <student_id>.json.
    def save_receipt(self):
        bill = self.calculate_bill()

        data = {
            "student_id": self.student_id,
            "cart": self.cart,
            "subtotal": bill[0],
            "discount": bill[1],
            "vat": bill[2],
            "total": bill[3]
        }

        file = open(self.student_id + ".json", "w")
        json.dump(data, file, indent=4)
        file.close()

    # Read <student_id>.json back and restore the cart.
    def load_receipt(self):
        file = open(self.student_id + ".json", "r")
        data = json.load(file)
        file.close()

        self.cart = data["cart"]


# Subclass: students get 15% off when the subtotal is AED 80 or more.
class StudentOrder(StationeryOrder):
    def discount(self, subtotal):
        if subtotal >= 80:
            return subtotal * 0.15
        else:
            return 0


# ---------- Gradio button handlers ----------

# Convert the cart into rows for the Cart table.
def get_cart_rows(order):
    rows = []

    if order != None:
        for item in order.cart:
            rows.append([item["item"], item["price"]])

    return rows


def start_order(student_id, current_order):
    student_id = student_id.strip()

    if student_id == "":
        return current_order, get_cart_rows(current_order), "Enter the student ID", ""

    order = StudentOrder(student_id)
    return order, [], "Order started for " + student_id, ""


def add_purchase(item_name, price, current_order):
    if current_order == None:
        return current_order, [], "Start an order first", ""

    try:
        current_order.add_item(item_name, price)
        return current_order, get_cart_rows(current_order), "Item added", ""
    except ValueError as error:
        return current_order, get_cart_rows(current_order), str(error), ""


def show_bill(current_order):
    if current_order == None:
        return "Start an order first"

    if len(current_order.cart) == 0:
        return "Add an item first"

    return current_order.display_receipt()


def save_current_receipt(current_order):
    if current_order == None:
        return "Start an order first"

    if len(current_order.cart) == 0:
        return "Add an item first"

    current_order.save_receipt()
    return "Receipt saved for " + current_order.student_id


def load_saved_receipt(student_id):
    student_id = student_id.strip()

    if student_id == "":
        return None, [], "Enter the student ID", ""

    order = StudentOrder(student_id)

    try:
        order.load_receipt()
        return order, get_cart_rows(order), "Receipt loaded for " + student_id, order.display_receipt()
    except FileNotFoundError:
        return None, [], "No saved receipt found for " + student_id, ""
    except:
        return None, [], "Could not load the saved receipt", ""


# ---------- Gradio screen ----------
with gr.Blocks() as app:
    gr.Markdown("# Campus Stationery Shop Billing App")

    current_order = gr.State(None)

    with gr.Row():
        with gr.Column():
            student_id = gr.Textbox(label="Student ID")
            item_name = gr.Textbox(label="Item name")
            price = gr.Textbox(label="Price in AED")

            start_button = gr.Button("Start order")
            add_button = gr.Button("Add item")
            bill_button = gr.Button("Show bill")
            save_button = gr.Button("Save receipt")
            load_button = gr.Button("Load receipt")

        with gr.Column():
            cart_table = gr.Dataframe(
                headers=["Item", "Price (AED)"],
                datatype=["str", "number"],
                interactive=False,
                label="Cart"
            )
            status = gr.Textbox(label="Status", interactive=False)
            receipt = gr.Markdown()

    start_button.click(
        start_order,
        inputs=[student_id, current_order],
        outputs=[current_order, cart_table, status, receipt]
    )

    add_button.click(
        add_purchase,
        inputs=[item_name, price, current_order],
        outputs=[current_order, cart_table, status, receipt]
    )

    bill_button.click(
        show_bill,
        inputs=[current_order],
        outputs=[receipt]
    )

    save_button.click(
        save_current_receipt,
        inputs=[current_order],
        outputs=[status]
    )

    load_button.click(
        load_saved_receipt,
        inputs=[student_id],
        outputs=[current_order, cart_table, status, receipt]
    )


if __name__ == "__main__":
    app.launch()

