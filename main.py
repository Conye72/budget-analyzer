import csv
import os
import sys
import tkinter as tk
from tkinter import messagebox
from tkinter import filedialog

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

def delete_selected(filename, transactions, listbox, category_dropdown, category_var, search_var):
    #Get selected index

    selection = listbox.curselection()
    if not selection:
        messagebox.showwarning("No Selection", "Please select a transaction to delete.")
        return

    index = selection[0]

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
    #Remove from listbox

    listbox.delete(index)
    messagebox.showinfo("Deleted", f"Deleted: {removed['category']} - ${removed['amount']}")

    #Refresh Categories

    refresh_category_dropdown(category_dropdown, category_var, transactions)

    filter_transactions(search_var.get(), category_var.get(), transactions, listbox)

def add_transaction_gui(filename, transactions, listbox, category_dropdown, category_var, search_var):
        add_win = tk.Toplevel()
        add_win.title("Add Transaction")
        add_win.geometry("350x250")

        # Labels + Entry fields

        tk.Label(add_win, text="Date (YYYY-MM-DD)").pack()
        entry_date = tk.Entry(add_win)
        entry_date.pack()

        tk.Label(add_win, text="Category:").pack()
        entry_category = tk.Entry(add_win)
        entry_category.pack()

        tk.Label(add_win, text="Amount:").pack()
        entry_amount = tk.Entry(add_win)
        entry_amount.pack()

        tk.Label(add_win, text="Description:").pack()
        entry_description = tk.Entry(add_win)
        entry_description.pack()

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
        
            #Refresh Listbox

            listbox.delete(0, tk.END)
            for tx in transactions:
                line = f"{tx['date']} | {tx['category']} | ${tx['amount']} | {tx['description']}"
                listbox.insert(tk.END, line)

            messagebox.showinfo("Success", "Transaction added successfully!")
            add_win.destroy()
        
            #Refresh Categories

            refresh_category_dropdown(category_dropdown, category_var, transactions)

            filter_transactions(search_var.get(), category_var.get(), transactions, listbox)

        tk.Button(add_win, text="Add Transaction", command=save_new).pack(pady=10)
    

def edit_selected(filename, transactions, listbox, category_dropdown, category_var, search_var):
    selection = listbox.curselection()
    if not selection:
        messagebox.showwarning("No Selection", "Please select a transaction to edit.")
        return
    
    index = selection[0]
    t = transactions[index]

    # Create popup window

    edit_win = tk.Toplevel()
    edit_win.title("Edit Transaction")
    edit_win.geometry("350x250")

    #Lables and Entry fields

    tk.Label(edit_win, text="Date:").pack()
    entry_date = tk.Entry(edit_win)
    entry_date.pack()
    entry_date.insert(0, t["date"])

    tk.Label(edit_win, text="Category:").pack()
    entry_category = tk.Entry(edit_win)
    entry_category.pack()
    entry_category.insert(0, t["category"])

    tk.Label(edit_win, text="Amount:").pack()
    entry_amount = tk.Entry(edit_win)
    entry_amount.pack()
    entry_amount.insert(0, t["amount"])

    tk.Label(edit_win, text="Description:").pack()
    entry_description = tk.Entry(edit_win)
    entry_description.pack()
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

        #Refresh Listbox

        listbox.delete(0, tk.END)
        for tx in transactions:
            line = f"{tx['date']} | {tx['category']} | ${tx['amount']} | {tx['description']}"
            listbox.insert(tk.END, line)

        messagebox.showinfo("Success", "Transaction updated successfully!")
        edit_win.destroy()

        #Refresh Categories

        refresh_category_dropdown(category_dropdown, category_var, transactions)

        filter_transactions(search_var.get(), category_var.get(), transactions, listbox)

    tk.Button(edit_win, text="Save Changes", command=save_changes).pack(pady=10)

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

    tk.Label(win, text="Spending by Category", font=("Arial", 14)).pack(pady=10)

    #Display Totals

    for category, total in category_totals.items():
        line = f"{category}: ${total:.2f}"
        tk.Label(win, text=line, font=("Arial", 12)).pack(anchor="w", padx=20)

def get_unique_categories(transactions):
    categories = set()
    for tx in transactions:
        categories.add(tx["category"])
    return sorted(categories)

def refresh_category_dropdown(category_dropdown, category_var, transactions):
    #Get updated categories

    new_categories = ["All Categories"] + get_unique_categories(transactions)

    #Clear the old menu

    menu = category_dropdown["menu"]
    menu.delete(0, "end")

    # Rebuile the menu with updated categories

    for cat in new_categories:
        menu.add_command(
            label=cat,
            command=lambda value=cat: category_var.set(value)
        )

def filter_transactions(search_text, selected_category, transactions, listbox):
    listbox.delete(0, tk.END)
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

        listbox.insert(tk.END, line)
        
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

def start_gui(filename, transactions):
    root = tk.Tk()
    root.title("Budget Analyzer")
    root.geometry("600x500")

    # --- Title ---
    label = tk.Label(root, text="Budget Analyzer GUI", font=("Arial", 16))
    label.pack(pady=20)

    # --- Filters (Category + Search) ---
    category_var = tk.StringVar()
    category_var.set("All Categories")

    categories = ["All Categories"] + get_unique_categories(transactions)

    category_dropdown = tk.OptionMenu(root, category_var, *categories)
    category_dropdown.pack(pady=5, padx=10)

    search_var = tk.StringVar()
    search_entry = tk.Entry(root, textvariable=search_var, font=("Arial", 12))
    search_entry.pack(pady=5, padx=10, fill="x")
    search_entry.insert(0, "Search...")

    # --- Frame for Listbox + Scrollbar ---
    frame = tk.Frame(root)
    frame.pack(fill="both", expand=True, padx=10, pady=10)

    scrollbar = tk.Scrollbar(frame)
    scrollbar.pack(side="right", fill="y")

    listbox = tk.Listbox(frame, yscrollcommand=scrollbar.set, font=("Arial", 12))
    listbox.pack(fill="both", expand=True)

    scrollbar.config(command=listbox.yview)

    # Populate listbox
    for t in transactions:
        line = f"{t['date']} | {t['category']} | ${t['amount']} | {t['description']}"
        listbox.insert(tk.END, line)

    # --- Traces (AFTER widgets exist) ---
    search_var.trace_add("write", lambda *args:
        filter_transactions(search_var.get(), category_var.get(), transactions, listbox))

    category_var.trace_add("write", lambda *args:
        filter_transactions(search_var.get(), category_var.get(), transactions, listbox))

    # --- Buttons ---
    frame_buttons = tk.Frame(root)
    frame_buttons.pack(pady=10)

    btn_total = tk.Button(frame_buttons, text="View Total Spending",
                          command=lambda: show_total(transactions))
    btn_total.grid(row=0, column=0, padx=5)

    btn_delete = tk.Button(frame_buttons, text="Delete Selected Transaction",
                           command=lambda: delete_selected(filename, transactions, listbox, category_dropdown, category_var, search_var))
    btn_delete.grid(row=0, column=1, padx=5)

    btn_edit = tk.Button(frame_buttons, text="Edit Selected Transaction",
                         command=lambda: edit_selected(filename, transactions, listbox, category_dropdown, category_var, search_var))
    btn_edit.grid(row=0, column=2, padx=5)

    btn_add = tk.Button(frame_buttons, text="Add New Transaction",
                        command=lambda: add_transaction_gui(filename, transactions, listbox, category_dropdown, category_var, search_var))
    btn_add.grid(row=1, column=0, padx=5)

    btn_category = tk.Button(frame_buttons, text="View Spending by Category",
                             command=lambda: view_spending_by_category(transactions))
    btn_category.grid(row=1, column=1, padx=5)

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
