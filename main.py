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
        #print(event.src_path)
        ttnow=time.time()
        new_e_to_ignore=[]
        ignore=False
        for tt,path_to_ignore in self.e_to_ignore:
            if ttnow-tt>1:
                continue
            new_e_to_ignore.append((tt,path_to_ignore))
            if path==path_to_ignore:
                ignore=True
        self.e_to_ignore = new_e_to_ignore
        if ignore:
            print(path,"e ignored")
            return
        new_e_to_ignore.append((ttnow,path))
        
        
        self.add(path,"e",ttnow) # e like edited
    def on_created(self, event):
        path=self._verif(event.src_path)
        if not path:
            return
        self.add(path,"c",time.time())

    def on_deleted(self, event):
        path=self._verif(event.src_path)
        if not path:
            return
        self.add(path,"d",time.time())
        
    def on_moved(self, event):
        path=self._verif(event.src_path)
        dstpath=self._verif(event.dest_path)
        if not (path and dstpath):
            return
        
        ttnow=time.time()
        
        if event.is_directory:
            self.m_to_ignore.append((ttnow,path))
        else:
            new_m_to_ignore=[]
            ignore=False
            for tt,dir_to_ignore in self.m_to_ignore:
                if ttnow-tt>1:
                    continue
                new_m_to_ignore.append((tt,dir_to_ignore))
                if path.startswith(dir_to_ignore):
                    ignore=True
            self.m_to_ignore=new_m_to_ignore
            if ignore:
                print(path,"m ignored")
                return
        
        #dst_path = event.dest_path
        self.add(f"{path},{dstpath}","m",ttnow)
        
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
