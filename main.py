import csv

def calculate_by_category(transactions):
    category_totals = {}

    for t in transactions:
        category = t[category]
        amount = float(t["amount"])

        if category not in category_totals:
            category_totals[category] = 0
        
        category_totals[category] += amount

    return category_totals

def load_transactions(filename):
    transactions = []
    with open(filename, 'r') as file:
        reader = csv.DictReader(file)
        for row in reader:
            transactions.append(row)
    return transactions

def calculate_total(transactions):
    total = 0
    for t in transactions:
        total += float(t["amount"])
    return total

transactions = load_transactions("sample_data.csv")
total = calculate_total(transactions)

print(f"Total spending: ${total:.2f}")