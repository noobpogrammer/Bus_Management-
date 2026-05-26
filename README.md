# Bus Flow — Bus Management System

A Python desktop application for booking bus tickets, built with Tkinter and CSV-based data storage.

## Features

- **User Authentication** — Sign up and log in with validated credentials
- **Ticket Booking** — Book seats on buses from Karachi to 5 destinations
- **Visual Seat Map** — Color-coded seat grid (available / selected / booked)
- **View & Cancel Bookings** — Browse your booking history and cancel any booking
- **Persistent Storage** — All users and bookings are saved to CSV files

## Destinations & Prices

| Destination | Price (PKR) |
|-------------|-------------|
| Hyderabad   | 3,000       |
| Sukkur      | 6,000       |
| Islamabad   | 8,000       |
| Quetta      | 7,000       |
| Sialkot     | 7,500       |

## Requirements

- Python 3.x
- Tkinter (included with standard Python)
- No external packages required

## How to Run

```bash
python bus_management.py
```

## Usage

1. **Sign Up** — Create an account with a valid username, email, and password
2. **Log In** — Enter your credentials to access the booking page
3. **Select a Route** — Choose a destination, date, and time slot
4. **Pick Seats** — Click seats on the grid to select them (green = selected, red = taken)
5. **Book** — Click "Book Tickets" to confirm your reservation
6. **Manage Bookings** — Use "View My Bookings" to see or cancel existing bookings

## Validation Rules

- **Username**: must start with a lowercase letter and contain at least 3 digits
- **Password**: minimum 6 characters, must include letters and numbers
- **Email**: must be a valid `@domain.com` format

## File Structure

```
bus_management.py   # Main application
users.csv           # Created on first run — stores user accounts
bookings.csv        # Created on first run — stores booking records
```

## Screenshots

> Login screen, seat selection grid, and booking summary dialogs.

## License

MIT License
