from re import A
import time
import os
import datetime
from watchdog.observers import Observer
from watchdog.events import FileSystemEventHandler

SRC="."
DST="history"

def add(path,action_type):
    relpath = os.path.relpath(path,SRC)
    now = datetime.datetime.now().replace(microsecond=0)
    file = os.path.join(DST,f"{now.date()}.csv")
    if not os.path.exists(file):
        with open(file,"x") as f:
            f.write("Time,Item,Type\n")
    with open(file,"a") as f:
        f.write(f"{now.time()},{relpath},{action_type}\n")
        
if not os.path.exists(DST):
    os.mkdir(DST)
class MyHandler(FileSystemEventHandler):
        
    def on_modified(self, event):
        
        if event.is_directory:
            print("is_directory")
        print(f'File {event.src_path} has been modified')

    def on_created(self, event):
        if event.is_directory:
            print("is_directory")
        print(f'File {event.src_path} has been created')

    def on_deleted(self, event):
        if event.is_directory:
            print("is_directory")
        print(f'File {event.src_path} has been deleted')
        
    def on_moved(self, event):
        print(f'File {event.src_path} was moved to {event.dest_path}')
        
add("t.py","a")
event_handler = MyHandler()
observer = Observer()

# Schedule the observer to monitor the directory
observer.schedule(event_handler, SRC, recursive=True)

observer.start()

try:
    while True:
        time.sleep(1)  # Keeps the program running
except KeyboardInterrupt:
    observer.stop()

observer.join()