import tkinter as tk
from tkinter import messagebox
import random
import time
import threading
from datetime import datetime

BG       = "#1a1a2e"
BG_PANEL = "#16213e"
BG_CARD  = "#0f3460"
ORANGE   = "#e94560"
YELLOW   = "#f5a623"
GREEN    = "#4caf50"
RED      = "#e53935"
CYAN     = "#00bcd4"
WHITE    = "#e0e0e0"
GRAY     = "#546e7a"
FONT     = "Consolas"


class Order:
    counter = 1

    def __init__(self, pizza, size, customer, table):
        self.id       = "ORD-" + str(Order.counter).zfill(3)
        self.pizza    = pizza
        self.size     = size
        self.customer = customer
        self.table    = table
        self.time     = datetime.now().strftime("%H:%M:%S")
        Order.counter += 1

    def __str__(self):
        return self.id + "  " + self.pizza + " " + self.size + "  |  " + self.customer + " - " + self.table


class Queue:
    def __init__(self):
        self.data = []

    def enqueue(self, order):
        self.data.append(order)

    def dequeue(self):
        if len(self.data) == 0:
            return None
        return self.data.pop(0)

    def is_empty(self):
        return len(self.data) == 0

    def size(self):
        return len(self.data)


class Stack:
    def __init__(self):
        self.data = []

    def push(self, step):
        self.data.append(step)

    def pop(self):
        if len(self.data) == 0:
            return None
        return self.data.pop()

    def is_empty(self):
        return len(self.data) == 0

    def clear(self):
        self.data = []


class FailureLog:
    def __init__(self):
        self.capacity = 10
        self.data     = [None] * 10
        self.pointer  = 0
        self.total    = 0

    def save(self, order, reason):
        self.data[self.pointer] = {
            "order" : order,
            "reason": reason,
            "time"  : datetime.now().strftime("%H:%M:%S")
        }
        self.pointer = (self.pointer + 1) % self.capacity
        self.total   = self.total + 1

    def count(self):
        return min(self.total, self.capacity)


class Kitchen:
    STEPS = [
        "GATHER INGREDIENTS",
        "BUILD PIZZA",
        "BAKE",
        "PACK AND DELIVER"
    ]

    def __init__(self, failure_log):
        self.stack       = Stack()
        self.failure_log = failure_log


class App(tk.Tk):
    def __init__(self):
        super().__init__()

        self.queue       = Queue()
        self.failure_log = FailureLog()
        self.kitchen     = Kitchen(self.failure_log)
        self.processing  = False

        self.title("PizzaStack -- Order Management System")
        self.geometry("1100x700")
        self.minsize(900, 600)
        self.configure(bg=BG)
        self.resizable(True, True)

        self._build_ui()
        self._load_sample_orders()
        self._refresh_all()

    def _build_ui(self):
        header = tk.Frame(self, bg=BG_CARD, pady=10)
        header.pack(fill="x")

        tk.Label(header, text="PIZZASTACK",
                 font=(FONT, 22, "bold"), fg=ORANGE, bg=BG_CARD).pack(side="left", padx=20)
        tk.Label(header, text="Order Management System",
                 font=(FONT, 11), fg=GRAY, bg=BG_CARD).pack(side="left", padx=5)

        self.lbl_stats = tk.Label(header, text="", font=(FONT, 10), fg=CYAN, bg=BG_CARD)
        self.lbl_stats.pack(side="right", padx=20)

        body = tk.Frame(self, bg=BG)
        body.pack(fill="both", expand=True, padx=10, pady=8)

        col_left = tk.Frame(body, bg=BG)
        col_left.pack(side="left", fill="both", expand=True, padx=(0, 5))

        col_right = tk.Frame(body, bg=BG)
        col_right.pack(side="right", fill="both", expand=True, padx=(5, 0))

        self._panel_new_order(col_left)
        self._panel_queue(col_left)
        self._panel_stack(col_right)
        self._panel_failures(col_right)
        self._panel_log(col_right)

    def _panel_new_order(self, parent):
        frame = self._make_panel(parent, "NEW ORDER")

        row1 = tk.Frame(frame, bg=BG_PANEL)
        row1.pack(fill="x", pady=4)

        tk.Label(row1, text="Pizza:", font=(FONT, 10), fg=WHITE, bg=BG_PANEL).pack(side="left")
        self.var_pizza = tk.StringVar(value="Margherita")
        pizza_options  = ["Margherita", "Pepperoni", "Hawaiian", "BBQ Chicken", "Vegetarian"]
        menu_pizza = tk.OptionMenu(row1, self.var_pizza, *pizza_options)
        self._style_menu(menu_pizza)
        menu_pizza.pack(side="left", padx=8)

        tk.Label(row1, text="Size:", font=(FONT, 10), fg=WHITE, bg=BG_PANEL).pack(side="left")
        self.var_size = tk.StringVar(value="Medium")
        menu_size = tk.OptionMenu(row1, self.var_size, "Personal", "Medium", "Large")
        self._style_menu(menu_size)
        menu_size.pack(side="left", padx=8)

        row2 = tk.Frame(frame, bg=BG_PANEL)
        row2.pack(fill="x", pady=4)

        tk.Label(row2, text="Customer:", font=(FONT, 10), fg=WHITE, bg=BG_PANEL).pack(side="left")
        self.entry_customer = tk.Entry(row2, font=(FONT, 10), bg=BG_CARD, fg=WHITE,
                                       insertbackground=WHITE, relief="flat", width=15)
        self.entry_customer.pack(side="left", padx=8, ipady=4)
        self.entry_customer.insert(0, "Customer")

        tk.Label(row2, text="Table:", font=(FONT, 10), fg=WHITE, bg=BG_PANEL).pack(side="left")
        self.entry_table = tk.Entry(row2, font=(FONT, 10), bg=BG_CARD, fg=WHITE,
                                    insertbackground=WHITE, relief="flat", width=12)
        self.entry_table.pack(side="left", padx=8, ipady=4)
        self.entry_table.insert(0, "Table 1")

        row3 = tk.Frame(frame, bg=BG_PANEL)
        row3.pack(fill="x", pady=6)

        self._button(row3, "  ADD TO QUEUE  ",   self._enqueue,      GREEN).pack(side="left", padx=4)
        self._button(row3, "  PREPARE NEXT  ",   self._prepare,      ORANGE).pack(side="left", padx=4)
        self._button(row3, "  LOAD SAMPLES  ",   self._load_samples, GRAY).pack(side="left", padx=4)

    def _panel_queue(self, parent):
        frame = self._make_panel(parent, "ORDER QUEUE  (FIFO)")
        frame.pack_configure(expand=True, fill="both")

        self.list_queue = tk.Listbox(frame,
                                     font=(FONT, 10), bg=BG_CARD, fg=WHITE,
                                     selectbackground=BG_CARD, activestyle="none",
                                     relief="flat", borderwidth=0, highlightthickness=0)
        scroll = tk.Scrollbar(frame, orient="vertical", command=self.list_queue.yview)
        self.list_queue.configure(yscrollcommand=scroll.set)
        scroll.pack(side="right", fill="y")
        self.list_queue.pack(fill="both", expand=True)

    def _panel_stack(self, parent):
        frame = self._make_panel(parent, "PREPARATION STACK  (LIFO)")

        self.list_stack = tk.Listbox(frame,
                                     font=(FONT, 10), bg=BG_CARD, fg=YELLOW,
                                     selectbackground=BG_CARD, activestyle="none",
                                     relief="flat", borderwidth=0, highlightthickness=0,
                                     height=5)
        self.list_stack.pack(fill="both", expand=True)

    def _panel_failures(self, parent):
        frame = self._make_panel(parent, "FAILURE LOG  (Fixed Array - 10 slots)")

        self.list_failures = tk.Listbox(frame,
                                        font=(FONT, 9), bg=BG_CARD, fg=RED,
                                        selectbackground=BG_CARD, activestyle="none",
                                        relief="flat", borderwidth=0, highlightthickness=0,
                                        height=5)
        self.list_failures.pack(fill="both", expand=True)

    def _panel_log(self, parent):
        frame = self._make_panel(parent, "SYSTEM LOG")
        frame.pack_configure(expand=True, fill="both")

        self.txt_log = tk.Text(frame,
                               font=(FONT, 9), bg="#0a0a1a", fg=WHITE,
                               relief="flat", borderwidth=0,
                               state="disabled", wrap="word")

        scroll = tk.Scrollbar(frame, orient="vertical", command=self.txt_log.yview)
        self.txt_log.configure(yscrollcommand=scroll.set)
        scroll.pack(side="right", fill="y")
        self.txt_log.pack(fill="both", expand=True)

        self.txt_log.tag_config("ok",    foreground=GREEN)
        self.txt_log.tag_config("error", foreground=RED)
        self.txt_log.tag_config("warn",  foreground=YELLOW)
        self.txt_log.tag_config("info",  foreground=CYAN)
        self.txt_log.tag_config("step",  foreground=WHITE)
        self.txt_log.tag_config("time",  foreground=GRAY)

    def _make_panel(self, parent, title):
        container = tk.Frame(parent, bg=BG)
        container.pack(fill="x", pady=4)

        tk.Label(container, text=" " + title + " ",
                 font=(FONT, 9, "bold"), fg=BG, bg=CYAN,
                 anchor="w").pack(fill="x")

        frame = tk.Frame(container, bg=BG_PANEL, padx=10, pady=8)
        frame.pack(fill="both", expand=True)
        return frame

    def _button(self, parent, text, command, color):
        return tk.Button(parent, text=text,
                         font=(FONT, 10, "bold"),
                         bg=color, fg=BG, relief="flat",
                         activebackground=WHITE, activeforeground=BG,
                         cursor="hand2", command=command,
                         padx=6, pady=5)

    def _style_menu(self, menu):
        menu.configure(font=(FONT, 10), bg=BG_CARD, fg=WHITE,
                       activebackground=BG_CARD, activeforeground=CYAN,
                       relief="flat", bd=0, highlightthickness=0)
        menu["menu"].configure(bg=BG_CARD, fg=WHITE, font=(FONT, 10),
                               activebackground=BG_CARD, activeforeground=CYAN)

    def _enqueue(self):
        pizza    = self.var_pizza.get()
        size     = self.var_size.get()
        customer = self.entry_customer.get().strip() or "Customer"
        table    = self.entry_table.get().strip() or "Counter"

        order = Order(pizza, size, customer, table)
        self.queue.enqueue(order)
        self._log("Queued: " + str(order), "info")
        self._refresh_all()

    def _prepare(self):
        if self.processing:
            return
        if self.queue.is_empty():
            messagebox.showwarning("Queue Empty", "There are no orders in the queue.")
            return
        thread = threading.Thread(target=self._prepare_thread, daemon=True)
        thread.start()

    def _prepare_thread(self):
        self.processing = True
        order = self.queue.dequeue()
        self._log("Preparing: " + str(order), "info")
        self.kitchen.stack.clear()
        self._refresh_all()

        failed = False
        for step in Kitchen.STEPS:
            time.sleep(0.5)
            self.kitchen.stack.push(step)
            self._log("  -> " + step, "step")
            self._refresh_stack()

            if step == "BAKE" and random.random() < 0.30:
                self._log("  ERROR: pizza got burned!", "error")
                self.failure_log.save(order, "Pizza burned")

                self._log("  Starting rollback...", "warn")
                while not self.kitchen.stack.is_empty():
                    s = self.kitchen.stack.pop()
                    time.sleep(0.3)
                    self._log("  <- undone: " + s, "warn")
                    self._refresh_stack()

                self._log("  Rollback complete.", "warn")
                failed = True
                break

        if not failed:
            self._log("DONE: " + order.id + " delivered to " + order.customer, "ok")
            self.kitchen.stack.clear()

        self.processing = False
        self._refresh_all()

    def _load_samples(self):
        self.queue.enqueue(Order("Pepperoni",   "Large",    "Carlos", "Table 1"))
        self.queue.enqueue(Order("Hawaiian",    "Medium",   "Sofia",  "Delivery"))
        self.queue.enqueue(Order("BBQ Chicken", "Personal", "Andres", "Table 5"))
        self._log("3 sample orders loaded", "info")
        self._refresh_all()

    def _load_sample_orders(self):
        self.queue.enqueue(Order("Pepperoni",   "Large",    "Carlos", "Table 1"))
        self.queue.enqueue(Order("Hawaiian",    "Medium",   "Sofia",  "Delivery"))
        self.queue.enqueue(Order("BBQ Chicken", "Personal", "Andres", "Table 5"))

    def _refresh_all(self):
        self._refresh_queue()
        self._refresh_stack()
        self._refresh_failures()
        self._refresh_stats()

    def _refresh_queue(self):
        self.list_queue.delete(0, "end")
        if self.queue.is_empty():
            self.list_queue.insert("end", "  (queue is empty)")
        else:
            for i in range(len(self.queue.data)):
                o = self.queue.data[i]
                if i == 0:
                    text = "  [NEXT]    " + str(o)
                else:
                    text = "  [#" + str(i + 1) + "]      " + str(o)
                self.list_queue.insert("end", text)
            self.list_queue.itemconfig(0, fg=GREEN, selectforeground=GREEN)

    def _refresh_stack(self):
        self.list_stack.delete(0, "end")
        data = self.kitchen.stack.data
        if len(data) == 0:
            self.list_stack.insert("end", "  (no order being prepared)")
        else:
            for i in range(len(data) - 1, -1, -1):
                if i == len(data) - 1:
                    text = "  [" + str(i) + "]  " + data[i] + "   <- TOP"
                else:
                    text = "  [" + str(i) + "]  " + data[i]
                self.list_stack.insert("end", text)
            self.list_stack.itemconfig(0, fg=YELLOW, selectforeground=YELLOW)

    def _refresh_failures(self):
        self.list_failures.delete(0, "end")
        for i in range(10):
            slot = self.failure_log.data[i]
            ptr  = " <-ptr" if i == self.failure_log.pointer else ""
            if slot is None:
                text = "  [" + str(i) + "]  empty" + ptr
                self.list_failures.insert("end", text)
                self.list_failures.itemconfig("end", fg=GRAY)
            else:
                o    = slot["order"]
                text = ("  [" + str(i) + "]  " + o.id +
                        "  " + (o.pizza + "            ")[:12] +
                        "  " + slot["time"] + ptr)
                self.list_failures.insert("end", text)
                self.list_failures.itemconfig("end", fg=RED)

    def _refresh_stats(self):
        text = ("Queue: " + str(self.queue.size()) +
                "   Failures: " + str(self.failure_log.count()) + "/10   " +
                datetime.now().strftime("%H:%M:%S"))
        self.lbl_stats.config(text=text)

    def _log(self, message, kind="step"):
        def write():
            t = datetime.now().strftime("%H:%M:%S")
            self.txt_log.configure(state="normal")
            self.txt_log.insert("end", t + "  ", "time")
            self.txt_log.insert("end", message + "\n", kind)
            self.txt_log.configure(state="disabled")
            self.txt_log.see("end")
            self._refresh_stats()
        self.after(0, write)


if __name__ == "__main__":
    app = App()
    app.mainloop()