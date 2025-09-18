from flask import Flask, render_template_string, request, jsonify
import requests

app = Flask(__name__)

@app.route('/')
def index():
    return '''
        <h1>Главная страница</h1>
        <ul>
            <li><a href="/duck">Утка</a></li>
            <li><a href="/fox/5">Лиса</a></li>
            <li><a href="/weather-minsk">Погода в Минске</a></li>
            <li><a href="/weather/Moscow">Погода в Москве</a></li>
        </ul>
    '''

@app.route('/duck/')
def duck():
    response = requests.get('https://random-d.uk/api/random')
    if response.status_code == 200:
        data = response.json()
        image_url = data['url']
        title = f'Рандомная утка '
        return render_template_string('''
            <h1>{{title}}</h1>
            <img src="{{image_url}}">
        ''', title=title, image_url=image_url)
    else:
        return 'Ошибка при получении случайной утки.', 500

if __name__ == '__main__':
    app.run(debug=True)