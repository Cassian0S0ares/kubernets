#!/usr/bin/env python3
"""Desenha a saida de um terminal (arquivo de log) em PNG, usando o VTE fora da tela."""
import sys
import gi
gi.require_version("Gtk", "3.0")
gi.require_version("Gdk", "3.0")
gi.require_version("Vte", "2.91")
from gi.repository import Gdk, GLib, Gtk, Pango, Vte

log, png = sys.argv[1:3]
texto = open(log, encoding="utf-8", errors="replace").read().replace("\r\n", "\n").rstrip("\n")
linhas = texto.split("\n")
colunas = min(118, max([100] + [len(l) for l in linhas]))
total = sum(max(1, -(-len(l.expandtabs()) // colunas)) for l in linhas) + 1

def cor(h):
    c = Gdk.RGBA()
    c.parse(h)
    return c

paleta = [cor(h) for h in ("#171421 #c01c28 #26a269 #a2734c #5aa9ff #a347ba #2aa1b3 #d0cfcc "
                           "#5e5c64 #f66151 #33d17a #e9ad0c #2a7bde #c061cb #33c7de #ffffff").split()]
term = Vte.Terminal()
term.set_font(Pango.FontDescription("Monospace 11"))
term.set_font_scale(2.0)  # alta resolucao, para o PDF
term.set_size(colunas, total)
term.set_colors(cor("#eeeeec"), cor("#1e1e1e"), paleta)
term.set_cursor_blink_mode(Vte.CursorBlinkMode.OFF)
janela = Gtk.OffscreenWindow()
caixa = Gtk.Box()
caixa.add(term)
janela.add(caixa)
term.set_size_request(colunas * term.get_char_width() + 4, total * term.get_char_height() + 4)
janela.show_all()
term.feed(texto.replace("\n", "\r\n").encode() + b"\x1b[?25l")

def salvar():
    janela.get_pixbuf().savev(png, "png", [], [])
    print(term.get_char_height())
    Gtk.main_quit()

GLib.timeout_add(700, salvar)
Gtk.main()
