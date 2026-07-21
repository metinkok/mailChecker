import pyscreenshot as ImageGrab
import random
import datetime

from pygame import mixer
from PIL import Image, ImageChops
from time import sleep

from ollama import chat
import pytesseract

def search(im):
    imageSizeW, imageSizeH = im.size


    for i in range(1, imageSizeW):
        for j in range(1, imageSizeH):
            pixVal = im.getpixel((i, j))
            if pixVal == (184, 138, 0):#Unread mail flag colour in our mail system
                return True

    return False

def summarize(mail, mixer):
    print("There is a new opened mail, summarizing...")
    response = chat(
    model='granite4.1:3b',
    messages=[{'role': 'user', 'content': 'Could you summarize \''+mail+'\' mail? Your response should be in three parts, the summary part should be Summary: \'Summary of the mail\' ,'
    '\n the want part should be Want:\'What is wanted in the mail you should write it her\' and the response part should be Response: \'How can I return this e-mail you should write it here\'.'
    ' Whatever the language used in the mail your summary and want part should be in English and response part should be in whatever language the mail is written.'}],
    think=False,
    )
    summary = response.message.content
    print('\n'+summary)

    mixer.music.load()#Mail summarized sound efect
    mixer.music.play()

    wait = input('\nWould you like to continue?')#Wait until user is ready

mixer.init()
sounds = []#List of sound efects

pytesseract.pytesseract.tesseract_cmd = r"C:\\Program Files\\Tesseract-OCR\\tesseract.exe"

while True:
    new_image = ImageGrab.grab(bbox=(400, 200, 800, 1000))#Screenshot the mail list
    last_image = Image.open("last.png")
   
    diff = ImageChops.difference(new_image, last_image)
    time = datetime.datetime.now()
    now = time.strftime("%d-%m-%Y %H:%M:%S")

    if diff.getbbox():
        if search(new_image):
            sound = random.choice(sounds)
            mixer.music.load(sound)
            mixer.music.play()
            print(str(now)+": You've got mail")
        else:
            print(str(now)+": No new mails")
    else:
        print(str(now)+": No new mails")
   
    new_image.save('last.png')
    
    old_image = Image.open('mail.png')
    old_text = pytesseract.image_to_string(old_image)

    mail = ImageGrab.grab(bbox=(950, 250, 1900, 1000))#Screenshot the opened mail
    mail.save('mail.png')

    new_text =  pytesseract.image_to_string(mail)
    if((old_text != new_text) and (new_text != '')):
        new_text = new_text.replace("\x0c", "").strip()
        summarize(new_text, mixer)
    else:
        sleep(10) #If not waiting user input wait 10 seconds to check again
