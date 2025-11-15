import csv
import os
import datetime
import sys

# Specify the path for the CSV file
CSV_FILE_PATH = "C:/Users/dell/OneDrive/Desktop/coding/python/items.csv"
RECEIPT_FILE_PATH = "C:/Users/dell/OneDrive/Desktop/coding/python/receipts/"


# Function to load items from a CSV file
def load_items():
    try:
        with open(CSV_FILE_PATH, 'r') as csvfile:
            reader = csv.DictReader(csvfile)
            items = list(reader)
        return items
    except FileNotFoundError:
        return []


# Function to save items to a CSV file
def save_items(items):
    with open(CSV_FILE_PATH, 'w', newline='') as csvfile:
        fieldnames = ['name', 'quantity', 'price', 'category', 'location', 'expiry_date']

        writer = csv.DictWriter(csvfile, fieldnames=fieldnames)
        writer.writeheader()


        for item in items:
            # Create a new dictionary with only the specified fieldnames
            filtered_item = {key: item.get(key, '') for key in fieldnames}
            writer.writerow(filtered_item)


# Function to calculate discount based on membership card
def calculate_membership_discount(total_amount, category):
    if total_amount > 250 and category.lower() == "food":
        additional_discount = 0.02 * ((total_amount - 250) // 250)  # 2% for every additional Rs 250
        total_discount = 0.02 * (total_amount - 250) + additional_discount
        return total_discount
    return 0.0


# Function to calculate discount for items that can expire in 5 days
def calculate_expiry_discount(price, expiry_date):
    if expiry_date:
        today = datetime.date.today()
        expiry_date = datetime.datetime.strptime(expiry_date, "%Y-%m-%d").date()
        days_until_expiry = (expiry_date - today).days


        if days_until_expiry <= 5:
            print("Warning: Expires in the less than 5 days. Give 5% off.")
            discount_percentage = 0.05
            return price * discount_percentage


    return 0.0


# Function to apply occasional event discount with discount code
def apply_occasional_discount(price):
    discount_code = input("Enter discount code (if any, else press enter): ")
    if discount_code.lower() == '5off':
        confirm = input("Apply 5% discount? (y/n): ")
        if confirm.lower() == 'y':
            return 0.05 * price
    elif discount_code.lower() == '10off':
        confirm = input("Apply 10% discount? (y/n): ")
        if confirm.lower() == 'y':
            return 0.1 * price
    elif discount_code.lower() == '15off':
        confirm = input("Apply 15% discount? (y/n): ")
        if confirm.lower() == 'y':
            return 0.15 * price
    return 0.0


# Function to locate the product in the mart
def locate_product(product_id, items):
    for item in items:
        if product_id.lower() == item['name'].lower():
            return f"The {product_id} is located in {item['location']}."
    return f"Location not specified for {product_id}."



def generate_receipt(purchased_items, total_amount, discount_applied):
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
            receipt_file.write(f"{item['name']} - Quantity: '1' - Price: Rs{item['price']}\n")
        receipt_file.write(f"\nTotal Amount: Rs{total_amount:.2f}\n")
        if discount_applied > 0:
            receipt_file.write(f"Discount Applied: Rs{discount_applied:.2f}\n")
        receipt_file.write("--------------------\n")


    print(f"Receipt generated successfully! File saved at: {receipt_file_path}")


# Load existing items from CSV file
items = load_items()


while True:
    display = input('Press enter to continue.')
    print('------------------Welcome to the supermarket------------------')
    print('1. View items\n2. Add items for sale\n3. Purchase items\n4. Locate product\n5. Exit')
    choice = input('Enter the number of your choice : ')


    if choice == '1':
        print('------------------View Items------------------')
        for item in items:
            for key, value in item.items():
                print(key, ':', value)
            print('\n')    


    elif choice == '2':
        print('------------------Add items------------------')
        item = {}
        item['name'] = input('Item name : ')
        while True:
            try:
                item['quantity'] = int(input('Item quantity : '))
                break
            except ValueError:
                print('Quantity should only be in digits')
        while True:
            try:
                item['price'] = int(input('Price Rs : '))
                break
            except ValueError:
                print('Price should only be in digits')
        item['category'] = input('Item category : ')
        item['location'] = input('Item location : ')
        expiry_date_input = input('Enter expiry date (YYYY-MM-DD) or press enter if none: ')
        if expiry_date_input:
            item['expiry_date'] = expiry_date_input
            expiry_date = datetime.datetime.strptime(expiry_date_input, "%Y-%m-%d").date()
            days_until_expiry = (expiry_date - datetime.date.today()).days
            if days_until_expiry <= 5:
                print("Warning: Expires in less than 5 days. 5% discount.")
        else:
            item['expiry_date'] = ''


        existing_item = next((i for i in items if i['name'].lower() == item['name'].lower()), None)
        if existing_item:
            existing_item['quantity'] += item['quantity']
        else:
            print('Item has been successfully added.')
            items.append(item)


        save_items(items)



    elif choice == '3':

        print('------------------purchase items------------------')
        purchased_items = []
        total_amount = 0
        discount_applied = 0

        while True:
            purchase_item = input('Which item do you want to purchase? Enter name (or type "done" to finish): ')
            
            if purchase_item.lower() == 'done':
                break

            found_item = next((item for item in items if purchase_item.lower() == item['name'].lower()), None)

            if found_item and int(found_item['quantity']) > 0:
                print(f'Pay {int(found_item["price"])} at checkout counter.')
                total_amount += int(found_item['price'])
                found_item['quantity'] = str(int(found_item['quantity']) - 1)
                purchased_items.append(found_item.copy())
                print('Inventory updated.')
            elif found_item:
                print('Item out of stock.')
            else:
                print('Item not found.')

        # Calculate and apply membership discount for each item in purchased_items
        has_membership_card = input('Do you have a membership card? (y/n): ').lower() == 'y'
        if has_membership_card:
            for item in purchased_items:
                membership_discount = calculate_membership_discount(int(item['price']), item['category'])
                total_amount -= membership_discount
                print(f'Membership card discount applied for {item["name"]}: {membership_discount:.2f}')

        # Calculate and apply expiry discount for each item in purchased_items
        for item in purchased_items:
            total_amount -= calculate_expiry_discount(int(item['price']), item.get('expiry_date', ''))

        # Calculate and apply occasional discount for each item in purchased_items
        total_amount -= apply_occasional_discount(total_amount)

        print(f'Total amount to pay: Rs{total_amount:.2f}')
        save_items(items)

        generate_receipt_option = input("Do you want to generate a receipt? (y/n): ").lower()
        if generate_receipt_option == 'y':
            generate_receipt(purchased_items, total_amount, discount_applied)

        save_items(items)


    elif choice == '4':
        print('------------------Locate product------------------')
        product_id = input('Enter the name of the product to locate: ')
        location_info = locate_product(product_id, items)
        print(location_info)
    

    elif choice == '5':
        sys.exit(0)

    else:
        print('Invalid choice')



