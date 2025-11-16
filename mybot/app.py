from  flask import Flask,render_template,request,redirect,url_for
from database import *
import requests

app = Flask(__name__)
db = Database()

BOT_TOKEN = '7759391036:AAEp_6A61OB9yQ__5c3-rtWpOgAp-CYJhQw'


def get_file_path(file_id):
    url = f'https://api.telegram.org/bot{BOT_TOKEN}/getFile?file_id={file_id}'
    response = requests.get(url)
    if response.status_code == 200 and response.json().get('ok'):
        return response.json()['result']['file_path']
    return None


@app.route('/')
def home():
    announcements = db.get_announcements()

    announcements_data = []
    for a in announcements:
        file_path = get_file_path(a[2]) if a[2] else None
        photo_url = f"https://api.telegram.org/file/bot{BOT_TOKEN}/{file_path}" if file_path else None
        announcements_data.append({
            'description': a[1],
            'photo_url': photo_url
        })

    return render_template("announcements.html", announcements=announcements_data)


if __name__ == '__main__':
    app.run(debug=True)
