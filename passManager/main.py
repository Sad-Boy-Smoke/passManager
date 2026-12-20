from paths import CONFIG_PATH, DATA_DIR, DB_PATH
import base64
import binascii
from cryptography.fernet import InvalidToken
import sqlite3
import crypto
import interface
import sq


VERIFICATION_TEXT = b"ghostCD4"


def readCredentials():
    try:
        with open(CONFIG_PATH, "r", encoding="ascii") as file:
            salt_text = file.readline().strip()
            verifier = file.readline().strip()
    except (OSError, UnicodeDecodeError) as error:
        raise ValueError("Файл data.ini повреждён или недоступен") from error

    if not salt_text or not verifier:
        raise ValueError("В data.ini отсутствуют соль или проверочная метка")

    try:
        salt = base64.b64decode(salt_text, validate=True)
    except (binascii.Error, ValueError) as error:
        raise ValueError("Соль в data.ini имеет неверный формат") from error

    if len(salt) != 16:
        raise ValueError("Соль в data.ini имеет неверную длину")

    return salt, verifier


def writeCredentials(salt_text, verifier):
    with open(CONFIG_PATH, "w", encoding="ascii") as file:
        file.write(salt_text + "\n" + verifier + "\n")


def createVault():
    user_pass = interface.firstLog()
    salt_text = crypto.genSalt()
    salt = base64.b64decode(salt_text, validate=True)
    key = crypto.genKey(salt, user_pass)
    verifier = crypto.encryptData(key, VERIFICATION_TEXT.decode("ascii"))
    try:
        sq.createTable()
        writeCredentials(salt_text, verifier)
    except (OSError, sqlite3.DatabaseError):
        CONFIG_PATH.unlink(missing_ok=True)
        DB_PATH.unlink(missing_ok=True)
        raise

    return key


def askNumber(prompt, maximum):
    answer = interface.Prompt.ask(prompt)
    try:
        number = int(answer)
    except (TypeError, ValueError):
        interface.console.print("Введите номер записи", style="bold red")
        return None

    if number < 1 or number > maximum:
        interface.console.print("Такого логина нет в базе", style="bold red")
        return None
    return number


def login():
    salt, verifier = readCredentials()

    while True:
        user_pass = interface.requistPass()
        key = crypto.genKey(salt, user_pass)
        try:
            verification_text = crypto.decryptData(key, verifier)
        except InvalidToken:
            interface.console.print("Неверный мастер-пароль", style="bold red")
            interface.waitForEnter("Нажмите Enter, чтобы попробовать снова...")
            continue

        if verification_text != VERIFICATION_TEXT:
            raise ValueError("Проверочная метка в data.ini повреждена")

        return key


def main():
    DATA_DIR.mkdir(exist_ok=True)
    if DB_PATH.exists() != CONFIG_PATH.exists():
        raise FileNotFoundError(f'В {DATA_DIR} должны быть вместе data.ini и secretPass.db. Проверьте файлы хранилища.')
    if DB_PATH.exists():
        try:
            key = login()
            sq.ensureUniqueEntries()
        except sq.DuplicateEntriesError as error:
            interface.console.print(str(error), style="bold red")
            return
        except (ValueError, sqlite3.DatabaseError) as error:
            interface.console.print(str(error), style="bold red")
            return
        except OSError as error:
            interface.console.print(f"Не удалось открыть хранилище: {error}", style="bold red")
            return
    else:
        try:
            key = createVault()
        except (OSError, sqlite3.DatabaseError, ValueError) as error:
            interface.console.print(f"Не удалось создать хранилище: {error}", style="bold red")
            return

    interface.console.print("Доступ открыт", style="green")
    interface.waitForEnter("Нажмите Enter, чтобы открыть меню...")
    while True:
        interface.console.clear()
        usrChoice = interface.mainScreen()
        match usrChoice:
            case '1':
                interface.console.print('Добавление пароля в базу')
                try:
                    tag, log, pas = interface.addPass()
                    cryptoUsrPass = crypto.encryptData(key, pas)
                    sq.addElement([(tag, log, cryptoUsrPass)])
                except sq.DuplicateEntryError as error:
                    interface.console.print(str(error), style="bold red")
                except ValueError as error:
                    interface.console.print(str(error), style="bold red")
                except sqlite3.DatabaseError as error:
                    interface.console.print(f"Не удалось изменить базу: {error}", style="bold red")
                else:
                    interface.console.print('Пароль добавлен в базу')
                
            case '2':
                tag = interface.Prompt.ask('Введи тег для поиска по базе паролей')
                foundedLog = []

                for i in sq.findTag(tag):
                    foundedLog.append(i[1])
                
                if foundedLog:
                    records = [(tag, login) for login in foundedLog]
                    interface.printLoginTable(records)
                    userChoose = askNumber(
                        'Выбери от какого логина нужен пароль',
                        len(foundedLog)
                    )
                    if userChoose is not None:
                        encryptedPass = sq.findPass(tag, foundedLog[userChoose - 1])
                        if encryptedPass is None:
                            interface.console.print('Пароль для этого логина не найден')
                        else:
                            userPass = crypto.decryptData(key, encryptedPass)
                            interface.printPassword(
                                foundedLog[userChoose - 1],
                                userPass.decode("utf-8")
                            )
                else:
                    interface.console.print("Записей с этим тегом не найдено", style="bold red")
                
            case '3':
                interface.console.print('Удалить пароль из базы')
                tag = interface.Prompt.ask('Введи тег для поиска по базе паролей')
                foundedLog = []

                for i in sq.findTag(tag):
                    foundedLog.append(i[1])

                if foundedLog:
                    records = [(tag, login) for login in foundedLog]
                    interface.printLoginTable(records)
                    userChoose = askNumber(
                        'Выбери от какого логина нужен пароль',
                        len(foundedLog)
                    )
                    if userChoose is not None:
                        sq.removeElement(tag, foundedLog[userChoose - 1])
                        interface.console.print('Пароль удален из базы')               
                else:
                    interface.console.print("Записей с этим тегом не найдено", style="bold red")
                
            case '4':
                interface.console.print('Выход')
                break
            case '5':
                interface.console.print('Удалить всю базу паролей!!! ALAAAAAARRRRMMMMMM')
                a = interface.Prompt.ask("Уверен в том что вообще делаешь????? Если да, то введи yes, если нет то no")
                b = interface.Prompt.ask("Точно???")
                a = a.strip().lower()
                b = b.strip().lower()
                if a == 'yes' and b == 'yes':
                    sq.clearTable()
                    interface.console.print("База паролей очищена", style="bold green")
                elif a == 'no' and b == 'no':
                    interface.console.print("Очистка базы отменена")
                else:
                    interface.console.print("Ответы не подтверждают очистку базы")
        interface.waitForEnter("Нажмите Enter, чтобы вернуться в меню...")
if __name__ == "__main__":
    main()
        