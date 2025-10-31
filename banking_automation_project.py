from tkinter import Tk,Label,Frame,Entry,Button,messagebox,Toplevel,simpledialog,filedialog,Scrollbar
from tkinter.ttk import Combobox,Treeview,Style
import time
from PIL import Image,ImageTk  #pip install pillow on cwd or terminal
import random
import generator   #import 
generator.generate_tables()
import sqlite3
import mailing
from tkcalendar import Calendar
from datetime import date,datetime
import os
import shutil,re
import datetime



# List of logo image file names used to show or change logos one by one on the screen
list_logo=['logo.jpg','logo1.jpg','logo2.jpg','logo3.jpg','logo4.jpg','logo5.jpg']
list_logo1=['lg1.jpg','lg2.jpg','lg3.jpg','lg4.jpg','banklogo4.jpg',"lg5.jpg"]

#object OR window creation
root=Tk()
#making window fullscreen
root.state("zoomed")

#root.update_idletasks()

#making fixed size fullscreen  by resizable()
root.resizable(width=False,height=False)

#give background color by configure
root.configure(bg="powder blue")

#to update time after each 1 sec
def update_time():
    dt=time.strftime("%A,%d-%b-%Y ⏰%r")
    lbl_dt.config(text=dt)
    root.after(1000,update_time)

#to update and give animation to logo images
def update_logo():
    #to give random images for logo in every time by the help of random module
    logo=random.choice(list_logo)

    #to open image and resize image
    img=Image.open(logo).resize((300,150))

    #to convert image into PIL image
    img_pil=ImageTk.PhotoImage(img,master=root)
    lbl_logo.configure(image=img_pil)
    lbl_logo.image=img_pil
    root.after(1000,update_logo)

#to update and give animation to logo images
def update_logo1():

    #to give random images for logo in every time by the help of random module
    logo1=random.choice(list_logo1)

    #to open image and resize image
    img1=Image.open(logo1).resize((300,150))

    #to convert image into PIL image
    img_pil1=ImageTk.PhotoImage(img1,master=root)
    lbl_logo1.configure(image=img_pil1)
    lbl_logo1.image=img_pil1
    root.after(1000,update_logo1)


def fp_frame():
    # Function to go back to the main frame
    def call_main_frame():
        frm.destroy()       # Close current frame
        main_frame()        # Open main frame

    # Create a new frame inside the main window
    frm=Frame(root,highlightbackground="black",highlightthickness=2)
    frm.configure(bg="green")
    frm.place(relx=0,rely=.23,relwidth=1,relheight=.67)

    def reset():
        e_acn.delete(0,"end")
        e_email.delete(0,"end")
        e_adhar.delete(0,"end")
        e_acn.focus()

    def send_otp():
            uacn=e_acn.get()       # Read account number from the entry field
            uemail=e_email.get()   # Read email from the entry field
            uadhar=e_adhar.get()   # Read Aadhaar number from the entry field

            if len(uacn)==0:
                messagebox.showerror("Forget Password","ACN can't be empty")
                return

            if len(uemail)==0:
                messagebox.showerror("Forget Password","Email can't be empty")
                return
            
            if len(uadhar)==0:
                messagebox.showerror("Forget Password","Adhar can't be empty")
                return
            
            if not re.fullmatch(r'[a-zA-Z0-9_.]+@[a-zA-Z0-9]+\.[a-zA-Z]+',uemail):
                messagebox.showerror("Forgot Password","Incorrect format of Email")
                return 
            
            if not re.fullmatch("^[0-9]{12}$",uadhar):
                messagebox.showerror("Forgot Password","Incorrect format of Adhar")
                return 
            

            conobj=sqlite3.connect(database='bank.sqlite')  # Connect to the SQLite database
            curobj=conobj.cursor()    # Create a cursor object to execute SQL queries
            query='select name,email,password from account where acno=? and email=? and adhar=?'
            curobj.execute(query,(uacn,uemail,uadhar))   # Execute query to find matching account

            row=curobj.fetchone()                        # Fetch the first matching record
            if row==None:
                messagebox.showerror("Password Recovery","Record not found")   # Show error if account not found
                return    # Stop further execution
            else:
                otp=generator.generate_otp()    # Generate a one-time password (OTP)
                utext=f"""Dear {row[0]}
            Kindly use otp {otp} to recover password of your account {uacn} in our Bank.
            

            Thanks,
            ABC Bank,Noida
            """       # Prepare email text with OTP
                
            try:
                mailing.send_close_otp(row[1],"OTP to close account",utext)   # Send OTP to customer's email
                messagebox.showinfo("Account","otp has been send to customer mail id")  # Show success message
                attempt=1
                while attempt<=3:   # only 3 attempts given
                    uotp=simpledialog.askstring("OTP","Enter OTP") # Prompt user to enter OTP
                    if str(otp)==uotp:
                        
                        messagebox.showinfo("password recovery",row[2])  # Show the password if OTP matches
                        break

                    else:
                        messagebox.showerror("password recovery","invalid otp")  # Show error if OTP is wrong
                        attempt+=1
                        if attempt==4:
                            messagebox.showerror("close","""maximum attampts completed ,
                                              You need to resend otp """)   # Maximum attempts reached

            except:
                # Handle email sending errors
                msg="""Something went wrong
                Kindly check internet connectivity or mail id"""
                messagebox.showerror("Account",msg)          # Show error message if email fails

    # Create a Back (🔙) button to return to the previous/main screen 
    btn_back=Button(frm,text="🔙",bg="powder blue",bd=4,font=("Segoe UI Emoji",12,"bold"),command=call_main_frame,relief="solid",
                    activebackground="#AED6F1", activeforeground="black",cursor="hand2")
    btn_back.place(relx=0,rely=0)

    # Create a label for ACN with a key emoji, custom font, and colors for fp_frame
    lbl_acn=Label(frm,text=' 🔑ACN   ',font=("arial",17,"bold"),bg='#0D9488',fg="Light Cyan",bd=2,relief="groove",
                  padx=10, pady=5)
    lbl_acn.place(relx=.32,rely=.1)

    # Create an entry box (input field) for acn with bold Arial font and border thickness
    e_acn=Entry(frm,font=("arial",15,'bold'),bd=5,relief="ridge")
    e_acn.place(relx=.45,rely=.1)

    # Create a label for email with a key emoji, custom font, and colors for fp_frame
    lbl_email=Label(frm,text='📧Emailid',font=("arial",17,"bold"),bg='#0D9488',fg="Light Cyan",bd=2,relief="groove",
                  padx=10, pady=5)
    lbl_email.place(relx=.32,rely=.26)

    # Create an entry box (input field) for password with bold Arial font and border thickness
    e_email=Entry(frm,font=("arial",15,'bold'),bd=5,relief="ridge")
    e_email.place(relx=.45,rely=.26)

    # Create a label for adhar with a key emoji, custom font, and colors for fp_frame
    lbl_adhar=Label(frm,text='🆔Addhar',font=("arial",17,"bold"),bg='#0D9488',fg="Light Cyan",bd=2,relief="groove",
                  padx=10, pady=5)
    lbl_adhar.place(relx=.32,rely=.43)

    # Create an entry box (input field) for email with bold Arial font and border thickness
    e_adhar=Entry(frm,font=("arial",15,'bold'),bd=5,relief="ridge")
    e_adhar.place(relx=.45,rely=.43)

    #create send otp button
    btn_reset=Button(frm,text="Send Otp",bg="powder blue",bd=10,font=("arial",12,"bold"),
                     activebackground="#AED6F1", activeforeground="black",cursor="hand2",command=send_otp)
    btn_reset.place(relx=0.41,rely=.58)

    #create reset button
    btn_reset=Button(frm,text="Reset",bg="powder blue",bd=10,font=("arial",12,"bold"),command=reset,
                     activebackground="#AED6F1", activeforeground="black",cursor="hand2")
    btn_reset.place(relx=0.5,rely=.58)


def customer_frame(cust_tup):
    # Create a new frame section inside the main window
    frm=Frame(root,highlightbackground="black",highlightthickness=2)
    frm.configure(bg="#90CAF9")  # Set background color of the frame
    frm.place(relx=0,rely=.23,relwidth=1,relheight=.67)  # Position and size of frame

    def logout():
        frm.destroy()   # Close the current admin frame
        main_frame()    # Return to the main frame

    
    def details():
        # Function to exit this screen and return to customer frame
        def exit1():  
            ifrm.destroy   # Close the details window
            customer_frame(cust_tup) # Go back to customer main frame
        
        # Create inner frame for details screen
        ifrm=Frame(frm,highlightbackground="black",highlightthickness=2)
        ifrm.place(relx=.2,rely=.15,relwidth=.7,relheight=.83)
        ifrm.configure(bg="white")

        

        # Title for details screen
        lbl_title=Label(ifrm,text="Customer Account Details",
                font=("arial",22,"bold","underline"),bg="white",fg="purple")
        lbl_title.pack() 

        # Exit button to return to previous screen i.e customer frame
        btn_view=Button(ifrm,text="Exit",bg="green",bd=5,font=("arial",10,"bold"),fg="white",command=exit1,
                        activebackground="#27AE60", activeforeground="white",cursor="hand2")
        btn_view.place(relx=0.955,rely=0) 

        # Fetch updated customer details from database (using account number from tupl
        conobj=sqlite3.connect(database="bank.sqlite")
        curobj=conobj.cursor()
        query="select * from account where acno=? "
        curobj.execute(query,(cust_tup[0],))          # Use customer's account number
        tup=curobj.fetchone()                         # Fetch customer record
        conobj.close                                  # Close database connection

        details=f'''
{'Account no.':25}:\n 
{'Customer Name':25}:\n
{'Customer Email':25}:\n
{'Customer Mob':25}:\n
{'Available Bal':25}:\n
{'Customer Adr':25}:\n
{'ACN Open Date':25}:
'''
        lbl_details=Label(ifrm,text=details,
                        font=('arial',11,),bg='white',fg='black',justify='left')
        lbl_details.place(relx=.3,rely=.1)

        details_values=f'''
{tup[0]:>25}\n
{tup[1]:>25}\n
{tup[5]:>25}\n
{tup[6]:>25}\n
{tup[7]:>25}\n
{tup[8]:>25}\n
{tup[10]:>25}
'''
        lbl_details_values=Label(ifrm,text=details_values,
                        font=('arial',11,),bg='white',fg='purple',justify='left')
        lbl_details_values.place(relx=.5,rely=.1)


    def edit_details():
        # Function to exit this screen and return to customer frame
        def exit1():
            ifrm.destroy   # Close the edit details window
            customer_frame(cust_tup) # Go back to customer main frame

        
        # Create inner frame for edit details screen
        ifrm=Frame(frm,highlightbackground="black",highlightthickness=2)
        ifrm.place(relx=.2,rely=.15,relwidth=.7,relheight=.83)
        ifrm.configure(bg="white")

        def reset():
            e_name.delete(0,"end")
            e_adhar.delete(0,"end")
            e_pass.delete(0,"end")
            e_email.delete(0,"end")
            e_adr.delete(0,"end")
            e_mob.delete(0,"end")
            e_pan.delete(0,"end")
            e_pin.delete(0,"end")

            e_name.focus()



        # Title for edit details screen
        lbl_title=Label(ifrm,text="Update Bank Account Details",
                font=("arial",22,"bold","underline"),bg="white",fg="purple")
        lbl_title.pack() 

        conobj=sqlite3.connect(database="bank.sqlite")
        curobj=conobj.cursor()
        query="select * from account where acno=? "
        curobj.execute(query,(cust_tup[0],))         # Use customer's account number
        tup=curobj.fetchone()                        # Fetch customer record
        conobj.close                                 # Close database connection

        def edit_db():
            uname=e_name.get()                     # Get the entered name from the name entry field
            uemail=e_email.get()                   # Get the entered email from the email entry field
            umob=e_mob.get()                       # Get the entered mobile number from the mobile entry field
            uadr=e_adr.get()                       # Get the entered address from the address entry field
            uadhar=e_adhar.get()                   # Get the entered Aadhaar number from the Aadhaar entry field
            upan=e_pan.get()                       # Get the entered PAN number from the PAN entry field
            upass=e_pass.get()                     # Get the entered date of birth from the Password entry field
            upin=e_pin.get()

            if len(uname)==0:
                messagebox.showerror("Edit Details","Name can't be empty")
                return
            
            if len(uemail)==0:
                messagebox.showerror("Edit Details","Email can't be empty")
                return
            
            if not re.fullmatch(r'[a-zA-Z0-9_.]+@[a-zA-Z0-9]+\.[a-zA-Z]+',uemail):
                messagebox.showerror("Edit Details","Incorrect format of Email")
                return 
            
            if len(umob)==0:
                messagebox.showerror("Edit Details","Mobile no. can't be empty")
                return
            
            if not re.fullmatch("^[0-9]{10}$",umob):
                messagebox.showerror("Edit Details","Incorrect format of Mobile no.")
                return 
            
            if len(uadr)==0:
                messagebox.showerror("Edit Details","Address can't be empty")
                return
            
            if len(uadhar)==0:
                messagebox.showerror("Edit Details","Adhar no. can't be empty")
                return
            
            if not re.fullmatch("^[0-9]{12}$",uadhar):
                messagebox.showerror("Edit Details","Incorrect format of Adhar")
                return 
            
            if len(upan)==0:
                messagebox.showerror("Edit Details","Pan card can't be empty")
                return
            
            if not re.fullmatch(r"^[A-Z]{5}[0-9]{4}[A-Z]{1}$",upan):
                messagebox.showerror("Edit Details","Incorrect format of Pan card ")
                return 
            
            
            if len(upass)==0:
                messagebox.showerror("Edit Details","Password can't be empty")
                return
            
            if not (upin.isdigit() and len(upin) == 4):
                messagebox.showerror("Edit Details", "PIN must be exactly 4 digits.")
                return
        
            
        
            # Insert new account into database by sqlite database
            conobj=sqlite3.connect(database="bank.sqlite")   # Connect to the bank database (or create it if not found)
            curobj=conobj.cursor()                           # Create a cursor object to execute SQL commands
            query="update account set name=?,password=?,adhar=?,mob=?,email=?,pan=?,adr=?,pin=? where acno=?"    # SQL query to insert a new record

            # Insert user details into the 'account' table by execute method
            curobj.execute(query,(uname,upass,uadhar,umob,uemail,upan,uadr,upin,cust_tup[0]))
            conobj.commit()      # Save (commit) the changes to the database
            conobj.close()       # Close the database connection
            messagebox.showinfo('Edit Details',"Account updated successfully")  # Show success message to the user

            
        # Name label and entry
        lbl_name=Label(ifrm,text='👤Name',font=("arial",12,"bold"),fg="Light Cyan",bd=2,relief="groove",bg="#0D9488",
                       padx=10, pady=5)
        lbl_name.place(relx=.03,rely=.16)

        e_name=Entry(ifrm,bd=5,font=("arial,12"),relief="ridge")
        e_name.place(relx=0.03,rely=0.26)
        e_name.focus()
        # email label and entry
        lbl_email=Label(ifrm,text='📧Email',font=("arial",12,"bold"),fg="Light Cyan",bd=2,relief="groove",bg="#0D9488",
                        padx=10, pady=5)
        lbl_email.place(relx=.03,rely=.41)

        e_email=Entry(ifrm,bd=5,font=("arial,12"),relief="ridge")
        e_email.place(relx=0.03,rely=0.51)

        # Mobile label and entry
        lbl_mob=Label(ifrm,text='📞Mob',font=("arial",12,"bold"),fg="Light Cyan",bd=2,relief="groove",padx=10, pady=5,bg="#0D9488")
        lbl_mob.place(relx=.03,rely=.64)

        e_mob=Entry(ifrm,bd=5,font=("arial,12"),relief="ridge")
        e_mob.place(relx=0.03,rely=0.74)

        # Adhar label and entry
        lbl_adhar=Label(ifrm,text='🪪Adhar',font=("arial",12,"bold"),fg="Light Cyan",bd=2,relief="groove",padx=10, pady=5,bg="#0D9488")
        lbl_adhar.place(relx=.33,rely=.16)

        e_adhar=Entry(ifrm,bd=5,font=("arial,12"),relief="ridge")
        e_adhar.place(relx=0.33,rely=0.26)

        # Address label and entry
        lbl_adr=Label(ifrm,text='📍Address',font=("arial",12,"bold"),fg="Light Cyan",bd=2,relief="groove",bg="#0D9488",
                      padx=10, pady=5)
        lbl_adr.place(relx=.33,rely=.41)

        e_adr=Entry(ifrm,bd=5,font=("arial,12"),relief="ridge")
        e_adr.place(relx=0.33,rely=0.51)

        # PAN label and entry
        lbl_pan=Label(ifrm,text='🪪PAN',font=("arial",12,"bold"),fg="Light Cyan",bd=2,relief="groove",bg="#0D9488",
                      padx=10, pady=5)
        lbl_pan.place(relx=.33,rely=.64)

        e_pan=Entry(ifrm,bd=5,font=("arial,12"),relief="ridge")
        e_pan.place(relx=0.33,rely=0.74)

        # Password label and entry
        lbl_pass=Label(ifrm,text='Password',font=("arial",12,"bold"),fg="Light Cyan",bd=2,relief="groove",padx=10, pady=5,bg="#0D9488")
        lbl_pass.place(relx=.63,rely=.16)

        e_pass=Entry(ifrm,bd=5,font=("arial,12"),relief="ridge")
        e_pass.place(relx=0.63,rely=0.26)

        lbl_pin=Label(ifrm,text='Pin',font=("arial",12,"bold"),fg="Light Cyan",bd=2,relief="groove",padx=10, pady=5,bg="#0D9488")
        lbl_pin.place(relx=.63,rely=.41)

        e_pin=Entry(ifrm,bd=5,font=("arial,12"),relief="ridge")
        e_pin.place(relx=0.63,rely=0.51)

        e_name.insert(0,tup[1])         # to already insert data in name
        e_email.insert(0,tup[5])        # to already insert data in email
        e_mob.insert(0,tup[6])          # to already insert data in mobile
        e_adhar.insert(0,tup[3])        # to already insert data in adhar
        e_adr.insert(0,tup[8])          # to already insert data in address
        e_pan.insert(0,tup[4])          # to already insert data in pan card
        e_pass.insert(0,tup[2])         # to already insert data in password
        e_pin.insert(0,tup[11])         
        

        
        # Save and Reset buttons for the form
        btn_update=Button(ifrm,text="Update",bg="green",bd=10,font=("arial",12,"bold"),fg="white",command=edit_db, 
                         activebackground="#27AE60", activeforeground="white",cursor="hand2")
        btn_update.place(relx=0.67,rely=.65)

        btn_reset=Button(ifrm,text="Reset",bg="red",bd=10,font=("arial",12,"bold"),fg="white",command=reset,
                         activebackground="#C0392B", activeforeground="white",cursor="hand2")
        btn_reset.place(relx=0.8,rely=.65)

        # Exit button to return to previous screen i.e customer frame
        btn_view=Button(ifrm,text="Exit",bg="green",bd=5,font=("arial",10,"bold"),fg="white",command=exit1,
                        activebackground="#27AE60", activeforeground="white",cursor="hand2")
        btn_view.place(relx=0.955,rely=0) 

    def deposit():
        # Function to return to customer main screen
        def exit1(): 
            ifrm.destroy  # Close deposit screen
            customer_frame(cust_tup)  # Go back to customer frame
        
        # Frame for Deposit Screen
        ifrm=Frame(frm,highlightbackground="black",highlightthickness=2)
        ifrm.place(relx=.2,rely=.15,relwidth=.7,relheight=.83)
        ifrm.configure(bg="white")

        def deposit_db():

            amt = e_amt.get().strip()   # Get raw input as string

           

            try:
                uamt = float(amt)  # Convert safely after check
            except ValueError:
                messagebox.showerror("Deposit", "Please enter a valid amount")
                return

            conobj=sqlite3.connect(database="bank.sqlite")
            curobj=conobj.cursor()
            query="select bal from account where acno=?"
            curobj.execute(query,(cust_tup[0],))
            ubal=curobj.fetchone()[0]
            conobj.close()


            conobj=sqlite3.connect(database="bank.sqlite")
            curobj=conobj.cursor()
            query1="update account set bal=bal+? where acno=?"
            query2="insert into txn_history values(?,?,?,?,?,?)"

            curobj.execute(query1,(uamt,cust_tup[0]))
            curobj.execute(query2,(cust_tup[0],uamt,"CR.",ubal+uamt,
                                   time.strftime("%d-%m-%Y %r"),None))
            
            conobj.commit()
            conobj.close()
            messagebox.showinfo("Deposit",f"""Amount {uamt} deposited 
                                Total Balance : {ubal+uamt} 
            """)

         # Title Label for deposit screen
        lbl_title=Label(ifrm,text="This is Deposit Amt Screen",
                font=("arial",22,"bold","underline"),bg="white",fg="purple")
        lbl_title.pack()  

        # Create a label for ACN with a key emoji, custom font, and colors
        lbl_amt=Label(frm,text='Ammount  ',font=("arial",17,"bold"),bg='#0D9488',fg="Light Cyan",
                  padx=10, pady=5, relief="groove", bd=2)
        lbl_amt.place(relx=.39,rely=.4)

        # Create an entry box (input field) for acn with bold Arial font and border thickness
        e_amt=Entry(frm,font=("arial",15,'bold'),bd=5,relief="ridge")
        e_amt.place(relx=.52,rely=.4)

        def ask_pin_before_deposit():
        # Create PIN Window
            amt = e_amt.get().strip()

            if amt == "":   # Check if empty
                messagebox.showerror("Deposit", "Amount can't be empty")
                return
            
            pin_win = Toplevel(ifrm)
            pin_win.title("Enter PIN")
            pin_win.geometry("300x150+800+430") 
            pin_win.config(bg="#F0F4F7")  # Light background
            pin_win.grab_set()  # Lock focus

            

            Label(pin_win, text="Enter 4-digit PIN", font=("arial", 12, "bold"), bg="#F0F4F7", fg="#333").pack(pady=5)
            pin_entry = Entry(pin_win, show="*", font=("Arial", 16, "bold"),
                      justify='center', bd=4, relief="ridge")
            pin_entry.pack(pady=10, ipadx=20, ipady=5)

            def check_pin():
                user_pin = pin_entry.get()
                if user_pin == "":
                    messagebox.showerror("PIN", "PIN can't be empty", parent=pin_win)
                    return
                
                con = sqlite3.connect("bank.sqlite")
                cur = con.cursor()
                cur.execute("SELECT pin FROM account WHERE acno=?", (cust_tup[0],))
                db_pin = cur.fetchone()[0]
                con.close()

                if user_pin == str(db_pin):
                    pin_win.destroy()   # Close PIN window
                    deposit_db()        # Call deposit function
                else:
                    messagebox.showerror("PIN", "Incorrect PIN!", parent=pin_win)

            Button(pin_win, text="Submit", command=check_pin,
           font=("Arial", 12, "bold"),
           bg="#28A745", fg="white",
           activebackground="#218838", activeforeground="white",
           padx=20, pady=5, cursor="hand2").pack(pady=10)


        btn_deposit=Button(ifrm,text="Deposit",bg="green",bd=10,font=("arial",12,"bold"),fg="white",command=ask_pin_before_deposit,
                         activebackground="#27AE60", activeforeground="white",cursor="hand2")
        btn_deposit.place(relx=0.44,rely=.5)

        


        # Exit button to return to previous screen i.e customer frame
        btn_view=Button(ifrm,text="Exit",bg="green",bd=5,font=("arial",10,"bold"),fg="white",command=exit1,
                        activebackground="#27AE60", activeforeground="white",cursor="hand2")
        btn_view.place(relx=0.955,rely=0) 

    def Withdraw():
        # Function to return to customer main screen
        def exit1():
            ifrm.destroy   # Close withdraw screen
            customer_frame(cust_tup) # Go back to customer frame
        
        # Frame for Withdraw Screen
        ifrm=Frame(frm,highlightbackground="black",highlightthickness=2)
        ifrm.place(relx=.2,rely=.15,relwidth=.7,relheight=.83)
        ifrm.configure(bg="white")

        # Title Label for withdraw screen
        lbl_title=Label(ifrm,text="This is Withdrawal Amt  Screen",
                font=("arial",22,"bold","underline"),bg="white",fg="purple")
        lbl_title.pack()  

        def withdraw_db():
            amt = e_amt.get().strip()   # Get raw input as string

            if amt == "":   # Check if empty
                messagebox.showerror("Deposit", "Amount can't be empty")
                return

            try:
                uamt = float(amt)  # Convert safely after check
            except ValueError:
                messagebox.showerror("Deposit", "Please enter a valid amount")
                return
            conobj=sqlite3.connect(database="bank.sqlite")
            curobj=conobj.cursor()
            query="select bal from account where acno=?"
            curobj.execute(query,(cust_tup[0],))
            ubal=curobj.fetchone()[0]
            conobj.close()
            if ubal>uamt:


                conobj=sqlite3.connect(database="bank.sqlite")
                curobj=conobj.cursor()
                query1="update account set bal=bal-? where acno=?"
                query2="insert into txn_history values(?,?,?,?,?,?)"

                curobj.execute(query1,(uamt,cust_tup[0]))
                curobj.execute(query2,(cust_tup[0],uamt,"DB.",ubal-uamt,
                                    time.strftime("%d-%m-%Y %r"),None))
                
                conobj.commit()
                conobj.close()
                messagebox.showinfo("Withdraw",f"""Amount {uamt} withdrawal 
                                    Total Balance : {ubal-uamt} 
                """)
            else:
                messagebox.showerror("withdraw",f"Insufficient Bal:{ubal}")

        
        # Create a label for ACN with a key emoji, custom font, and colors
        lbl_amt=Label(frm,text='Ammount  ',font=("arial",17,"bold"),bg='#0D9488',fg="Light Cyan",
                  padx=10, pady=5, relief="groove", bd=2)
        lbl_amt.place(relx=.39,rely=.4)

        # Create an entry box (input field) for acn with bold Arial font and border thickness
        e_amt=Entry(frm,font=("arial",15,'bold'),bd=5,relief="ridge")
        e_amt.place(relx=.52,rely=.4)

        def ask_pin_before_withdraw():
        # Create PIN Window
            amt = e_amt.get().strip()

            if amt == "":   # Check if empty
                messagebox.showerror("Deposit", "Amount can't be empty")
                return
            
            pin_win = Toplevel(ifrm)
            pin_win.title("Enter PIN")
            pin_win.geometry("300x150+800+430") 
            pin_win.config(bg="#F0F4F7")  # Light background
            pin_win.grab_set()  # Lock focus

            

            Label(pin_win, text="Enter 4-digit PIN", font=("arial", 12, "bold"), bg="#F0F4F7", fg="#333").pack(pady=5)
            pin_entry = Entry(pin_win, show="*", font=("Arial", 16, "bold"),
                      justify='center', bd=4, relief="ridge")
            pin_entry.pack(pady=10, ipadx=20, ipady=5)

            def check_pin():
                user_pin = pin_entry.get()
                if user_pin == "":
                    messagebox.showerror("PIN", "PIN can't be empty", parent=pin_win)
                    return
                
                con = sqlite3.connect("bank.sqlite")
                cur = con.cursor()
                cur.execute("SELECT pin FROM account WHERE acno=?", (cust_tup[0],))
                db_pin = cur.fetchone()[0]
                con.close()

                if user_pin == str(db_pin):
                    pin_win.destroy()   # Close PIN window
                    withdraw_db()        # Call deposit function
                else:
                    messagebox.showerror("PIN", "Incorrect PIN!", parent=pin_win)

            Button(pin_win, text="Submit", command=check_pin,
           font=("Arial", 12, "bold"),
           bg="#28A745", fg="white",
           activebackground="#218838", activeforeground="white",
           padx=20, pady=5, cursor="hand2").pack(pady=10)


        btn_withdraw=Button(ifrm,text="Withdraw",bg="green",bd=10,font=("arial",12,"bold"),fg="white",command=ask_pin_before_withdraw,
                         activebackground="#27AE60", activeforeground="white",cursor="hand2")
        btn_withdraw.place(relx=0.44,rely=.5)


        # Exit button to return to previous screen i.e customer frame
        btn_view=Button(ifrm,text="Exit",bg="green",bd=5,font=("arial",10,"bold"),fg="white",command=exit1,
                        activebackground="#27AE60", activeforeground="white",cursor="hand2")
        btn_view.place(relx=0.955,rely=0) 

    def Transfer():
        # Function to return to customer main screen
        def exit1():
            ifrm.destroy  # Close transfer screen
            customer_frame(cust_tup)  # Go back to customer frame

        
        # Frame for transfer Screen
        ifrm=Frame(frm,highlightbackground="black",highlightthickness=2)
        ifrm.place(relx=.2,rely=.15,relwidth=.7,relheight=.83)
        ifrm.configure(bg="white")

        # Title Label for transfer screen
        lbl_title=Label(ifrm,text="This is Transfer Amt Screen",
                font=("arial",22,"bold","underline"),bg="white",fg="purple")
        lbl_title.pack()

        def transfer_db():
            toacn=e_to.get()

            if len(toacn)==0:
                messagebox.showerror("Tranfer","ACN can't be empty")
                return

            amt = e_amt.get().strip()   # Get raw input as string

            if amt == "":   # Check if empty
                messagebox.showerror("Deposit", "Amount can't be empty")
                return

            try:
                uamt = float(amt)  # Convert safely after check
            except ValueError:
                messagebox.showerror("Deposit", "Please enter a valid amount")
                return
            


            conobj=sqlite3.connect(database="bank.sqlite")
            curobj=conobj.cursor()
            query="select * from account where acno=?"
            curobj.execute(query,(toacn,))
            to_details=curobj.fetchone()
            conobj.close()

            if to_details==None:
                messagebox.showerror("Transfer",f"To ACN does not exist:{toacn}")
                return
            
            conobj=sqlite3.connect(database="bank.sqlite")
            curobj=conobj.cursor()
            query="select bal from account where acno=?"
            curobj.execute(query,(cust_tup[0],))
            ubal=curobj.fetchone()[0]
            conobj.close()
            if ubal>uamt:


                conobj=sqlite3.connect(database="bank.sqlite")
                curobj=conobj.cursor()
                query1="update account set bal=bal-? where acno=?"
                query2="update account set bal=bal+? where acno=?"
                query3="insert into txn_history values(?,?,?,?,?,?)"
                query4="insert into txn_history values(?,?,?,?,?,?)"


                curobj.execute(query1,(uamt,cust_tup[0]))
                curobj.execute(query2,(uamt,toacn))
                curobj.execute(query3,(cust_tup[0],uamt,"DB.",ubal-uamt,
                                    time.strftime("%d-%m-%Y %r"),None))
                curobj.execute(query4,(toacn,uamt,"CR.",ubal+uamt,
                                    time.strftime("%d-%m-%Y %r"),None))
                    
                conobj.commit()
                conobj.close()
                messagebox.showinfo("Transfer",f"""Amount {uamt} Transfered
                                    Total Balance : {ubal-uamt} 
                """)
            else:
                messagebox.showerror("Transfer",f"Insufficient Bal:{ubal}")


        lbl_to=Label(frm,text='To  ACN',font=("arial",17,"bold"),bg='#0D9488',fg="Light Cyan",
                  padx=10, pady=5, relief="groove", bd=2)
        lbl_to.place(relx=.39,rely=.3)

        # Create an entry box (input field) for acn with bold Arial font and border thickness
        e_to=Entry(frm,font=("arial",15,'bold'),bd=5,relief="ridge")
        e_to.place(relx=.52,rely=.3)


        # Create a label for ACN with a key emoji, custom font, and colors
        lbl_amt=Label(frm,text='Ammount  ',font=("arial",17,"bold"),bg='#0D9488',fg="Light Cyan",
                  padx=10, pady=5, relief="groove", bd=2)
        lbl_amt.place(relx=.39,rely=.45)

        # Create an entry box (input field) for acn with bold Arial font and border thickness
        e_amt=Entry(frm,font=("arial",15,'bold'),bd=5,relief="ridge")
        e_amt.place(relx=.52,rely=.45)

        def ask_pin_before_tranfer():
        # Create PIN Window
            amt = e_amt.get().strip()

            toacn=e_to.get()

            if len(toacn)==0:
                messagebox.showerror("Tranfer","ACN can't be empty")
                return

            if amt == "":   # Check if empty
                messagebox.showerror("Deposit", "Amount can't be empty")
                return
            
            pin_win = Toplevel(ifrm)
            pin_win.title("Enter PIN")
            pin_win.geometry("300x150+800+430") 
            pin_win.config(bg="#F0F4F7")  # Light background
            pin_win.grab_set()  # Lock focus

            

            Label(pin_win, text="Enter 4-digit PIN", font=("arial", 12, "bold"), bg="#F0F4F7", fg="#333").pack(pady=5)
            pin_entry = Entry(pin_win, show="*", font=("Arial", 16, "bold"),
                      justify='center', bd=4, relief="ridge")
            pin_entry.pack(pady=10, ipadx=20, ipady=5)

            def check_pin():
                user_pin = pin_entry.get()
                if user_pin == "":
                    messagebox.showerror("PIN", "PIN can't be empty", parent=pin_win)
                    return
                
                con = sqlite3.connect("bank.sqlite")
                cur = con.cursor()
                cur.execute("SELECT pin FROM account WHERE acno=?", (cust_tup[0],))
                db_pin = cur.fetchone()[0]
                con.close()

                if user_pin == str(db_pin):
                    pin_win.destroy()   # Close PIN window
                    transfer_db()        # Call deposit function
                else:
                    messagebox.showerror("PIN", "Incorrect PIN!", parent=pin_win)

            Button(pin_win, text="Submit", command=check_pin,
           font=("Arial", 12, "bold"),
           bg="#28A745", fg="white",
           activebackground="#218838", activeforeground="white",
           padx=20, pady=5, cursor="hand2").pack(pady=10)



        btn_tranfer=Button(ifrm,text="Transfer",bg="green",bd=10,font=("arial",12,"bold"),fg="white",command=ask_pin_before_tranfer,
                         activebackground="#27AE60", activeforeground="white",cursor="hand2")
        btn_tranfer.place(relx=0.44,rely=.6)


        # Exit button to return to previous screen i.e customer frame
        btn_view=Button(ifrm,text="Exit",bg="green",bd=5,font=("arial",10,"bold"),fg="white",command=exit1,
                        activebackground="#27AE60", activeforeground="white",cursor="hand2")
        btn_view.place(relx=0.955,rely=0) 


    def history():
        # Function to return to customer main screen
        def exit1():
            ifrm.destroy  # Close history screen
            customer_frame(cust_tup)  # Go back to customer frame
        
        # Frame for history Screen
        ifrm=Frame(frm,highlightbackground="black",highlightthickness=2)
        ifrm.place(relx=.2,rely=.15,relwidth=.7,relheight=.83)
        ifrm.configure(bg="white")

        # Title Label for history screen
        lbl_title=Label(ifrm,text="View Transaction History",
                font=("arial",22,"bold","underline"),bg="white",fg="purple")
        lbl_title.place(relx=0.35, rely=0.015)  


        def open_calendar():
           # Open a modal date picker to select DOB
           top = Toplevel(ifrm)                    # Create a new popup window on top of the current frame
           top.title("Select Date")                # Set the title of the popup window
           top.geometry("250x240+500+425")         # Set the size and position of the popup window (width x height + x_offset + y_offset)
           top.lift()                              # Bring the popup window to the front above all other windows
           top.attributes('-topmost', True)        # Keep the popup window always on top until closed

           top.grab_set()  # Make the calendar modal (blocks other windows)

            # Create a Calendar widget
           cal = Calendar(top, selectmode='day',
                            year=date.today().year,                # Show current year in calendar
                            month=date.today().month,              # Show current month
                            day=date.today().day,                  # Highlight current day
                            date_pattern="dd-mm-yyyy",             # Set date format as Day-Month-Year
                            background="white",                    # Calendar background color
                            foreground="black",                    # Text color in the calendar
                            headersbackground='#89CFF0',         # Background color for day/month headers
                            normalbackground='#E0F7FA',          # Background for normal weekdays
                            weekendbackground='#FFF3E0',         # Background for weekends (Sat/Sun)
                            selectbackground='#1976D2',          # Selected date background color
                            selectforeground='white',              # Text color for selected date
                            font=("Segoe UI", 9, "bold"))          # Font style and size for calendar text
           cal.configure(state="normal")                           # Enable full interaction (selectable date)

           # Simulate subtle gradient on weekdays # (UI nicety) tag weekdays with subtle gradient backgrounds
           for i, bg in enumerate(['#E0F7FA', '#B2EBF2', '#80DEEA', '#4DD0E1', '#26C6DA', '#00BCD4']):
             cal.tag_config(f'weekday{i}', background=bg)
           cal.pack(pady=10)

        # Function to get the selected date
           def pick_date():
               # Put selected date into the DOB entry and close calendar
               selected = cal.get_date()
               e_start.delete(0, "end")
               e_start.insert(0, selected)
               top.destroy()
            
            # Button inside calendar to confirm date
           Button(top, text="Select",font=("arial",11,"bold"),bg="powder blue",bd=5, command=pick_date,
                  activebackground="#AED6F1", activeforeground="white",cursor="hand2").pack(pady=5)
        # Calendar button next to DOB field
        btn = Button(ifrm, text="📅", command=open_calendar,font=("Segoe UI Emoji",8,"bold"),relief="solid",bg="lightblue", fg="black",
                     activebackground="#0288D1", activeforeground="white",cursor="hand2")



        btn.place(relx=0.4,rely=0.15)


        def open_calendar2():
           # Open a modal date picker to select DOB
           top = Toplevel(ifrm)                    # Create a new popup window on top of the current frame
           top.title("Select Date")                # Set the title of the popup window
           top.geometry("250x240+850+410")         # Set the size and position of the popup window (width x height + x_offset + y_offset)
           top.lift()                              # Bring the popup window to the front above all other windows
           top.attributes('-topmost', True)        # Keep the popup window always on top until closed

           top.grab_set()  # Make the calendar modal (blocks other windows)

            # Create a Calendar widget
           cal = Calendar(top, selectmode='day',
                            year=date.today().year,                # Show current year in calendar
                            month=date.today().month,              # Show current month
                            day=date.today().day,                  # Highlight current day
                            date_pattern="dd-mm-yyyy",             # Set date format as Day-Month-Year
                            background="white",                    # Calendar background color
                            foreground="black",                    # Text color in the calendar
                            headersbackground='#89CFF0',         # Background color for day/month headers
                            normalbackground='#E0F7FA',          # Background for normal weekdays
                            weekendbackground='#FFF3E0',         # Background for weekends (Sat/Sun)
                            selectbackground='#1976D2',          # Selected date background color
                            selectforeground='white',              # Text color for selected date
                            font=("Segoe UI", 9, "bold"))          # Font style and size for calendar text
           cal.configure(state="normal")                           # Enable full interaction (selectable date)

           # Simulate subtle gradient on weekdays # (UI nicety) tag weekdays with subtle gradient backgrounds
           for i, bg in enumerate(['#E0F7FA', '#B2EBF2', '#80DEEA', '#4DD0E1', '#26C6DA', '#00BCD4']):
             cal.tag_config(f'weekday{i}', background=bg)
           cal.pack(pady=10)

        # Function to get the selected date
           def pick_date():
               # Put selected date into the DOB entry and close calendar
               selected = cal.get_date()
               e_end.delete(0, "end")
               e_end.insert(0, selected)
               top.destroy()
            
            # Button inside calendar to confirm date
           Button(top, text="Select",font=("arial",11,"bold"),bg="powder blue",bd=5, command=pick_date,
                  activebackground="#AED6F1", activeforeground="white",cursor="hand2").pack(pady=5)
        # Calendar button next to DOB field
        btn = Button(ifrm, text="📅", command=open_calendar2,font=("Segoe UI Emoji",8,"bold"),relief="solid",bg="lightblue", fg="black",
                     activebackground="#0288D1", activeforeground="white",cursor="hand2")
        btn.place(relx=0.92,rely=0.15)

        
        lbl_start=Label(ifrm,text='Start month',font=("arial",12,"bold"),fg="Light Cyan",bd=2,relief="groove",padx=10, pady=5,bg="#0D9488")
        lbl_start.place(relx=.03,rely=.15)

        e_start=Entry(ifrm,bd=5,font=("arial",12),relief="ridge")
        e_start.place(relx=0.17,rely=0.15)


        lbl_end=Label(ifrm,text='End month',font=("arial",12,"bold"),fg="Light Cyan",bd=2,relief="groove",padx=10, pady=5,bg="#0D9488")
        lbl_end.place(relx=.565,rely=.15)

        e_end=Entry(ifrm,bd=5,font=("arial",12),relief="ridge")
        e_end.place(relx=0.7,rely=0.15)

        # ---------- Treeview (styled) ----------
        tv = Treeview(ifrm, selectmode='browse')
        tv.place(relx=.03, rely=.35, relwidth=.94, relheight=.64)

        tv.tag_configure('oddrow', background='#dce3ea')     # Light Gray Blue
        tv.tag_configure('evenrow', background='#c7d7eb')    # Light Steel Blue

        style = Style()
        style.theme_use("default")  # You can try 'clam', 'default', 'alt', etc.

        style.configure("Treeview",
                        background="#f0f4f7",
                        foreground="#000000",
                        rowheight=30,
                        fieldbackground="#f0f4f7",
                        font=("Segoe UI", 11),
                        borderwidth=1)

        style.configure("Treeview.Heading",
                        font=("Arial", 13, "bold"),
                        background="#1565c0",     # Dark blue
                        foreground="white",
                        relief="raised")

        style.map("Treeview",
                background=[('selected', '#4CAF50')],
                foreground=[('selected', 'white')])
        
        style.configure("Treeview",
                relief="groove",
                borderwidth=2,
                padding=(4, 4))
        
        tv.tag_configure('oddrow', background='#ffffff')
        tv.tag_configure('evenrow', background='#f0f8ff')
        style.map("Treeview",
                background=[("selected", "#0d47a1")],
                foreground=[("selected", "#ffffff")])


        # scrollbar
        sb = Scrollbar(ifrm, orient="vertical", command=tv.yview)
        sb.place(relx=.97, rely=.35, relheight=.64)
        tv.configure(yscrollcommand=sb.set)

        # columns: acno | txn date | txn amount | txn type | updated bal
        tv["columns"] = ("acno", "txn_date", "txn_amount", "txn_type", "updated_bal")
        tv.column("#0", width=0, stretch=False)         # hide phantom column
        tv.column("acno", anchor="center", width=110)
        tv.column("txn_date", anchor="center", width=150)
        tv.column("txn_amount", anchor="center", width=120)
        tv.column("txn_type", anchor="center", width=80)
        tv.column("updated_bal", anchor="center", width=120)

        tv.heading("acno", text="Account No.")
        tv.heading("txn_date", text="Txn Date")
        tv.heading("txn_amount", text="Amount")
        tv.heading("txn_type", text="Type")
        tv.heading("updated_bal", text="Updated Bal")

        tv["show"] = "headings"

        # zebra striping tags
        tv.tag_configure('oddrow', background='#F7F9FB')
        tv.tag_configure('evenrow', background='#FFFFFF')
        tv.tag_configure('highlight', background='#D6EAF8')

        # ---------- helper functions ----------
        def clear_tree():
            for row in tv.get_children():
                tv.delete(row)

        

        def insert_rows(rows):
            clear_tree()
            for i, r in enumerate(rows):
                tag = 'evenrow' if i % 2 == 0 else 'oddrow'
                # r = (acno, txtdate, amt, type, upbal)
                tv.insert('', 'end', values=(r[0], r[1], r[2], r[3], r[4]), tags=(tag,))
                tv.insert('', 'end', values=("", "", "", "", ""), tags=(tag,))

        def fetch_history(txn_filter):
        
            selected_date= e_start.get()  # '2025-10-16'
            current_time= datetime.datetime.now().strftime("%H:%M:%S")
            datetime_start= f"{selected_date} {current_time}"

            selected_date = e_end.get()  # '2025-10-16'
            current_time = datetime.datetime.now().strftime("%H:%M:%S")
            datetime_end= f"{selected_date} {current_time}"

            min_amt = e_min_amt.get().strip()

            conobj=sqlite3.connect(database="bank.sqlite")
            curobj=conobj.cursor()

            if txn_filter == 'AMT':
                if min_amt == "":
                    messagebox.showerror("Amount Filter", "Please enter minimum amount.")
                    return
                try:
                    min_amt = float(min_amt)
                except:
                    messagebox.showerror("Amount Filter", "Invalid amount! Enter numbers only.")
                    return
                    
            # Validate dates
            if not datetime_start or not datetime_end:
                # simple alert - replace with your messagebox if available in project
                messagebox.showerror("Missing Dates", "Please select both Start and End dates.")
                return

            # Ensure start<=end (lexicographic works for YYYY-MM-DD)
            if datetime_start > datetime_end:
                messagebox.showerror("Date Range Error", "Start date must be before or equal to End date.")
                return

            try:
                if txn_filter == 'ALL':
                    q1 = """SELECT acno, txtdate, amt, type, upbal
                        FROM txn_history
                        WHERE acno=? AND txtdate BETWEEN ? AND ?
                        ORDER BY txtdate, txnid"""
                    curobj.execute(q1, (cust_tup[0], datetime_start, datetime_end))

                elif txn_filter == 'AMT':
                    q_amt = """SELECT acno, txtdate, amt, type, upbal
                            FROM txn_history
                            WHERE acno=? AND amt > ?
                            ORDER BY amt DESC"""
                    curobj.execute(q_amt, (cust_tup[0], min_amt))
                else:
                    q = """SELECT acno, txtdate, amt, type, upbal
                        FROM txn_history
                        WHERE acno=? AND txtdate BETWEEN ? AND ? AND type=?
                        ORDER BY txtdate, txnid"""
                    curobj.execute(q, (cust_tup[0], datetime_start,datetime_end, txn_filter))
                rows = curobj.fetchall()
                if not rows:
                    
                    messagebox.showinfo("No Data", "No transactions found for the selected date range and filter.")
                    clear_tree()
                    return
                insert_rows(rows)
            except Exception as ex:
                
                
                messagebox.showerror("DB Error", str(ex))
                



        btn_credit_amt=Button(ifrm,text="CR History",bg="green",bd=6,font=("arial",15,"bold"),fg="white",command=lambda: fetch_history('CR.'),
                        activebackground="#27AE60", activeforeground="white",cursor="hand2")
        btn_credit_amt.place(relx=0.008,rely=0.015,width=130, height=40)

        btn_Debit_Account=Button(ifrm,text="DB History",bg="#B91C1C",fg="white",bd=6,font=("arial",15,"bold"),command=lambda: fetch_history('DB.'),
                     activebackground="#991B1B", activeforeground="white",cursor="hand2")
        btn_Debit_Account.place(relx=0.8,rely=0.015,width=130, height=40)

        btn_all = Button(ifrm, text="Show All", bg="#0C4A6E", fg="white", bd=6, font=("Arial",12,"bold"),
                     activebackground="#075985", cursor="hand2", command=lambda: fetch_history('ALL'))
        btn_all.place(relx=0.16, rely=0.015,width=130, height=40)

        # Amount Filter Label
        lbl_min_amt = Label(ifrm, text="Min Amount", font=("arial",12,"bold"), bg="#0D9488", fg="Light Cyan",
                            bd=2, relief="groove", padx=10, pady=5)
        lbl_min_amt.place(relx=0.03, rely=0.25)

        # Amount Entry
        e_min_amt = Entry(ifrm, bd=5, font=("arial",12), relief="ridge")
        e_min_amt.place(relx=0.17, rely=0.25)

        # Button for Amount Filter
        btn_filter_amt = Button(ifrm, text="Filter > Amt", bg="#0C4A6E", fg="white", bd=6,
                                font=("Arial",12,"bold"), activebackground="#075985",
                                cursor="hand2", command=lambda: fetch_history('AMT'))
        btn_filter_amt.place(relx=0.4, rely=0.25, width=100, height=30)




        # Exit button to return to previous screen i.e customer frame
        btn_view=Button(ifrm,text="Exit",bg="green",bd=5,font=("arial",10,"bold"),fg="white",command=exit1,
                        activebackground="#27AE60", activeforeground="white",cursor="hand2")
        btn_view.place(relx=0.955,rely=0) 
    def update_pic():
        filepath=filedialog.askopenfilename()
        shutil.copy(filepath,f"{cust_tup[0]}.jpg")
        img_profile=Image.open(f"{cust_tup[0]}.jpg").resize((125,125))         # Open and resize image
        #convert the image into jgp to PIL i.e pillow approved image    
        img_profilepil=ImageTk.PhotoImage(img_profile,master=frm)       # Convert to Tkinter-compatible image
        lbl_profilepic=Label(frm,image=img_profilepil,relief="solid")   # Create label to show image
        lbl_profilepic.image=img_profilepil                             # Keep reference to avoid garbage collection
        lbl_profilepic.place(relx=0,rely=0.08)                          # Position image on frame


  
    # Top label to welcome the customer/Admin
    lbl_WA=Label(frm,text=f'Welcome,{cust_tup[1]}',font=("arial",17,"bold"),bd=2,relief="groove",bg="#90CAF9")
    lbl_WA.place(relx=0,rely=0)

    # Logout button to return from customer panel to login/main screen
    btn_logout=Button(frm,text="Logout",bg="powder blue",bd=10,font=("arial",12,"bold"),command=logout,
                      activebackground="#AED6F1", activeforeground="black",cursor="hand2")
    btn_logout.place(relx=0.935,rely=0)

    if os.path.exists(f"{cust_tup[0]}.jpg"):
        img_profile=Image.open(f"{cust_tup[0]}.jpg").resize((125,125))   
    else:
        # Load and display default profile picture
        img_profile=Image.open("default.jpg").resize((125,125))         # Open and resize image
        #convert the image into jgp to PIL i.e pillow approved image    
    img_profilepil=ImageTk.PhotoImage(img_profile,master=frm)       # Convert to Tkinter-compatible image
    lbl_profilepic=Label(frm,image=img_profilepil,relief="solid")   # Create label to show image
    lbl_profilepic.image=img_profilepil                             # Keep reference to avoid garbage collection
    lbl_profilepic.place(relx=0,rely=0.08)                          # Position image on frame

    # Button to update profile picture
    btn_update_pic=Button(frm,text="🔄",bg="powder blue",font=("Segoe UI Emoji",15,"bold"),bd=2,relief="solid",fg="white",command=update_pic,
                          activebackground="#AED6F1", activeforeground="black",cursor="hand2")
    btn_update_pic.place(relx=0.11,rely=.25)    # Position update button

    # Button to view customer details
    btn_reset=Button(frm,text="View Details",bg="#0D9488",bd=10,font=("arial",10,"bold"),width=15,fg="white",command=details,
                     activebackground="#0F766E", activeforeground="white",cursor="hand2")
    btn_reset.place(relx=0,rely=.36)           # Position update button

    # Button to edit customer details
    btn_reset=Button(frm,text="Edit Details",bg="#0284C7",bd=10,font=("arial",10,"bold"),width=15,fg="white",command=edit_details,
                     activebackground="#0369A1", activeforeground="white",cursor="hand2")
    btn_reset.place(relx=0,rely=.47)           # Position update button

    # Button to deposit amount
    btn_reset=Button(frm,text="Deposit Amt",bg="#15803D",fg="white",bd=10,font=("arial",10,"bold"),width=15,command=deposit,
                     activebackground="#166534", activeforeground="white",cursor="hand2")
    btn_reset.place(relx=0,rely=.58)            # Position update button

    # Button to withdraw amount
    btn_reset=Button(frm,text="Withdraw Amt",bg="#B91C1C",fg="white",bd=10,font=("arial",10,"bold"),width=15,command=Withdraw,
                     activebackground="#991B1B", activeforeground="white",cursor="hand2")
    btn_reset.place(relx=0,rely=.69)

    # Button to transfer amount
    btn_reset=Button(frm,text="Transfer Amt",bg="#1E3A8A",fg="white",bd=10,font=("arial",10,"bold"),width=15,command=Transfer,
                     activebackground="#1E40AF", activeforeground="white",cursor="hand2")
    btn_reset.place(relx=0,rely=.8)

    # Button to view transaction history
    btn_reset=Button(frm,text="View History",bg="#6B21A8",fg="white",bd=10,font=("arial",10,"bold"),width=15,command=history,
                     activebackground="#581C87", activeforeground="white",cursor="hand2")
    btn_reset.place(relx=0,rely=.91)

    
    

def admin_frame():
    # Create main admin area frame
    frm=Frame(root,highlightbackground="black",highlightthickness=2)
    frm.configure(bg="pink")
    frm.place(relx=0,rely=.23,relwidth=1,relheight=.67)

    def logout():
        # Logout and return to main login page
        frm.destroy()
        main_frame()

    


    def open():
        # Open Account section

        def exit1():
            # Close 'Open Account' screen and return to admin home
            ifrm.destroy()
            admin_frame()

        def save():
            # Fetch input values from entry fields
            uname=e_name.get()                     # Get the entered name from the name entry field
            uemail=e_email.get()                   # Get the entered email from the email entry field
            umob=e_mob.get()                       # Get the entered mobile number from the mobile entry field
            uadr=e_adr.get()                       # Get the entered address from the address entry field
            uadhar=e_adhar.get()                   # Get the entered Aadhaar number from the Aadhaar entry field
            upan=e_pan.get()                       # Get the entered PAN number from the PAN entry field
            udob=e_dob.get()                       # Get the entered date of birth from the DOB entry field
            ubal=0   # Initial balance is 0
            upass=generator.generate_password()   # Auto generate password
            uopendate=time.strftime("%d-%b-%Y %r")  # Current timestamp

            if len(uname)==0:
                messagebox.showerror("Account","Name can't be empty")
                return
            
            if len(uemail)==0:
                messagebox.showerror("Account","Email can't be empty")
                return
            
            if not re.fullmatch(r'[a-zA-Z0-9_.]+@[a-zA-Z0-9]+\.[a-zA-Z]+',uemail):
                messagebox.showerror("Account","Incorrect format of Email")
                return 
            
            if len(umob)==0:
                messagebox.showerror("Account","Mobile no. can't be empty")
                return
            
            if not re.fullmatch("^[0-9]{10}$",umob):
                messagebox.showerror("Account","Incorrect format of Mobile no.")
                return 
            
            if len(uadr)==0:
                messagebox.showerror("Account","Address can't be empty")
                return
            
            if len(uadhar)==0:
                messagebox.showerror("Account","Adhar no. can't be empty")
                return
            
            if not re.fullmatch("^[0-9]{12}$",uadhar):
                messagebox.showerror("Account","Incorrect format of Adhar")
                return 
            
            
            if len(upan)==0:
                messagebox.showerror("Account","Pan card can't be empty")
                return
            
            if not re.fullmatch(r"^[A-Z]{5}[0-9]{4}[A-Z]{1}$",upan):
                messagebox.showerror("Account","Incorrect format of Pan card ")
                return 
            
            if len(udob)==0:
                messagebox.showerror("Account","DOB can't be empty")
                return
            
            if not re.fullmatch(r"^(0[1-9]|[12][0-9]|3[01])-(0[1-9]|1[0-2])-(19|20)\d{2}$",udob):
                messagebox.showerror("Account","Incorrect format of Date of birth ")
                return 
        

            # Insert new account into database by sqlite database
            conobj=sqlite3.connect(database="bank.sqlite")   # Connect to the bank database (or create it if not found)
            curobj=conobj.cursor()                           # Create a cursor object to execute SQL commands
            query="""insert into account (
            acno, name, password, adhar, pan,
            email, mob, bal, adr, dob, opendate
            ) values(?,?,?,?,?,?,?,?,?,?,?)"""   # SQL query to insert a new record

            # Insert user details into the 'account' table by execute method
            curobj.execute(query,(None,uname,upass,uadhar,upan,uemail,umob,ubal,uadr,udob,uopendate))
            conobj.commit()      # Save (commit) the changes to the database
            conobj.close()       # Close the database connection
            messagebox.showinfo('account',"Account open successfully")  # Show success message to the user

            
            conobj=sqlite3.connect(database="bank.sqlite")  # Reconnect to the database
            curobj=conobj.cursor()                 # Create a cursor to execute SQL commands
            query="select max(acno) from account"  # SQL query to get the highest account number
            curobj.execute(query)                  # Execute the query
            uacn=curobj.fetchone()[0]             # Fetch the result (latest account number) from the query

            # Prepare account details email
            usub="Account Opened in ABC Bank"  # Subject of the email

            # Email message body with account details
            utext=f"""Dear {uname}
            We have successfully opened your account in our Bank.
            Your ACN={uacn}
            Your Password={upass}

            Thanks,
            ABC Bank,Noida
            """

            # Send email to the customer's email ID
            try:
                mailing.send_acn_cred(uemail,usub,utext)     # Function to send account credentials via email
                messagebox.showinfo("Account","Credential has been send to your mail id")  # Success message


            except:
                msg="""Something went wrong   
                Kindly check internet connectivity or mail id"""
                messagebox.showerror("Account",msg)  # Error message if email fails

        def reset():
        # Clear all input fields after save
            
            e_name.delete(0,"end")  
            e_name.focus()
            e_email.delete(0,"end")
            e_mob.delete(0,"end")
            e_adhar.delete(0,"end")
            e_adr.delete(0,"end")
            e_dob.delete(0,"end")
            e_pan.delete(0,"end")
            
        
        # Create inner frame for 'Open Account'
        ifrm=Frame(frm,highlightbackground="black",highlightthickness=2)
        ifrm.place(relx=.1,rely=.19,relwidth=.8,relheight=.77)

        # title for open account frame
        lbl_title=Label(ifrm,text="This is Open Account Screen",
                font=("arial",22,"bold","underline"),bg="white",fg="purple")
        lbl_title.pack()   

        # Name label and entry
        lbl_name=Label(ifrm,text='👤Name',font=("arial",12,"bold"),fg="Light Cyan",bd=2,relief="groove",bg="#0D9488",
                       padx=10, pady=5)
        lbl_name.place(relx=.07,rely=.16)

        e_name=Entry(ifrm,bd=5,font=("arial",12),relief="ridge")
        e_name.place(relx=0.07,rely=0.26)
        e_name.focus()
        # email label and entry
        lbl_email=Label(ifrm,text='📧Email',font=("arial",12,"bold"),fg="Light Cyan",bd=2,relief="groove",bg="#0D9488",
                        padx=10, pady=5)
        lbl_email.place(relx=.07,rely=.41)

        e_email=Entry(ifrm,bd=5,font=("arial",12),relief="ridge")
        e_email.place(relx=0.07,rely=0.51)

        # Mobile label and entry
        lbl_mob=Label(ifrm,text='📞Mob',font=("arial",12,"bold"),fg="Light Cyan",bd=2,relief="groove",padx=10, pady=5,bg="#0D9488")
        lbl_mob.place(relx=.07,rely=.64)

        e_mob=Entry(ifrm,bd=5,font=("arial",12),relief="ridge")
        e_mob.place(relx=0.07,rely=0.74)

        # Adhar label and entry
        lbl_adhar=Label(ifrm,text='🪪Adhar',font=("arial",12,"bold"),fg="Light Cyan",bd=2,relief="groove",padx=10, pady=5,bg="#0D9488")
        lbl_adhar.place(relx=.35,rely=.16)

        e_adhar=Entry(ifrm,bd=5,font=("arial",12),relief="ridge")
        e_adhar.place(relx=0.35,rely=0.26)

        # Address label and entry
        lbl_adr=Label(ifrm,text='📍Address',font=("arial",12,"bold"),fg="Light Cyan",bd=2,relief="groove",bg="#0D9488",
                      padx=10, pady=5)
        lbl_adr.place(relx=.35,rely=.41)

        e_adr=Entry(ifrm,bd=5,font=("arial,12"),relief="ridge")
        e_adr.place(relx=0.35,rely=0.51)

        # PAN label and entry
        lbl_pan=Label(ifrm,text='🪪PAN',font=("arial",12,"bold"),fg="Light Cyan",bd=2,relief="groove",bg="#0D9488",
                      padx=10, pady=5)
        lbl_pan.place(relx=.35,rely=.64)

        e_pan=Entry(ifrm,bd=5,font=("arial,12"),relief="ridge")
        e_pan.place(relx=0.35,rely=0.74)

        # DOB label and entry
        lbl_dob=Label(ifrm,text='DOB',font=("arial",12,"bold"),fg="Light Cyan",bd=2,relief="groove",padx=10, pady=5,bg="#0D9488")
        lbl_dob.place(relx=.65,rely=.16)

        e_dob=Entry(ifrm,bd=5,font=("arial,12"),relief="ridge")
        e_dob.place(relx=0.65,rely=0.26)

        def open_calendar():
           # Open a modal date picker to select DOB
           top = Toplevel(ifrm)                    # Create a new popup window on top of the current frame
           top.title("Select Date")                # Set the title of the popup window
           top.geometry("250x240+970+400")         # Set the size and position of the popup window (width x height + x_offset + y_offset)
           top.lift()                              # Bring the popup window to the front above all other windows
           top.attributes('-topmost', True)        # Keep the popup window always on top until closed

           top.grab_set()  # Make the calendar modal (blocks other windows)

            # Create a Calendar widget
           cal = Calendar(top, selectmode='day',
                            year=date.today().year,                # Show current year in calendar
                            month=date.today().month,              # Show current month
                            day=date.today().day,                  # Highlight current day
                            date_pattern="dd-mm-yyyy",             # Set date format as Day-Month-Year
                            background="white",                    # Calendar background color
                            foreground="black",                    # Text color in the calendar
                            headersbackground='#89CFF0',         # Background color for day/month headers
                            normalbackground='#E0F7FA',          # Background for normal weekdays
                            weekendbackground='#FFF3E0',         # Background for weekends (Sat/Sun)
                            selectbackground='#1976D2',          # Selected date background color
                            selectforeground='white',              # Text color for selected date
                            font=("Segoe UI", 9, "bold"))          # Font style and size for calendar text
           cal.configure(state="normal")                           # Enable full interaction (selectable date)

           # Simulate subtle gradient on weekdays # (UI nicety) tag weekdays with subtle gradient backgrounds
           for i, bg in enumerate(['#E0F7FA', '#B2EBF2', '#80DEEA', '#4DD0E1', '#26C6DA', '#00BCD4']):
             cal.tag_config(f'weekday{i}', background=bg)
           cal.pack(pady=10)

        # Function to get the selected date
           def pick_date():
               # Put selected date into the DOB entry and close calendar
               selected = cal.get_date()
               e_dob.delete(0, "end")
               e_dob.insert(0, selected)
               top.destroy()
            
            # Button inside calendar to confirm date
           Button(top, text="Select",font=("arial",11,"bold"),bg="powder blue",bd=5, command=pick_date,
                  activebackground="#AED6F1", activeforeground="white",cursor="hand2").pack(pady=5)
        # Calendar button next to DOB field
        btn = Button(ifrm, text="📅", command=open_calendar,font=("Segoe UI Emoji",10,"bold"),relief="solid",bg="lightblue", fg="black",
                     activebackground="#0288D1", activeforeground="white",cursor="hand2")



        btn.place(relx=0.9,rely=0.27)

        # Save and Reset buttons for the form
        btn_reset=Button(ifrm,text="Save",bg="green",bd=10,font=("arial",12,"bold"),fg="white",command=save,
                         activebackground="#27AE60", activeforeground="white",cursor="hand2")
        btn_reset.place(relx=0.7,rely=.55)

        btn_reset=Button(ifrm,text="Reset",bg="red",bd=10,font=("arial",12,"bold"),fg="white",command=reset,
                         activebackground="#C0392B", activeforeground="white",cursor="hand2")
        btn_reset.place(relx=0.8,rely=.55)

        # Exit button to close the inner form
        btn_view=Button(ifrm,text="Exit",bg="green",bd=5,font=("arial",10,"bold"),fg="white",command=exit1,
                        activebackground="#27AE60", activeforeground="white",cursor="hand2")
        btn_view.place(relx=0.96,rely=0)

        
    
    def close():
        # Close Account screen
        def exit1():
            ifrm.destroy()  # Close Close-Account inner frame
            admin_frame()  # Return to admin home
        ifrm=Frame(frm,highlightbackground="black",highlightthickness=2)
        ifrm.place(relx=.1,rely=.19,relwidth=.8,relheight=.77)

        def send_otp():
            uacn=e_acn.get()               # Read ACN entered by admin

            if len(uacn)==0:
                messagebox.showerror("close account","ACN can't be empty")
                return
            
            conobj=sqlite3.connect(database='bank.sqlite')  # Open DB connection
            curobj=conobj.cursor()                          # Create cursor to run SQL
            query='select name,email,password from account where acno=?'  # SQL to fetch account
            curobj.execute(query,(uacn,))                         # Execute query with ACN
            row=curobj.fetchone()                                 # Get first matching row (or None)
            if row==None:
                messagebox.showerror("close Account","Record not found")  # Show error if no record
            else:
                otp=generator.generate_otp()                # Create a one-time password
                utext=f"""Dear {row[0]}
            Kindly share otp {otp} with bank to close your account in our Bank.
            

            Thanks,
            ABC Bank,Noida            
            """                                 # Prepare email body with OTP
                
            try:
                # Send OTP email to customer's email from DB
                mailing.send_close_otp(row[1],"OTP to close account",utext)
                messagebox.showinfo("Account","otp has been send to customer mail id") # Inform admin
                attempt=1
                while attempt<=3:          # Allow up to 3 OTP attempts
                    uotp=simpledialog.askstring("OTP","Enter OTP")  # Prompt admin for OTP input
                    if str(otp)==uotp:     # Check if the OTP entered by the user matches the generated OTP
                        # OTP correct: delete account from DB
                        conobj=sqlite3.connect(database="bank.sqlite")   # Connect to the SQLite database
                        curobj=conobj.cursor()                           # Create a cursor object to execute SQL commands
                        query="delete from account where acno=?"         # SQL query to delete the account with the given account number

                        curobj.execute(query,(uacn,))                    # Execute the delete query with the provided account number
                        conobj.commit()              # Save deletion
                        conobj.close()               # Close DB
                        messagebox.showinfo("close","Account closed")   # Notify success
                        break

                    else:
                        messagebox.showerror("close","invalid otp")        # Wrong OTP
                        attempt+=1
                        if attempt==4:
                            messagebox.showerror("close","""maximum attampts completed ,
                                              You need to resend otp """)          # Max attempts reached




            except:
                # Error sending email (connectivity or invalid address)
                msg="""Something went wrong
                Kindly check internet connectivity or mail id"""
                messagebox.showerror("Account",msg)
                

            conobj.close()               # Ensure DB connection closed

        # UI for Close Account screen: title, ACN label/entry, send OTP button
        lbl_title=Label(ifrm,text="This is Close Account Screen",
                font=("arial",22,"bold","underline"),bg="white",fg="purple")
        lbl_title.pack()  

        lbl_acn=Label(ifrm,text=' 🔑ACN  ',font=("arial",17,"bold"),bg='#0D9488',fg="Light Cyan",bd=2,relief="groove",
                      padx=10, pady=5)
        lbl_acn.place(relx=.3,rely=.3)

        e_acn=Entry(ifrm,font=("arial",15,'bold'),bd=5,relief="ridge")
        e_acn.place(relx=.45,rely=.3)
        e_acn.focus()

        btn_sendotp=Button(ifrm,text="Send Otp",bg="green",bd=10,font=("arial",12,"bold"),fg="white",
                           activebackground="#27AE60", activeforeground="white",cursor="hand2",command=send_otp)
        btn_sendotp.place(relx=0.41,rely=.5)


        btn_view=Button(ifrm,text="Exit",bg="green",bd=5,font=("arial",10,"bold"),fg="white",command=exit1,
                        activebackground="#27AE60", activeforeground="white",cursor="hand2")
        btn_view.place(relx=0.96,rely=0)

        
    def view():
        # View Account screen
        def exit1():
            ifrm.destroy()   # Close inner frame
            admin_frame()    # Return to admin home
        
        # Get account number to search
        ifrm=Frame(frm,highlightbackground="black",highlightthickness=2)
        ifrm.place(relx=.1,rely=.19,relwidth=.8,relheight=.77)

        def view_customer():
            uacn=e_acn.get()                               # Read ACN from entry field

            if len(uacn)==0:
                messagebox.showerror("view Account","ACN can't be empty")
                return
            
            conobj=sqlite3.connect(database="bank.sqlite") # Connect to the database
            curobj=conobj.cursor()                         # Create a DB cursor
            query="select * from account where acno=?"     # SQL to fetch the account row
            curobj.execute(query,(uacn,))                  # Execute query with provided ACN
            row=curobj.fetchone()                          # Fetch the first matching row (or None)
            if row == None:
                # Popup: No record found
                popup = Toplevel()                         # Create a new popup window
                popup.title("Result Not Found")            # Set popup title
                popup.geometry("350x200+750+400")          # Set popup size & position
                popup.config(bg="white")                   # Set background color
                popup.resizable(False, False)              # Disable resizing

                # Title
                Label(popup, text="No Record Found",       # Title message
                    font=("Arial", 15, "bold"),
                    fg="red", bg="white").pack(pady=20)    # Explanation

                # Message
                Label(popup, text="The Account Number you entered\ndoes not exist!",
                    font=("Arial", 12),
                    fg="black", bg="white").pack(pady=10)

                # OK Button                          
                Button(popup, text="OK", command=popup.destroy,  # OK button to close popup
                    font=("Arial", 11, "bold"),
                    bg="#F8BBD0", fg="black", padx=20, pady=5,
                    activebackground="red", activeforeground="white").pack(pady=10)

            else:
                # Popup: show account details in a formatted window
                # Custom Popup Window
                popup = Toplevel()                   # Create details popup
                popup.title("Account Details")       # Set title
                popup.geometry("450x350+750+200")    # Set size & position
                popup.config(bg="white")             # Background color
                popup.resizable(False, False)        # Disable resizing

                # Title Label 
                Label(popup, text="Account Details",    # Header
                    font=("Arial", 16, "bold"),
                    fg="purple", bg="white").pack(pady=10)

                # Details Frame
                details_frame = Frame(popup, bg="white")  # Frame to hold detail rows
                details_frame.pack(pady=10)

        

                data = [
                ("Name", row[1]),                         # Customer name
                ("Balance", row[7]),                      # Account balance
                ("Mobile", row[6]),                       # Mobile number
                ("Email", row[5]),                        # Email address
                ("Open Date", row[10]),                   # Account open date
                ("Adhar No", row[3])                      # Adhar number
            ]
                
                # Create rows showing label : value
                # Creating table-like rows
                for i, (label, value) in enumerate(data):
                    Label(details_frame, text=f"{label} :", font=("Arial", 12, "bold"), 
                        bg="white", fg="black").grid(row=i, column=0, sticky="w", pady=5, padx=20) # Field label
                    Label(details_frame, text=value, font=("Arial", 12), 
                        bg="white", fg="black").grid(row=i, column=1, sticky="w", pady=5)          # Field value
                
                # OK button to close details popup
                # OK Button
                Button(popup, text="OK", command=popup.destroy,
                    font=("Arial", 11, "bold"),
                    bg="#D1C4E9", fg="black", padx=20, pady=5,
                    activebackground="purple", activeforeground="white").pack(pady=15)

            conobj.close()               # Close DB connection


        # Title label for the View Account screen, bold, underlined, purple text on white background
        lbl_title=Label(ifrm,text="This is View Account Screen",
                font=("arial",22,"bold","underline"),bg="white",fg="purple")
        lbl_title.pack()   

        # Label for ACN (Account Number), styled with a groove border, placed at 20% from left and top
        lbl_acn=Label(ifrm,text=' 🔑ACN  ',font=("arial",17,"bold"),bg='#0D9488',fg="Light Cyan",bd=2,relief="groove",
                      padx=10, pady=5)
        lbl_acn.place(relx=.2,rely=.2)

        # Entry box for the user to type the ACN, focused by default
        e_acn=Entry(ifrm,font=("arial",15,'bold'),bd=5,relief="ridge")
        e_acn.place(relx=.35,rely=.2)
        e_acn.focus()

        # Button to view account details. Green with white text. Calls view_customer() on click.
        btn_view=Button(ifrm,text="View Account",bg="green",bd=8,font=("arial",10,"bold"),fg="white",
                        activebackground="#27AE60", activeforeground="white",cursor="hand2",command=view_customer)
        btn_view.place(relx=0.65,rely=.2)

        # Exit button for this screen. Green with white text, calls exit1() to return to admin home.
        btn_view=Button(ifrm,text="Exit",bg="green",bd=5,font=("arial",10,"bold"),fg="white",command=exit1,
                        activebackground="#27AE60", activeforeground="white",cursor="hand2")
        btn_view.place(relx=0.96,rely=0)


    # Top label on admin frame welcoming the admin. Pink background, bold text
    lbl_WA=Label(frm,text='Welcome Admin',font=("arial",17,"bold"),bd=2,relief="groove",padx=10, pady=5,bg="pink")
    lbl_WA.place(relx=0,rely=0)

    # Logout button at top-right of admin frame. Powder blue color, calls logout() on click
    btn_logout=Button(frm,text="Logout",bg="powder blue",bd=10,font=("arial",12,"bold"),command=logout,
                      activebackground="#AED6F1", activeforeground="black",cursor="hand2")
    btn_logout.place(relx=0.935,rely=0)

    # Button to open a new account. Green with white text, calls open() function
    btn_open=Button(frm,text="Open Account",bg="green",fg="white",bd=5,font=("arial",12,"bold"),command=open,
                    activebackground="#27AE60", activeforeground="white",cursor="hand2")
    btn_open.place(relx=0.25,rely=0.1)

    # Button to close an existing account. Red with white text, calls close() function
    btn_close=Button(frm,text="Close Account",bg="red",fg="white",bd=5,font=("arial",12,"bold"),command=close,
                     activebackground="#C0392B", activeforeground="white",cursor="hand2")
    btn_close.place(relx=0.45,rely=0.1)

    # Button to view account details from admin frame. Blue with white text, calls view() function
    btn_view=Button(frm,text="View Account",bg="blue",fg="white",bd=5,font=("arial",12,"bold"),command=view,
                    activebackground="#1E88E5", activeforeground="white",cursor="hand2")
    btn_view.place(relx=0.65,rely=0.1)

# This function creates the main (login) screen of the app or to give main frame and give header and footer
def main_frame():
    # Function to display the main login frame of the banking system.
    def refresh_captcha(): # Allows updating the outer variable 'gen_captcha' inside this function
        # Refreshes the CAPTCHA whenever user clicks the refresh button.
        nonlocal gen_captcha
        gen_captcha=generator.generate_captcha()  # Generate a new CAPTCHA value by the help of generator function or module   
        lbl_captcha.config(text=gen_captcha)      # Update the CAPTCHA label with the new value 

    def call_fp_frame():
        frm.destroy()    # Close the current frame 
        fp_frame()       # Open the fingerprint frame

    def reset():
        e_acn.delete(0,"end")
        e_pass.delete(0,"end")
        e_captcha.delete(0,"end")
        e_acn.focus()

    

    def login():
        utype=cb_user.get()    # Get selected user type from dropdown  # Read selected user type (Admin/Customer) from dropdown
        uacn=e_acn.get()       # Read account number entered by the user
        upass=e_pass.get()     #  Read password entered by the user
        ucaptcha=e_captcha.get()
        
        if len(uacn)==0:
            messagebox.showerror("Login","ACN can't be empty")
            return
        
        if len(upass)==0:
            messagebox.showerror("Login","Pass can't be empty")
            return

        
        if ucaptcha!=gen_captcha.replace(" ",""):
            messagebox.showerror("Login","Invalid Captcha")
            return
        

        if utype=="Admin" and uacn=="-1" and upass=="Admin":
            frm.destroy()   # Close current frame
            admin_frame()   # Open admin panel


        elif utype=="Customer":  # Future action for customer (not implemented)  # If user selected Customer for login
            # Connect to the database
            conobj=sqlite3.connect(database="bank.sqlite")
            curobj=conobj.cursor()
            # Check if entered ACN and Password match any record
            query="select * from account where acno=? and password=?"
            curobj.execute(query,(uacn,upass))
            tup=curobj.fetchone()              # Fetch one matching row
            conobj.close()                     # Close DB connection


            if tup==None:
                # If no record found, show error message
                messagebox.showerror("Login","Invalid ACN/Pass")
            else:
                # Successful login — open Customer dashboard
                frm.destroy()   # Close current frame
                customer_frame(tup)  # Open customer panel
        else:
            # If user type is not selected properly
            messagebox.showerror("Login","Invalid user type")  # Error for wrong selection


    # Creates a box inside the main window with a black border
    frm=Frame(root,highlightbackground="black",highlightthickness=2)

    #to color the frame 
    frm.configure(bg="#3B82F6")

    # Puts the box a little below the top and makes it cover most of the window
    frm.place(relx=0,rely=.23,relwidth=1,relheight=.67)

    # Create a label for ACN with a key emoji, custom font, and colors
    lbl_acn=Label(frm,text="🔑 Account Num:",font=("arial",17,"bold"),bg='#0D9488',fg="Light Cyan",
                  padx=10, pady=5, relief="groove", bd=2)
    lbl_acn.place(relx=.27,rely=.1)

    # Create an entry box (input field) for acn with bold Arial font and border thickness
    e_acn=Entry(frm,font=("arial",15,'bold'),bd=5,relief="ridge")
    e_acn.place(relx=.45,rely=.1)

    # Create a label for password with a key emoji, custom font, and colors
    lbl_pass=Label(frm,text="🔒 Password:",font=("arial",17,"bold"),bg='#0D9488',fg="Light Cyan",bd=2,relief="groove",
                   padx=10, pady=5)
    lbl_pass.place(relx=.30,rely=.22)

    # Create an entry box (input field) for Password with bold Arial font and border thickness
    e_pass=Entry(frm,font=("arial",15,'bold'),bd=5,show="*",relief="ridge")
    e_pass.place(relx=.45,rely=.22)

    # Create a label for user with a key emoji, custom font, and colors
    lbl_type=Label(frm,text='👤 User Type ',font=("comic sans MS",17,"bold"),bg='#0D9488',fg="Light Cyan",bd=2,relief="groove",
                   padx=10, pady=5)
    lbl_type.place(relx=.29,rely=.35)

    # Create an combobox (input field) for user type with bold Arial font and border thickness
    cb_user=Combobox(frm,values=["Customer","Admin"],font=("arial",15,"bold"))

    #give the default option in combobox
    cb_user.current(0)
    cb_user.place(relx=.45,rely=.35)

    # Generate a CAPTCHA and create a label to display it by the help of generator module
    gen_captcha=generator.generate_captcha()
    lbl_captcha=Label(frm,text=gen_captcha,width=15,font=("Segoe Script",15,"bold"),bg='purple',fg="Light Cyan",bd=2,relief="solid")
    lbl_captcha.place(relx=.45,rely=.45)

    # Create a label for captcha with a key emoji, custom font, and colors
    lbl_captcha_text=Label(frm,text='hCAPTCHA',font=("arial",19,"bold"),bg='#0D9488',fg="Light Cyan",bd=2,relief="groove",
                   padx=10, pady=5)
    lbl_captcha_text.place(relx=.30,rely=.55)

    # Create an entry box (input field) for Password with bold Arial font and border thickness
    e_captcha=Entry(frm,font=("arial",15,'bold'),bd=5,relief="sunken")
    e_captcha.place(relx=.45,rely=.55)

    # Create a Refresh button to generate a new CAPTCHA
    btn_refresh=Button(frm,text="🔄",bg="powder blue",font=("Segoe UI Emoji",15,"bold"),command=refresh_captcha,bd=2,relief="solid",
                       activebackground="#AED6F1", activeforeground="black",cursor="hand2")
    btn_refresh.place(relx=0.62,rely=.43)

    #create login button 
    btn_login=Button(frm,text="Login",bg="powder blue",bd=10,font=("arial",12,"bold"),command=login,
                     activebackground="#AED6F1", activeforeground="black",cursor="hand2")
    btn_login.place(relx=0.42,rely=.7)

    #create reset button
    btn_reset=Button(frm,text="Reset",bg="powder blue",bd=10,font=("arial",12,"bold"),command=reset,
                     activebackground="#AED6F1", activeforeground="black",cursor="hand2")
    btn_reset.place(relx=0.5,rely=.7)

    # create forget password button
    btn_fp=Button(frm,text="Forgot Password",bg="powder blue",bd=13,command=call_fp_frame,
                  font=("arial",12,"bold"),width=20,
                  activebackground="#AED6F1", activeforeground="black",cursor="hand2")
    btn_fp.place(relx=0.4,rely=.85)




#give project title by Label() , give message by the help of 
#text var 
lbl_title=Label(root,text="🏦  ABC Bank of India",
                font=("arial",46,"bold","underline"),bg="powder blue",fg="#0F172A")
lbl_title.pack()


#making permanent date and time by Label()
lbl_dt=Label(root,text="",font=("arial",20,"bold"),bg="powder blue",fg="green")
lbl_dt.pack()

#calling of update_logo function 
update_time()

#to upload image in project
img=Image.open("logo.jpg").resize((160,110))
#convert the image into jgp to PIL i.e pillow approved image
img_pil=ImageTk.PhotoImage(img,master=root)
lbl_logo=Label(root,image=img_pil,relief="solid")
lbl_logo.place(relx=0,rely=0)
update_logo()

# Makes a text label that shows developer info at the bottom center of the window
lbl_footer=Label(root,text='Developed by :Team DEV\n📞9058068999',
                 font=("arial",20,"bold"),bg='powder blue')
lbl_footer.pack(side="bottom")

# Makes a text label that shows email address of developer  at the bottom left of the window
lbl_footer_l=Label(root,text='Email Address :Team DEV\n📧varshneyd110@gmail.com',
                 font=("arial",15,"bold"),bg='powder blue')
lbl_footer_l.place(relx=0,rely=1.0,anchor="sw")

# Makes a text label that shows website information of developer  at the bottom right of the window
lbl_footer_r=Label(root,text='our website link:Team DEV\nwebsite:🌐www.devtindia.com',
                 font=("arial",15,"bold"),bg='powder blue')
lbl_footer_r.place(relx=1.0,rely=1.0,anchor="se")

#calling of main_frame function
main_frame()
#lbl_logo.place(relx=.8,rely=0)

#this is give and display right side logo
img1=Image.open("banklogo.jpg").resize((300,150))
img_pil1=ImageTk.PhotoImage(img1,master=root)
lbl_logo1=Label(root,image=img_pil1,relief="solid")
lbl_logo1.place(relx=0.78,rely=0)

#calling of right side logo function 
update_logo1()

#to show screen in window 
root.mainloop()
