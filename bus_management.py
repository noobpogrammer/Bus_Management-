import tkinter as tk
from tkinter import ttk, messagebox
import csv
import os
import re
from datetime import datetime, timedelta


# Files for storing user and booking data
USER_FILE = "users.csv"
BOOKING_FILE = "bookings.csv"

# Global variables
seat_prices = {"Hyderabad": 3000, "Sukkur": 6000, "Islamabad": 8000, "Quetta": 7000, "Sialkot": 7500}
selected_seats = []
seat_buttons = {}
current_user = None
booked_seats = {}


# Ensure CSV files exist
def initialize_files():
    if not os.path.exists(USER_FILE):
        with open(USER_FILE, mode='w', newline='') as file:
            writer = csv.writer(file)
            writer.writerow(["Username", "Password"])  # Header for user data

    if not os.path.exists(BOOKING_FILE):
        with open(BOOKING_FILE, mode='w', newline='') as file:
            writer = csv.writer(file)
            writer.writerow(
                ["bookingid,Username", "Bus Name", "Destination", "Time Slot","date", "Selected Seats", "Total Cost"])
def validate_username(username):
     if username[0].islower():
                digit_count = sum(1 for char in username if char.isdigit())
                if digit_count >= 3:
                    return True
                else:
                    messagebox.showerror("Error", "The  username must contain at least 3 integers.")
                    return False
     else:
                messagebox.showerror("Error", "The username should have the first letter lower .")
                return False          
            

# User authentication
def validate_password(password,confirm_password):
    if len(password) < 6 or not re.search(r"[A-Za-z]", password) or not re.search(r"[0-9]", password):
        messagebox.showerror("Error", "minimum lenghth should be six and password should a character and number")
        return False
    if password != confirm_password:
     messagebox.showerror("Error", "confiem password should be equal to password")
     return False
      
    return True
def validate_gmail(gmail):
    if gmail[-4:] == '.com':
        at_index = gmail.rfind('@')
        dot_index = gmail.rfind('.')
        if at_index < dot_index and at_index != -1:
            return True
        else:
            messagebox.showerror("Error", "The Gmail  should be before .com.")
            return False
    else:
        messagebox.showerror("Error", "The gmail must be in the form of '<xyz>@local domain.com")
        return False



def signup(username, password, gmail,confirm_password,):
    try:
        # Ensure username, password, and Gmail are not empty
        if not username or not password or not gmail or not confirm_password:
            raise ValueError("Username, password, and Gmail cannot be empty.")

        # Validate username
        if not validate_username(username):
            return False
        # Validate password
        if not validate_password(password,confirm_password):
            raise ValueError("Password must be at least 6 characters long and include both letters and numbers.")

        # Validate Gmail
        if not validate_gmail(gmail):
            raise ValueError

        # Check if username already exists
        with open(USER_FILE, mode='r') as file:
            reader = csv.reader(file)
            for row in reader:
                if row[0] == username and row[2] == gmail:
                    raise ValueError("Username already exists. Please choose a different one.")

        # Write new user to file
        with open(USER_FILE, mode='a', newline='') as file:
            writer = csv.writer(file)
            writer.writerow([username, password, gmail])
            messagebox.showinfo("Signup Successful", "Your account has been created! You can now log in.")
            reload_booked_seats()
            signup_window.destroy()
            
    except ValueError as ve:
        messagebox.showerror("Signup Error", str(ve))  # Display validation errors
    except Exception as e:
        messagebox.showerror("Error", f"An unexpected error occurred: {str(e)}")



def login(username,password):
    global current_user
    try:
        if not username or not password:
            raise ValueError("Username and password cannot be empty.")

        with open(USER_FILE, mode='r') as file:
            reader = csv.reader(file)
            for row in reader:
                if row[0] == username and row[1] == password :
                    current_user = username
                    messagebox.showinfo("Login Successful", f"Welcome, {username}!")
                    show_booking_page()
                    return
        raise ValueError("Invalid username or password.")
    except ValueError as ve:
        messagebox.showerror("Login Error", ve)
    except Exception as e:
        messagebox.showerror("Error", f"An unexpected error occurred: {e}")
def reload_booked_seats():
    global booked_seats
    booked_seats.clear()
    try:
        with open(BOOKING_FILE, mode='r') as file:
            reader = csv.reader(file)
            for row in reader:
                destination = row[3]
                time_slot = row[4]
                seats = row[6].split(", ")
                key = (destination, time_slot)
                if key not in booked_seats:
                    booked_seats[key] = []
                booked_seats[key].extend(seats)
    except FileNotFoundError:
        booked_seats = {}

# Call reload_booked_seats during initialization
reload_booked_seats()


# Reset seat selection
def reset_seats():
    global selected_seats
    selected_seats = []
    key = (destination_var.get(), time_slot_var.get())
    for seat_no, seat_btn in seat_buttons.items():
        if seat_no not in booked_seats.get(key, []):
            seat_btn.config(bg="SystemButtonFace")

# Update seat display dynamically
def update_seat_display():
    key = (destination_var.get(), time_slot_var.get())
    for seat_no, seat_btn in seat_buttons.items():
        if seat_no in booked_seats.get(key, []):
            seat_btn.config(bg="red")
        else:
            seat_btn.config(bg="SystemButtonFace")


# Select/deselect seats
def select_seat(seat_no):
    try:
        key = (destination_var.get(), time_slot_var.get())
        if seat_no in booked_seats.get(key, []):
            messagebox.showerror("Seat Error", "This seat is already booked.")
            return

        if seat_no in selected_seats:
            selected_seats.remove(seat_no)
            seat_buttons[seat_no].config(bg="SystemButtonFace")
        else:
            selected_seats.append(seat_no)
            seat_buttons[seat_no].config(bg="lightgreen")
    except Exception as e:
        messagebox.showerror("Error", f"An error occurred while selecting seats: {e}")

# Save booking to CSV
def save_booking_to_file(user, bus_name, destination, time_slot, seats, date, cost):
    """Save a booking to the CSV file with a unique booking ID."""
    try:
        # Initialize booking ID
        booking_id = 1  # Start from 1 by default

        # Debug: Log the start of ID generation
        print("Starting booking ID generation...")

        # Check if the bookings file exists and read its content
        if os.path.exists(BOOKING_FILE):
            with open(BOOKING_FILE, mode='r') as file:
                reader = csv.reader(file)
                bookings = list(reader)  # Read all rows

                if bookings:  # Check if the file is not empty
                    # Debug: Log the bookings read from the file
                    print(f"Bookings read: {bookings}")

                    # Extract the first column (booking ID) and find the highest ID
                    try:
                        valid_ids = [int(row[0]) for row in bookings if row and row[0].isdigit()]
                        # Debug: Log valid IDs
                        print(f"Valid booking IDs: {valid_ids}")
                        if valid_ids:
                            booking_id = max(valid_ids) + 1  # Increment for the new booking
                    except ValueError as ve:
                        # Debug: Log the exception
                        print(f"Error parsing booking IDs: {ve}")
                        booking_id = 1

        # Debug: Log the generated booking ID
        print(f"Generated booking ID: {booking_id}")

        # Append the new booking to the file
        with open(BOOKING_FILE, mode="a", newline='') as file:
            writer = csv.writer(file)
            writer.writerow([booking_id, user, bus_name, destination, time_slot, date, ", ".join(seats), cost])

        # Debug: Confirm booking save
        print(f"Booking saved with ID {booking_id}")

        # Update in-memory booked seats
        key = (destination, time_slot)
        if key not in booked_seats:
            booked_seats[key] = []
        booked_seats[key].extend(seats)

        return booking_id  # Return the booking ID for reference

    except Exception as e:
        # Debug: Log any unexpected errors
        print(f"Unexpected error in save_booking_to_file: {e}")
        messagebox.showerror("Error", f"Failed to save booking data: {e}")
        return None

# Book tickets
def book_tickets():
    try:
        if not destination_var.get():
            raise ValueError("Please select a destination.")
        if not time_slot_var.get():
            raise ValueError("Please select a time slot.")
        if not selected_seats:
            raise ValueError("No seats selected.")
        if not date_var.get():
            raise ValueError("Please select a date.")

        total_cost = len(selected_seats) * seat_prices[destination_var.get()]
        bus_name = f"K{destination_var.get()[0].upper()}{time_slot_var.get()[0]}"

        save_booking_to_file(current_user, bus_name, destination_var.get(), time_slot_var.get(), selected_seats, date_var.get(),
                             total_cost)

        summary = f"Destination: {destination_var.get()}\nBus Name: {bus_name}\nDate: {date_var.get()}\n"
        summary += f"Selected Seats: {', '.join(selected_seats)}\nTotal Cost: Rs. {total_cost}"
        messagebox.showinfo("Booking Summary", summary)
        reset_seats()
    except ValueError as ve:
        messagebox.showerror("Input Error", ve)
    except Exception as e:
        messagebox.showerror("Error", f"An unexpected error occurred: {e}")



# Search bookings
def search_bookings():
    try:
        with open(BOOKING_FILE, mode='r') as file:
            reader = csv.reader(file)
            bookings = [row for row in reader if row[1] == current_user]

        if not bookings:
            messagebox.showinfo("No Bookings", "You have no bookings.")
            return

        booking_summary = "\n\n".join([
            f"Bus Name: {b[1]}\nDestination: {b[2]}\nTime Slot: {b[3]}\nSeats: {b[4]}\nCost: Rs. {b[5]}"
            for b in bookings[1:]  # Skip header
        ])
        messagebox.showinfo("Your Bookings", booking_summary)
    except Exception as e:
        messagebox.showerror("Error", f"Failed to search bookings: {e}")

def cancel_booking(booking_id, view_window):
    """Function to cancel a specific booking."""
    try:
        # Read the bookings from the file
        with open(BOOKING_FILE, mode='r') as file:
            reader = csv.reader(file)
            bookings = list(reader)  # Read all rows into a list

        # Ensure `booking_id` is treated as a string for comparison
        bookings_to_keep = [booking for booking in bookings if booking[0] != str(booking_id)]

        # If the booking was not found
        if len(bookings) == len(bookings_to_keep):
            messagebox.showerror("Error", "Booking not found.")
            return

        # Write the updated bookings back to the file
        with open(BOOKING_FILE, mode='w', newline='') as file:
            writer = csv.writer(file)
            writer.writerows(bookings_to_keep)

        # Refresh seat availability
        reload_booked_seats()
        update_seat_display()

        # Inform the user that the booking has been canceled
        messagebox.showinfo("Success", "Your booking has been successfully canceled.")

        # Refresh the view bookings window
        view_window.destroy()  # Close the current window
        view_bookings()  # Reopen the updated view bookings window

    except Exception as e:
        messagebox.showerror("Error", f"Failed to cancel booking: {str(e)}")


def view_bookings():
    """Function to display the user's bookings and provide cancellation options."""
    view_window = tk.Toplevel(root)
    view_window.title("Your Bookings")
    view_window.geometry("600x400")

    tk.Label(view_window, text=f"Bookings for {current_user}", font=("Arial", 16)).pack(pady=10)

    try:
        with open(BOOKING_FILE, mode='r') as file:
            reader = csv.reader(file)
            bookings = [row for row in reader if row[1] == current_user]

        if not bookings:
            tk.Label(view_window, text="You have no bookings.", font=("Arial", 12), fg="red").pack(pady=10)
        else:
            canvas = tk.Canvas(view_window)
            canvas.pack(side="left", fill="both", expand=True)

            scrollbar = tk.Scrollbar(view_window, orient="vertical", command=canvas.yview)
            scrollbar.pack(side="right", fill="y")

            frame = tk.Frame(canvas)
            canvas.create_window((0, 0), window=frame, anchor="nw")
            canvas.configure(yscrollcommand=scrollbar.set)

            for booking in bookings:
                booking_id = booking[0]  # Ensure booking_id is captured in this iteration
                booking_summary = f"Bus Name: {booking[2]}\n"
                booking_summary += f"Destination: {booking[3]}\n"
                booking_summary += f"Time Slot: {booking[4]}\n"
                booking_summary += f"Seats: {booking[6]}\n"
                booking_summary += f"Date: {booking[5]}\n\n"
                booking_summary += f"Total Cost Rs: {booking[7]}\n\n"

                label = tk.Label(frame, text=booking_summary, font=("Arial", 12))
                label.pack(pady=10, anchor="w")

                # Use a lambda with a default argument to bind the current booking_id
                cancel_button = tk.Button(
                    frame,
                    text="Cancel Booking",
                    font=("Arial", 10),
                    command=lambda booking_id=booking_id: cancel_booking(booking_id, view_window)
                )
                cancel_button.pack(pady=5)

            frame.update_idletasks()
            canvas.config(scrollregion=canvas.bbox("all"))

    except Exception as e:
        messagebox.showerror("Error", f"Failed to retrieve bookings: {str(e)}")

                

# Sample root window
# Booking page
def show_booking_page():
    for widget in root.winfo_children():
        widget.destroy()

    # Main Frame
    main_frame = tk.Frame(root)
    main_frame.pack(fill="both", expand=True, padx=10, pady=10)

    # Center Align the Frame
    main_frame.place(relx=0.5, rely=0.5, anchor="center")

    # Welcome Label
    tk.Label(main_frame, text=f"Welcome, {current_user}", font=("Arial", 16)).grid(row=0, column=0, columnspan=2, pady=10)

    # Destination Section
    tk.Label(main_frame, text="From: Karachi", font=("Arial", 12)).grid(row=1, column=0, sticky="w", pady=5)
    tk.Label(main_frame, text="To:", font=("Arial", 12)).grid(row=2, column=0, sticky="w", pady=5)
    global destination_var
    destination_var = tk.StringVar()
    destination_dropdown = ttk.Combobox(
        main_frame, textvariable=destination_var,
        values=["Hyderabad", "Sukkur", "Islamabad", "Quetta", "Sialkot"],
        state="readonly"
    )
    destination_dropdown.grid(row=2, column=1, pady=5)

    # Date Section
    tk.Label(main_frame, text="Select Date:", font=("Arial", 12)).grid(row=3, column=0, sticky="w", pady=5)
    global date_var
    date_var = tk.StringVar()
    dates = [(datetime.now() + timedelta(days=i)).strftime("%d-%m-%Y") for i in range(30)]
    date_dropdown = ttk.Combobox(main_frame, textvariable=date_var, values=dates, state="readonly")
    date_dropdown.grid(row=3, column=1, pady=5)

    # Time Slot Section
    tk.Label(main_frame, text="Select Time Slot:", font=("Arial", 12)).grid(row=4, column=0, sticky="w", pady=5)
    global time_slot_var
    time_slot_var = tk.StringVar()
    time_slot_dropdown = ttk.Combobox(
        main_frame, textvariable=time_slot_var,
        values=["1 (10 AM)", "2 (12 PM)", "3 (3 PM)"],
        state="readonly"
    )
    time_slot_dropdown.grid(row=4, column=1, pady=5)

    destination_dropdown.bind("<<ComboboxSelected>>", lambda e: update_seat_display())
    date_dropdown.bind("<<ComboboxSelected>>", lambda e: update_seat_display())
    time_slot_dropdown.bind("<<ComboboxSelected>>", lambda e: update_seat_display())

    # Seat Selection Section
    seat_frame = tk.Frame(main_frame, bd=2, relief="groove")
    seat_frame.grid(row=5, column=0, columnspan=2, pady=20, padx=10)

    tk.Label(seat_frame, text="Seats: Available | Selected [Green] | Booked [Red]",
             font=("Arial", 10), fg="blue").grid(row=0, columnspan=10, pady=5)
    seat_number = 1
    for row in range(6):
        tk.Label(seat_frame, text=f"Row {row + 1}", font=("Arial", 10)).grid(row=row + 1, column=0, padx=10)
        for col in range(5):
            if col == 2:
                tk.Label(seat_frame, width=2).grid(row=row + 1, column=col + 1)
                continue
            seat_no = f"S{seat_number}"
            seat_btn = tk.Button(seat_frame, text=seat_no, width=5, height=2, command=lambda s=seat_no: select_seat(s))
            seat_btn.grid(row=row + 1, column=col + 1, padx=5, pady=5)
            seat_buttons[seat_no] = seat_btn
            seat_number += 1

    update_seat_display()

    # Buttons
    button_frame = tk.Frame(main_frame)
    button_frame.grid(row=6, column=0, columnspan=2, pady=10)

    tk.Button(button_frame, text="Book Tickets", bg="blue", fg="white", font=("Arial", 12), command=book_tickets).pack(
        side="left", padx=10)
    tk.Button(button_frame, text="View My Bookings", bg="green", fg="white", font=("Arial", 12),
              command=view_bookings).pack(side="left", padx=10)
    tk.Button(button_frame, text="Logout", bg="red", fg="white", font=("Arial", 12), command=show_login).pack(side="left",
                                                                                                             padx=10)


def show_signup():
    global signup_window
    signup_window = tk.Toplevel(root)
    signup_window.title("Sign-Up Page")
    signup_window.geometry("300x250")  # Adjust size as needed

    signup_window.attributes("-topmost", True)


    # Create labels and entry fields in the Toplevel window
    tk.Label(signup_window, text="Username:").grid(row=0, column=0, padx=10, pady=5)
    username_entry = tk.Entry(signup_window)
    username_entry.grid(row=0, column=1, padx=10, pady=5)

    tk.Label(signup_window, text="Email:").grid(row=1, column=0, padx=10, pady=5)
    gmail_entry = tk.Entry(signup_window)
    gmail_entry.grid(row=1, column=1, padx=10, pady=5)

    tk.Label(signup_window, text="Password:").grid(row=2, column=0, padx=10, pady=5)
    password_entry = tk.Entry(signup_window, show="*")
    password_entry.grid(row=2, column=1, padx=10, pady=5)

    tk.Label(signup_window, text="Confirm Password:").grid(row=3, column=0, padx=10, pady=5)
    confirm_password_entry= tk.Entry(signup_window, show="*")
    confirm_password_entry.grid(row=3, column=1, padx=10, pady=5) 
    tk.Button(signup_window, text="Signup", command=lambda: signup(username_entry.get(), password_entry.get(),gmail_entry.get(),confirm_password_entry.get())).grid(row=4, column=0, columnspan=2, pady=10) 
      

# Main login/signup window
def show_login():
    for widget in root.winfo_children():
        widget.destroy()

    tk.Label(root, text="Bus Flow", font=("Arial", 18, "bold")).pack(pady=10)

    tk.Label(root, text="Username:", font=("Arial", 12)).pack()
    username_entry = tk.Entry(root)
    username_entry.pack()

    tk.Label(root, text="Password:", font=("Arial", 12)).pack()
    password_entry = tk.Entry(root, show="*")   
    password_entry.pack()
    

    

    tk.Button(root, text="Login", command=lambda: login(username_entry.get(), password_entry.get(),)).pack(pady=5)
    tk.Button(root, text="Signup", command=show_signup).pack(pady=5)

# Initialize application
root = tk.Tk()
root.title("Bus Flow")
root.geometry("800x100")
initialize_files()
show_login()
root.mainloop()