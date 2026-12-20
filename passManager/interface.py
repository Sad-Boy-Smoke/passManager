from rich.console import Console
from rich.prompt import Prompt
from rich.panel import Panel
from rich.text import Text
from rich.table import Table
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
        if not masterPass_1 or len(masterPass_1) < 8:
            console.print("Мастер-пароль должен содержать минимум 8 символов", style="bold red")
            waitForEnter("Нажмите Enter, чтобы попробовать снова...")
            continue
        if masterPass_2 == masterPass_1:
            console.print("""
                Отлично, мастер-пароль задан!
                Можешь переходить к использованию менеджера
            """,  style = "rgb(138,43,226)", justify = "center")
            waitForEnter()
            return masterPass_1
        else:
            console.print("Пароли не совпадают. Попробуйте еще раз.", style="bold red")
            waitForEnter("Нажмите Enter, чтобы попробовать снова...")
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


def waitForEnter(message="Нажмите Enter, чтобы продолжить..."):
    console.input(f"[dim]{message}[/dim]")

def addPass():
    tag = Prompt.ask('Введи тэга')
    login = Prompt.ask('Введи логин')
    pas = Prompt.ask('Введи пароль', password = True)
    if not tag.strip() or not login.strip() or not pas:
        raise ValueError("Тег, логин и пароль не могут быть пустыми")
    return tag.strip(), login.strip(), pas


def printLoginTable(records):
    table = Table(title="Найденные записи", border_style="rgb(138,43,226)")
    table.add_column("№", justify="right", style="cyan", no_wrap=True)
    table.add_column("Тег", style="magenta")
    table.add_column("Логин", style="green")

    for number, (_, login) in enumerate(records, start=1):
        table.add_row(str(number), records[number - 1][0], login)

    console.print(table)


def printPassword(login, password):
    table = Table(title="Пароль найден", border_style="green")
    table.add_column("Логин", style="cyan")
    table.add_column("Пароль", style="bold green")
    table.add_row(login, password)
    console.print(table)

# def requisTag():
#     console.print("Введи тег для поиска по базе паролей", style = "rgb(138,43,226)")
#     return Prompt.ask("Введи тег")

# mainScreen()
# from rich.prompt import Prompt
# name = Prompt.ask("Enter your name")
# print(name)
