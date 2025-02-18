from re import A
import time
import os
import datetime
from watchdog.observers import Observer
from watchdog.events import FileSystemEventHandler


class MyHandler(FileSystemEventHandler):

    def __init__(self,src,dst):
        self.src=src
        self.dst=dst
        self.reldst=os.path.relpath(self.dst,self.src)
        if not os.path.exists(self.dst):
            os.mkdir(self.dst)
        self.e_to_ignore=[]
        
    def _verif(self,path):
        path = os.path.relpath(path,self.src)
        if path.startswith(self.reldst):
            return
        return path
    def on_modified(self, event):
        if event.is_directory:
            return
        src_path=self._verif(event.src_path)
        if not src_path:
            return
        
        ttnow=time.time()
        new_e_to_ignore=[]
        ignore=False
        for tt,path in self.e_to_ignore:
            if ttnow-tt>1:
                continue
            new_e_to_ignore.append((tt,path))
            if path==src_path:
                ignore=True
        if ignore:
            print(src_path,"ignored")
            return
        print(src_path)
        new_e_to_ignore.append((ttnow,src_path))
        self.e_to_ignore = new_e_to_ignore
        
        self.add(event.src_path,"e") # e like edited
    def on_created(self, event):
        src_path=self._verif(event.src_path)
        if not src_path:
            return
        self.add(event.src_path,"c")

    def on_deleted(self, event):
        src_path=self._verif(event.src_path)
        if not src_path:
            return
        self.add(event.src_path,"d")
        
    def on_moved(self, event):
        src_path=self._verif(event.src_path)
        if not src_path:
            return
        self.add(event.src_path,"m")
        
    def add(self,path,action_type):

        now = datetime.datetime.now().replace(microsecond=0)
        file = os.path.join(self.dst,f"{now.date()}.csv")
        if not os.path.exists(file):
            with open(file,"x") as f:
                f.write("Time,Item,Type\n")
        with open(file,"a") as f:
            f.write(f"{now.time()},{path},{action_type}\n")
            
    def start(self,input_to_stop=True):
        self.observer = Observer()

        # Schedule the observer to monitor the directory
        self.observer.schedule(self, self.src, recursive=True)

        self.observer.start()
        
        if input_to_stop:
            try:
                while True:
                    time.sleep(1)  # Keeps the program running
            except KeyboardInterrupt:
                self.observer.stop()

            self.observer.join()
            
    def stop(self):
        self.observer.stop()
        

MyHandler(".","history").start()
