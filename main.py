import csv
import os
import sys
import tkinter as tk
import matplotlib.pyplot as plt
from tkinter import messagebox
from tkinter import filedialog
from tkinter import ttk

#################################################
def edit_transaction(filename, transactions):
    print("\n--- Edit Transaction ---")

    if not transactions:
        print("No transactions to edit.")
        return
    
    # Display transactions with index numbers

    for i, t in enumerate(transactions):
        print(f"{i+1}. {t['date']} | {t['category']} | {t['amount']} | {t['description']}")

    try:
        choice = int(input("\nEnter the number of the transaction: "))
        if choice < 1 or choice > len(transactions):
            print("Invalid selection")
            return
    except ValueError:
        print("Invalid input.")
        return
    
    # Get the selected transaction

    t = transactions[choice - 1]

    print("\nPress Enter to keep the current value. \n")

    # Prompt for new values (Enter keeps old)

    new_date = input(f"Date ({t['date']}): ").strip() or t['date']
    new_category = input(f"Category ({t['category']})").strip() or t['category']
    new_amount = input(f"Amount ({t['amount']}): ").strip() or t['amount']
    new_description = input(f"Description ({t['description']}): ").strip() or t['description']

    #Validate amount

    try:
        float(new_amount.replace('$', '').strip())
    except ValueError:
        print("Invalid amount. Edit canceled. ")
        return
    
    # Update the transaction

    t.update({
        "date": new_date,
        "category": new_category,
        "amount": new_amount,
        "description": new_description
     })

    #Rewrite CSV file
    fieldnames = ["date", "category", "amount", "description"]
    try:
        with open(filename, 'w', newline='') as file:
            writer = csv.DictWriter(file, fieldnames=fieldnames)
            writer.writeheader()
            writer.writerows(transactions)
    except Exception as e:
        print(f"Error updating file: {e}")
        return
    
    print("Transaction updated successfully!")

def delete_transaction(filename, transactions):
    print("\n--- Delete Transaction ---")
    if not transactions:
        print("No transactions to delete")
        return
    
    #Display Transactions with Index Numbers

    for i, t in enumerate(transactions):
        print(f"{i+1}. {t['date']} | {t['category']} | {t['amount']} | {t['description']}")
    
    try:
        choice = int(input("\nEnter the number of the transaction to delete:"))
        if choice < 1 or choice > len(transactions):
            print("Invalid Selection")
            return
    except ValueError:
        print("Invalid Input")
        return
    
    #Remove From List
    removed = transactions.pop(choice - 1)

    #Rewriting CSV File
    fieldnames = ["date", "category", "amount", "description"]
    try:
        with open(filename, 'w', newline='') as file:
            writer = csv.DictWriter(file, fieldnames=fieldnames)
            writer.writeheader()
            writer.writerows(transactions)
    except Exception as e:
        print(f"Error updating file: {e}")
        return
    print(f"Deleted Transaction: {removed['category']} - ${removed['amount']}")
    

def add_transaction(filename, transactions):
    print("\n--- Add New Transaction ---")

    date = input("Enter a Date MM/DD/YYYY: ").strip()
    category = input("Enter Category: ").strip()
    amount = input("Enter Amount: ").strip()
    description = input("Enter Description (optional): ").strip()

    # Validate amount
    try:
        amount = amount.replace('$', '').strip() # Remove $ if user included it
        float(amount)
    except ValueError:
        print("Invalid amount. Transaction not added.")
        return

    # Build new transaction dictionary
    new_transaction = {
        "date": date,
        "category": category,
        "amount": amount,
        "description": description
    }

    # Check if file is empty
    file_empty = not os.path.exists(filename) or os.path.getsize(filename) == 0

    # Append to CSV file
    try:
        fieldnames = ["date", "category", "amount", "description"]
        with open(filename, 'a', newline='') as file:
            writer = csv.DictWriter(file, fieldnames=fieldnames)

            if file_empty:
                writer.writeheader()

            writer.writerow(new_transaction)
    except Exception as e:
        print(f"Error writing to file: {e}")
        return

    # Update in-memory list
    transactions.append(new_transaction)

    print("Transaction Saved Successfully!")

def display_sorted_categories(category_totals):
    if not category_totals:
        print("No category data available.")
        return
    
    sorted_items = sorted(category_totals.items(), key=lambda x: x[1], reverse=True)
    print("\n--- Spending by Category (Sorted) ---")
    for category, amount in sorted_items:
        print(f"{category}: ${amount:.2f}")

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
            print(f"Warning: Invalid amount '{t['amount']}' - skipping.")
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
########################################################

# GUI Functions

def show_total(transactions):
    total = calculate_total(transactions)
    messagebox.showinfo("Total Spending", f"Total Spending: ${total:.2f}")

def delete_selected(filename, transactions, tree, category_dropdown, category_var, search_var):
    #Get selected index

    selection = tree.selection()
    if not selection:
        messagebox.showwarning("No Selection", "Please select a transaction to delete.")
        return

    item_id = selection[0]
    index = tree.index(item_id)

    #Confirm Deletion

    confirm = messagebox.askyesno("Confirm Delete", "Are you sure you want to delete this transaction?")
    if not confirm:
        return
    
    #Remove from in-memory list

    removed = transactions.pop(index)

    #Rewrite CSV file

    fieldnames = ["date", "category", "amount", "description"]
    try:
        with open(filename, 'w', newline='') as file:
            writer = csv.DictWriter(file, fieldnames=fieldnames)
            writer.writeheader()
            writer.writerows(transactions)
    except Exception as e:
        messagebox.showerror("Error", f"Error updating file: {e}")
        return
    #Remove from tree

    tree.delete(tree.get_children()[index])
    messagebox.showinfo("Deleted", f"Deleted: {removed['category']} - ${removed['amount']}")

    #Refresh Categories

    refresh_category_dropdown(category_dropdown, category_var, transactions)

    filter_transactions(search_var.get(), category_var.get(), transactions, tree)

def add_transaction_gui(filename, transactions, tree, category_dropdown, category_var, search_var):
    add_win = tk.Toplevel()
    add_win.title("Add Transaction")
    add_win.geometry("350x300")

    ttk.Label(add_win, text="Add New Transaction", font=("Segoe UI", 14, "bold")).pack(pady=10)

    ttk.Label(add_win, text="Date (YYYY-MM-DD)").pack()
    entry_date = ttk.Entry(add_win)
    entry_date.pack(pady=5)

    ttk.Label(add_win, text="Category:").pack()
    entry_category = ttk.Entry(add_win)
    entry_category.pack(pady=5)

    ttk.Label(add_win, text="Amount:").pack()
    entry_amount = ttk.Entry(add_win)
    entry_amount.pack(pady=5)

    ttk.Label(add_win, text="Description:").pack()
    entry_description = ttk.Entry(add_win)
    entry_description.pack(pady=5)
    def save_new():
        date = entry_date.get().strip()
        category = entry_category.get().strip()
        amount = entry_amount.get().strip()
        description = entry_description.get().strip()

            # Validate amount
        try:
            float(amount.replace("$", "").strip())
        except ValueError:
            messagebox.showerror("Invalid Amount", "Please enter a valid number.")
            return
            
        #Create new transaction dict
        new_tx = {
            "date": date,
            "category": category,
            "amount": amount,
            "description": description
            }

            #Add to in-memory list

        transactions.append(new_tx)

        #Rewrite CSV

        fieldnames = ["date", "category", "amount", "description"]
        try:
            with  open(filename, 'w', newline='') as file:
                writer = csv.DictWriter(file, fieldnames=fieldnames)
                writer.writeheader()
                writer.writerows(transactions)
        except Exception as e:
            messagebox.showerror("Error", f"Error updating file: {e}")
            return
        
        #Refresh Tree

        tree.delete(*tree.get_children())
        for tx in transactions:
            line = f"{tx['date']} | {tx['category']} | ${tx['amount']} | {tx['description']}"
            tree.insert("", "end", values=(tx["date"], tx["category"], f"${tx['amount']}", tx["description"]))

        messagebox.showinfo("Success", "Transaction added successfully!")
        add_win.destroy()
        
            #Refresh Categories

        refresh_category_dropdown(category_dropdown, category_var, transactions)

        filter_transactions(search_var.get(), category_var.get(), transactions, tree)

    tk.Button(add_win, text="Add Transaction", command=save_new).pack(pady=10)
    
def export_tree_to_csv(tree):
    file_path = filedialog.asksaveasfilename(
        defaultextension=".csv",
        filetypes=[("CSV Files", "*.csv")],
        title="Save Exported Transactions"
    )
    if not file_path:
        return
    columns = [col for col in tree["columns"]]

    try: 
        with open(file_path, "w", newline="", encoding="utf-8") as f:
            writer = csv.writer(f)
            writer.writerow(columns)

            for item_id in tree.get_children():
                values = tree.item(item_id, "values")
                writer.writerow(values)

        messagebox.showinfo("Success", f"Transactions exported to:\n{file_path}")
    except Exception as e:
        messagebox.showerror("Error", f"Failed to export CSV:\n{e}")

def edit_selected(filename, transactions, tree, category_dropdown, category_var, search_var):
    selection = tree.selection()
    if not selection:
        messagebox.showwarning("No Selection", "Please select a transaction to edit.")
        return
    
    item_id = selection[0]
    index = tree.index(item_id)
    t = transactions[index]
    # Create popup window

    edit_win = tk.Toplevel()
    edit_win.title("Edit Transaction")
    edit_win.geometry("350x250")

    #Lables and Entry fields
    ttk.Label(edit_win, text="Edit Transaction", font=("Segoe UI", 14, "bold")).pack(pady=10)

    ttk.Label(edit_win, text="Date:").pack()
    entry_date = ttk.Entry(edit_win)
    entry_date.pack()
    entry_date.insert(0, t["date"])

    ttk.Label(edit_win, text="Category:").pack()
    entry_category = ttk.Entry(edit_win)
    entry_category.pack(pady=5)
    entry_category.insert(0, t["category"])

    ttk.Label(edit_win, text="Amount:").pack()
    entry_amount = ttk.Entry(edit_win)
    entry_amount.pack(pady=5)
    entry_amount.insert(0, t["amount"])

    ttk.Label(edit_win, text="Description:").pack()
    entry_description = ttk.Entry(edit_win)
    entry_description.pack(pady=5)
    entry_description.insert(0, t["description"])

    #Save button inside popup

    def save_changes():
        new_date = entry_date.get().strip()
        new_category = entry_category.get().strip()
        new_amount = entry_amount.get().strip()
        new_description = entry_description.get().strip()

        #Validate amount

        try:
            float(new_amount.replace("$", "").strip())
        except ValueError:
            messagebox.showerror("Invalid Amount", "Please enter a valid number")
            return

        #Update in-memory list

        t.update({
            "date": new_date,
            "category": new_category,
            "amount": new_amount,
            "description": new_description
        })

        #Rewrite CSV

        fieldnames = ["date", "category", "amount", "description"]
        try:
            with open(filename, 'w', newline='') as file:
                writer = csv.DictWriter(file, fieldnames=fieldnames)
                writer.writeheader()
                writer.writerows(transactions)
        except Exception as e:
            messagebox.showerror("Error", f"Error updating file: {e}")
            return

        #Refresh tree

        tree.delete(*tree.get_children())
        for tx in transactions:
            line = f"{tx['date']} | {tx['category']} | ${tx['amount']} | {tx['description']}"
            tree.insert("", "end", values=(tx["date"], tx["category"], f"${tx['amount']}", tx["description"]))

        messagebox.showinfo("Success", "Transaction updated successfully!")
        edit_win.destroy()

        #Refresh Categories

        refresh_category_dropdown(category_dropdown, category_var, transactions)

        filter_transactions(search_var.get(), category_var.get(), transactions, tree)

    ttk.Button(edit_win, text="Save Changes", command=save_changes).pack(pady=10)

def view_spending_by_category(transactions):
    #Calculate totals

    category_totals = {}

    for tx in transactions:
        category = tx["category"]
        amount = float(tx["amount"].replace("$", "").strip())

        if category not in category_totals:
            category_totals[category] = 0.0
        
        category_totals[category] += amount
    #Creates popup window

    win = tk.Toplevel()
    win.title("Spending by Category")
    win.geometry("300x300")

    ttk.Label(win, text="Spending by Category", font=("Arial", 14)).pack(pady=10)

    #Display Totals

    for category, total in category_totals.items():
        line = f"{category}: ${total:.2f}"
        ttk.Label(win, text=line, font=("Segoe UI", 11)).pack(anchor="w", padx=20, pady=2)

def get_unique_categories(transactions):
    categories = set()
    for tx in transactions:
        categories.add(tx["category"])
    return sorted(categories)

def refresh_category_dropdown(category_dropdown, category_var, transactions):
    #Get updated categories

    new_categories = ["All Categories"] + get_unique_categories(transactions)

    #Clear the old menu

    category_dropdown["values"] = new_categories

    # Rebuild the menu with updated categories

    if category_var.get() not in new_categories:
        category_var.set("All Categories")

def filter_transactions(search_text, selected_category, transactions, tree):
    tree.delete(*tree.get_children())
    search_text = search_text.lower().strip()

    for tx in transactions:
        line = f"{tx['date']} | {tx['category']} | ${tx['amount']} | {tx['description']}"
        line_lower = line.lower()

        # Category Filter
        if selected_category != "All Categories" and tx["category"] != selected_category:
            continue

        # Search Filter
        if search_text and search_text != "search..." and search_text not in line_lower:
            continue

        tree.insert("", "end", values=(tx["date"], tx["category"], f"${tx['amount']}", tx["description"]))

def choose_file():
    file_path = filedialog.askopenfilename(
        title="Select a CSV file",
        filetypes=[("CSV Files", "*.csv")]
    )
    return file_path

def create_new_file():
    file_path = filedialog.asksaveasfilename(
        title="Create a new CSV file",
        defaultextension=".csv",
        filetypes=[("CSV Files", "*.csv")]
    )

    if not file_path:
        return None
    
    # Create an empty CSV with header

    with open(file_path, 'w', newline='')as file:
        writer = csv.DictWriter(file, fieldnames=["date", "category", "amount", "description"])
        writer.writeheader()
    return file_path

def visualize_spending_by_category(transactions):
    category_totals = {}

    for tx in transactions:
        category = tx["category"]
        amount = float(tx["amount"].replace("$", "").strip())
        category_totals[category] = category_totals.get(category, 0) + amount

    labels = list(category_totals.keys())
    values = list(category_totals.values())

    plt.figure(figsize= (6,6))
    plt.pie(values, labels=labels, autopct="%1.1f%%", startangle=140)
    plt.title("Spending by Category")
    plt.tight_layout()
    plt.show()

def start_gui(filename, transactions):
    root = tk.Tk()
    root.title("Budget Analyzer")
    root.geometry("600x500")

    # Modern Font + Background
    root.option_add("*Font", ("Segoe UI", 10))
    root.configure(bg="#f5f5f5")

    # Header
    ttk.Label(root, text="Budget Analyzer", font=("Arial", 18, "bold")).pack(pady=15)

    # --- Filters ---
    category_var = tk.StringVar(value="All Categories")
    categories = ["All Categories"] + get_unique_categories(transactions)

    category_dropdown = ttk.Combobox(root, textvariable=category_var, values=categories, state="readonly")
    category_dropdown.pack(pady=5, padx=10, fill="x")

    search_var = tk.StringVar()
    search_entry = ttk.Entry(root, textvariable=search_var)
    search_entry.pack(pady=5, padx=10, fill="x")
    search_entry.insert(0, "Search...")

    # --- Treeview Frame ---
    frame = tk.Frame(root, bg="#f5f5f5")
    frame.pack(fill="both", expand=True, padx=10, pady=10)

    scrollbar = tk.Scrollbar(frame)
    scrollbar.pack(side="right", fill="y")

    tree = ttk.Treeview(frame, columns=("date", "category", "amount", "description"), show="headings")
    tree.heading("date", text="Date")
    tree.heading("category", text="Category")
    tree.heading("amount", text="Amount")
    tree.heading("description", text="Description")

    tree.column("date", width=100)
    tree.column("category", width=100)
    tree.column("amount", width=80)
    tree.column("description", width=200)

    tree.pack(fill="both", expand=True)
    scrollbar.config(command=tree.yview)
    tree.configure(yscrollcommand=scrollbar.set)

    # Populate tree
    for t in transactions:
        tree.insert("", tk.END, values=(t['date'], t['category'], f"${t['amount']}", t['description']))

    # --- Traces ---
    search_var.trace_add("write", lambda *args:
        filter_transactions(search_var.get(), category_var.get(), transactions, tree))

    category_var.trace_add("write", lambda *args:
        filter_transactions(search_var.get(), category_var.get(), transactions, tree))

    # ============================================================
    #                     BUTTON SECTIONS
    # ============================================================

    # --- ACTIONS FRAME ---
    frame_actions = ttk.LabelFrame(root, text="Actions")
    frame_actions.pack(pady=5, padx=10, fill="x")

    ttk.Button(frame_actions, text="Add Transaction",
               command=lambda: add_transaction_gui(filename, transactions, tree, category_dropdown, category_var, search_var)).grid(row=0, column=0, padx=5, pady=5)

    ttk.Button(frame_actions, text="Edit Transaction",
               command=lambda: edit_selected(filename, transactions, tree, category_dropdown, category_var, search_var)).grid(row=0, column=1, padx=5, pady=5)

    ttk.Button(frame_actions, text="Delete Transaction",
               command=lambda: delete_selected(filename, transactions, tree, category_dropdown, category_var, search_var)).grid(row=0, column=2, padx=5, pady=5)


    # --- INSIGHTS FRAME ---
    frame_insights = ttk.LabelFrame(root, text="Insights")
    frame_insights.pack(pady=5, padx=10, fill="x")

    ttk.Button(frame_insights, text="View Total Spending",
               command=lambda: show_total(transactions)).grid(row=0, column=0, padx=5, pady=5)

    ttk.Button(frame_insights, text="Spending by Category",
               command=lambda: view_spending_by_category(transactions)).grid(row=0, column=1, padx=5, pady=5)

    ttk.Button(frame_insights, text="View Pie Chart",
               command=lambda: visualize_spending_by_category(transactions)).grid(row=0, column=2, padx=5, pady=5)


    # --- FILE FRAME ---
    frame_file = ttk.LabelFrame(root, text="File")
    frame_file.pack(pady=5, padx=10, fill="x")

    ttk.Button(frame_file, text="Export to CSV",
               command=lambda: export_tree_to_csv(tree)).grid(row=0, column=0, padx=5, pady=5)

    # ============================================================

    # Bring window to front
    root.lift()
    root.attributes("-topmost", True)
    root.after_idle(root.attributes, "-topmost", False)

    root.mainloop()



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
        print("5. View Sorted Category Data")
        print("6. Add Transaction to file")
        print("7. Exit")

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
                for category, amount in anomalies.items():
         
                    print(f"{category}: ${amount:.2f}")
        elif choice == "5":
            category_totals = calculate_by_category(transactions)
            display_sorted_categories(category_totals)
        elif choice == "6":
            add_transaction(filename, transactions)
        elif choice == "7":
            print("Goodbye!")
            break
        else:
            print("\nInvalid Choice. Please Try Again")


if __name__ == "__main__":
    filename = choose_file()
    
    if not filename:
        #User Canceled - offer to create a new file

        filename = create_new_file()
    
    if not filename:
        # User canceled both dialogs
        messagebox.showwarning("No File Selected", "Not file selected, exiting program.")
        sys.exit()
    
    #Load transactions from the chosen file

    transactions = load_transactions(filename)

    start_gui(filename, transactions)
