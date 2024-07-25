import smtplib
from email.mime.text import MIMEText

def send_invitation_email(recipient_email, invitation_link):
    msg = MIMEText(f"Please click the following link to complete your registration: {invitation_link}")
    msg['Subject'] = 'Complete your registration'
    msg['From'] = 'rsasasaasaas@localrobertodev.aaa'
    msg['To'] = recipient_email

    with smtplib.SMTP('localhost', 1025) as server:
        server.sendmail('rsasasaasaas@localrobertodev.aaa', [recipient_email], msg.as_string())
