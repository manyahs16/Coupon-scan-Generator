import qrcode
import json
import uuid
import tkinter as tk
from tkinter import messagebox
from datetime import datetime
from PIL import Image, ImageTk

JSON_FILE = "coupons.json"
ADMIN_PASSWORD = "admin123"

# Cafe menu with prices
CAFE_MENU = {
    "Coffee": 60,
    "Tea": 40,
    "Sandwich": 90,
    "Cake": 70,
    "Smoothie": 120,
    "Pastry": 80,
    "Juice": 50
}

def get_user_feedback(coupon_id):
    feedback_win = tk.Toplevel()
    feedback_win.title("Submit Feedback")
    feedback_win.geometry("300x300")

    tk.Label(feedback_win, text="Rate your experience (1 to 5 stars):").pack(pady=5)
    rating_var = tk.IntVar(value=5)
    for i in range(1, 6):
        tk.Radiobutton(feedback_win, text=str(i), variable=rating_var, value=i).pack(anchor="w")

    tk.Label(feedback_win, text="Additional comments (optional):").pack(pady=5)
    comment_entry = tk.Text(feedback_win, height=5, width=30)
    comment_entry.pack(pady=5)

    def submit_feedback():
        rating = rating_var.get()
        comment = comment_entry.get("1.0", "end").strip()

        try:
            with open(JSON_FILE, "r") as file:
                coupons = json.load(file)
        except (FileNotFoundError, json.JSONDecodeError):
            coupons = {}

        if coupon_id in coupons:
            if "feedback" not in coupons[coupon_id]:
                coupons[coupon_id]["feedback"] = []
            coupons[coupon_id]["feedback"].append({
                "timestamp": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
                "rating": rating,
                "comment": comment
            })

            with open(JSON_FILE, "w") as file:
                json.dump(coupons, file, indent=4)

            messagebox.showinfo("Thank you!", "Your feedback has been recorded.")
        else:
            messagebox.showerror("Error", "Coupon not found to save feedback.")

        feedback_win.destroy()

    submit_btn = tk.Button(feedback_win, text="Submit Feedback", command=submit_feedback)
    submit_btn.pack(pady=10)

def show_qr_image(qr_filename):
    # Open a new window to display QR code
    qr_win = tk.Toplevel()
    qr_win.title("Coupon QR Code")

    img = Image.open(qr_filename)
    img = img.resize((250, 250))
    img_tk = ImageTk.PhotoImage(img)

    label = tk.Label(qr_win, image=img_tk)
    label.image = img_tk
    label.pack()

def generate_coupon():
    discount = discount_entry.get()
    valid_until_date = valid_until_entry.get()
    cafe_name = cafe_name_entry.get()

    if not discount or not valid_until_date or not cafe_name:
        messagebox.showerror("Input Error", "Please fill all fields")
        return

    # Validate discount as float or int
    try:
        discount_val = float(discount)
        if not (0 <= discount_val <= 100):
            raise ValueError
    except ValueError:
        messagebox.showerror("Input Error", "Discount must be a number between 0 and 100")
        return

    # Auto-set expiry time to 11:59 PM
    full_valid_until = valid_until_date.strip() + " 23:59"

    try:
        datetime.strptime(full_valid_until, "%Y-%m-%d %H:%M")  # Validate date/time format
    except ValueError:
        messagebox.showerror("Date Format Error", "Enter date in YYYY-MM-DD format")
        return

    selected_items = []
    total_price = 0
    for item, var in menu_vars.items():
        if var.get():
            price = CAFE_MENU[item]
            selected_items.append({
                "item": item,
                "price": price
            })
            total_price += price

    if not selected_items:
        messagebox.showerror("Selection Error", "Please select at least one menu item")
        return

    try:
        with open(JSON_FILE, "r") as file:
            coupons = json.load(file)
    except (FileNotFoundError, json.JSONDecodeError):
        coupons = {}

    coupon_id = str(uuid.uuid4())

    # Calculate price after discount
    price_after_discount = total_price * (1 - discount_val / 100)

    coupon_details = {
        "id": coupon_id,
        "discount_percent": discount_val,
        "valid_until": full_valid_until,
        "cafe_name": cafe_name,
        "used": False,
        "menu_items": selected_items,
        "total_price": total_price,
        "price_after_discount": round(price_after_discount, 2),
        "feedback": []
    }

    coupons[coupon_id] = coupon_details

    with open(JSON_FILE, "w") as file:
        json.dump(coupons, file, indent=4)

    qr = qrcode.make(coupon_id)
    qr_filename = f"coupon_{coupon_id}.png"
    qr.save(qr_filename)

    messagebox.showinfo("Success",
                        f"Coupon QR Generated and saved as:\n{qr_filename}\n\nCoupon Code:\n{coupon_id}\n"
                        f"Total Price: ${total_price:.2f}\nPrice After {discount_val}% Discount: ${price_after_discount:.2f}")

    show_qr_image(qr_filename)
    get_user_feedback(coupon_id)

def open_generator_window():
    global discount_entry, valid_until_entry, cafe_name_entry, menu_vars

    window = tk.Tk()
    window.title("Coupon Generator")
    window.geometry("450x550")

    tk.Label(window, text="Discount (%):").pack(pady=5)
    discount_entry = tk.Entry(window)
    discount_entry.pack()

    tk.Label(window, text="Valid Until (YYYY-MM-DD):").pack(pady=5)
    valid_until_entry = tk.Entry(window)
    valid_until_entry.pack()

    tk.Label(window, text="Café Name:").pack(pady=5)
    cafe_name_entry = tk.Entry(window)
    cafe_name_entry.pack()

    tk.Label(window, text="Select Menu Items:").pack(pady=10)

    menu_vars = {}
    for item, price in CAFE_MENU.items():
        var = tk.IntVar()
        cb = tk.Checkbutton(window, text=f"{item} (${price:.2f})", variable=var)
        cb.pack(anchor="w")
        menu_vars[item] = var

    tk.Button(window, text="Generate Coupon", command=generate_coupon).pack(pady=20)

    window.mainloop()

def verify_admin():
    def check_password():
        if password_entry.get() == ADMIN_PASSWORD:
            password_window.destroy()
            open_generator_window()
        else:
            messagebox.showerror("Access Denied", "Incorrect password")

    password_window = tk.Tk()
    password_window.title("Admin Login")
    password_window.geometry("300x120")

    tk.Label(password_window, text="Enter Admin Password").pack(pady=10)
    password_entry = tk.Entry(password_window, show="*")
    password_entry.pack(pady=5)
    tk.Button(password_window, text="Login", command=check_password).pack(pady=10)

    password_window.mainloop()

verify_admin()
