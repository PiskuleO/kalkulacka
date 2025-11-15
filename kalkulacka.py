#!/usr/bin/env python3
import gi
gi.require_version("Gtk", "3.0")
from gi.repository import Gtk, Gdk

class Calculator(Gtk.Window):
    def __init__(self):
        super().__init__(title="GTK+3 Kalkulačka")
        self.set_border_width(15)
        self.set_default_size(300, 450)

        self.current_value = ""
        self.last_result = None
        self.history = []
        self.current_number = ""  # Pro sledování aktuálně zadávaného čísla
        self.showing_error = False  # Flag pro zobrazení chyby

        grid = Gtk.Grid(column_spacing=5, row_spacing=5)
        self.add(grid)

        # Display
        self.entry = Gtk.Entry()
        self.entry.set_editable(True)
        self.entry.set_alignment(1)
        self.entry.connect("changed", self.on_entry_changed)
        self.entry.connect("key-press-event", self.on_key_press)
        grid.attach(self.entry, 0, 0, 4, 1)

        # History list
        self.store = Gtk.ListStore(str, str)
        self.history_view = Gtk.TreeView(self.store)

        renderer1 = Gtk.CellRendererText()
        column1 = Gtk.TreeViewColumn("Operace", renderer1, text=0)

        renderer2 = Gtk.CellRendererText()
        column2 = Gtk.TreeViewColumn("Výsledek", renderer2, text=1)

        self.history_view.append_column(column1)
        self.history_view.append_column(column2)

        self.history_view.connect("row-activated", self.on_history_click)

        history_scroller = Gtk.ScrolledWindow()
        history_scroller.set_min_content_height(100)
        history_scroller.add(self.history_view)

        grid.attach(history_scroller, 0, 1, 4, 1)

        # Buttons
        buttons = [
            ("7", self.on_number), ("8", self.on_number), ("9", self.on_number), ("/", self.on_operator),
            ("4", self.on_number), ("5", self.on_number), ("6", self.on_number), ("*", self.on_operator),
            ("1", self.on_number), ("2", self.on_number), ("3", self.on_number), ("-", self.on_operator),
            ("0", self.on_number), (".", self.on_decimal), ("=", self.on_equals), ("+", self.on_operator),
        ]

        row = 2
        col = 0
        for label, handler in buttons:
            btn = Gtk.Button(label=label)
            btn.connect("clicked", handler)
            grid.attach(btn, col, row, 1, 1)
            col += 1
            if col > 3:
                col = 0
                row += 1

        # Clear button
        clear_btn = Gtk.Button(label="C")
        clear_btn.connect("clicked", self.on_clear)
        grid.attach(clear_btn, 0, row, 4, 1)

    def on_number(self, widget):
        # Pokud je zobrazena chyba, vyčistit při novém vstupu
        if "Error" in self.entry.get_text() or "Chybný" in self.entry.get_text():
            self.current_value = ""
            self.current_number = ""
        
        digit = widget.get_label()
        self.current_value += digit
        self.current_number += digit
        self.entry.set_text(self.current_value)

    def on_decimal(self, widget):
        # Ošetření více desetinných teček v jednom čísle
        if "." not in self.current_number:
            self.current_value += "."
            self.current_number += "."
            self.entry.set_text(self.current_value)

    def on_operator(self, widget):
        label = widget.get_label()
        if len(self.current_value) == 0:
            return
        if self.current_value[-1] in "+-*/":
            return
        self.current_value += label
        self.current_number = ""  # Reset čísla pro další vstup
        self.entry.set_text(self.current_value)

    def on_equals(self, widget):
        expr = self.current_value
        print(f"DEBUG: Výraz k vyhodnocení: '{expr}'")  # Debug výpis
        
        if not expr:
            print("DEBUG: Prázdný výraz")
            return

        try:
            # Security-safe eval replacement
            result = self.safe_eval(expr)
            print(f"DEBUG: Výsledek: {result}")
            
            # Úspěšný výpočet
            self.last_result = result
            self.current_value = str(result)
            self.current_number = str(result)
            self.entry.set_text(str(result))
            self.store.append([expr, str(result)])
            
        except ZeroDivisionError as e:
            print(f"DEBUG: Zachyceno ZeroDivisionError: {e}")
            # Zobrazit chybu uživateli
            self.showing_error = True
            self.entry.set_text("Error: dělení nulou")
            self.current_value = ""
            self.current_number = ""
            self.showing_error = False
            return
            
        except Exception as e:
            print(f"DEBUG: Zachycena jiná chyba: {type(e).__name__}: {e}")
            # Zobrazit chybu uživateli
            self.showing_error = True
            self.entry.set_text("Chybný výraz")
            self.current_value = ""
            self.current_number = ""
            self.showing_error = False
            return

    def safe_eval(self, expr):
        """Bezpečné vyhodnocení matematického výrazu"""
        print(f"DEBUG safe_eval: Vyhodnocuji výraz: '{expr}'")
        
        allowed = "0123456789.+-*/()"
        if any(ch not in allowed for ch in expr):
            raise ValueError("Nepovolený znak")
        
        # Kontrola prázdného výrazu
        if not expr or expr.strip() == "":
            raise ValueError("Prázdný výraz")
        
        # Kontrola na špatně ukončený výraz (operátor na konci)
        if expr[-1] in "+-*/":
            raise ValueError("Neúplný výraz")
        
        # Bezpečné vyhodnocení - bez přístupu k built-in funkcím
        # Python automaticky vyhodí ZeroDivisionError při dělení nulou
        try:
            result = eval(expr, {"__builtins__": {}}, {})
            print(f"DEBUG safe_eval: Výsledek je: {result}")
            return result
        except ZeroDivisionError as e:
            print(f"DEBUG safe_eval: ZeroDivisionError zachycen!")
            raise

    def on_clear(self, widget):
        self.current_value = ""
        self.current_number = ""
        self.entry.set_text("")

    def on_history_click(self, tree, path, col):
        iter_ = self.store.get_iter(path)
        operation = self.store.get_value(iter_, 0)
        result = self.store.get_value(iter_, 1)

        # If clicked on column 0 = operation
        if col.get_title() == "Operace":
            self.current_value = operation
            self.current_number = ""
        else:
            self.current_value = result
            self.current_number = result

        self.entry.set_text(self.current_value)

    def on_entry_changed(self, widget):
        """Reaguje na změny v textovém poli - umožňuje ruční editaci"""
        # Pokud zobrazujeme chybovou hlášku, nefiltrovat
        if self.showing_error:
            return
            
        text = widget.get_text()
        
        # Filtrovat nepovolené znaky
        allowed = "0123456789.+-*/"
        filtered = ''.join(ch for ch in text if ch in allowed)
        
        if filtered != text:
            # Pokud byly některé znaky odstraněny, aktualizovat pole
            widget.set_text(filtered)
            return
        
        self.current_value = filtered
        
        # Aktualizovat current_number - najít poslední číslo ve výrazu
        self.update_current_number()

    def update_current_number(self):
        """Aktualizuje current_number na základě current_value"""
        # Najít poslední číslo ve výrazu
        temp = ""
        for ch in reversed(self.current_value):
            if ch in "0123456789.":
                temp = ch + temp
            else:
                break
        self.current_number = temp

    def on_key_press(self, widget, event):
        """Obsluha stisku kláves pro Enter jako rovná se"""
        if event.keyval == Gdk.KEY_Return or event.keyval == Gdk.KEY_KP_Enter:
            self.on_equals(None)
            return True
        return False


if __name__ == "__main__":
    app = Calculator()
    app.connect("destroy", Gtk.main_quit)
    app.show_all()
    Gtk.main()
