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
        self.m_to_ignore=[]
        
    def _verif(self,path):
        path = os.path.relpath(path,self.src)
        if path.startswith(self.reldst):
            return
        return path
    def on_modified(self, event):
        if event.is_directory:
            return
        path=self._verif(event.src_path)
        if not path:
            return
        
        ttnow=time.time()
        new_e_to_ignore=[]
        ignore=False
        for tt,path in self.e_to_ignore:
            if ttnow-tt>1:
                continue
            new_e_to_ignore.append((tt,path))
            if path==path:
                ignore=True
        if ignore:
            print(path,"e ignored")
            return
        new_e_to_ignore.append((ttnow,path))
        self.e_to_ignore = new_e_to_ignore
        
        self.add(repr(path),"e",ttnow) # e like edited
    def on_created(self, event):
        path=self._verif(event.src_path)
        if not path:
            return
        self.add(repr(path),"c",time.time())

    def on_deleted(self, event):
        path=self._verif(event.src_path)
        if not path:
            return
        self.add(repr(path),"d",time.time())
        
    def on_moved(self, event):
        path=self._verif(event.src_path)
        if not path:
            return
        
        ttnow=time.time()
        
        if event.is_directory:
            self.m_to_ignore.append((ttnow,path))
        else:
            new_m_to_ignore=[]
            ignore=False
            for tt,dir in self.m_to_ignore:
                if ttnow-tt>1:
                    continue
                new_m_to_ignore.append((tt,dir))
                if path.startswith(dir):
                    ignore=True
            if ignore:
                print(path,"m ignored")
                return
        
        #dst_path = event.dest_path
        self.add(event.src_path,"m",ttnow)
        
    def add(self,path,action_type,ttnow):
        print(action_type,path)
        now = datetime.datetime.fromtimestamp(ttnow).replace(microsecond=0)
        file = os.path.join(self.dst,f"{now.date()}.csv")
        if not os.path.exists(file):
            with open(file,"x") as f:
                f.write("Time,ActionType,Path,NewPath\n")
        with open(file,"a") as f:
            f.write(f"{now.time()},{action_type},{path}\n")
            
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
