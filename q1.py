import csv
import os
import datetime
import sys
import tkinter as tk
from tkinter import messagebox, simpledialog

CSV_FILE_PATH = "C:/Users/dell/OneDrive/Desktop/coding/python/items.csv"
RECEIPT_FILE_PATH = "C:/Users/dell/OneDrive/Desktop/coding/python/receipts/"

class ShoppingMart:
    def __init__(self, root):
        self.root = root
        self.root.geometry("250x250")
        self.root.title("GEU Shopping Mart")

        self.items = load_items()

        self.menu_label = tk.Label(root, text="Shopping Mart Menu", font="Helvetica 12 bold")
        self.menu_label.pack(pady=10)

        self.choice_var = tk.StringVar()
        self.choice_var.set("1")

        choices = [("View Items", "1"), ("Add Items", "2"), ("Purchase Items", "3"), ("Locate Product", "4"), ("Exit", "5")]

        for text, value in choices:
            tk.Radiobutton(root, text=text, variable=self.choice_var, value=value).pack(anchor="w")

        self.continue_button = tk.Button(root, text="Continue", command=self.handle_choice)
        self.continue_button.pack(pady=10)

    def handle_choice(self):
        choice = self.choice_var.get()

        if choice == "1":
            self.view_items()
        elif choice == "2":
            self.add_items()
        elif choice == "3":
            self.purchase_items()
        elif choice == "4":
            self.locate_product()
        elif choice == "5":
            self.exit_program()
        else:
            messagebox.showinfo("Invalid Choice", "Please select a valid option.")

    def view_items(self):
        view_items_window = tk.Toplevel(self.root)
        view_items_window.title("View Items")

    # Listbox to display items
        items_listbox = tk.Listbox(view_items_window, width=50, height=20)
        items_listbox.pack(side=tk.LEFT, fill=tk.Y)

    # Scrollbar to associate it with the Listbox
        scrollbar = tk.Scrollbar(view_items_window, command=items_listbox.yview)
        scrollbar.pack(side=tk.RIGHT, fill=tk.Y)
        items_listbox.config(yscrollcommand=scrollbar.set)

    # Fill the Listbox with item details
        items_listbox.insert(tk.END, "**********Available Items**********")
        for item in self.items:
            items_listbox.insert(tk.END, "")
            for key, value in item.items():
                items_listbox.insert(tk.END, f"{key}: {value}")
            items_listbox.insert(tk.END, "")

    # Button to close the window
        close_button = tk.Button(view_items_window, text="Close", command=view_items_window.destroy)
        close_button.pack(pady=10)

    def add_items(self):
        add_items_window = tk.Toplevel(self.root)
        add_items_window.title("Add Items")

        item_name_label = tk.Label(add_items_window, text="Item name:")
        item_name_label.grid(row=0, column=0, padx=10, pady=5)

        item_name_entry = tk.Entry(add_items_window)
        item_name_entry.grid(row=0, column=1, padx=10, pady=5)

        item_quantity_label = tk.Label(add_items_window, text="Item quantity:")
        item_quantity_label.grid(row=1, column=0, padx=10, pady=5)

        item_quantity_entry = tk.Entry(add_items_window)
        item_quantity_entry.grid(row=1, column=1, padx=10, pady=5)

        item_price_label = tk.Label(add_items_window, text="Price Rs.:")
        item_price_label.grid(row=2, column=0, padx=10, pady=5)

        item_price_entry = tk.Entry(add_items_window)
        item_price_entry.grid(row=2, column=1, padx=10, pady=5)

        item_category_label = tk.Label(add_items_window, text="Item category:")
        item_category_label.grid(row=3, column=0, padx=10, pady=5)

        item_category_entry = tk.Entry(add_items_window)
        item_category_entry.grid(row=3, column=1, padx=10, pady=5)

        item_location_label = tk.Label(add_items_window, text="Item location:")
        item_location_label.grid(row=4, column=0, padx=10, pady=5)

        item_location_entry = tk.Entry(add_items_window)
        item_location_entry.grid(row=4, column=1, padx=10, pady=5)

        expiry_date_label = tk.Label(add_items_window, text="Expiry date (YYYY-MM-DD):")
        expiry_date_label.grid(row=5, column=0, padx=10, pady=5)

        expiry_date_entry = tk.Entry(add_items_window)
        expiry_date_entry.grid(row=5, column=1, padx=10, pady=5)

        def save_new_item():
            new_item = {
                'name': item_name_entry.get(),
                'quantity': int(item_quantity_entry.get()),
                'price': int(item_price_entry.get()),
                'category': item_category_entry.get(),
                'location': item_location_entry.get(),
                'expiry_date': expiry_date_entry.get()
            }

            existing_item = next((i for i in self.items if i['name'].lower() == new_item['name'].lower()), None)
            if existing_item:
                existing_quantity = int(existing_item['quantity'])
                new_quantity = int(new_item['quantity'])
                existing_item['quantity'] = str(existing_quantity + new_quantity)
            else:
                print('Item has been successfully added.')
                self.items.append(new_item)

            #Saving the items into the file
            save_items(self.items)
            #Closing the add items window
            add_items_window.destroy()

        save_button = tk.Button(add_items_window, text="Save", command=save_new_item)
        save_button.grid(row=6, column=0, columnspan=2, pady=10)

        cancel_button = tk.Button(add_items_window, text="Cancel", command=add_items_window.destroy)
        cancel_button.grid(row=7, column=0, columnspan=2, pady=10)

    def purchase_items(self):
        purchased_items = []
        total_amount = 0
        discount_applied = 0

        while True:
            purchase_item = simpledialog.askstring("Purchase Items", "Which item do you want to purchase? Enter name (or type 'done' to finish): ")

            if purchase_item is None:
                return

            if purchase_item.lower() == 'done':
                break

            found_item = next((item for item in self.items if purchase_item.lower() == item['name'].lower()), None)

            if found_item and int(found_item['quantity']) > 0:
                price = int(found_item['price'])
                total_amount += price
                found_item['quantity'] = str(int(found_item['quantity']) - 1)
                purchased_items.append(found_item.copy())
                print('Inventory updated.')
            elif found_item:
                print('Item out of stock.')
            else:
                print('Item not found.')

        # Applying membership discount for each item in purchased_items
        has_membership_card = messagebox.askyesno("Membership Discount", "Do you have a membership card?")

        if has_membership_card:
            membership_discount = simpledialog.askfloat("Membership Discount", "Enter membership discount percentage:")
            if 0 <= membership_discount <= 100:
                for item in purchased_items:
                    item_discount = (membership_discount / 100) * int(item['price'])
                    total_amount -= item_discount
                    print(f'Membership card discount applied for {item["name"]}: Rs.{item_discount:.2f}')
            else:
                print('Invalid membership discount percentage.')

        # Applying coupon discount
        coupon_discounts = {'5off': 0.05, '10off': 0.1, '15off': 0.15}
        coupon_code = simpledialog.askstring("Coupon Discount", "Enter coupon code (if any, else press enter): ")

        if coupon_code.lower() in coupon_discounts:
            discount_applied = coupon_discounts[coupon_code.lower()] * total_amount
            total_amount -= discount_applied
        elif coupon_code:
            messagebox.showinfo("No discount", "No such coupon exist!")
            
        # Applying expiry discount for each item in purchased_items
        for item in purchased_items:
            total_amount -= calculate_expiry_discount(int(item['price']), item.get('expiry_date', ''))

        print(f'Total amount to pay: Rs.{total_amount:.2f}')

        # Generate receipt
        generate_receipt_option = messagebox.askyesno("Generate Receipt", "Do you want to generate a receipt?")
        if generate_receipt_option:
            self.generate_receipt(purchased_items, total_amount, discount_applied)

        # Save items
        save_items(self.items)

    def locate_product(self):
        product_id = simpledialog.askstring("Locate Product", "Enter the name of the product to locate:")
        location_info = locate_product(product_id, self.items)
        messagebox.showinfo("Product Location", location_info)

    def exit_program(self):
        sys.exit(0)

    def generate_receipt(self, purchased_items, total_amount, discount_applied):
        timestamp = datetime.datetime.now().strftime("%Y%m%d%H%M%S")
        receipt_file_name = f"receipt_{timestamp}.txt"
        receipt_file_path = os.path.join(RECEIPT_FILE_PATH, receipt_file_name)

        # Create the directory if it doesn't exist
        os.makedirs(os.path.dirname(receipt_file_path), exist_ok=True)

        with open(receipt_file_path, 'w') as receipt_file:
            receipt_file.write("----- Receipt -----\n")
            receipt_file.write(f"Timestamp: {timestamp}\n\n")
            receipt_file.write("Purchased Items:\n")
            for item in purchased_items:
                receipt_file.write(f"{item['name']} - Quantity: 1 - Price: Rs.{item['price']}\n")
            receipt_file.write(f"\nTotal Amount: Rs.{total_amount:.2f}\n")
            if discount_applied > 0:
                receipt_file.write(f"Discount Applied: Rs.{discount_applied:.2f}\n")
            receipt_file.write("--------------------\n")

        messagebox.showinfo("Receipt Generated", f"Receipt generated successfully! File saved at: {receipt_file_path}")

def load_items():
    try:
        with open(CSV_FILE_PATH, 'r') as csvfile:
            reader = csv.DictReader(csvfile)
            items = list(reader)
        return items
    except FileNotFoundError:
        return []

def save_items(items):
    with open(CSV_FILE_PATH, 'w', newline='') as csvfile:
        fieldnames = ['name', 'quantity', 'price', 'category', 'location', 'expiry_date']
        writer = csv.DictWriter(csvfile, fieldnames=fieldnames)
        writer.writeheader()
        for item in items:
            filtered_item = {key: item.get(key, '') for key in fieldnames}
            writer.writerow(filtered_item)

def calculate_expiry_discount(price, expiry_date):
    if expiry_date:
        today = datetime.date.today()
        expiry_date = datetime.datetime.strptime(expiry_date, "%Y-%m-%d").date()
        days_until_expiry = (expiry_date - today).days

        if days_until_expiry <= 5:
            print("Warning: Expires in the next 5 days. Give 5% off.")
            discount_percentage = 0.05
            return price * discount_percentage

    return 0.0

def locate_product(product_id, items):
    if product_id is None:
        return "Loaction operation cancelled"
    for item in items:
        if product_id.lower() == item['name'].lower():
            return f"The {product_id} is located in {item['location']}."
    return f"Location not specified for {product_id}."

if __name__ == "__main__":
    root = tk.Tk()
    app = ShoppingMart(root)
    root.mainloop()