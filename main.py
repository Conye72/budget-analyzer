import csv

#Searches for the highest category in which money is spent
def find_highest_category(category_totals):
    highest_category = None
    highest_amount = 0

    for category, total in category_totals.items():
        if total > highest_amount:
            highest_amount = total
            highest_category = category
    
    return highest_category, highest_amount

#Calculates the categories where money is spent
def calculate_by_category(transactions):
    category_totals = {}

    for t in transactions:
        category = t["category"]
        amount = float(t["amount"])

        if category not in category_totals:
            category_totals[category] = 0
        
        category_totals[category] += amount

    return category_totals

#Loads transactions from the file
def load_transactions(filename):
    transactions = []
    try:
        with open(filename, 'r') as file:
            reader = csv.DictReader(file)
            for row in reader:
                transactions.append(row)
    except FileNotFoundError:
        print(f"Error the file '{filename}' was not found")
        return[]
    except Exception as e:
        print(f"Unexpected error while reading file: {e}")
        return[]
    return transactions

#Calculates the total money spent 
def calculate_total(transactions):
    total = 0
    for t in transactions:
        try:
            total += float(t["amount"])
        except ValueError:
            print(f"Warning: Invalid ")
    return total

#Anomaly detector function
def detect_anomalies(category_totals, threshold = 1.5):
    anomalies = {}

    # Calculates the Average Spending across all categories

    amounts = list(category_totals.values())
    if not amounts:
        return anomalies
    
    average = sum(amounts) / len(amounts)

    # Flag categories that exceed the threshold

    for category, amount in category_totals.items():
        if amount > average * threshold:
            anomalies[category] = amount
        
    return anomalies


#Main Function and Code Menu
def main():
    filename = input("Enter the CSV filename (Press Enter for default): ").strip()
    if filename == "":
        filename = "sample_data.csv"

    transactions = load_transactions(filename)

    if not transactions:
        print("No transactions loaded. Please check your file and try again")
        return

    while True:
        print("\n--- Budget Analyzer ---")
        print("1. View Total Spending")
        print("2. View Spending By Category")
        print("3. View Highest Category")
        print("4. Detect Unusual Spending")
        print("5. Exit")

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
            category_totals = calculate_by_category(transactions)
            anomalies = detect_anomalies(category_totals)

            if not anomalies:
                print("No anomalies detected")
            else:
                print("UNUSUAL SPENDING DETECTED")
                for catergory, amount in anomalies.items():
         
                    print(f"{category}: ${amount:.2f}")
        elif choice == "5":
            print("Goodbye!")
            break

        else:
            print("\nInvalid Choice. Please Try Again")


if __name__ == "__main__":
    main()
