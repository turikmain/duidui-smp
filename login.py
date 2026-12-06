print("=== CYBER LOGIN ===")

correct_password = "12345"

for attempt in range(3):
    password = input("Password: ")

    if password == correct_password:
        print("ACCESS GRANTED")
        break
    else:
        print("WRONG PASSWORD")
else:
    print("ACCESS BLOCKED")
