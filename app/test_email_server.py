import smtpd
import asyncore

class CustomSMTPServer(smtpd.SMTPServer):
    def process_message(self, peer, mailfrom, rcpttos, data):
        print(f'Received message from: {peer}')
        print(f'Message addressed from: {mailfrom}')
        print(f'Message addressed to: {rcpttos}')
        print(f'Message length: {len(data)}')
        return

server = CustomSMTPServer(('localhost', 1025), None)

asyncore.loop()
