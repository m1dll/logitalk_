
# Онлайн-чат_клієнт - базова версія

from customtkinter import *
from socket import *
from threading import Thread
from tkinter.messagebox import *

#---Головне вікно програми---
class MainWindow(CTk):
    def __init__(self):
        super().__init__()
        self.geometry('400x300')
        self.title('Онлайн-чат')
        
        #---Фрейм висувного меню налаштувань---
        self.frame = CTkFrame(self, width=200,
                              height=self.winfo_height())
        self.frame.pack_propagate(False)
        self.frame.configure(width=0)
        self.is_show_menu = False
        self.frame_speed = 20
        self.frame_width = 0
        self.frame.place(x=0, y=0)
        
        #---Кнопка виклику меню---
        self.btn = CTkButton(self, text='Меню', width=30,
                             command=self.toggle_show_menu)
        self.btn.place(x=0, y=0)
        
        #---Меню програми---
        self.label = CTkLabel(self.frame, text='Налаштування:')
        self.label.pack(pady=30)
        self.name_entry = CTkEntry(self.frame, state='normal',
                              placeholder_text="Ім'я/нікнейм")
        self.name_entry.pack()
        self.signup_btn = CTkButton(self.frame, text='Зареєструватися',
                                    command=self.sign_up)
        self.signup_btn.pack(pady=10)
        self.signout_btn = CTkButton(self.frame, text='Вийти з чату', command = self.leave_chat)
        self.signout_btn.pack(pady=10)
        self.theme = CTkOptionMenu(self.frame,
                                   values=['Темна тема', 'Світла тема'], command = self.change_theme)
        self.theme.pack(pady=10)
        
        #---Вікно чату---
        self.chat_text = CTkTextbox(self, state='disabled',
                                    wrap='word')
        self.chat_text.place(x=0, y=30)
        
        self.message_entry = CTkEntry(
            self, placeholder_text='Введіть повідомлення',
            width=200
        )
        self.message_entry.place(x=0, y=250)
        
        self.send_button = CTkButton(self, text='>>',
                                     width=40, height=30,
                                     command=self.send_message)
        
        self.send_button.place(x=200, y=250)
        
        self.username = ''
        
        self.adaptive_ui()
        
        try:
           self.client_socket = socket(AF_INET, SOCK_STREAM)
           self.client_socket.connect((HOST, PORT))
           t = Thread(target=self.recv_message, daemon=True)
           t.start()
        except Exception as e:
            self.add_message(f"Не вдалося підключитися до сервера: {e}")

    #---ПРОЦЕДУРИ І ФУНКЦІЇ---
        
    #---Перемикання меню налаштувань чату---
    def toggle_show_menu(self):
        if self.is_show_menu == True:
            self.is_show_menu = False
            self.close_menu()
        else:
            self.is_show_menu = True
            self.show_menu()
    
    #---Відкрити меню---
    def show_menu(self):
        if self.frame_width <= 200:
            self.frame_width += self.frame_speed
            self.frame.configure(
                width=self.frame_width,
                height=self.winfo_height())
        if self.is_show_menu == True:
            self.after(20, self.show_menu)
    
    #---Закрити меню---
    def close_menu(self):
        if self.frame_width >= 0:
            self.frame_width -= self.frame_speed
            self.frame.configure(
                width=self.frame_width,
                height=self.winfo_height())
        if self.is_show_menu == False:
            self.after(20, self.close_menu)

    #---Адаптивний інтерфейс---
    def adaptive_ui(self):
        self.chat_text.configure(
            width=self.winfo_width()-self.frame.winfo_width(),
            height=self.winfo_height()-self.send_button.winfo_height()-30
        )
        self.chat_text.place(x=self.frame.winfo_width())
        
        self.message_entry.configure(
            width=self.winfo_width()
            -self.frame.winfo_width()
            -self.send_button.winfo_width()
        )
        self.message_entry.place(
            x=self.frame.winfo_width(),
            y=self.winfo_height()-self.message_entry.winfo_height()
        )
        
        self.send_button.place(
            x=self.winfo_width()-self.send_button.winfo_width(),
            y=self.winfo_height()-self.send_button.winfo_height()
        )
        
        if self.frame.winfo_width() > self.btn.winfo_width():
            self.btn.place(x=self.frame.winfo_width()-self.btn.winfo_width())
 
        self.after(20, self.adaptive_ui)    
    
    #---Реєстрація в чаті---
    def sign_up(self):
        try:
            if self.name_entry.get() == '':
                showerror('ПОМИЛКА!', 'Поле імені порожнє!')
            else:
                self.client_socket = socket(AF_INET, SOCK_STREAM)
                self.client_socket.connect((HOST, PORT))
                t = Thread(target=self.recv_message, daemon=True)
                t.start()
                self.username = self.name_entry.get().strip()
                hello = f'{self.username} приєднується'
                self.client_socket.sendall(hello.encode())
                self.name_entry.configure(state='disabled')
                self.signup_btn.configure(state='disabled')
                self.add_message(f'Нікнейм: {self.username}')
                showinfo('ВІТАЄМО!', 'Реєстрація успішна')
        except Exception as e:
            self.add_message(f"Не вдалося підключитися до сервера: {e}")
    
    def send_message(self):
        message = self.message_entry.get()
        if message != '':
            text = f'{self.username}: {message}'
            try:
                self.client_socket.sendall(text.encode())
                if f'{self.username}' in text:
                    text = text.replace(f'{self.username}:', 'Я:')
                self.add_message(text)
            except Exception as e:
                self.add_message(str(e))
                #pass
        self.message_entry.delete(0, END)

    def add_message(self, text):
        self.chat_text.configure(state='normal')
        self.chat_text.insert(END, text + '\n')
        self.chat_text.configure(state='disabled')
    
    def recv_message(self):
        while True:
            try:
                message = self.client_socket.recv(4096).decode().strip()
                if message != '':
                    self.add_message(message)
            except:
                break
    def change_theme(self, value):
        if value == 'Темна тема':
            set_appearance_mode('dark')
        if value == 'Світла тема':
            set_appearance_mode('light')
    def leave_chat(self):
        message = f'{self.username} вийшов з чату'
        self.client_socket.sendall(message.encode())
        self.client_socket.close()
        self.name_entry.configure(state='normal')
        self.signup_btn.configure(state='normal')
        
            
    
#---Взаємодія з програмою-сервером---
HOST = '127.0.0.1'
PORT = 8080

window = MainWindow()
window.mainloop()