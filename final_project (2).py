import tkinter as tk
import ttkbootstrap as ttkb

from tkinter import messagebox, filedialog
# i got the messagebox from tkinter python library and here is the link to it: https://docs.python.org/3/library/tkinter.messagebox.html#module-tkinter.messagebox

import sqlite3
DB_NAME = "final.db"
import csv


# Requires matplotlib:  pip install matplotlib and this is from the drag and drop tkinter code from tkinter editor
from matplotlib.figure import Figure
from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg


# these are the files i used for the creation and use of specific programs in the personal financial tracker
IMPORT_FILE = "import.csv"
EXPORT_FILE = "export.csv"


#creating these global variables to keep track on the personal finance chart to chart out
global cash, iteration
cash = 0.0
iteration = 0





#this along with most of the visual came from code taken from drag and drop tkinter editor using ttkbootstrap
class Form3:
    def __init__(self, master):
        root = ttkb.Toplevel(master=master)
        self.root = root
        root.title("Form 3")
        root.geometry("520x380")
        apply_theme(root)


#similar to class form3 except i will be putting comments where i put my own code in
def styled(name, **options):
    """Define a named ttk style and return its name.

    ttk widgets take their colours and fonts from a style rather than from
    constructor options, so a per-widget look needs a per-widget style."""
    ttkb.Style().configure(name, **options)
    return name

#came from tkinter editor 
THEME_BG = "#fcfcfc"
THEME_FG = "#1a1a1a"
THEME_ACCENT = "#2a7de1"
THEME_ACCENT_FG = "#ffffff"
THEME_FIELD_BG = "#ffffff"
THEME_FONT = ("Helvetica", 10)


#came from tkinter editor as well
def apply_theme(root):
    """Layer the project theme over the ttkbootstrap theme. Per-widget
    styles override these; the base theme still supplies hover and focus."""
    style = ttkb.Style()
    style.configure(".", background=THEME_BG, foreground=THEME_FG, font=THEME_FONT)
    style.configure("TButton", background=THEME_ACCENT, foreground=THEME_ACCENT_FG)
    style.configure("TMenubutton", background=THEME_ACCENT, foreground=THEME_ACCENT_FG)
    for field in ("TEntry", "TCombobox", "TSpinbox"):
        style.configure(field, fieldbackground=THEME_FIELD_BG, foreground=THEME_FG)
    style.configure("Treeview", fieldbackground=THEME_FIELD_BG)
    root.configure(background=THEME_BG)
    root.option_add("*Listbox.background", THEME_FIELD_BG)
    root.option_add("*Listbox.foreground", THEME_FG)
    root.option_add("*Text.background", THEME_FIELD_BG)
    root.option_add("*Text.foreground", THEME_FG)
    root.option_add("*font", THEME_FONT)


# majority of this was created inside of tkinter editor and moved inside of it to get specific dimentions, colors, and 
class Application:
    def __init__(self, root):

        #calling on the reset here as i couldnt determine a way to hook it to tkinter closing 
        #so i implemented it at the start of the next activation to ensure that the cleaning process goes smoothly and without the user noticing
        self.the_big_reset()
        #creates the transactions table in SQlite database if one is not present with the 5 categories that i used for this financial 
        self.create_a_table()

        self.root = root
        root.title("Personal Expense Tracker")
        root.geometry("680x340")
        apply_theme(root)
        
        self.entry1_var = tk.StringVar()
        self.entry2_var = tk.StringVar()
        self.combobox2_var = tk.StringVar()
        self.combobox3_var = tk.StringVar()
        self.entry3_var = tk.StringVar()

        self.listbox1 = tk.Listbox(root)
        self.listbox1.place(x=390, y=230, width=270, height=110)
        
        self.Date = ttkb.Label(root, text="Date: ")
        self.Date.place(x=0, y=17, width=90, height=26)

        self.label4 = ttkb.Label(root, text="Notes:")
        self.label4.place(x=0, y=170, width=90, height=26)

        self.Type = ttkb.Label(root, text="Type:")
        self.Type.place(x=0, y=91, width=90, height=26)

        self.label18 = ttkb.Label(root, text="Category:")
        self.label18.place(x=0, y=130, width=90, height=26)

        self.label7 = ttkb.Label(root, text="Amount In Cash:")
        self.label7.place(x=15, y=49, width=110, height=30)

        self.label6 = ttkb.Label(root, text="User History")
        self.label6.place(x=500, y=204, width=90, height=26)   

        self.entry1 = ttkb.Entry(root, textvariable=self.entry1_var)
        self.entry1.place(x=95, y=15, width=70, height=28)

        self.entry2 = ttkb.Entry(root, textvariable=self.entry2_var)
        self.entry2.place(x=130, y=49, width=70, height=28)

        # almost forgot i made this into a readonly so people cant type in whatever they want and the filtering for combobox 3 outputs could be based off of combobox2
        self.combobox2 = ttkb.Combobox(root, values=["Income ", "Expenses "], textvariable=self.combobox2_var, state="readonly")
        self.combobox2.place(x=85, y=89, width=80, height=28)

        self.combobox2.bind('<<ComboboxSelected>>', self.update_combobox3)
        
        self.combobox3 = ttkb.Combobox(root, values=["Food", "Bills", "Rent", "Entertainment", "Utilities", "Salary", "Other Expenses"], textvariable=self.combobox3_var)
        self.combobox3.place(x=85, y=128, width=80, height=28)

        self.entry3 = ttkb.Entry(root, textvariable=self.entry3_var)
        self.entry3.place(x=75, y=170, width=70, height=28)

        self.Save_Update_Button = ttkb.Button(root, text="Save / Update Transaction", command=self.save_or_update_transaction, style=styled("Save_Update_Button.TButton", foreground="#030303", background="#ffffff"))
        self.Save_Update_Button.place(x=5, y=220, width=190, height=40)

        self.Delete_Button = ttkb.Button(root, text="Delete Transaction", command=self.delete_transaction, style=styled("Delete_Button.TButton", foreground="#030303", background="#ffffff"))
        self.Delete_Button.place(x=205, y=220, width=120, height=40)

        self.Export_csv = ttkb.Button(root, text="Export File", command=self.export_csv, style=styled("Export_csv.TButton", foreground="#030303", background="#ffffff"))
        self.Export_csv.place(x=205, y=280, width=110, height=40)

        self.Import_csv = ttkb.Button(root, text="Import File", command=self.import_csv, style=styled("Import_csv.TButton", foreground="#030303", background="#ffffff"))
        self.Import_csv.place(x=30, y=280, width=110, height=40)


        #imported the base from tkinter drag and drop editor then edited the x and y limits while assigning labels for x and y before drawing it to the tkinter interface
        self.chart1 = FigureCanvasTkAgg(Figure(figsize=(2.40, 1.40), dpi=100, layout="constrained", facecolor="#fcfcfc"), master=root)
        self.chart1_axes = self.chart1.figure.add_subplot(111)
        self.chart1_axes.set_title("Finances")
        self.chart1_axes.set_xlabel("Entries")
        self.chart1_axes.set_xlim(0, 25)
        self.chart1_axes.set_ylabel("Cash")
        self.chart1_axes.set_ylim(0, 100000)
        self.chart1.draw()
        # i also messed with the positioning of the chart to get it right above history (as that was the only place to realistically put it)
        self.chart1.get_tk_widget().place(x=315, y=10, width=340, height=200)

        


        

    # this is also from tkinter editor drag and drop except i took the frame they gave me and used it to plot points
    def plot_chart1(self):
        # i need to specify global or it thinks its a local one. as for the other part of the function its creating dots based on the calculations of the current
        # income - expenses and using the stored value and current iteration to plot points with a red o on the graph
        global iteration, cash
        self.chart1_axes.plot(iteration, cash, marker="o", markersize=4, color="red", linestyle="None")
        self.chart1.draw()


    #as the function implies it is taking the current cash and pulling the type and amount values from transaction and retrieving the rows for them then closing the connection to sqlite database
    def calculate_cash(self):
        # allows global cash to be updated from inside this function
        global cash
        try:
            connection = sqlite3.connect(DB_NAME)
            cursor = connection.cursor()
            cursor.execute("""
            SELECT type, amount FROM transactions
            """
            )
            allrows = cursor.fetchall()
            connection.close()

            # from here i created the income and expense variables and used the for loop to iterate throug the rows from the database and filter Income and Expenses into different categories hence the 2 variables
            income = 0.0
            expenses = 0.0
            for rows in allrows:
                # need to strip and make it lowercase to ensure that imports are being calculated correctly hence this change
                
                case_insensitive = str(rows[0].strip().lower())
                currentAmount = float(rows[1])
                # had to change the filtering to lowercase to account for .lower in the rows[0] search
                if case_insensitive == "income":
                    income += currentAmount
   
                elif case_insensitive == ("expenses"):
                    expenses += currentAmount

                # this is if it somehow pulled something that was neither income or expenses to just continue onto the next variable
                else:
                    continue
                # and to execute last it is to get the total and assign it to the global cash value
        finally:
            total = income - expenses
            cash = total



    # this is self explanitory
    def open_form_3(self):
        return Form3(self.root)


    # now for this i decided that the user interface for combobox should not show both expenses and income options so i decided that whenever the user
    # selected an option for combobox2 the choices for combobox3 would be decided from the users choice
    def update_combobox3(self, event):
        # made the selection variable that stripped and got the variable for the combobox2 selection and fed it to an if elif else
        selection = self.combobox2_var.get().strip()
        income = ["Salary", "Other"]
        expense = ["Bills", "Rent", "Entertainment", "Utilities", "Other Expenses"]
        # if its income set the values inside combobox to the list of income
        if selection == "Income":
            self.combobox3["values"] = income
            # else if its expenses do the values of expense into it
        elif selection == "Expenses":
            self.combobox3["values"] = expense
            #and if its none of the 2 options set it to be blank and the read only stops the user from putting anything custom in here and also sets the drop down to "" as well
        else:
            self.combobox3["values"] = []
            self.combobox3.set("")

       

        # this function and what it is doing should be self explanitory
    def create_a_table(self):
        try:
            connection = sqlite3.connect(DB_NAME)
            cursor = connection.cursor()
            # the creation of the transactions that is used just about everywhere when using sqlite3 database
            cursor.execute("""
            CREATE TABLE IF NOT EXISTS transactions ( id INTEGER PRIMARY KEY AUTOINCREMENT,
            date TEXT,
            amount REAL,
            type TEXT,
            category TEXT,
            notes TEXT
            )
        """                  
        )
            connection.commit()
            connection.close()
        # sqlite3 error exception catcher
        except sqlite3.Error as error:
            # will tell you what the error is in a string
            messagebox.showerror("Error", str(error))


    def save_or_update_transaction(self):
        global iteration
        #get the values and then use strip to remove leading or newlines from the string obtained 
        date_value = self.entry1_var.get().strip()
        amount_value = self.entry2_var.get().strip()
        type_value = self.combobox2_var.get().strip()
        category_value = self.combobox3_var.get().strip()
        notes_value = self.entry3_var.get().strip()

        #checks if there is anything in date or amount and if not gives an error message to the user and ends it with the return
        if not date_value or not amount_value or not type_value:
            messagebox.showerror("Error", "Date and Amount and Type are required")
            return
        try:
            converted_amount = float(amount_value)
            #if the converted amount does not work it should be caught by the valueerror below and says it needs a valid number to work with
        except ValueError:
            messagebox.showerror("Error","amount must be a valid number")
            return


        try:
            connection = sqlite3.connect(DB_NAME)
            cursor = connection.cursor()

            cursor.execute(
            #checks the 3 values to see if they are empty and then stores the results gotten into check_row
            """
            SELECT id FROM transactions WHERE date = ? AND type = ? AND category = ?
            """,
            (date_value, type_value, category_value)
            )

            check_row = cursor.fetchone()

            # if it really is empty then insert the values into transactions and close it
            if check_row is None:
                cursor.execute("""
                INSERT INTO transactions (date, type, category, amount, notes)
                VALUES (?, ?, ?, ?, ?)""", 
                (date_value, type_value, category_value, converted_amount, notes_value))
                connection.commit()
                connection.close()

                #shows a message where it says transaction saved where they are all saved as empty values
                messagebox.showinfo("Saved", "Transaction Saved")
                self.entry1_var.set("")
                self.entry2_var.set("")
                self.combobox2_var.set("")
                self.combobox3_var.set("")
                self.entry3_var.set("")

                # only calculate when a value is saved not updated otherwise it counts itself again
                self.all_transactions()
                self.calculate_cash()
                self.plot_chart1()
                iteration+=1
                
            else:
                # this section has a variable that gets the id of the existing row and then uses that in the WHERE to identify which value is to be updated before comitting and closing
                updated_check = check_row[0]
                cursor.execute("""
                UPDATE transactions
                SET date = ?, type = ?, category = ?, amount = ?, notes = ? WHERE id = ?
                """, (date_value, type_value, category_value, converted_amount, notes_value, updated_check))
                connection.commit()
                connection.close()
                #messages the user about the update and says that it worked
                messagebox.showinfo("Updated", "Transaction Updated")
                self.entry1_var.set("")
                self.entry2_var.set("")
                self.combobox2_var.set("")
                self.combobox3_var.set("")
                self.entry3_var.set("")

                # to show that the transaction was changed in the history
                self.all_transactions()





        # error exception handling
        except sqlite3.Error as error:
            messagebox.showerror("Error", str(error))




        
                
    
    
    
    def delete_transaction(self):
        #same as save when it comes to the .get.strip values
        date_value = self.entry1_var.get().strip()
        amount_value = self.entry2_var.get().strip()
        type_value = self.combobox2_var.get().strip()
        category_value = self.combobox3_var.get().strip()
        notes_value = self.entry3_var.get().strip()

        #if nothing is in date and category values then message an error and user return to stop
        if not date_value and not category_value:
            messagebox.showerror("Error", "Enter at least a date or a category to delete")
            return

        
        conditions = []
        parameters = []        

        if date_value:
            conditions.append("date = ?")
            parameters.append(date_value)

        if amount_value:
            try:
                floatconversion = float(amount_value)
            except ValueError:
                messagebox.showerror("Error","amount must be a valid number")
                return
            conditions.append("amount = ?")
            parameters.append(floatconversion)
            

        if type_value:
            conditions.append("type = ?")
            parameters.append(type_value)

        if category_value:
            conditions.append("category = ?")
            parameters.append(category_value)

        if notes_value:
            conditions.append("notes = ?")
            parameters.append(notes_value)


        clause = " AND ".join(conditions)


        try:
            connection = sqlite3.connect(DB_NAME)
            cursor = connection.cursor()
            
            
            cursor.execute(
            f"DELETE FROM transactions WHERE {clause}", 
            tuple(parameters))


            deleted_counter = cursor.rowcount
            connection.commit()
            connection.close()

            if deleted_counter > 0:

                messagebox.showinfo("Deleted", "Transaction Deleted")
                
                if date_value:
                    self.entry1_var.set("")
                if amount_value:
                    self.entry2_var.set("")
                if type_value:
                    self.combobox2_var.set("")
                if category_value:
                    self.combobox3_var.set("")
                if notes_value:
                    self.entry3_var.set("")
            else:
                messagebox.showwarning("None Found", "No Matching Transactions To Delete")
            

        except sqlite3.Error as error:
            messagebox.showerror("Error", str(error))
        finally:
            # apparently i have to specify for all of them
            global iteration
            self.all_transactions()
            self.calculate_cash()
            self.plot_chart1()
            iteration+=1


            




    def export_csv(self):
        success_or_failure = 0
        try:
            connection = sqlite3.connect(DB_NAME)
            cursor = connection.cursor()
            cursor.execute("SELECT date, type, category, amount, notes FROM transactions")
            all_rows = cursor.fetchall()

            with open (EXPORT_FILE, mode="w", newline="", encoding="utf-8") as Export:
                writing = csv.writer(Export)
                writing.writerow(["date", "type", "category", "amount", "notes"])
                writing.writerows(all_rows)
                success_or_failure += 1

        except Exception as error:
            messagebox.showerror("Export Error", str(error))
            connection.close()
            return

        finally:
            connection.close()
        if success_or_failure > 0:
            messagebox.showinfo("Export Completed", f"Exported {len(all_rows)} rows to {EXPORT_FILE}")
            



    def import_csv(self):
        # needed to specify it here
        global iteration
        # allows the user to input files but only accecpts them in csv format
        filepathway = filedialog.askopenfilename(title="Select CSV File To Import", initialfile=IMPORT_FILE, filetypes=[("CSV files", "*.csv")],)
        # if no pathway is given return nothing and had to put it up here otherwise the program would think its an import error
        if not filepathway:
            return

        
        connection = sqlite3.connect(DB_NAME)
        counting = 0
        
        try:
            with open (IMPORT_FILE, mode="r", newline="", encoding="utf-8") as Import:
                reading = csv.reader(Import)
                cursor = connection.cursor()


                for rows in reading:
                    if not rows or rows[0].lower().strip() == "date":
                        continue
                        "just continue if the row does not exist or the first check and the second check is to see if the first row contains date and if it does"
                        "skip it as its the headers row and does not need to be added to the actual values."

                    date_value = rows[0].strip()
                    type_value = rows[1].strip()
                    category_value = rows[2].strip()
                    amount_value = float(rows[3].strip())
                    if len(rows) > 4:
                        notes_value = rows[4].strip()
                    else:
                        notes_value = ""

                    cursor.execute("INSERT INTO transactions (date, type, category, amount, notes) VALUES (?, ?, ?, ?, ?)", 
                    (date_value, type_value, category_value, amount_value, notes_value))
                    #removed plotting to not get a line straight through the bottom
                    self.calculate_cash()
                    iteration+=1
                    counting += 1
                    
                connection.commit()
                #allows import history to be seen
                self.all_transactions()





        except FileNotFoundError as error:
            connection.close()
            messagebox.showerror("Error", "No import file selected or blank")
            return


        except Exception as error:
            connection.close()
            messagebox.showerror("Error", str(error))
            return


        connection.close()
        
        
        if counting == 0:
            messagebox.showinfo("Imported CSV", "No new transactions added")
        else:
            messagebox.showinfo("Imported CSV", f"Imported {counting} transactions.")
        

    def all_transactions (self):
        # found this use case for tk.END which refers to the end of the last line in the listbox and here is the link: https://anzeljg.github.io/rin2/book2/2405/docs/tkinter/listbox.html
        # i used it to basically delete the entire list if there was anything in there to begin with and prevent lots of duplication by accident or intentional.
        self.listbox1.delete(0, tk.END)

        connection = sqlite3.connect(DB_NAME)
        cursor = connection.cursor()
        cursor.execute("SELECT * FROM transactions")
        allofit = cursor.fetchall()
        connection.close()

        #after the delete which is basically a full delete of whats inside listbox1 and the fetchall from transactions to get all rows
        # then inside a for loop using a variable that skips rows[0] as that is the index that should not be shown to the user 
        # it then goes and inserts the values from the end of listbox1  
        for rows in allofit:
            skipping_index = f"{rows[1]} {rows[2]} {rows[3]} {rows[4]} {rows[5]}"
            self.listbox1.insert(tk.END, skipping_index)

    def the_big_reset(self):
        # the great reset aka the wiping out of what was left after tkinter terminal was exited by setting it back to being blank or their base values such as cash and iteration. 
        # and deleting the transactions which held all the sqlite data put into it

        global cash, iteration
        try:
            connection = sqlite3.connect(DB_NAME)
            cursor = connection.cursor()
            cursor.execute("DELETE FROM transactions")
            connection.commit()
            connection.close()
        finally:
            cash = 0.0
            iteration = 0



    
    


if __name__ == "__main__":
    root = ttkb.Window(themename="litera")
    app = Application(root)
    root.mainloop()

        






