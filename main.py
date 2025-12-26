import csv

def find_highest_category(category_totals):
    highest_category = None
    highest_amount = 0

    for category, total in category_totals.items():
        if total > highest_amount:
            highest_amount = total
            highest_category = category
    
    return highest_category, highest_amount


def calculate_by_category(transactions):
    category_totals = {}

    for t in transactions:
        category = t["category"]
        amount = float(t["amount"])

        if category not in category_totals:
            category_totals[category] = 0
        
        category_totals[category] += amount

    return category_totals


def load_transactions(filename):
    transactions = []
    try:
        with open(filename, 'r') as file:
            reader = csv.DictReader(file)
            for row in reader:
                transactions.append(row)
    except FileNotFoundError:
        print(f"Error the file '{filename}' was not found")
        return
    except Exception as e:
        print(f"Unexpected error while reading file: {e}")
        return[]
    return transactions


def calculate_total(transactions):
    total = 0
    for t in transactions:
        total += float(t["amount"])
    return total

filename = input("Enter the csv filename")
transactions = load_transactions(filename)
total = calculate_total(transactions)

print(f"Total spending: ${total:.2f}")

category_totals = calculate_by_category(transactions)

print("\nSpending by Category")
for category, amount in category_totals.items():
    print(f"{category}: ${amount:.2f}")


def main():
    transactions = load_transactions("sample_data.csv")

    while True:
        print("\n--- Budget Analyzer ---")
        print("1. View Total Spending")
        print("2. View Spending By Category")
        print("3. View Highest Category")
        print("4. Exit")

        choice = input("Enter your choice: ")

        if choice == "1":
            total = calculate_total(transactions)
            print(f"\nTotal spending: ${total:.2f}")
        elif choice == "2":
            category_totals = calculate_by_category(transactions)
            print("\nSpending by Category")
            for category, amount in category_totals.items():
                print(f"{category}: ${amount:.2f}")
        elif choice == "3":
            category_totals = calculate_by_category(transactions)
            highest_category, highest_amount = find_highest_category(category_totals)
            print(f"\nHighest Spending Category: {highest_category} (${highest_amount:.2f})")
        elif choice == "4":
            print("Goodbye!")
            break
        else:
            print("Invalid Choice. Please Try Again")


if __name__ == "__main__":
    main()
