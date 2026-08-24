import ctypes
import time

print("Windows will lock in 5 seconds...")
time.sleep(5)

ctypes.windll.user32.LockWorkStation()