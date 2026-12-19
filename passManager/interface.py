from rich.console import Console
from rich.prompt import Prompt
from rich.panel import Panel
from rich.text import Text
from msvcrt import getch


# variants = {
#     '1' : 
# }
console = Console(color_system = "auto")
#First use dp
def firstLog():
    a = 'Введи'
    console.print("""

        Добро пожаловать в менеджер паролеЙ!
        Для начала работы необходимо создать мастер пароль,
        который будешь использовать для доступа к менеджеру

    """, 
    style = "rgb(138,43,226)", 
    justify = "center")

    while True:
        masterPass_1 = Prompt.ask(f"{a} мастер-пароль", password=True)
        masterPass_2 = Prompt.ask("Подтверди мастер-пароль", password=True)
        if masterPass_2 == masterPass_1:
            console.print("""
                Отлично, мастер-пароль задан!
                Можешь переходить к использованию менеджера
            """,  style = "rgb(138,43,226)", justify = "center")
            return masterPass_1
        else:
            a = 'Еще раз введи'
            continue

def mainScreen():
    titleText = Text("Что хочешь сделать? (Выбери цифру на клавиатуре)", style = "rgb(138,43,226)")

    console.print(Panel("""
    1. Добавить пароль в базу\n
    2. Посмотреть базу паролей\n
    3. Удалить пароль из базы\n
    4. Выход\n
    5. Удалить всю базу паролей!!! ALAAAAAARRRRMMMMMM""",
                    style = "rgb(255,250,205)",
                    title = titleText)) 
    
    while True:
        choose = getch().decode('utf-8')
        if choose in '12345':
            return choose
    
def requistPass():
    console.print("""

        Добро пожаловать в менеджер паролеЙ!
        Для начала работы необходимо создать мастер пароль,
        который будешь использовать для доступа к менеджеру

    """, 
    style = "rgb(138,43,226)", 
    justify = "center")

    console.print("Введи пароль для доступа к менеджеру паролей",
                  style="rgb(138,43,226)")
    return Prompt.ask("Введи мастер-пароль", password = True)

def addPass():
    tag = Prompt.ask('Введи тэга')
    login = Prompt.ask('Введи логин')
    pas = Prompt.ask('Введи пароль', password = True)
    return tag, login, pas

# def requisTag():
#     console.print("Введи тег для поиска по базе паролей", style = "rgb(138,43,226)")
#     return Prompt.ask("Введи тег")

# mainScreen()
# from rich.prompt import Prompt
# name = Prompt.ask("Enter your name")
# print(name)
