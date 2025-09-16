import socket

def main():
    # Адрес и порт сервера
    HOST = '172.16.248.29'
    PORT = 8080
    
    # Список пользователей для регистрации
    users_to_register = [
        {"login": "user1", "password": "Password1"},
        {"login": "user2", "password": "Password2"}
    ]
    
    # Подключаемся к серверу
    with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as s:
        s.connect((HOST, PORT))
        
        # Регистрируем каждого пользователя
        for user in users_to_register:
            reg_command = f"command:reg; login:{user['login']}; password:{user['password']}"
            s.send(reg_command.encode())
            response = s.recv(1024).decode()
            print(response)
        
        # Выполняем вход зарегистрированных пользователей
        for user in users_to_register:
            signin_command = f"command:signin; login:{user['login']}; password:{user['password']}"
            s.send(signin_command.encode())
            response = s.recv(1024).decode()
            print(response)

if __name__ == '__main__':
    main()