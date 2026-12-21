"""GUI and main flow. Run this file (F5)."""
import tkinter as tk
import webbrowser
from tkinter import ttk, messagebox
from urllib.parse import quote

import collector
import config
import processor


class App:
    def __init__(self, root):
        self.rows = {}
        root.title("Cheapest Gas Station Finder - (c) OpenStreetMap contributors")
        root.geometry("1500x780")
        ttk.Style().theme_use("clam")
        tk.Label(root, text="Cheapest Gas Station Finder", bg="#003893", fg="white",
                 font=("Arial", 18, "bold"), pady=8).pack(fill="x")

        top = ttk.Frame(root, padding=8)
        top.pack(fill="x")
        self.province = self.combo(top, "Province", list(config.PROVINCES))
        self.region = self.combo(top, "City",
                                 list(config.PROVINCES[self.province.get()]))
        self.fuel = self.combo(top, "Fuel", list(config.FUELS))
        self.order = self.combo(top, "Sort by", ["price", "name"])
        ttk.Label(top, text="District / name").pack(side="left")
        self.text = ttk.Entry(top, width=18)
        self.text.pack(side="left", padx=5)
        self.text.bind("<KeyRelease>", lambda e: self.show())
        ttk.Button(top, text="Refresh", command=self.refresh).pack(side="left")

        self.status = tk.Label(root, fg="#b00020")
        self.status.pack()
        self.summary = tk.Label(root, font=("Arial", 11, "bold"))
        self.summary.pack()

        body = ttk.Frame(root, padding=8)
        body.pack(fill="both", expand=True)
        side = ttk.Frame(body, padding=(8, 0))
        side.pack(side="right", fill="y")
        self.tree = ttk.Treeview(body, columns=("Name", "Price", "Address"), show="headings")
        for name, width in (("Name", 170), ("Price", 70), ("Address", 300)):
            self.tree.heading(name, text="Demo price" if name == "Price" else name)
            self.tree.column(name, width=width)
        self.tree.pack(side="left", fill="both", expand=True)
        self.tree.bind("<<TreeviewSelect>>", self.details)

        ttk.Label(side, text="Station location map (positions only)").pack()
        self.map = tk.Canvas(side, width=700, height=540, bg="#eaf2e3")
        self.map.pack()
        self.info = tk.Label(side, text="Click a station for details",
                             justify="left", wraplength=690)
        self.info.pack(anchor="w", pady=8)
        ttk.Button(side, text="Open in web map", command=self.web_map).pack()
        processor.setup()
        self.refresh()

    def combo(self, parent, label, values):
        ttk.Label(parent, text=label).pack(side="left")
        box = ttk.Combobox(parent, values=values, state="readonly", width=16)
        box.current(0)
        box.pack(side="left", padx=5)
        actions = {"Sort by": self.show, "Province": self.change_province}
        action = actions.get(label, self.refresh)
        box.bind("<<ComboboxSelected>>", lambda e: action())
        return box

    def change_province(self):
        self.region["values"] = list(config.PROVINCES[self.province.get()])
        self.region.current(0)
        self.refresh()

    def refresh(self):
        self.status.config(text="Loading...")
        self.status.update()
        self.status.config(text=processor.refresh(self.region.get(), self.fuel.get()))
        self.show()

    def show(self):
        stations = processor.load(self.region.get(), self.fuel.get(),
                                  self.text.get().strip(), self.order.get())
        self.rows = {s["id"]: s for s in stations}
        self.tree.delete(*self.tree.get_children())
        for s in stations:
            self.tree.insert("", "end", iid=s["id"],
                             values=(s["name"], "%.0f" % s["price"], s["address"]))
        self.summary.config(text=processor.summary(stations))
        self.info.config(text="Click a station for details")
        self.draw()

    def draw(self, chosen=None):
        self.map.delete("all")
        points = [s for s in self.rows.values() if s["x"] and s["y"]]
        if not points:
            return
        xs, ys = [s["x"] for s in points], [s["y"] for s in points]
        width, height = (max(xs) - min(xs)) or 1, (max(ys) - min(ys)) or 1
        for s in points:
            px = 30 + (s["x"] - min(xs)) / width * 640
            py = 505 - (s["y"] - min(ys)) / height * 475
            color = "red" if s["id"] == chosen else "#003893"
            tag = "s" + s["id"]
            self.map.create_oval(px - 7, py - 7, px + 7, py + 7, fill=color, tags=tag)
            self.map.create_text(px, py + 16, text="%.0f" % s["price"], tags=tag)
            self.map.tag_bind(tag, "<Button-1>",
                              lambda e, i=s["id"]: self.tree.selection_set(i))

    def details(self, event):
        if not self.tree.selection():
            return
        s = self.rows[self.tree.selection()[0]]
        self.draw(s["id"])
        if s["source"] == "DEMO":
            extra = "DEMO DATA\nPhone: none\nOperating hours: 06:00-23:00 (sample)"
        else:
            extra = s["brand"] + "\nData (c) OpenStreetMap contributors"
        self.info.config(text="%s\n%s\nDemo price: %.0f won\n%s" % (
            s["name"], s["address"], s["price"], extra))

    def web_map(self):
        if not self.tree.selection():
            messagebox.showinfo("Map", "Select a station first.")
            return
        s = self.rows[self.tree.selection()[0]]
        webbrowser.open("https://map.naver.com/p/search/" + quote(s["name"] + " " + s["address"]))


if __name__ == "__main__":
    window = tk.Tk()
    try:
        App(window)
        window.mainloop()
    except Exception as error:
        messagebox.showerror("Error", str(error))
