
from queue import Queue
from tkinter import Button, Entry, Label, Tk
from tkinter.ttk import Progressbar
from typing import Optional

from stress_test import StressTest

class LoadTester(Tk):
    def __init__(self, loop, *args, **kwargs):
        super().__init__(*args, **kwargs)

        # 线程安全队列
        self._queue = Queue()
        self._refresh_ms = 25

        self._loop = loop
        self._load_test: Optional[StressTest] = None

        self._init_ui()

    def _init_ui(self):
        self.title("URL Requester")
        self.geometry("500x160")

        self._url_label = Label(self, text="URL:")
        self._url_label.grid(row=0, column=0)

        self._url_field = Entry(self, width=30)
        self._url_field.grid(row=0, column=1)
        self._url_field.insert(0, "http://example.com")

        self._request_label = Label(self, text="Number of requests:")
        self._request_label.grid(row=1, column=0)

        self._request_field = Entry(self, width=10)
        self._request_field.grid(row=1, column=1,)
        self._request_field.insert(0, "1000")

        self._submit = Button(self, text="Submit", command=self._start)
        self._submit.grid(row=1, column=2)

        self._pb_label = Label(self, text="Progress:")
        self._pb_label.grid(row=3, column=0)

        self._pb = Progressbar(self, orient='horizontal', length=200, mode='determinate')
        self._pb.grid(row=3, column=1, columnspan=2)

    def _update_bar(self, percent_complete: int):
        if percent_complete >= 100:
            self._submit['text'] = 'Submit'
            self._load_test = None
        else:
            self._pb['value'] = percent_complete
            self.after(self._refresh_ms, self._poll_queue)

    def _queue_update(self, percent_complete: int, total_requests: int):
        print(f"Completed {percent_complete} of {total_requests} requests")
        self._queue.put(percent_complete / total_requests * 100)

    def _poll_queue(self):
        if self._queue.empty():
            if self._load_test:
                self.after(self._refresh_ms, self._poll_queue)
        else:
            percent_complete = self._queue.get()
            self._update_bar(percent_complete)

    def _start(self):
        if self._load_test:
            self._load_test.cancel()
            self._load_test = None
            self._submit['text'] = 'Submit'
        else:
            test = StressTest(self._loop, self._url_field.get(), int(self._request_field.get()), self._queue_update)
            self.after(self._refresh_ms, self._poll_queue)
            test.start()
            self._load_test = test
            self._submit['text'] = 'Cancel'


