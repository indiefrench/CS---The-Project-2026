import tkinter as tk
from tkinter import messagebox
import csv
from PIL import Image, ImageTk
from datetime import datetime 

#states the maximum number of tables within BookBrew.
MAX_tables = 40

#----Classes----

class User:
    #defines a user
    def __init__(self, userID, email, password, firstname, surname, phone, address, postcode, DoB, isAdmin, isHigherAdmin):
        self.userID = userID
        self.email = email
        self.password = password
        self.firstname = firstname
        self.surname = surname
        self.phone = phone #must be len(11)
        self.address = address
        self.postcode = postcode
        self.DoB = DoB #format dd/mm/yyyy
        self.isAdmin = (isAdmin == "True") #if user is admin level 
        self.isHigherAdmin = (isHigherAdmin == "True") #if user is higher admin level (admin must be true if higher admin is true)

class Book:
    #defines a book
    def __init__(self, bookID, image, title, genre, author, description, releaseyear, pagenum, totalcopies):
        self.bookID = bookID
        self.image = image #filepath = BookCover/(book title)
        self.title = title
        self.genre = genre
        self.author = author
        self.description = description 
        self.releaseyear = releaseyear 
        self.pagenum = pagenum #int (must be +ve)
        self.totalcopies = totalcopies #int (must be +ve)

class Request:
    #defines a delivery/collection request
    def __init__(self, bookID, userID, tablenum, request_type, timestamp):
        self.bookID = bookID
        self.userID = userID
        self.tablenum = tablenum
        self.request_type = request_type #collection/delivery
        self.timestamp = timestamp #format - dd/mm/yyyy HH:MM:SS

class Review:
    #defines a review
    def __init__(self, bookID, userID, rating, description, timestamp):
        self.bookID = bookID
        self.userID = userID
        self.rating = rating #out of 5
        self.description = description
        self.timestamp = timestamp #format - dd/mm/yyyy HH:MM:SS

#----Utilities----

def LoadAllUserReviews(userID):
    #loads all reviews left by a specific user and places them into a list

    reviews=[]#the list

    with open("reviews.csv", newline="") as file:
        reader = csv.DictReader(file)
        for row in reader:
            #to match to specific user (userID)
            if row["userID"] == str(userID):
                reviews.append(Review(row["bookID"], row["userID"], row["rating"], row["description"], row["timestamp"]))
    return reviews

def LoadReviews(bookID):
    #loads all reviews left by all users on a specific book, places these into a list

    reviews = []#the list

    with open("reviews.csv", newline="") as file:
        reader = csv.DictReader(file)
        for row in reader:
            #to match to specific book (bookID)
            if row["bookID"] == str(bookID):
                reviews.append(Review(row["bookID"], row["userID"], row["rating"], row["description"], row["timestamp"]))
    return reviews

def SaveReview(bookID, userID, rating, description):
    #saves the review to reviews.csv with all relevant associated data
    with open("reviews.csv", "a", newline="") as file:
        writer = csv.writer(file)
        writer.writerow([
            bookID,
            userID,
            rating,
            description,
            datetime.now().strftime("%d/%m/%Y %H:%M:%S") #time right now dd/mm/yyyy HH/MM/SS
        ])

def LoadRequests():
    #loads the requests by index from adminstream.csv

    requests = [] #stores them in a list

    with open("adminstream.csv", newline="") as file:
        reader = csv.reader(file)
        next(reader)
        for row in reader:
            if row:
                requests.append(Request(row[0], row[1], row[2], row[3], row[4])) #for each header in adminstream.csv (bookID, userID, tablenumber, option, timeRequested)
    return requests

def SaveRequests(requests):
    #saves requests to the adminstream.csv
    with open("adminstream.csv", "w", newline="") as file:
        writer = csv.writer(file)
        writer.writerow(["bookID","userID", "tablenum", "request_type", "timestamp"])
        for r in requests: #r = each individual request in the csv
            writer.writerow([r.bookID, r.userID, r.tablenum, r.request_type, r.timestamp])

def LoadBooks():
    #loads and reloads books after changes have been made. stores the data in a list

    books = []#the list

    with open("books.csv", newline="") as file:
        reader = csv.DictReader(file)
        for row in reader:
            book = Book(
                row["bookID"],
                row["image"],
                row["title"],
                row["genre"],
                row["author"],
                row["description"],
                row["releaseyear"],
                row["pagenum"],
                row["totalcopies"]
            )
            books.append(book)
    return books

def UpdateBookCsv(book, field, new_value):
    #updates certain fields in book.csv when a chnage has been made
    rows = []

    #opens books.csv
    with open("books.csv", newline="") as file:
        reader = csv.DictReader(file)
        headers = reader.fieldnames

        #for each row in the file
        for row in reader:
            if row["bookID"] == str(book.bookID): #if bookID in file = the chosen books bookID
                row[field] = new_value #the attribute field that needs to be changed thats linked to the chosen bookID gets updated to the new value

            rows.append(row)
    
    with open("books.csv", "w", newline="") as file:
        writer = csv.DictWriter(file, fieldnames=headers)
        writer.writeheader()
        writer.writerows(rows) #saves the file with the changes
    
def LoadUsers():
    #loads sers from csv into a list
    users = []
    with open("users.csv", newline="") as file:
        reader = csv.DictReader(file)
        for row in reader:
            all_users = User(
                row["userID"],
                row["email"],
                row["password"],
                row["firstname"],
                row["surname"],
                row["phone"],
                row["address"],
                row["postcode"],
                row["DoB"],
                row["isAdmin"],
                row["isHigherAdmin"]
            )
            users.append(all_users)
    return users

def UpdateUserCsv(user, field, new_value):
    #updates certain fields in csv when a chnage has been made
    rows = []

    #opens users.csv
    with open("users.csv", newline="") as file:
        reader = csv.DictReader(file)
        headers = reader.fieldnames

        #for each row in the file
        for row in reader:
            if row["userID"] == str(user.userID): #if userID in file = the current users userID
                row[field] = new_value #the attribute field that needs to be changed thats linked to the current usersID gets updated to the new value

            rows.append(row)
    
    with open("users.csv", "w", newline="") as file:
        writer = csv.DictWriter(file, fieldnames=headers)
        writer.writeheader()
        writer.writerows(rows) #saves the file with the changes

def get_UnavailableCopies(bookID):
    #grabs how many copies are unavailable per book (from adminstream.csv)
    
    #unavailable books starts from 0
    unavailable = 0

    #get requests from adminstream.csv
    requests = LoadRequests()
    #r = each specific request
    for r in requests:
        if r.bookID == str(bookID):
            if r.request_type == "Delivery": #if the book is seen to be requested for delivery, # unavailable +1 
                unavailable += 1 #one more unavailable
            elif r.request_type == "Collection": #if the book is seen to be requested for collection, # unavailable +1 
                unavailable -= 1 #one more available
    return max(0, unavailable)

def get_AverageRating(bookID):
    #creates an average rating value for each book
    reviews = LoadReviews(bookID)
    if not reviews: #if there are no reviews for a book the books rating is null
        return None
    total = sum(int(r.rating) for r in reviews) #calculates to find average rating
    return total / len(reviews)

#----Frame-Management----

def SwitchFrame(root, new_frame):
    #used to switch between frames (used universally throughout program)
    #hides the previous frame and shows the new chosen frame
    for widget in root.winfo_children():
        widget.pack_forget()
    new_frame.pack(fill="both", expand=True)

#----Account----

def SearchAccount(root, user):
    search_frame = tk.Frame(root)
    
    #load all user as "users"
    users = LoadUsers()

    #creates frame to place search bar and filter options.
    find_frame = tk.Frame(search_frame)
    find_frame.pack()

    #creates search bar.
    search_lbl = tk.Label(find_frame, text="Search:")
    search_lbl.pack(side="left")
    search_entry = tk.Entry(find_frame)
    search_entry.pack(side="left")

    #creates scrollbar frame.
    canvas = tk.Canvas(search_frame)
    canvas.pack(side="left", fill="both", expand=True)

    #creates scrollbar.
    scrollbar = tk.Scrollbar(search_frame, orient="vertical", command=canvas.yview)
    scrollbar.pack(side="right", fill="y")
    canvas.configure(yscrollcommand=scrollbar.set)

    #creates frame to display users.
    content_frame = tk.Frame(canvas)
    canvas.create_window((0, 0), window=content_frame)
    content_frame.bind("<Configure>", lambda e: canvas.configure(scrollregion=canvas.bbox("all")))

    #number of columns(users).
    columns = 1

    def display_users(user_list):
        #removes all currently active widgets
        for widget in content_frame.winfo_children():
            widget.destroy()

        #for loop to read and display all users within users.csv.
        for i, u in enumerate(user_list):
            row = i // columns
            col = i % columns
            frame = tk.Frame(content_frame, bd=2, relief="groove")
            frame.grid(row=row, column=col)

            left_frame = tk.Frame(frame)
            left_frame.pack(side="left")

            right_frame = tk.Frame(frame)
            right_frame.pack(side="right", fill="both", expand=True)
        
            #displays all info for all users.
            #u = specific user within users.csv
            email = tk.Label(right_frame, text= u.email, font=("Arial", 10, "bold"), wraplength=200, justify="left")
            email.pack()

            firstname = tk.Label(right_frame, text=f"Firstname: {u.firstname}")
            firstname.pack()

            surname = tk.Label(right_frame, text=f"Surname: {u.surname}")
            surname.pack()

            phone = tk.Label(right_frame, text=f"Phone Number: {u.phone}")
            phone.pack()

            address = tk.Label(right_frame, text=f"Address: {u.address}")
            address.pack()

            #creates frame to place buttons.
            button_frame = tk.Frame(right_frame)
            button_frame.pack()

            #button to view/edit chosen accounts details
            view_btn = tk.Button(button_frame, text="View/Edit", command=lambda usr=u: ViewAccount(root, usr, user))
            view_btn.pack()

    def search_users(event=None):
        #query = user input(lowercase).
        query = search_entry.get().lower()
        #creates the filtered version of users
        filtered = [u for u in users if query in u.firstname.lower() or query in u.surname.lower() or query in u.userID or query in u.email.lower()]
        display_users(filtered) #displays the list of users but using the chosen filter 
    
    #applies search filter as its being typed.
    search_entry.bind("<KeyRelease>", search_users)
    display_users(users)

    #button to return to main menu
    back_btn = tk.Button(search_frame, text="Back", command=lambda: MainMenu_Display(root, user))
    back_btn.pack()
    
    SwitchFrame(root, search_frame)

def AllUserReviews(root, view_user, current_user):
    main_review_frame = tk.Frame(root)

    title_lbl = tk.Label(main_review_frame, text=f"Reviews by {view_user.firstname.title()} {view_user.surname.title()}", font=("Arial", 10, "bold"))
    title_lbl.pack()

    #scrollable canvas
    canvas = tk.Canvas(main_review_frame)
    canvas.pack(side="left", fill="both", expand=True)

    #creates scrollbar
    scrollbar = tk.Scrollbar(main_review_frame, orient="vertical", command=canvas.yview) #veritcle
    scrollbar.pack(side="right", fill="y") #across y-axis
    canvas.configure(yscrollcommand=scrollbar.set)

    content_frame = tk.Frame(canvas)
    canvas.create_window((0,0), window=content_frame, anchor="nw")
    content_frame.bind("<Configure>", lambda e: canvas.configure(scrollregion=canvas.bbox("all")))

    all_user_reviews = LoadAllUserReviews(view_user.userID) #grabs all reviews for the user being viewed

    if not all_user_reviews: #if the user hasnt left any reviews
        no_reviews = tk.Label(content_frame, text="No reviews", font=("Arial", 10, "bold"))
        no_reviews.pack()
    else:
        #loads book details
        books=LoadBooks()

        def delete_review(review_timestamp): #to delete reviews
            rows = []
            with open("reviews.csv", newline="") as file:
                reader = csv.DictReader(file)
                headers = reader.fieldnames
                for row in reader:
                    if not (row["userID"] == str(view_user.userID) and row["timestamp"] == review_timestamp):
                        rows.append(row)
            with open("reviews.csv", "w", newline="") as file:
                writer = csv.DictWriter(file, fieldnames=headers)
                writer.writeheader()
                writer.writerows(rows)  
            messagebox.showinfo("Success", "The review has been deleted.") #confirmation
            AllUserReviews(root, view_user, current_user) #return and reload

        for review in all_user_reviews:
            stars_display = "★" * int(review.rating) + "☆" * (5 - int(review.rating))
            book = next((b for b in books if b.bookID == review.bookID), None)
            book_title = book.title if book else "Unknown Book" #incase book has been deleted from library

            review_frame = tk.Frame(content_frame, bd=2, relief="groove", padx=10, pady=10)
            review_frame.pack(fill="x", padx=10, pady=5)

            #creates content of each review
            info_text = f"Book: {book_title}\n"
            info_text += f"{stars_display}\n"
            info_text += f"{review.description}\n"
            info_text += f"{review.timestamp}"

            #places the review content
            review_lbl = tk.Label(review_frame, text=info_text, justify="left", font=("Arial", 10))
            review_lbl.pack(anchor="w")     

            #users can delete their own reviews, admins can delete any review
            if current_user.isAdmin or current_user.userID == view_user.userID:
                del_btn = tk.Button(review_frame, text="Delete Review", font=("Arial", 10), command=lambda ts=review.timestamp: delete_review(ts))
                del_btn.pack(anchor="e", pady=(2, 0))

    #returns to account view
    back_btn = tk.Button(main_review_frame, text="Back", font=("Arial", 10), command=lambda: ViewAccount(root, view_user, current_user))
    back_btn.pack(pady=10)

    SwitchFrame(root, main_review_frame)
                    
def ViewAccount(root, view_user, current_user):
    view_frame = tk.Frame(root)

    #edits the specific field
    def edit_field(field_name, current_value, validation_func):
        edit_frame = tk.Frame(root)
        
        #center the edit content
        content_container = tk.Frame(edit_frame)
        content_container.place(relx=0.5, rely=0.5, anchor="center")
        
        #prompts to edit details
        #label to indicate where the current version of the desired attribute is
        current_lbl = tk.Label(content_container, text=f"Current {field_name}: ", font=("Arial", 10, "bold"))
        current_lbl.grid(row=0, column=0)

        #shows the current value for the desired attribute
        current_value_lbl = tk.Label(content_container, text=current_value)
        current_value_lbl.grid(row=0, column=1)

        #label to indicate where the new version of the desired attribute should be inputted
        new_lbl = tk.Label(content_container, text=f"New {field_name}: ", font=("Arial", 10, "bold"))
        new_lbl.grid(row=1, column=0)

        #if the user wishes to change their password
        if field_name.lower() == "password":
            new_entry = tk.Entry(content_container, show="*")#shows password as "*"
        else:
            new_entry = tk.Entry(content_container)
        new_entry.grid(row=1, column=1)

        def save():
            #updates and saves the new attribute within the file
            new_value = new_entry.get().strip()
            if validation_func(new_value):
                setattr(view_user, field_name.lower().replace(" ", ""), new_value) #change the attribute
                UpdateUserCsv(view_user, field_name.lower().replace(" ", ""), new_value) #save the attribute
                messagebox.showinfo("Success", "Saved changes.") #confirmation
                ViewAccount(root, view_user, current_user)
            else:
                return

        #buttons
        save_btn = tk.Button(content_container, text="Save", command=save) #saves new entry
        save_btn.grid(row=2, column=0)

        back_btn = tk.Button(content_container, text="Back", command=lambda: ViewAccount(root, view_user, current_user)) #returns the user to account view
        back_btn.grid(row=2, column=1)
        
        SwitchFrame(root, edit_frame)

    #validation
    def validate_firstname(value):
        #length check
        if len(value) == 0 or len(value) > 20:
            messagebox.showerror("Error", "Firstname invalid (Should be between 0 and 20 characters)")
            return False #return to fix error in firstname 
        
        #ensure only alphabetical, exceptions for hyphen.
        if not all(c.isalpha() or c in "-" for c in value):
            messagebox.showerror("Error", "Firstname must contain only letters or hyphen.")
            return False #return to fix error in firstname 
        return True #firstname is validated successfully

    def validate_surname(value):
        #len check
        if len(value) == 0 or len(value) > 20:
            messagebox.showerror("Error", "Invalid surname (Should be between 0 and 20 characters)")
            return False #return to fix error in surname
        
        #only alphabetical, exception for hyphen
        if not all(c.isalpha() or c in "-" for c in value):
            messagebox.showerror("Error", "surname must contain only letters or hyphen.")
            return False #return to fix error in surname
        return True #surname is validated successfully

    def validate_address(value):
        #length check
        if len(value) == 0 or len(value) > 30:
            messagebox.showerror("Error", "Invalid address (Should be between 0 and 30 characters)")
            return False #return to fix error in address
        return True #address is validated successfully

    def validate_postcode(value):
        #len check - uk postcode between 5 and 7 characters
        if len(value) < 5 or len(value) > 7:
            messagebox.showerror("Error", "Invalid Postcode (Should be between 5 and 7 characters)")
            return False #return to fix error in postcode
        return True #postcode is validated successfully

    def validate_phone(value):
        #uk phone num must be 11 digits
        if len(value) != 11:
            messagebox.showerror("Error", "Invalid Phone number (must be 11 characters)")
            return False #return to fix error in Phone number
        
        #type check
        if not value.isdigit():
            messagebox.showerror("Error", "Phone must contain only digits.")
            return False #return to fix error in Phone number
        return True #Phone number is validated successfully

    def validate_dob(value):
        #dob len check, must contain forward slash
        if len(value) < 8 or len(value) > 10 or "/" not in value:
            messagebox.showerror("Error", "Invalid Date of Birth (dd/mm/yyyy)")
            return False #return to fix error in DoB
        return True #DoB is validated successfully

    def validate_password(value):
        #password presence check
        if len(value) == 0:
            messagebox.showerror("Error", "Password must be present")
            return False #return to fix error in password
        return True #password is validated successfully

    #center the content
    content_container = tk.Frame(view_frame)
    content_container.place(relx=0.5, rely=0.5, anchor="center")

    def edit_option():
        #removes current edit and back button 
        edit_btn.grid_forget()
        back_btn.grid_forget()
        
        #edit buttons for each attribute - once pressed goes to "edit_field" for the secific attribute
        firstname_edit = tk.Button(content_container, text="Edit", command=lambda: edit_field("firstname", view_user.firstname.title(), validate_firstname))
        firstname_edit.grid(row=0, column=2)
    
        surname_edit = tk.Button(content_container, text="Edit", command=lambda: edit_field("surname", view_user.surname.title(), validate_surname))
        surname_edit.grid(row=0, column=5)
    
        address_edit = tk.Button(content_container, text="Edit", command=lambda: edit_field("address", view_user.address.title(), validate_address))
        address_edit.grid(row=1, column=2)
    
        postcode_edit = tk.Button(content_container, text="Edit", command=lambda: edit_field("postcode", view_user.postcode.upper(), validate_postcode))
        postcode_edit.grid(row=1, column=5)
        
        phone_edit = tk.Button(content_container, text="Edit", command=lambda: edit_field("phone", view_user.phone, validate_phone))
        phone_edit.grid(row=2, column=2)
        
        DoB_edit = tk.Button(content_container, text="Edit", command=lambda: edit_field("DoB", view_user.DoB, validate_dob))
        DoB_edit.grid(row=2, column=5)
        
        #users can edit their own password, or higher admins can edit other users' passwords but they cannot see the password ("*")
        if view_user.userID == current_user.userID or current_user.isHigherAdmin:
            password_edit = tk.Button(content_container, text="Edit", command=lambda: edit_field("password", "********", validate_password)) #shows password as "********"
            password_edit.grid(row=3, column=2)
        
        #cancel changes and return to main menu
        cancel_btn = tk.Button(content_container, text="Cancel", command=lambda: MainMenu_Display(root, current_user))
        cancel_btn.grid(row=4, column=3)

    #all labels to show each current value, theyre placed in the center container
    firstname_lbl1 = tk.Label(content_container, text="First Name: ", font=("Arial",10,"bold"))
    firstname_lbl1.grid(row=0, column=0)
    firstname_lbl2 = tk.Label(content_container, text=str(view_user.firstname).title())
    firstname_lbl2.grid(row=0, column=1)

    surname_lbl1 = tk.Label(content_container, text="Surname: ", font=("Arial",10,"bold"))
    surname_lbl1.grid(row=0, column=3)
    surname_lbl2 = tk.Label(content_container, text=str(view_user.surname).title())
    surname_lbl2.grid(row=0, column=4)

    address_lbl1 = tk.Label(content_container, text="Address: ", font=("Arial",10,"bold"))
    address_lbl1.grid(row=1, column=0)
    address_lbl2 = tk.Label(content_container, text=str(view_user.address).title())
    address_lbl2.grid(row=1, column=1)

    post_lbl1 = tk.Label(content_container, text="Postcode: ", font=("Arial",10,"bold"))
    post_lbl1.grid(row=1, column=3)
    post_lbl2 = tk.Label(content_container, text=str(view_user.postcode).upper())
    post_lbl2.grid(row=1, column=4)

    phone_lbl1 = tk.Label(content_container, text="Phone: ", font=("Arial",10,"bold"))
    phone_lbl1.grid(row=2, column=0)
    phone_lbl2 = tk.Label(content_container, text=view_user.phone)
    phone_lbl2.grid(row=2, column=1)

    Dob_lbl1 = tk.Label(content_container, text="DoB: ", font=("Arial",10,"bold"))
    Dob_lbl1.grid(row=2, column=3)
    Dob_lbl2 = tk.Label(content_container, text=view_user.DoB)
    Dob_lbl2.grid(row=2, column=4)

    #show password label for users viewing their own account or higher admins viewing other users
    if view_user.userID == current_user.userID or current_user.isHigherAdmin:
        password_lbl1 = tk.Label(content_container, text="Password: ", font=("Arial",10,"bold"))
        password_lbl1.grid(row=3, column=0)
        password_lbl2 = tk.Label(content_container, text="********") #passwords are shown as "*******"
        password_lbl2.grid(row=3, column=1)

    #higher admins viewing other users can change access levels but they cannot change their own level
    if current_user.isHigherAdmin and view_user.userID != current_user.userID:
        #current status of the account
        if view_user.isHigherAdmin:
            current_status = "Higher Admin"
        elif view_user.isAdmin:
            current_status = "Admin"
        else:
            current_status = "Customer"
        
        #dropdown menu to allow high level admins to edit the access level of other accounts
        status_var = tk.StringVar(value=current_status)
        #options to change access level to...
        status_option=["Customer", "Admin", "Higher Admin"]
        status_dropdown= tk.OptionMenu(content_container, status_var, *status_option)
        status_dropdown.grid(row=4, column=1)
        
        def update_status():
            #updates the new status of an account
            new_status = status_var.get()
            answer = messagebox.askyesno("Confirm", f"Are you sure you wish to change {view_user.email} status to {new_status}?") #confirmation
            if answer: #if yes
                #chosen user is now customer
                if new_status == "Customer": #if the new desired status is "customer"
                    view_user.isAdmin = False
                    view_user.isHigherAdmin = False
                    UpdateUserCsv(view_user, "isAdmin", "False") #saves isadmin as false for the chosen account
                    UpdateUserCsv(view_user, "isHigherAdmin", "False") #saves ishigheradmin as false for the chosen account
                #chosen user is now admin
                elif new_status == "Admin":
                    view_user.isAdmin = True
                    view_user.isHigherAdmin = False
                    UpdateUserCsv(view_user, "isAdmin", "True") #saves isadmin as true for the chosen account
                    UpdateUserCsv(view_user, "isHigherAdmin", "False") #saves isadmin as false for the chosen account
                #chosen user is now high level
                elif new_status == "Higher Admin":
                    view_user.isAdmin = True
                    view_user.isHigherAdmin = True
                    UpdateUserCsv(view_user, "isAdmin", "True") #saves isadmin as true for the chosen account
                    UpdateUserCsv(view_user, "isHigherAdmin", "True") #saves isadmin as true for the chosen account
                    
                messagebox.showinfo("Success", f"Status updated to {new_status}")#confirmation
                ViewAccount(root, view_user, current_user)
        
        #save status change button
        update_status_button = tk.Button(content_container, text="Save Status", command=update_status)
        update_status_button.grid(row=4, column=2)
        
        #returns to main menu
        back_btn = tk.Button(content_container, text="Back", command=lambda: MainMenu_Display(root, current_user))
        back_btn.grid(row=5, column=2)
        
        #allow edits to the account
        edit_btn = tk.Button(content_container, text="Edit", command=edit_option)
        edit_btn.grid(row=5, column=3)
    else:
        #customers or admins viewing their own account
        back_btn = tk.Button(content_container, text="Back", command=lambda: MainMenu_Display(root, current_user))
        back_btn.grid(row=4, column=2)
        
        #allow edits to the account
        edit_btn = tk.Button(content_container, text="Edit", command=edit_option)
        edit_btn.grid(row=4, column=3)

    #reviews section
    if not view_user.isAdmin:
        user_reviews = LoadAllUserReviews(view_user.userID)

        #all users reviews are shown here
        reviews_section_lbl = tk.Label(content_container, text="My Reviews", font=("Arial", 10, "bold"))
        reviews_section_lbl.grid(row=6, column=0, columnspan=6, pady=(20, 5))

        #if the user has not yet left any reviews
        if not user_reviews:
            no_reviews = tk.Label(content_container, text="No reviews left yet.", font=("Arial", 10), fg="grey")
            no_reviews.grid(row=7, column=0, columnspan=6)
        else: #if they have left reviews
            books = LoadBooks() #load book data
            reviews_to_show = user_reviews[:3] #show 3 reviews on the first page

            for idx, review in enumerate(reviews_to_show):#for each review the user has left
                stars_display = "★" * int(review.rating) + "☆" * (5 - int(review.rating))
                book = next((b for b in books if b.bookID == review.bookID), None)
                book_title = book.title if book else "Unknown Book" #if the book has been deleted from the library

                #defines where the review info is placed
                review_frame = tk.Frame(content_container, bd=1, relief="groove", padx=8, pady=6)
                review_frame.grid(row=7 + idx, column=0, columnspan=6, sticky="ew", padx=10, pady=3)

                #defines what info is shown with each review
                info_text = f"Book: {book_title}   {stars_display}\n"
                info_text += f"{review.description}\n"
                info_text += f"{review.timestamp}"

                #creates the label, places in review_frame and places the above described info into the label
                rev_lbl = tk.Label(review_frame, text=info_text, justify="left", font=("Arial", 10), wraplength=400)
                rev_lbl.pack(anchor="w")

            if len(user_reviews) > 3: #if the user has more than 3 reviews, create a "show more" button
                see_all_btn = tk.Button(content_container, text=f"See all {len(user_reviews)} reviews", font=("Arial", 10), 
                                        command=lambda: AllUserReviews(root, view_user, current_user)) #shows the user all reviews (same style as admin stream)
                see_all_btn.grid(row=7 + len(reviews_to_show), column=0, columnspan=6, pady=(6, 0))   
    
    SwitchFrame(root, view_frame)

#----Reading-A-Book----

def CollectBook(root, user, book, tablenum):
    #opens adminstream.csv to save details of collection request.
    with open("adminstream.csv", "a", newline="") as file:
        writer = csv.writer(file)
        writer.writerow([
            book.bookID,
            user.userID,
            tablenum,
            "Collection", #this request is for collection
            datetime.now().strftime("%d/%m/%Y %H:%M:%S") #in format DD/MM/YYYY hh:mm:ss
        ])
    messagebox.showinfo("Success", "Your book will be collected shortly") #confirmation
    #returns to main menu
    MainMenu_Display(root, user)

def ReadingView(root, book, user, tablenum):
    read_frame = tk.Frame(root)
    
    #centers the content
    content_container = tk.Frame(read_frame)
    content_container.place(relx=0.5, rely=0.5, anchor="center")

    #generates image linked to the current book being read
    try:
        img = Image.open(book.image)
    except: #if the filepath cannot be found the program displays an error image instead, this way the program can continue instead of being disrupted
        img = Image.open("noimage.png")

    #resize the image
    img = img.resize((120, 180))
    photo = ImageTk.PhotoImage(img)

    #book labels/data
    #image
    img_label = tk.Label(content_container, image=photo)
    img_label.image = photo
    img_label.grid(row=0, column=0, rowspan=8)

    #title
    title = tk.Label(content_container, text=book.title, font=("Arial", 10, "bold"))
    title.grid(row=0, column=1)

    #author
    author = tk.Label(content_container, text="Author: "+book.author, font=("Arial", 10))
    author.grid(row=1, column=1)

    #genre
    genre = tk.Label(content_container, text="Genre: "+book.genre, font=("Arial", 10))
    genre.grid(row=2, column=1)

    #number of pages
    pagenum = tk.Label(content_container, text="Pages: "+book.pagenum, font=("Arial", 10))
    pagenum.grid(row=3, column=1)
    
    #year released
    year = tk.Label(content_container, text="Released: "+book.releaseyear, font=("Arial", 10))
    year.grid(row=4, column=1)

    #description
    description = tk.Label(content_container, text=book.description, wraplength=300, font=("Arial", 10), justify="left")
    description.grid(row=5, column=1)

    avg = get_AverageRating(book.bookID)
    if avg is not None: #if the book has an reviews
        full_stars = int(avg) #number of "★"
        half = avg - full_stars >= 0.5 #number of "⯪"
        empty_stars = 5 - full_stars - (1 if half else 0) #number of "☆"
        stars_str = "★" * full_stars + ("⯪" if half else "") + "☆" * empty_stars #creates the string value from whats been calculated
        avg_rating_lbl = tk.Label(content_container, text=f"Rating: {stars_str} ({avg:.1f})", font=("Arial", 10)) #places it into this label
    else: #if the book has no reviews
        avg_rating_lbl = tk.Label(content_container, text="Rating: No reviews yet", font=("Arial", 10), fg="grey")
    avg_rating_lbl.grid(row=6, column=1)

    all_reviews = LoadReviews(book.bookID)#loads all reviews from within reviews.csv

    selected_rating = tk.IntVar(value=0)
    rating_buttons = []

    def set_rating(star_value):
        #sets the average star rating for each book.
        selected_rating.set(star_value)
        for i, btn in enumerate(rating_buttons):
            btn.config(relief="sunken" if i < star_value else "raised")

    def validate_review():
        #validates the review when being submitted
        rating = selected_rating.get() #grabs the star rating left
        review_text = review_entry.get("1.0", "end").strip() #and the description
        if rating == 0: #if the rating isnt present
            messagebox.showerror("Error", "Please select a star rating")#must be present to leave a review (description optional)
            return
        SaveReview(book.bookID, user.userID, rating, review_text) #save the review is validated
        messagebox.showinfo("Success", "Your review has been submitted")#confirmation
        review_entry.delete("1.0", "end")
        set_rating(0)

    # right side (review content)
    content_container.columnconfigure(3, minsize=60)
    review_frame = tk.Frame(content_container, relief="groove")
    review_frame.grid(row=0, column=4, rowspan=8)

    submit_lbl = tk.Label(review_frame, text="Submit Review", font=("Arial", 10, "bold"))
    submit_lbl.pack(anchor="n")

    # star ratings
    stars_frame = tk.Frame(review_frame)
    stars_frame.pack(anchor="w")

    rating_lbl = tk.Label(stars_frame, text="Rating:", font=("Arial", 10))
    rating_lbl.pack(side="left", padx=(0, 6))
    for i in range(1, 6):
        starbuttons = tk.Button(stars_frame, text="★" * i, font=("Arial", 10), command=lambda v=i: set_rating(v))
        starbuttons.pack(side="left")
        rating_buttons.append(starbuttons)

    # description entry
    review_lbl = tk.Label(review_frame, text="Description:", font=("Arial", 10))
    review_lbl.pack(anchor="w", pady=(8, 0))
    review_entry = tk.Text(review_frame, width=30, height=5, font=("Arial", 10), wrap="word")
    review_entry.pack(anchor="w", pady=(2, 0))

    # submit review
    submit_review = tk.Button(review_frame, text="Submit Review", font=("Arial", 10), command=validate_review)
    submit_review.pack(anchor="w", pady=(6, 0))

    # show past reviews
    if all_reviews: #if reviews are present
        reviews_lbl = tk.Label(review_frame, text="Reviews:", font=("Arial", 10, "bold"))
        reviews_lbl.pack(anchor="w", pady=(12, 0))

        def show_reviews(show_all=False):
            for widget in review_frame.winfo_children():
                if getattr(widget, "_is_review_widget", False):
                    widget.destroy()

            reviews_to_show = all_reviews if show_all else all_reviews[:2]

            for review in reviews_to_show: #for review in all the reviews in csv
                stars_display = "★" * int(review.rating) + "☆" * (5 - int(review.rating)) #calculate star ratings
                rev_frame = tk.Frame(review_frame, bd=1, relief="groove", pady=4)
                rev_frame._is_review_widget = True
                rev_frame.pack(fill="x", pady=(0, 4))

                #creates labels with review data
                star_lbl = tk.Label(rev_frame, text=stars_display, font=("Arial", 10))
                star_lbl.pack(anchor="w", padx=(4, 4))

                desc_lbl = tk.Label(rev_frame, text=review.description, font=("Arial", 10), wraplength=200, justify="left")
                desc_lbl.pack(anchor="w", padx=(4, 4))

                time_lbl = tk.Label(rev_frame, text=review.timestamp, font=("Arial", 8), fg="grey")
                time_lbl.pack(anchor="w", padx=(4, 4))

            if not show_all and len(all_reviews) > 2: #if there are more reviews that arent shown
                see_more_btn = tk.Button(review_frame, text=f"See all {len(all_reviews)} reviews", font=("Arial", 10),
                                          command=lambda: AllReviews(root, book, user, is_reading=True, tablenum=tablenum))#show all reviews from here
                see_more_btn._is_review_widget = True
                see_more_btn.pack(anchor="w", pady=(4, 0))

        show_reviews()

    #button
    #when the user is finished reading their book, they can ask for their book to be collected. This sends a new entry to the adminstream and returns the user to the main menu.
    #this ensures a customer can only be reading one book at a time and also ensures all books are accounted for at any given time.
    collection = tk.Button(content_container, text="Finished Reading", font=("Arial", 10), command=lambda: CollectBook(root, user, book, tablenum))
    collection.grid(row=7, column=2)
    
    SwitchFrame(root, read_frame)

def AskTable(root, book, user):
    table_frame = tk.Frame(root)
    
    #centers the content
    content_container = tk.Frame(table_frame)
    content_container.place(relx=0.5, rely=0.5, anchor="center")

    #table number label
    tablenumber = tk.Entry(content_container)
    tablenumber.grid(row=0, column=1)
    #table number entry widget
    tablenum_label = tk.Label(content_container, text="Table Number:")
    tablenum_label.grid(row=0, column=0)

    #validates inputted tablenumber (>0 and <MAX_Tables)
    def validate_and_request():
        try:
            #get table number with removed blank space
            table = tablenumber.get().strip()
            if table == "": #presence check
                raise ValueError
            
            tablenum = int(table) #is tablenum an integer
            #range check
            if tablenum <= 0 or tablenum > MAX_tables:
                raise ValueError
            
            #opens csv and saves details on new row
            with open("adminstream.csv", "a", newline="") as file:
                writer = csv.writer(file)
                writer.writerow([
                    book.bookID,
                    user.userID,
                    tablenum,
                    "Delivery", #this request is for Delivery
                    datetime.now().strftime("%d/%m/%Y %H:%M:%S") #grabs timestamp in format DD/MM/YYYY HH:MM:SS
                ])
                    
            messagebox.showinfo("Success","The book has been Requested") #confirmation
            #once a book has been requested for delivery the user is shown a limited "reading mode" view of the program
            ReadingView(root, book, user, tablenum)
        
        #if any validation is unacceptable, value error is raised and returns the error message.
        except ValueError: 
            messagebox.showerror("Error", "Invalid table number, Try again.")


    #buttons
    confirm = tk.Button(content_container, text="Confirm", command=validate_and_request)#confirm the table number inputted -> validates and confirms
    confirm.grid(row=0, column=2)
    
    back_btn = tk.Button(content_container, text="Back", command=lambda: MainMenu_Display(root, user)) #return to the main menu, forgets tablenumber
    back_btn.grid(row=1, column=1)
    
    SwitchFrame(root, table_frame)

#----Main-Menu/-Viewing-A-Book----

def AdminStream(root, user):
    stream_frame = tk.Frame(root)

    active_filters = {"table_range": None, "request_type": None}

    def delete_entry(request_index):
        #removes an entry from the admin stream and adminstream.csv
        requests = LoadRequests()
        del requests[request_index]
        SaveRequests(requests)
        messagebox.showinfo("Success", "Request completed and removed from Admin Stream") #confirmation
        AdminStream(root, user)

    filter_frame = tk.Frame(stream_frame)
    filter_frame.pack(fill="x", pady=5)

    filter_button = tk.Menubutton(filter_frame, text="Filter by:", relief="raised")
    filter_button.pack(side="left", padx=5)
    filter_menu = tk.Menu(filter_button, tearoff=0)
    filter_button.config(menu=filter_menu)

    table_menu = tk.Menu(filter_menu, tearoff=0)
    type_menu = tk.Menu(filter_menu, tearoff=0)
    filter_menu.add_cascade(label="Table Range", menu=table_menu)
    filter_menu.add_cascade(label="Request Type", menu=type_menu)
    filter_menu.add_command(label="Clear Filter", command = lambda: apply_filter(None, None))

    table_ranges = [(1,10), (11,20), (21,30), (31,40)]
    for low, high in table_ranges:
        table_menu.add_command(label=f"{low}-{high}", command=lambda l=low, h=high: apply_filter(table_range=(l,h), request_type=active_filters["request_type"]))

    for r_type in ["Delivery", "Collection"]:
        type_menu.add_command(label=r_type, command=lambda t=r_type: apply_filter(table_range=active_filters["table_range"], request_type = t))

    #create a frame for the scrollbar
    canvas = tk.Canvas(stream_frame)
    canvas.pack(side="left", fill="both", expand=True)

    #create scrollbar and places it in its frame
    scrollbar = tk.Scrollbar(stream_frame, orient="vertical", command=canvas.yview)
    scrollbar.pack(side="right", fill="y")
    canvas.configure(yscrollcommand=scrollbar.set)

    #create a frame to display requests
    content_frame = tk.Frame(canvas)
    canvas.create_window((0, 0), window=content_frame, anchor="nw")
    content_frame.bind("<Configure>", lambda e: canvas.configure(scrollregion=canvas.bbox("all")))

    def apply_filter(table_range, request_type):
        active_filters["table_range"] = table_range
        active_filters["request_type"] = request_type

        all_requests = LoadRequests()
        filtered = []
        for request in all_requests:
            if table_range:
                low, high = table_range
                if not (low <= int(request.tablenum) <= high):
                    continue
            if request_type:
                if request.request_type != request_type:
                    continue
            filtered.append(request)

        display_requests(filtered)
    
    def display_requests(requests):
        for widget in content_frame.winfo_children():
            widget.destroy()

        if not requests:
            no_data_lbl = tk.Label(content_frame, text="No requests found", font=("Arial", 10, "bold"))
            no_data_lbl.pack(pady=20)
        else:
            books = LoadBooks()
            users = LoadUsers()
            all_requests = LoadRequests()

            for i, request in enumerate(requests):
                true_index = next(
                    j for j, req in enumerate(all_requests)
                    if req.bookID == request.bookID
                    and req.userID == request.userID
                    and req.timestamp == request.timestamp
                )

                book = next((b for b in books if b.bookID == request.bookID), None)
                req_user = next((u for u in users if u.userID == request.userID), None)

                request_frame = tk.Frame(content_frame, bd=2, relief="groove", padx=10, pady=10)
                request_frame.pack(fill="x", padx=10, pady=5)

                info_text = f"Request #{i+1} - {request.request_type}\n"
                info_text += f"Book: {book.title} by {book.author}\n"
                info_text += f"User: {req_user.firstname} {req_user.surname} (ID: {request.userID})\n"
                info_text += f"Table Number: {request.tablenum}\n"
                info_text += f"Time: {request.timestamp}"

                request_lbl = tk.Label(request_frame, text=info_text, justify="left", font=("Arial", 10))
                request_lbl.pack(anchor="w")

                done = tk.Button(request_frame, text="Mark as Done", justify="right", font=("Arial", 10, "bold"),command=lambda idx=true_index: delete_entry(idx))
                done.pack(anchor="e")

    apply_filter(None, None)

    back = tk.Button(stream_frame, text="Back", command = lambda: MainMenu_Display(root, user))
    back.pack(pady=10)


    SwitchFrame(root, stream_frame)

def AddBook(root, user):
    #add new book to the library and books.csv
    addbook = tk.Frame(root)

    #to validate book details
    def validbook():
        #places all data into list
        fields = {
        "title" : title_entry.get(),
        "author" : author_entry.get(),
        "genre" : genre_entry.get(),
        "releaseyear" : year_entry.get(),
        "pagenum" : pagenum_entry.get(),
        "description" : desc_entry.get(),
        "totalcopies" : copies_entry.get()
        }

        for csv_field, value in fields.items():
            if not ValidateBookField(csv_field, value):
                return
        
        savebook()

    def savebook():
        #save the new entry to books.csv
        with open("books.csv", newline="") as file:
            reader = csv.reader(file)
            next(reader)
            #grabs all ID's
            ids = [int(row[0]) for row in reader if row]

        #lastID +1 to create new ID
        last_id = max(ids) if ids else 0
        bookID = f"{last_id + 1}"

        #open books.csv to save all entries
        with open("books.csv", mode="a", newline="") as file:
            writer = csv.writer(file)
            writer.writerow([
                bookID,
                imgpath_entry.get(),
                title_entry.get(),
                genre_entry.get(),
                author_entry.get(),
                desc_entry.get(),
                year_entry.get(),
                pagenum_entry.get(),
                copies_entry.get()
            ])

        messagebox.showinfo("Success", "The book has been saved to books.csv")
        MainMenu_Display(root, user)

    #centers the content
    content_container = tk.Frame(addbook)
    content_container.place(relx=0.5, rely=0.5, anchor="center")

    #labels and entries
    imgpath_lbl = tk.Label(content_container, text="Image Path:", font=("Arial", 10))
    imgpath_lbl.grid(row=0, column=0)
    imgpath_entry = tk.Entry(content_container)
    imgpath_entry.grid(row=0, column=1)

    title_lbl = tk.Label(content_container, text="Title:", font=("Arial", 10))
    title_lbl.grid(row=1, column=0)
    title_entry = tk.Entry(content_container)
    title_entry.grid(row=1, column=1)

    author_lbl = tk.Label(content_container, text="Author:", font=("Arial", 10))
    author_lbl.grid(row=2, column=0)
    author_entry = tk.Entry(content_container)
    author_entry.grid(row=2, column=1)

    genre_lbl = tk.Label(content_container, text="Genre:", font=("Arial", 10))
    genre_lbl.grid(row=3, column=0)
    genre_entry = tk.Entry(content_container)
    genre_entry.grid(row=3, column=1)

    year_lbl = tk.Label(content_container, text="Release Year:", font=("Arial", 10))
    year_lbl.grid(row=4, column=0)
    year_entry = tk.Entry(content_container)
    year_entry.grid(row=4, column=1)

    pagenum_lbl = tk.Label(content_container, text="Num of Pages:", font=("Arial", 10))
    pagenum_lbl.grid(row=5, column=0)
    pagenum_entry = tk.Entry(content_container)
    pagenum_entry.grid(row=5, column=1)

    desc_lbl = tk.Label(content_container, text="Description:", font=("Arial", 10))
    desc_lbl.grid(row=6, column=0)
    desc_entry = tk.Entry(content_container)
    desc_entry.grid(row=6, column=1)

    copies_lbl = tk.Label(content_container, text="Total Copies:", font=("Arial", 10))
    copies_lbl.grid(row=7, column=0)
    copies_entry = tk.Entry(content_container)
    copies_entry.grid(row=7, column=1)

    #buttons
    save = tk.Button(content_container, text="Save book", command=lambda: validbook())
    save.grid(row=8, column=0)

    back = tk.Button(content_container, text="Back", command=lambda:MainMenu_Display(root, user))
    back.grid(row=8, column=1)

    SwitchFrame(root, addbook)

def ValidateBookField(csv_field, value):
    if not value.strip():
        messagebox.showerror("Error", f"{csv_field} cannot be empty")
        return False
    
    if csv_field == "releaseyear":
        try:
            if int(value) < 0 or int(value) > 2026:
                messagebox.showerror("Error", "Year Released incorrect")
                return False
        except ValueError:
            messagebox.showerror("Error", "Year must be an integer")
            return False

    if csv_field == "pagenum":
        try:
            if int(value) < 0 or int(value) > 5000:
                messagebox.showerror("Error", "Page number incorrect (max 5000 pages)")
                return False
        except ValueError:
            messagebox.showerror("Error", "Number of pages must be an integer")
            return False

    if csv_field == "description":
        if len(value.strip()) < 10 or len(value.strip()) > 250:
            messagebox.showerror("Error", "Description must be between 10 and 250 characters")
            return False

    if csv_field == "totalcopies":
        try:
            if int(value) < 0:
                messagebox.showerror("Error", "Number of copies must be greater than 0")
                return False
        except ValueError:
            messagebox.showerror("Error", "Number of copies must be an integer")
            return False

    return True
    
def AllReviews(root, book, user, is_admin=False, is_reading=False, tablenum=None):
    main_review_frame = tk.Frame(root)
    
    #title/header
    title_lbl = tk.Label(main_review_frame, text=f"Reviews - {book.title}", font=("Arial", 10, "bold"))
    title_lbl.pack(pady=10)

    #scrollable canvas
    canvas = tk.Canvas(main_review_frame)
    canvas.pack(side="left", fill="both", expand=True)

    #creates scrollbar
    scrollbar = tk.Scrollbar(main_review_frame, orient="vertical", command=canvas.yview)#veticle
    scrollbar.pack(side="right", fill="y")#y-axis on the right side
    canvas.configure(yscrollcommand=scrollbar.set)

    #creates frame that moved with scrollbar
    content_frame = tk.Frame(canvas)
    canvas.create_window((0,0), window=content_frame, anchor="nw")
    content_frame.bind("<Configure>", lambda e: canvas.configure(scrollregion=canvas.bbox("all")))

    #loads all reviews for the book bieng viewed
    all_reviews = LoadReviews(book.bookID)

    #if there are no reviews for the book
    if not all_reviews:
        no_reviews = tk.Label(content_frame, text="no reviews found", font=("Arial", 10))
        no_reviews.pack(pady=20)
    else:
        #to delete reviews (uses bookID and timestamp to delete)
        def delete_review(review_timestamp):
            rows = []
            with open("reviews.csv", newline="") as file:
                reader = csv.DictReader(file)
                headers = reader.fieldnames
                for row in reader:
                    if not (row["bookID"] == str(book.bookID) and row["timestamp"] == review_timestamp): #if the time and book dont matcg, move on
                        rows.append(row)
            with open("reviews.csv","w", newline="") as file:
                writer = csv.DictWriter(file, fieldnames=headers)
                writer.writeheader()
                writer.writerows(rows)
            messagebox.showinfo("success", "The review has been deleted")
            AllReviews(root, book,user, is_admin) #returns and reloads

        #loads all users in users.csv
        all_users = LoadUsers()

        for i, review in enumerate(all_reviews):
            stars_display = "★" * int(review.rating) + "☆" * (5 - int(review.rating))

            rev_frame = tk.Frame(content_frame, bd=2, relief="groove", padx=10, pady=10)
            rev_frame.pack(fill="x", padx=10, pady=5)

            reviewing_user = next((u for u in all_users if u.userID == review.userID), None)
    
            #creates review content
            info_text = f"Reviewed by: {reviewing_user.firstname.title()} {reviewing_user.surname.title()}\n"
            info_text += f"{stars_display}\n"
            info_text += f"{review.description}\n"
            info_text += f"{review.timestamp}"

            #places the reviews content
            review_lbl = tk.Label(rev_frame, text=info_text, justify="left", font=("Arial", 10))
            review_lbl.pack(anchor="w")

            #if the user is an admin they can delete reviews
            if is_admin:
                del_btn = tk.Button(rev_frame, text="Delete Review", font=("Arial", 10), command=lambda ts=review.timestamp: delete_review(ts))
                del_btn.pack(anchor="e", pady=(2, 0))

    #button to go return to book view or reading view
    if is_reading:
        back_btn = tk.Button(main_review_frame, text="Back", font=("Arial", 10), command=lambda: ReadingView(root, book, user, tablenum))
    else:
        back_btn = tk.Button(main_review_frame, text="Back", font=("Arial", 10), command=lambda: ViewBook(root, book, user))
    back_btn.pack(pady=10)

    SwitchFrame(root, main_review_frame)

def ViewBook(root, book, user):
    view_frame = tk.Frame(root)

    #holds the book covers reference, from filepath ("BookCover/")
    view_frame.image_refs = []

    def deletebook():
        #delete book from the main menu and books.csv
        answer = messagebox.askyesno("Warning", "Are you sure you want to delete this book from books.csv?") #confirmtion
        if answer: #if user presses yes

            #defines a list to store each newline in csv
            rows=[]

            #reads books.csv
            with open("books.csv", "r", newline="", encoding="utf-8") as file:
                reader = csv.DictReader(file)
                fieldnames = reader.fieldnames

                #checks for relevant bookID
                for row in reader:
                    if row["bookID"] != str(book.bookID):
                        rows.append(row)
            
            #re-writes the file with previous bookID removed
            with open("books.csv", "w", newline="", encoding="utf-8") as file:
                writer=csv.DictWriter(file, fieldnames=fieldnames)
                writer.writeheader()
                writer.writerows(rows)
            
            messagebox.showinfo("Success", "The book has been deleted succesfully") #confirmation

            MainMenu_Display(root, user) #go back to main menu

    def edit_book_field(field_name, current_value, csv_field):
        edit_frame = tk.Frame(root)
        
        # Center the content
        content_container = tk.Frame(edit_frame)
        content_container.place(relx=0.5, rely=0.5, anchor="center")
        
        current_lbl = tk.Label(content_container, text=f"Current {field_name}: ", font=("Arial", 10, "bold"))
        current_lbl.grid(row=0, column=0)

        current_value_lbl = tk.Label(content_container, text=str(current_value))
        current_value_lbl.grid(row=0, column=1)

        new_lbl = tk.Label(content_container, text=f"New {field_name}: ", font=("Arial", 10, "bold"))
        new_lbl.grid(row=1, column=0)

        new_entry = tk.Entry(content_container)
        new_entry.grid(row=1, column=1)

        def save():
            new_value = new_entry.get().strip()

            if not ValidateBookField(csv_field, new_value):
                return

            if field_name.lower() in ["title", "author", "genre"]:
                new_value = new_value.title()
            
            UpdateBookCsv(book, csv_field, new_value)
            messagebox.showinfo("Success", "Saved changes.")
            updated_books = LoadBooks()
            updated_book = next(b for b in updated_books if b.bookID == book.bookID)
            ViewBook(root, updated_book, user)

        save_btn = tk.Button(content_container, text="Save", command=save)
        save_btn.grid(row=2, column=0)

        back_btn = tk.Button(content_container, text="Back", command=lambda: ViewBook(root, book, user))
        back_btn.grid(row=2, column=1)
        
        SwitchFrame(root, edit_frame)

    def addcopy():
        current_copies=int(book.totalcopies)
        new_copies = current_copies +1

        UpdateBookCsv(book, "totalcopies", str(new_copies))
        book.totalcopies = str(new_copies)
        
        updated_books = LoadBooks()
        updated_book = next(b for b in updated_books if b.bookID == book.bookID)
        ViewBook(root, updated_book, user)

    def deletecopy():
        current_copies = int(book.totalcopies)
        unavailable = get_UnavailableCopies(book.bookID)
        
        # Check if we can delete a copy
        if current_copies <= 1:
            messagebox.showerror("Error", "Cannot reduce below 1 copy. Use 'Delete Book' to remove the book entirely.")
            return
        
        if current_copies <= unavailable:
            messagebox.showerror("Error", f"Cannot delete copy. {unavailable} copies are currently in use.")
            return
        
        new_copies = current_copies - 1
        UpdateBookCsv(book, "totalcopies", str(new_copies))
        book.totalcopies = str(new_copies)

        # Reload the book with updated data
        updated_books = LoadBooks()
        updated_book = next(b for b in updated_books if b.bookID == book.bookID)
        ViewBook(root, updated_book, user)

    # Center the content
    content_container = tk.Frame(view_frame)
    content_container.place(relx=0.5, rely=0.5, anchor="center")

    #Display bookCovers.
    try:
        img = Image.open(book.image)
    except:
        img = Image.open("noimage.png")

    img = img.resize((120, 180))
    photo = ImageTk.PhotoImage(img)
    view_frame.image_refs.append(photo)

    img_label = tk.Label(content_container, image=photo)
    img_label.image = photo
    img_label.grid(row=0, column=0, rowspan=6)

    title = tk.Label(content_container, text=book.title, font=("Arial", 10, "bold"))
    title.grid(row=0, column=1)

    author = tk.Label(content_container, text="Author: "+book.author, font=("Arial", 10))
    author.grid(row=1, column=1)

    genre = tk.Label(content_container, text="Genre: "+book.genre, font=("Arial", 10))
    genre.grid(row=2, column=1)

    pagenum = tk.Label(content_container, text="Pages: "+book.pagenum, font=("Arial", 10))
    pagenum.grid(row=3, column=1)

    year = tk.Label(content_container, text="Released: "+book.releaseyear, font=("Arial", 10))
    year.grid(row=4, column=1)

    description = tk.Label(content_container, text=book.description, wraplength=300, font=("Arial", 10), justify="left")
    description.grid(row=5, column=1)

    avg = get_AverageRating(book.bookID)
    if avg is not None:
        full_stars = int(avg)
        half = avg - full_stars >= 0.5
        empty_stars = 5 - full_stars - (1 if half else 0)
        stars_str = "★" * full_stars + ("⯪" if half else "") + "☆" * empty_stars
        avg_rating_lbl = tk.Label(content_container, text=f"Rating: {stars_str} ({avg:.1f})", font=("Arial", 10))
    else:
        avg_rating_lbl = tk.Label(content_container, text="Rating: No reviews yet", font=("Arial", 10), fg="grey")
    avg_rating_lbl.grid(row=6, column=1)

    back_button = tk.Button(view_frame, text="Back", font=("Arial", 10), command=lambda: MainMenu_Display(root, user))
    back_button.pack(side= "bottom", padx=10, pady=75)

    all_reviews = LoadReviews(book.bookID)

    if not user.isAdmin:
        selected_rating = tk.IntVar(value=0)
        rating_buttons = []

        def set_rating(star_value):
            selected_rating.set(star_value)
            for i, btn in enumerate(rating_buttons):
                btn.config(relief="sunken" if i < star_value else "raised")

        def validate_review():
            rating = selected_rating.get()
            review_text = review_entry.get("1.0", "end").strip()
            if rating == 0:
                messagebox.showerror("Error", "Please select a star rating")
                return
            SaveReview(book.bookID, user.userID, rating, review_text)
            messagebox.showinfo("Success", "Your review has been submitted")
            review_entry.delete("1.0", "end")
            set_rating(0)
        
        #left side (book content)
        button_frame = tk.Frame(content_container)
        button_frame.grid(row=7, column=1)

        table_butt = tk.Button(button_frame, text="Request", font=("Arial", 10), command=lambda: AskTable(root, book, user))
        table_butt.pack(side="left")

        #right side (review content)
        content_container.columnconfigure(3, minsize=60)
        review_frame = tk.Frame(content_container, relief="groove")
        review_frame.grid(row=0, column=4, rowspan=7)

        submit_lbl = tk.Label(review_frame, text="Submit Review", font=("Arial", 10, "bold"))
        submit_lbl.pack(anchor="n")

        #star ratings
        stars_frame = tk.Frame(review_frame)
        stars_frame.pack(anchor="w")

        rating_lbl = tk.Label(stars_frame, text="Rating:", font=("Arial", 10))
        rating_lbl.pack(side="left", padx=(0,6))
        for i in range(1, 6):
            starbuttons = tk.Button(stars_frame, text="★" * i, font=("Arial", 10), command=lambda v=i: set_rating(v))
            starbuttons.pack(side="left")
            rating_buttons.append(starbuttons)
        
        #description entry
        review_lbl = tk.Label(review_frame, text="Description:", font=("Arial", 10))
        review_lbl.pack(anchor="w", pady=(8,0))
        review_entry = tk.Text(review_frame, width=30, height=5, font=("Arial", 10), wrap="word")
        review_entry.pack(anchor="w", pady=(2,0))

        #submit review
        submit_review = tk.Button(review_frame, text="Submit Review", font=("Arial", 10), command = validate_review)
        submit_review.pack(anchor="w", pady=(6,0))

        #show past reviews
        if all_reviews:
            reviews_lbl = tk.Label(review_frame, text="Reviews: ", font=("Arial", 10, "bold"))
            reviews_lbl.pack(anchor="w", pady=(12,0))

            def show_reviews(show_all=False):
                for widget in review_frame.winfo_children():
                    if getattr(widget, "_is_review_widget", False):
                        widget.destroy()

                reviews_to_show = all_reviews if show_all else all_reviews[:2]

                for review in reviews_to_show:
                    stars_display = "★" * int(review.rating) + "☆" * (5 - int(review.rating))
                    rev_frame = tk.Frame(review_frame, bd=1, relief="groove", pady=4)
                    rev_frame._is_review_widget = True
                    rev_frame.pack(fill="x", pady=(0,4))

                    star_lbl = tk.Label(rev_frame, text=stars_display, font=("Arial", 10))
                    star_lbl.pack(anchor="w", padx=(4,4))

                    desc_lbl = tk.Label(rev_frame, text=review.description, font=("Arial", 10), wraplength=200, justify="left")
                    desc_lbl.pack(anchor="w", padx=(4,4))

                    time_lbl = tk.Label(rev_frame, text=review.timestamp, font=("Arial", 8), fg="grey")
                    time_lbl.pack(anchor="w", padx=(4,4))

                if not show_all and len(all_reviews) > 2:
                    see_more_btn = tk.Button(review_frame, text=f"See all {len(all_reviews)} reviews", font=("Arial", 10),
                                              command=lambda: AllReviews(root, book, user, is_admin=False))
                    see_more_btn._is_review_widget = True
                    see_more_btn.pack(anchor="w", pady=(4,0))

            show_reviews()
                    

    if user.isAdmin:
        unavailable = get_UnavailableCopies(book.bookID)

        edit_image = tk.Button(content_container, text="Edit", font=("Arial", 10), command=lambda: edit_book_field("Image Path", book.image, "image"))
        edit_image.grid(row=6, column=0, pady=(5,0))

        edit_title = tk.Button(content_container, text="Edit", font=("Arial", 10), command=lambda: edit_book_field("Title", book.title, "title"))
        edit_title.grid(row=0, column=2)

        edit_author = tk.Button(content_container, text="Edit", font=("Arial", 10), command=lambda: edit_book_field("Author", book.author, "author"))
        edit_author.grid(row=1, column=2)

        edit_genre = tk.Button(content_container, text="Edit", font=("Arial", 10), command=lambda: edit_book_field("Genre", book.genre, "genre"))
        edit_genre.grid(row=2, column=2)

        edit_pagenum = tk.Button(content_container, text="Edit", font=("Arial", 10), command=lambda: edit_book_field("Page Number", book.pagenum, "pagenum"))
        edit_pagenum.grid(row=3, column=2)

        edit_year = tk.Button(content_container, text="Edit", font=("Arial", 10), command=lambda: edit_book_field("Release Year", book.releaseyear, "releaseyear"))
        edit_year.grid(row=4, column=2)

        edit_description = tk.Button(content_container, text="Edit", font=("Arial", 10), command=lambda: edit_book_field("Description", book.description, "description"))
        edit_description.grid(row=5, column=2)

        totalCopies = tk.Label(content_container, text=f"Total Copies: {book.totalcopies}", font=("Arial", 10))
        totalCopies.grid(row=7, column=0)

        copiesUnavailable = tk.Label(content_container, text=f"Copies in use: {unavailable}", font=("Arial", 10))
        copiesUnavailable.grid(row=8, column=0)

        AddCopy_button = tk.Button(content_container, text="Add Copy", command=lambda:addcopy())
        AddCopy_button.grid(row=7, column=2)

        DeleteCopy_button = tk.Button(content_container, text="Delete Copy", command=lambda:deletecopy())
        DeleteCopy_button.grid(row=8, column=2)

        delete_book = tk.Button(content_container, text="Delete Book", font=("Arial", 10), command=lambda: deletebook())
        delete_book.grid(row=9, column=2)

        #admin review view
        content_container.columnconfigure(3, minsize=60)
        review_frame = tk.Frame(content_container, bd=2)
        review_frame.grid(row=0, column=4, rowspan=10)

        reviews_lbl = tk.Label(review_frame, text="Reviews: ", font=("Arial", 10, "bold"))
        reviews_lbl.pack(anchor="w", pady=(0,6))

        if not all_reviews:
            no_reviews_lbl = tk.Label(review_frame, text="No Reviews Available", font=("Arial", 10))
            no_reviews_lbl.pack(anchor="w")
        else:
            def delete_review(review_timestamp):
                rows = []
                with open("reviews.csv", newline="") as file:
                    reader = csv.DictReader(file)
                    headers = reader.fieldnames
                    for row in reader:
                        if not (row["bookID"] == str(book.bookID) and row["timestamp"] == review_timestamp):
                            rows.append(row)
                with open("reviews.csv", "w", newline="") as file:
                    writer = csv.DictWriter(file, fieldnames=headers)
                    writer.writeheader()
                    writer.writerows(rows)
                messagebox.showinfo("Success", "The review has been deleted")
                ViewBook(root, book, user)

            def show_reviews_admin(show_all=False):
                for widget in review_frame.winfo_children():
                    if getattr(widget, "_is_review_widget", False):
                        widget.destroy()

                reviews_to_show = all_reviews if show_all else all_reviews[:2]

                for review in reviews_to_show:
                    stars_display = "★" * int(review.rating) + "☆" * (5 - int(review.rating))
                    rev_frame = tk.Frame(review_frame, bd=1, relief="groove", pady=4)
                    rev_frame._is_review_widget = True
                    rev_frame.pack(fill="x", pady=(0,4))

                    star_lbl = tk.Label(rev_frame, text=stars_display, font=("Arial", 10))
                    star_lbl.pack(anchor="w", padx=(4,4))

                    desc_lbl = tk.Label(rev_frame, text=review.description, font=("Arial", 10), wraplength=200, justify="left")
                    desc_lbl.pack(anchor="w", padx=(4,4))

                    time_lbl = tk.Label(rev_frame, text=review.timestamp, font=("Arial", 8), fg="grey")
                    time_lbl.pack(anchor="w", padx=(4,4))

                    del_btn = tk.Button(rev_frame, text="Delete Review", font=("Arial", 10),command=lambda ts=review.timestamp: delete_review(ts))
                    del_btn._is_review_widget = True
                    del_btn.pack(anchor="e", pady=(2,0))

                if not show_all and len(all_reviews) > 2:
                    see_more_btn = tk.Button(review_frame, text=f"See all {len(all_reviews)} reviews", font=("Arial", 10),
                                              command=lambda: AllReviews(root, book, user, is_admin=True))
                    see_more_btn._is_review_widget = True
                    see_more_btn.pack(anchor="w", pady=(4,0))

            show_reviews_admin()



    SwitchFrame(root, view_frame)

def MainMenu_Display(root, user):
    mainmenu = tk.Frame(root)

    #create image references from filepath (BookCover/)
    mainmenu.image_refs = []

    #logout and end program
    def logout():
        #confirmation
        if messagebox.askyesno("Logout", "Are you sure you want to exit?"):
            root.destroy() #destroys the program

    #when higher admin chooses to view accounts
    def admin_choice_account():
        #higher admin can choose whos account to view (personal/other)
        if not user.isHigherAdmin: #if customer or low level admin they can only view their own personal account
            ViewAccount(root, user, user)
        else: #if high level admin
            choice_frame = tk.Frame(root)
            
            #center the content
            content_container = tk.Frame(choice_frame)
            content_container.place(relx=0.5, rely=0.5, anchor="center")
            
            #"Whose account would you like to view?" header
            ask_lbl = tk.Label(content_container, text="Whose account would you like to view?", font=("Arial", 12))
            ask_lbl.pack(pady=20)

            #where to place buttons
            button_frame = tk.Frame(content_container)
            button_frame.pack(pady=10)

            #buttons

            #view own account
            personal = tk.Button(button_frame, text="Personal", width=15, command=lambda: ViewAccount(root, user, user))
            personal.pack(side="left", padx=10)

            #view other account
            other = tk.Button(button_frame, text="Other", width=15, command=lambda: SearchAccount(root, user))
            other.pack(side="left", padx=10)
            
            #go back to mainmenu
            back_btn = tk.Button(content_container, text="Back", command=lambda: MainMenu_Display(root, user))
            back_btn.pack(pady=10)
            
            SwitchFrame(root, choice_frame)

    #load books
    books = LoadBooks()

    #creates frame to place search bar and filter options.
    find_frame = tk.Frame(mainmenu)
    find_frame.pack(fill="x", pady=5)

    #creates search bar.
    search_lbl = tk.Label(find_frame, text="Search:")
    search_lbl.pack(side="left", padx=5)
    search_entry = tk.Entry(find_frame)
    search_entry.pack(side="left", fill="x", expand=True, padx=5)

    #creates filter menu.
    filter_button = tk.Menubutton(find_frame, text="Filter by", relief="raised")
    filter_button.pack(side="left", padx=5)
    filter_menu = tk.Menu(filter_button, tearoff=0)
    filter_button.config(menu=filter_menu)

    #creates filter options.
    genre_menu = tk.Menu(filter_menu, tearoff=0)
    year_menu = tk.Menu(filter_menu, tearoff=0)
    filter_menu.add_cascade(label="Genre", menu=genre_menu)
    filter_menu.add_cascade(label="Year", menu=year_menu)
    filter_menu.add_command(label="Clear Filter", command=lambda: display_books(books))

    #creates scrollbar frame.
    canvas_frame = tk.Frame(mainmenu)
    canvas_frame.pack(fill="both", expand=True)

    canvas = tk.Canvas(canvas_frame)
    canvas.pack(side="left", fill="both", expand=True)

    #creates scrollbar.
    scrollbar = tk.Scrollbar(canvas_frame, orient="vertical", command=canvas.yview)
    scrollbar.pack(side="right", fill="y")
    canvas.configure(yscrollcommand=scrollbar.set)

    #creates frame to display books.
    content_frame = tk.Frame(canvas)
    canvas.create_window((0, 0), window=content_frame, anchor="nw")
    content_frame.bind("<Configure>", lambda e: canvas.configure(scrollregion=canvas.bbox("all")))

    #bottom buttons frame
    bottom_frame = tk.Frame(mainmenu)
    bottom_frame.pack(side="bottom", fill="x", pady=10)

    #creates logout button
    log_butt = tk.Button(bottom_frame, text="Logout", command=logout)
    log_butt.pack(side="right", padx=10)

    #creates view account button.
    account = tk.Button(bottom_frame, text="Account", command=admin_choice_account)
    account.pack(side="right", padx=10)

    if user.isAdmin: #admins can add new books and view the admin stream
        add_book = tk.Button(bottom_frame, text="Add New Book", command=lambda: AddBook(root, user))
        add_book.pack(side="right", padx=10)

        stream = tk.Button(bottom_frame, text="Admin Stream", command=lambda: AdminStream(root, user))
        stream.pack(side="right", padx=10)

    #number of columns(books).
    columns = 3

    #creates books in grid on mainmenu.
    def display_books(books):
        mainmenu.image_refs.clear()

        for widget in content_frame.winfo_children():
            widget.destroy()

        if not user.isAdmin:
            #user can only see available books (when totalcopies <= unavailable copies)
            available_books = []
            for book in books:
                unavailable = get_UnavailableCopies(book.bookID)
                total=int(book.totalcopies)
                if total > unavailable:
                    available_books.append(book)
            books_to_display = available_books
        else: #admins can see all books within the library (available and unavailable)
            books_to_display = books

        #for loop to read and display all books within books.csv.
        for i, book in enumerate(books_to_display):
            #defines where rows and columns are.
            row = i // columns
            col = i % columns
            frame = tk.Frame(content_frame, bd=2, relief="groove")
            frame.grid(row=row, column=col, padx=10, pady=10, sticky="n")

            left_frame = tk.Frame(frame)
            left_frame.pack(side="left", padx=5, pady=5)


            try: #try to get image
                img = Image.open(book.image)
            except: #if image is not in BookCover, open noimage.png (noimage.png saved near python file)
                img = Image.open("noimage.png")

            img = img.resize((120, 180))
            photo = ImageTk.PhotoImage(img)
            mainmenu.image_refs.append(photo)

            img_lbl = tk.Label(left_frame, image=photo)
            img_lbl.pack()

            right_frame = tk.Frame(frame)
            right_frame.pack(side="left", padx=10, pady=5, fill="both", expand=True)
        
            #displays all info for all books.
            title = tk.Label(right_frame, text=book.title, font=("Arial", 10, "bold"), wraplength=200, justify="left")
            title.pack(anchor="w")

            author = tk.Label(right_frame, text=f"Author: {book.author}")
            author.pack(anchor="w")

            genre = tk.Label(right_frame, text=f"Genre: {book.genre}")
            genre.pack(anchor="w")

            year = tk.Label(right_frame, text=f"Year: {book.releaseyear}")
            year.pack(anchor="w")

            page = tk.Label(right_frame, text=f"Pages: {book.pagenum}")
            page.pack(anchor="w")

            average = get_AverageRating(book.bookID)
            if average is not None:
                full_stars = int(average)
                half = average - full_stars >= 0.5
                empty_stars = 5 - full_stars - (1 if half else 0)
                stars_str = "★" * full_stars + ("⯪" if half else "") + "☆" * empty_stars 
                average_rating_lbl = tk.Label(right_frame, text=f"Rating: {stars_str} ({average:.1f})")
                average_rating_lbl.pack(anchor="w")
            else:
                average_rating_lbl = tk.Label(right_frame, text="Rating: No reviews yet", font=("Arial", 10), fg="grey")
                average_rating_lbl.pack(anchor="w")

            if user.isAdmin:
                #if user is admin they can see total copies and how many are unavailable
                unavailable = get_UnavailableCopies(book.bookID)

                #total copies
                totalcopies_lbl = tk.Label(right_frame, text=f"Total Copies: {book.totalcopies}")
                totalcopies_lbl.pack(anchor="w")

                #unavailable copies
                copiesUnavailable = tk.Label(right_frame, text=f"Copies in use: {unavailable}")
                copiesUnavailable.pack(anchor="w")


            #creates frame to place buttons.
            button_frame = tk.Frame(right_frame)
            button_frame.pack(anchor="w", pady=(8,0))

            if not user.isAdmin:
                #if user is customer they can request books (admins cannot)
                request_butt = tk.Button(button_frame, text="Request", width=10, command=lambda b=book: AskTable(root, b, user))
                request_butt.pack(side="left")
                
                view = tk.Button(button_frame, text="View", width=10, command=lambda b=book: ViewBook(root, b, user))
                view.pack(side="left", padx=(5,0))

            else:
                #if user is admin they can edit book details
                view = tk.Button(button_frame, text="View/Edit", width=10, command=lambda b=book: ViewBook(root, b, user))
                view.pack(side="left", padx=(5,0))

    #to search.
    def search_books(event=None):
        query = search_entry.get().lower()

        #which fields are contained within the search
        filtered = [book for book in books if query in book.title.lower() or query in book.author.lower() or query in book.genre.lower()]
        display_books(filtered)

    #genre filter
    def filter_by_genre(genre):
        filtered = [book for book in books if book.genre.lower() == genre.lower()]
        display_books(filtered)

    #year filter
    def filter_by_year(min_year):
        filtered = [book for book in books if int(book.releaseyear) >= min_year] if min_year else books
        display_books(filtered)

    #gathers the genres from books in books.csv. 
    genres = sorted(set(book.genre for book in books))
    for g in genres:
        genre_menu.add_command(label=g, command=lambda genre=g: filter_by_genre(genre))

    #years the user can filter through.
    year_menu.add_command(label="2010+", command=lambda: filter_by_year(2010))

    #applies search filter as its being typed.
    search_entry.bind("<KeyRelease>", search_books)
    display_books(books)
    
    SwitchFrame(root, mainmenu)

#----Account-Creation/-Logging-in----

def SaveAccount(root, email_entry, password_test, password_entry, firstname, surname, phone, address, postcode, DoB):

    if len(firstname.get().strip()) == 0:
        messagebox.showerror("Error", "Firstname not present")
        return
    
    if not all(char.isalpha() or char == '-' for char in firstname.get()):
        messagebox.showerror("Error", "Firstname must be alphabetical")
        return

    if len(surname.get().strip()) == 0:
        messagebox.showerror("Error", "Surname not present")
        return
    
    if not all(char.isalpha() or char == '-' for char in surname.get()):
        messagebox.showerror("Error", "Surname must be alphabetical")
        return
    
    if len(phone.get().strip()) != 11 or not phone.get().isdigit():
        messagebox.showerror("Error", "Phone number invalid (must be 11 characters)")
        return
    
    if len(address.get().strip()) == 0:
        messagebox.showerror("Error", "Address not present")
        return
    
    if len(postcode.get().strip()) == 0:
        messagebox.showerror("Error", "Postcode not present")
        return
    
    if len(postcode.get().strip()) >8 or len(postcode.get().strip()) <6:
        messagebox.showerror("Error", "Postcode invalid")
        return
    
    if len(DoB.get().strip()) == 0:
        messagebox.showerror("Error", "Date of Birth not present")
        return
    
    if len(DoB.get().strip()) != 10 or "/" not in DoB.get():
        messagebox.showerror("Error", "Date of Birth invalid (dd/mm/yyyy)")
        return 

    #if previous password has been confirmed
    if password_test.get() == password_entry.get():
        #open user.csv
        with open("users.csv", newline="") as file:
            reader = csv.reader(file)
            next(reader)
            #grab all ids
            ids = [int(row[0]) for row in reader if row]

        #last id in csv = maxID
        last_id = max(ids) if ids else 0

        #new user gets ID created, (lastID in csv+ 1)
        userID = f"{last_id + 1}"

        #open user.csv and save new entry
        with open("users.csv", mode="a", newline="") as file:
            writer = csv.writer(file)
            writer.writerow([
                userID,
                email_entry.get(),
                password_entry.get(),
                firstname.get(),
                surname.get(),
                phone.get(),
                address.get(),
                postcode.get(),
                DoB.get(),
                #new users are auto saved as customers
                "False", #user is not admin
                "False"  #user is not high level admin
            ])
            
        messagebox.showinfo("Success","Account created successfully!")
        
        #create user object and go to main menu
        user = User(userID, email_entry.get(), password_entry.get(), firstname.get(), surname.get(), phone.get(), address.get(), postcode.get(), DoB.get(), "False", "False")
        MainMenu_Display(root, user)
    else:
        messagebox.showerror("Error", "Passwords do not match. Please try again.")

def AccountCreation_Display(root, email, password):
#all accounts are created as customer access level, then must be promoted by a higher level admin

    accountcreation_frame = tk.Frame(root)
    
    #center the content
    content_container = tk.Frame(accountcreation_frame)
    content_container.place(relx=0.5, rely=0.5, anchor="center")
    
    #"Create Account" header
    title_lbl = tk.Label(content_container, text="Create Account", font=("Arial", 14, "bold"))
    title_lbl.grid(row=0, column=0, columnspan=4)

    #all entry widgets
    firstname = tk.Entry(content_container)
    firstname.grid(row=1, column=1)
    firstname_lbl = tk.Label(content_container, text="First Name:")
    firstname_lbl.grid(row=1, column=0)

    surname = tk.Entry(content_container)
    surname.grid(row=1, column=3)
    surname_lbl = tk.Label(content_container, text="Surname:")
    surname_lbl.grid(row=1, column=2)

    phone = tk.Entry(content_container)
    phone.grid(row=2, column=1)
    phone_lbl = tk.Label(content_container, text="Phone Number:")
    phone_lbl.grid(row=2, column=0)

    DoB = tk.Entry(content_container)
    DoB.grid(row=2, column=3)
    DoB_lbl = tk.Label(content_container, text="Date of Birth (dd/mm/yyyy):")
    DoB_lbl.grid(row=2, column=2)

    address = tk.Entry(content_container)
    address.grid(row=3, column=1)
    address_lbl = tk.Label(content_container, text="First Line Address:")
    address_lbl.grid(row=3, column=0)

    postcode = tk.Entry(content_container)
    postcode.grid(row=3, column=3)
    post_lbl = tk.Label(content_container, text="Postcode:")
    post_lbl.grid(row=3, column=2)

    email_lbl = tk.Label(content_container, text="Email:")
    email_lbl.grid(row=4, column=0)
    email_disp = tk.Label(content_container, text=email)
    email_disp.grid(row=4, column=1)

    pass_conf = tk.Label(content_container, text="Password Confirmation:")
    pass_conf.grid(row=4, column=2)
    password_test = tk.Entry(content_container, show="*") #hides password as "***"
    password_test.grid(row=4, column=3)

    #create hidden entry widgets to store email and password for time being
    email_entry = tk.Entry(content_container)
    email_entry.insert(0, email)
    password_entry = tk.Entry(content_container)
    password_entry.insert(0, password)

    #where the buttons go
    button_frame = tk.Frame(content_container)
    button_frame.grid(row=5, column=0, columnspan=4)

    #buttons
    create = tk.Button(button_frame, text="Create Account", 
                       command=lambda: SaveAccount(root, email_entry, password_test, password_entry, firstname, surname, phone, address, postcode, DoB))
    create.pack()

    back = tk.Button(button_frame, text="Back", command=lambda: FirstMenu_Display(root))
    back.pack()
    
    SwitchFrame(root, accountcreation_frame)

def AccountCreation_Validation(root, email_entry, password_entry):
    #email and password = whats been entered
    email = email_entry.get()
    password = password_entry.get()
    
    #validation - email
    #@ must be present
    #len check
    if "@" not in email or len(email) == 0 or len(email) > 35:
        messagebox.showerror("Error", "Please enter a valid email")
        return
    
    #password presence check
    if len(password) == 0:
        messagebox.showerror("Error", "Password must be present")
        return
    
    #open users.csv
    with open("users.csv", newline="") as file:
        reader = csv.DictReader(file)
        for row in reader:
            #if any row contains the same email as what the user has entered, account cannot be made (must be unique)
            if row["email"] == email:
                messagebox.showerror("Error", "This email is already linked to an account, try logging in.")
                return

    #confirmation
    answer = messagebox.askyesno("Warning", "Are the entered email and password correct? They will be linked to your account and used to log in next time.")
    if answer:
        AccountCreation_Display(root, email, password)

def Login(root, email_entry, password_entry):
    #email and password = whats been entered in login screen
    email = email_entry.get()
    password = password_entry.get()
    
    #open users.csv
    with open("users.csv", newline="") as file:
        reader = csv.DictReader(file)
        for row in reader:
            #if the entered email and password are linked to the same account (on the same row) within the csv, the user can log in.
            if row["email"] == email and row["password"] == password:
                #the users stored details are assigned
                user = User(
                    row["userID"],
                    row["email"],
                    row["password"],
                    row["firstname"],
                    row["surname"],
                    row["phone"],
                    row["address"],
                    row["postcode"],
                    row["DoB"],
                    row["isAdmin"],
                    row["isHigherAdmin"]
                )
                MainMenu_Display(root, user)
                return

    answer = messagebox.askyesno("Error","Invalid Email and Password combination. Would you like to create an account instead? \n(Forgot password? Speak to our team!)")
    if answer:
        AccountCreation_Validation(root, email_entry, password_entry)

def FirstMenu_Display(root):
    login_frame = tk.Frame(root)
    
    #centers the content using "place"
    content_container = tk.Frame(login_frame)
    content_container.place(relx=0.5, rely=0.5, anchor="center")
    
    #title("BookBrew" header)
    title_lbl = tk.Label(content_container, text="BookBrew", font=("Arial", 16, "bold"))
    title_lbl.grid(row=0, column=0, columnspan=2)
    
    #email
    email_lbl = tk.Label(content_container, text="Email:")
    email_lbl.grid(row=1, column=0)
    email = tk.Entry(content_container)
    email.grid(row=1, column=1)
    
    #password
    pass_lbl = tk.Label(content_container, text="Password:")
    pass_lbl.grid(row=2, column=0)
    password = tk.Entry(content_container, show="*") #hides password as "***"
    password.grid(row=2, column=1)

    #buttons
    button_frame = tk.Frame(content_container)
    button_frame.grid(row=3, column=0, columnspan=2)

    login_btn = tk.Button(button_frame, text="Log In", command=lambda: Login(root, email, password))
    login_btn.pack(side="left")

    create_btn = tk.Button(button_frame, text="Create Account", command=lambda: AccountCreation_Validation(root, email, password))
    create_btn.pack(side="left")
    
    SwitchFrame(root, login_frame)

def FirstMenu():
    #only one window throughout program, content gets destroyed and created
    #defines the program frame as root
    root = tk.Tk()

    #name of the window
    root.title("BookBrew")

    #force maximised state
    root.state("zoomed")
    
    #calls first menu after creating the window (and defining root)
    FirstMenu_Display(root)
    
    root.mainloop()

FirstMenu()