# event.py - Basit event modülü
import threading

class Event:
    def __init__(self):
        self._flag = False
        self._cond = threading.Condition()
        
    def set(self):
        with self._cond:
            self._flag = True
            self._cond.notify_all()
            
    def clear(self):
        with self._cond:
            self._flag = False
            
    def is_set(self):
        return self._flag
        
    def wait(self, timeout=None):
        with self._cond:
            if not self._flag:
                self._cond.wait(timeout)
            return self._flag