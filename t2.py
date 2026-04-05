import time
import atexit

class MyContextManager:
    def __init__(self,confirmation):
        self.confirmation=confirmation
    def __enter__(self):
        # Code to execute when entering the context
        print("Entering the context")
        return self  # This value will be returned and available as the variable after `as` in `with`
    
    def __exit__(self, exc_type, exc_value, traceback):
        # Code to execute when exiting the context
        print("Exiting the context")
        # Handle exceptions if any, by returning True to suppress the exception
        with open("confirmation.txt","w") as f:
            f.write(self.confirmation)
        if exc_type is not None:
            print(f"Exception type: {exc_type}")
            print(f"Exception value: {exc_value}")
        return True  # This suppresses the exception (if any)
def cleanup():
    with open("confirmation.txt","w") as f:
        f.write("5")
    #print("Cleaning up before exit...")

atexit.register(cleanup)
while True:
    time.sleep(1)
    pass
# # Example usage
# with MyContextManager("23") as cm:
#     while True:
#         print("Inside the context")
#         time.sleep(1)
#     # You can raise an exception here to see how the context manager handles it
#     # raise ValueError("An error occurred")
