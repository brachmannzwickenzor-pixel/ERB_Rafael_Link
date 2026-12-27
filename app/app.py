"""ERB Rafael Link - cliente Windows com interface gráfica."""
import json
import queue
import threading
import time
import tkinter as tk
import urllib.request
from tkinter import messagebox

import comandos
import config

INTERVALO = 2.5  # segundos entre consultas


class App:
    def __init__(self, raiz):
        self.raiz = raiz
        self.eventos = queue.Queue()  # a thread só fala com a tela por aqui
        self.parar = threading.Event()
        raiz.title("ERB Rafael Link")
        cfg = config.carregar()

        tk.Label(raiz, text="URL do servidor HTTPS").pack(anchor="w", padx=10)
        self.url = tk.Entry(raiz, width=55)
        self.url.insert(0, cfg.get("url", ""))
        self.url.pack(padx=10, fill="x")
        tk.Label(raiz, text="PIN de voz").pack(anchor="w", padx=10)
        self.pin = tk.Entry(raiz, show="•")
        self.pin.insert(0, cfg.get("pin", ""))
        self.pin.pack(padx=10, fill="x")
        tk.Button(raiz, text="Salvar e Conectar", command=self.conectar).pack(pady=8)

        self.status = tk.Label(raiz, text="● Desconectado", fg="red")
        self.status.pack()
        self.checagem = tk.Label(raiz, text="Última checagem: -")
        self.checagem.pack()
        self.log = tk.Text(raiz, height=12, width=60, state="disabled")
        self.log.pack(padx=10, pady=8, fill="both", expand=True)

        raiz.after(200, self.atualizar)
        if cfg.get("url") and cfg.get("pin"):
            self.conectar()

    def conectar(self):
        url = self.url.get().strip().rstrip("/")
        pin = self.pin.get().strip()
        local = url.startswith(("http://localhost", "http://127.0.0.1"))
        if not (url.startswith("https://") or local) or not pin:
            messagebox.showwarning("Atenção", "Informe uma URL https:// e o PIN.")
            return
        config.salvar({"url": url, "pin": pin})
        self.parar.set()  # encerra a consulta anterior
        self.parar = threading.Event()
        threading.Thread(target=self.consultar, args=(url, pin, self.parar), daemon=True).start()
        self.registrar("Conectando...")

    def consultar(self, url, pin, parar):
        """Polling em segundo plano."""
        while not parar.is_set():
            try:
                pedido = urllib.request.Request(f"{url}/comandos/pendentes", headers={"X-Pin": pin})
                with urllib.request.urlopen(pedido, timeout=10) as resposta:
                    dados = json.load(resposta)
                if parar.is_set():
                    break
                self.eventos.put(("status", True))
                for item in dados["comandos"]:
                    self.eventos.put(("log", f"Recebido: {item['comando']}"))
                    self.eventos.put(("log", comandos.executar(item["comando"])))
            except Exception as erro:
                self.eventos.put(("status", False))
                self.eventos.put(("erro", str(erro)))
                parar.wait(5)
            parar.wait(INTERVALO)

    def atualizar(self):
        while not self.eventos.empty():
            tipo, valor = self.eventos.get()
            if tipo == "status":
                self.status.config(text="● Conectado" if valor else "● Desconectado",
                                   fg="green" if valor else "red")
                self.checagem.config(text=f"Última checagem: {time.strftime('%H:%M:%S')}")
                if valor:
                    self.ultimo_erro = None
            elif tipo == "erro":
                if valor != getattr(self, "ultimo_erro", None):  # não repete no log
                    self.registrar(f"Falha na conexão: {valor}")
                    self.ultimo_erro = valor
            else:
                self.registrar(valor)
        self.raiz.after(200, self.atualizar)

    def registrar(self, texto):
        self.log.config(state="normal")
        self.log.insert("end", f"[{time.strftime('%H:%M:%S')}] {texto}\n")
        self.log.see("end")
        self.log.config(state="disabled")


if __name__ == "__main__":
    janela = tk.Tk()
    App(janela)
    janela.mainloop()
