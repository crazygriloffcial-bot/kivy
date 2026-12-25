import os
from kivy.app import App
from kivy.metrics import dp
from kivy.storage.jsonstore import JsonStore
from kivy.uix.boxlayout import BoxLayout
from kivy.uix.button import Button
from kivy.uix.label import Label
from kivy.uix.scrollview import ScrollView
from kivy.uix.textinput import TextInput


def advice(a, t, r):
    """a = li hui classes, t = total, r = zaroori %"""
    if t == 0:
        return "Abhi koi class nahi hui"
    if a * 100 >= r * t:
        skip = a * 100 // r - t
        return f"Aap {skip} class chhor sakte hain" if skip else "Agli class mat chhorein"
    gap = 100 - r
    need = (r * t - 100 * a + gap - 1) // gap
    return f"Lagataar {need} class leni hongi"


def row(*widgets, height=45):
    box = BoxLayout(size_hint_y=None, height=dp(height), spacing=dp(6))
    for w in widgets:
        box.add_widget(w)
    return box


class BunkApp(App):
    title = "Bunk Calculator"

    def build(self):
        self.store = JsonStore(os.path.join(self.user_data_dir, "data.json"))
        self.subjects = self.store.get("data")["list"] if self.store.exists("data") else []

        root = BoxLayout(orientation="vertical", padding=dp(10), spacing=dp(8))
        self.inputs = [
            TextInput(hint_text=hint, multiline=False, input_filter=kind)
            for hint, kind in [("Subject", None), ("Total", "int"),
                               ("Li hui", "int"), ("Zaroori %", "int")]
        ]
        self.inputs[3].text = "75"
        self.message = Label(size_hint_y=None, height=dp(25))
        root.add_widget(row(*self.inputs))
        root.add_widget(row(Button(text="Subject add karein", on_release=self.add)))
        root.add_widget(self.message)

        self.cards = BoxLayout(orientation="vertical", size_hint_y=None, spacing=dp(14))
        self.cards.bind(minimum_height=self.cards.setter("height"))
        scroll = ScrollView()
        scroll.add_widget(self.cards)
        root.add_widget(scroll)
        self.refresh()
        return root

    def add(self, _):
        name, total, attended, required = [i.text.strip() for i in self.inputs]
        try:
            t, a, r = int(total), int(attended), int(required)
            if not name or not (0 <= a <= t) or not (1 <= r <= 99):
                raise ValueError
        except ValueError:
            self.message.text = "Sab khane sahi bharein"
            return
        self.subjects.append({"name": name, "a": a, "t": t, "r": r})
        for i in self.inputs[:3]:
            i.text = ""
        self.message.text = ""
        self.save()

    def mark(self, subject, present):
        subject["t"] += 1
        subject["a"] += present
        self.save()

    def delete(self, subject):
        self.subjects.remove(subject)
        self.save()

    def save(self):
        self.store.put("data", list=self.subjects)
        self.refresh()

    def refresh(self):
        self.cards.clear_widgets()
        for s in self.subjects:
            a, t, r = s["a"], s["t"], s["r"]
            percent = a * 100 / t if t else 0
            color = (0.3, 0.9, 0.4, 1) if not t or a * 100 >= r * t else (1, 0.35, 0.35, 1)
            self.cards.add_widget(row(Label(
                text=f"{s['name']}: {percent:.1f}%  ({a}/{t})", color=color), height=30))
            self.cards.add_widget(row(Label(text=advice(a, t, r), color=color), height=25))
            if t:
                self.cards.add_widget(row(Label(
                    text=f"Aaj chhuti ki to: {a * 100 / (t + 1):.1f}%"), height=25))
            self.cards.add_widget(row(
                Button(text="Present", on_release=lambda _, s=s: self.mark(s, 1)),
                Button(text="Absent", on_release=lambda _, s=s: self.mark(s, 0)),
                Button(text="Delete", on_release=lambda _, s=s: self.delete(s))))


if __name__ == "__main__":
    BunkApp().run()
