
import time
from watchdog.observers import Observer
from watchdog.events import FileSystemEventHandler

"""
Notes problems:
1.  when sth (dir/file) is created/moved/deleted, it also say parent dir modified (not when modified) (what my program will ignore)
2.  
    a. when moving a dir, it also says all his items moved inside
    b. when deleting it, it doesn't say anything about his items (no problems)
3.  
    a. when moving a file/dir outside, it says deleted (no problems)
    b. when adding from outside, it says created (no problems)
4.  when editing a file, it repeats the event 3 times (maybe because i'm in Onedrive ?) (my program will try to detect duplicates modifications)

Solutionsddff
- ignore every dir modified (1)
- ignore all moved events of type aa/bb -> cc/bb if there's already aa -> cc (dont know how will i encounter it) (2)
- don't repeat overloading modified events

OMG, can also listen on "/" !


Comment: it's always a pain when is_directory=True
List of events:
FileModifiedEvent(src_path='...', dest_path='', event_type='modified', is_directory=False, is_synthetic=False)
FileCreatedEvent(src_path='...',dest_path='', event_type='created', is_directory=False, is_synthetic=False)
DirModifiedEvent(src_path='...', dest_path='', event_type='modified', is_directory=True, is_synthetic=False)
FileDeletedEvent(src_path='...', dest_path='', event_type='deleted', is_directory=False, is_synthetic=False)
FileMovedEvent(src_path='...', dest_path='...', event_type='moved', is_directory=False, is_synthetic=False)

List of listener commands:
on_modified
on_created
on_deleted
on_moved

on_any_event
(on_opened)
(on_closed)
(on_closed_no_write)

PLAN OF MY PROGRAM
with my function like handler, it would store everything in a df and then make it to a csv file, where
each file .csv is a date ! in a function.


ABOUT ALIAS
when I create symlink -> on_created
when I hardlink it says nothing (just dir modified)
when I edit symlink, it says original file edited (perfect), except when original is outside
ok so no problem
when I edit hardlink it says both are edited !

"""



#FileSystemEventHandler.on_any_event()
# Define a custom event handler
#FileSystemEventHandler.on_
class MyHandler(FileSystemEventHandler):
    # def on_opened(self,event):
    #     print(event)
        
    # def on_closed(self,event):
    #     print(event)
    
    # def on_closed_no_write(self,event):
    #     print(event)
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
# Define the directory to watch
directory_to_watch = '.'

# Initialize event handler and observer
event_handler = MyHandler()
observer = Observer()

# Schedule the observer to monitor the directory
observer.schedule(event_handler, "a", recursive=True)

# Start the observer
observer.start()
print("observer started")
try:
    while True:
        time.sleep(1)  # Keeps the program running
except KeyboardInterrupt:
    observer.stop()

observer.join()
