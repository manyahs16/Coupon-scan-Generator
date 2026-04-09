import cv2
import json
import tkinter as tk
from tkinter import messagebox
from datetime import datetime

JSON_FILE = "coupons.json"

def scan_coupon():
    cap = cv2.VideoCapture(0)
    detector = cv2.QRCodeDetector()

    while True:
        ret, frame = cap.read()
        if not ret:
            continue

        data, bbox, _ = detector.detectAndDecode(frame)
        if data:
            coupon_id = data.strip()

            try:
                with open(JSON_FILE, "r") as file:
                    coupons = json.load(file)
            except (FileNotFoundError, json.JSONDecodeError):
                messagebox.showerror("Error", "No coupon database found.")
                break

            if coupon_id in coupons:
                coupon = coupons[coupon_id]

                try:
                    expiry_date = datetime.strptime(coupon["valid_until"], "%Y-%m-%d %H:%M")
                    if expiry_date < datetime.now():
                        messagebox.showwarning("Expired Coupon", "This coupon has expired.")
                        break
                except ValueError:
                    messagebox.showerror("Invalid Data", "Invalid expiry format.")
                    break

                if not coupon["used"]:
                    messagebox.showinfo("Valid Coupon", f"Details: {coupon}")
                    coupons[coupon_id]["used"] = True
                    with open(JSON_FILE, "w") as file:
                        json.dump(coupons, file, indent=4)
                    messagebox.showinfo("Success", "Coupon marked as used.")
                else:
                    messagebox.showwarning("Used Coupon", "This coupon has already been used!")
            else:
                messagebox.showerror("Invalid Coupon", "This coupon is not valid.")

            break

        cv2.imshow("QR Code Scanner", frame)
        if cv2.waitKey(1) & 0xFF == ord("q"):
            break

    cap.release()
    cv2.destroyAllWindows()

root = tk.Tk()
root.title("Coupon QR Code Scanner")
root.geometry("300x150")
tk.Button(root, text="Scan QR Code", command=scan_coupon).pack(pady=40)
root.mainloop()
