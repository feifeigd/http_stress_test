

import asyncio
from threading import Thread

from load_tester import LoadTester

class ThreadedEventLoop(Thread):
    def __init__(self, loop: asyncio.AbstractEventLoop):
        super().__init__()
        self.loop = loop
        self.daemon = True # Ensure thread exits when main program exits

    def run(self):
        self.loop.run_forever()

def main():
    print("Hello from python!")
    loop = asyncio.new_event_loop()
    asyncio_thread = ThreadedEventLoop(loop)
    asyncio_thread.start()

    app = LoadTester(loop)
    app.mainloop()


if __name__ == "__main__":
    main()
