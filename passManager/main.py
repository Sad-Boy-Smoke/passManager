from paths import CONFIG_PATH, DATA_DIR, DB_PATH
import base64
from cryptography.fernet import InvalidToken
from time import sleep
import crypto
import interface
import sq


VERIFICATION_TEXT = b"ghostCD4"


def readCredentials():
    with open(CONFIG_PATH, "r", encoding="ascii") as file:
        salt_text = file.readline().strip()
        verifier = file.readline().strip()

    if not salt_text or not verifier:
        raise ValueError("В data.ini отсутствуют соль или проверочная метка")

    salt = base64.b64decode(salt_text, validate=True)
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
    writeCredentials(salt_text, verifier)
    sq.createTable()

    return key


def login():
    salt, verifier = readCredentials()

    while True:
        user_pass = interface.requistPass()
        key = crypto.genKey(salt, user_pass)
        try:
            verification_text = crypto.decryptData(key, verifier)
        except InvalidToken:
            interface.console.print("Неверный мастер-пароль", style="bold red")
            continue

        if verification_text != VERIFICATION_TEXT:
            raise ValueError("Проверочная метка в data.ini повреждена")

        return key


def main():
    DATA_DIR.mkdir(exist_ok=True)
    if DB_PATH.exists() != CONFIG_PATH.exists():
        raise FileNotFoundError(f'В {DATA_DIR} должны быть вместе data.ini и secretPass.db. Проверьте файлы хранилища.')
    if DB_PATH.exists():
        key = login()
    else:
        key = createVault()

    interface.console.print("Доступ открыт", style="green")
    while True:
        interface.console.clear()
        usrChoice = interface.mainScreen()
        match usrChoice:
            case '1':
                interface.console.print('Добавление пароля в базу')
                tag, log, pas = interface.addPass()
                cryptoUsrPass = crypto.encryptData(key, pas)
                sq.addElement([(tag, log, cryptoUsrPass)])
                interface.console.print('Пароль добавлен в базу')
                sleep(1)
                
            case '2':
                tag = interface.Prompt.ask('Введи тег для поиска по базе паролей')
                
                count = 1
                foundedLog = []
                
                for i in sq.findTag(tag):
                    interface.console.print(f"{count}. {i[0]} - {i[1]}")
                    count += 1
                    foundedLog.append(i[1])

                if foundedLog:
                    userChoose = int(interface.Prompt.ask('Выбери от какого логина нужен пароль'))
                    if userChoose > len(foundedLog) or userChoose < 1:
                        interface.console.print('Такого логина нет в базе')
                    else:
                        encryptedPass = sq.findPass(tag, foundedLog[userChoose - 1])
                        if encryptedPass is None:
                            interface.console.print('Пароль для этого логина не найден')
                        else:
                            userPass = crypto.decryptData(key, encryptedPass)
                            interface.console.print(f"Пароль от {foundedLog[userChoose - 1]} - {userPass.decode('utf-8')}")
            case '3':
                interface.console.print('Удалить пароль из базы')
            case '4':
                interface.console.print('Выход')
                break
            case '5':
                interface.console.print('Удалить всю базу паролей!!! ALAAAAAARRRRMMMMMM')

if __name__ == "__main__":
    main()
        