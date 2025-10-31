import gmail

email='varshneyd110@gmail.com'
pwd=""   #create app password in gmail account and write here

def send_acn_cred(uemail,usub,utext):
    con=gmail.GMail(email,pwd)
    msg=gmail.Message(to=uemail,subject=usub,text=utext)
    con.send(msg)

def send_close_otp(uemail,usub,utext):
    con=gmail.GMail(email,pwd)
    msg=gmail.Message(to=uemail,subject=usub,text=utext)
    con.send(msg)
