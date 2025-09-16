import socket
from datetime import datetime

# Класс для обработки запросов HTTP
class HttpHandler:
    def __init__(self):
        self.root_dir = "./public_html/"
    
    # Обработка пути "/"
    def handle_root(self):
        with open(f"{self.root_dir}/index.html", 'rb') as file:
            return b'HTTP/1.1 200 OK\r\nContent-Type: text/html\r\n\r\n' + file.read()
    
    # Обработка путей типа "/test/number"
    def handle_test_path(self, path):
        number = path.split('/')[2]
        if not number.isdigit():
            return b'HTTP/1.1 400 Bad Request\r\nContent-Type: text/plain\r\n\r\nInvalid test number'
        response_body = f"Тест с номером {number} запущен".encode('utf-8')
        return b'HTTP/1.1 200 OK\r\nContent-Type: text/plain\r\n\r\n' + response_body
    
    # Обработка сообщений пользователей вида "/message/login/text"
    def handle_message_path(self, path):
        parts = path.strip("/").split('/')
        now = datetime.now().strftime('%Y-%m-%d %H:%M:%S')
        try:
            _, login, text = parts[:3]
            print(f'{now} - сообщение от пользователя {login}: {text}')
            response_body = f'{now} - сообщение от пользователя {login}: {text}'.encode('utf-8')
            return b'HTTP/1.1 200 OK\r\nContent-Type: text/plain\r\n\r\n' + response_body
        except ValueError:
            return b'HTTP/1.1 400 Bad Request\r\nContent-Type: text/plain\r\n\r\nBad request format'
    
    # Обработка файлового ресурса
    def handle_file_request(self, path):
        filename = path.lstrip("/")
        try:
            with open(f"{self.root_dir}/{filename}", 'rb') as file:
                content_type = "application/octet-stream"
                if filename.endswith(".html"):
                    content_type = "text/html"
                elif filename.endswith(".css"):
                    content_type = "text/css"
                elif filename.endswith(".js"):
                    content_type = "application/javascript"
                elif filename.endswith(".jpg") or filename.endswith(".jpeg"):
                    content_type = "image/jpeg"
                elif filename.endswith(".png"):
                    content_type = "image/png"
                headers = f'HTTP/1.1 200 OK\r\nContent-Type: {content_type}\r\n\r\n'.encode('utf-8')
                return headers + file.read()
        except FileNotFoundError:
            return b'HTTP/1.1 404 Not Found\r\nContent-Type: text/plain\r\n\r\nFile not found'
    
    # По умолчанию выводится ошибка при неизвестном запросе
    def default_response(self, path):
        error_msg = f"Пришли неизвестные данные по HTTP - путь '{path}'"
        return b'HTTP/1.1 400 Bad Request\r\nContent-Type: text/plain\r\n\r\n' + error_msg.encode('utf-8')
    
    # Главный метод обработки HTTP-запросов
    def process_http_request(self, data):
        lines = data.decode("utf-8").split("\n")
        first_line = lines[0].strip()
        method, path, _ = first_line.split()[:3]
        
        if method != "GET":
            return b'HTTP/1.1 405 Method Not Allowed\r\nContent-Type: text/plain\r\n\r\nMethod not allowed'
        
        if path == '/':
            return self.handle_root()
        elif path.startswith('/test/'):
            return self.handle_test_path(path)
        elif path.startswith('/message/'):
            return self.handle_message_path(path)
        elif '/' in path:
            return self.handle_file_request(path)
        else:
            return self.default_response(path)

# Основной класс сервера
class MyServer:
    def __init__(self, host='localhost', port=8080):
        self.host = host
        self.port = port
        self.users = {}
        self.http_handler = HttpHandler()
        self.sock = None
    
    # Проверка правильности пароля
    @staticmethod
    def validate_password(password):
        has_digit = any(char.isdigit() for char in password)
        return len(password) >= 8 and has_digit
    
    # Проверка правильного имени пользователя
    @staticmethod
    def validate_login(login):
        return login.isalnum() and len(login) >= 6
    
    # Регистрация нового пользователя
    def register_user(self, login, password):
        now = datetime.now().strftime('%Y-%m-%d %H:%M:%S')
        if not self.validate_login(login):
            return f"{now} - ошибка регистрации {login} - неверный логин"
        if not self.validate_password(password):
            return f"{now} - ошибка регистрации {login} - неверный пароль"
        if login in self.users:
            return f"{now} - ошибка регистрации {login} - пользователь уже существует"
        self.users[login] = {'password': password}
        return f"{now} - пользователь {login} зарегистрирован"
    
    # Авторизация пользователя
    def sign_in_user(self, login, password):
        now = datetime.now().strftime('%Y-%m-%d %H:%M:%S')
        user_data = self.users.get(login)
        if user_data is None or user_data['password'] != password:
            return f"{now} - ошибка входа {login} - неверный пароль/логин"
        return f"{now} - пользователь {login} произвел вход"
    
    # Отправляет клиенту сформированный ответ
    def send_response(self, conn, resp):
        conn.sendall(resp.encode('utf-8'))
    
    # Обрабатываем входящие запросы клиентов
    def handle_client_connection(self, client_socket):
        while True:
            data = client_socket.recv(1024).decode('utf-8').strip()
            if not data:
                break
            
            # Разделяем обработку HTTP и произвольных команд
            if data.startswith("GET ") or data.startswith("POST "):
                response = self.http_handler.process_http_request(data)
                client_socket.send(response)
            else:
                cmd_parts = data.split('; ')
                command = cmd_parts[0].split(':')[1]
                params = dict(part.split(':') for part in cmd_parts[1:])
                now = datetime.now().strftime('%Y-%m-%d %H:%M:%S')
                
                if command == 'reg':
                    login = params.get('login', '')
                    password = params.get('password', '')
                    result = self.register_user(login, password)
                    self.send_response(client_socket, result)
                    
                elif command == 'signin':
                    login = params.get('login', '')
                    password = params.get('password', '')
                    result = self.sign_in_user(login, password)
                    self.send_response(client_socket, result)
                else:
                    msg = f"{now} - пришли неизвестные данные - {data}"
                    self.send_response(client_socket, msg)
        
        client_socket.close()
    
    # Запускаем сервер
    def start_server(self):
        self.sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        self.sock.bind((self.host, self.port))
        self.sock.listen(5)
        print(f"Слушаю порт {self.port}")
        
        try:
            while True:
                client_sock, addr = self.sock.accept()
                print(f"Подключение от {addr}")
                self.handle_client_connection(client_sock)
        finally:
            self.sock.close()

if __name__ == "__main__":
    server = MyServer(host="localhost", port=8080)
    server.start_server()