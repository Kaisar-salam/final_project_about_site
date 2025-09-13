# -*- coding: utf-8 -*-
from flask import Flask, jsonify, render_template, request, Response
import random
import requests
from datetime import datetime

app = Flask(__name__)

def result_calculate(size, lights, device):
    # Переменные для энергозатратности приборов
    home_coef = 100
    light_coef = 0.04
    devices_coef = 5
    return size * home_coef + lights * light_coef + device * devices_coef


# Первая страница
@app.route('/')
def index():
    return render_template('index.html')


# Вторая страница
@app.route('/<size>')
def lights(size):
    return render_template(
        'lights.html',
        size=size
    )


# Третья страница
@app.route('/<size>/<lights>')
def electronics(size, lights):
    return render_template(
        'electronics.html',
        size=size,
        lights=lights
    )


@app.route('/about')
def about():
    return render_template('about.html')


# Расчет
@app.route('/<size>/<lights>/<device>')
def end(size, lights, device):
    return render_template(
        'end.html',
        result=result_calculate(int(size),
                                int(lights),
                                int(device)
                                )
    )


# Форма
@app.route('/form')
def form():
    return render_template('form.html')


@app.route('/home')
def home():
    return render_template('index.html')



# 🔹 Эта страница будет открывать твой weather.html
@app.route("/weather")
def weather():
    return render_template("weather.html")

# 🔹 Этот эндпоинт — только для API/JS


@app.route('/rand')
def random_data_page():
    return render_template('index.html')


@app.route('/random_data')
def random_data():
    data = {
        "timestamp": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
        "value": random.uniform(25, 35)
    }
    return jsonify(data)


@app.route('/third')
def word_temperature():
    return render_template('word-temperature.html')


# Результаты формы
@app.route('/submit', methods=['POST'])
def submit_form():
    # Создай переменные для сбора информации
    name = request.form['name']
    address = request.form['address']
    email = request.form['email']
    date = request.form['date']

    with open('form.txt', 'a', encoding='utf-8') as f:
        f.write(name + '\n')
        f.write(address + '\n')
        f.write(email + '\n')
        f.write(date + '\n')
        f.write(" " + '\n')

    return render_template('form_result.html',
                           name=name,
                           address=address,
                           email=email,
                           date=date
                           )


@app.route('/data')
def data():
    return jsonify({
        "timestamp": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
        "value": round(random.uniform(25, 35), 2)
    })


# ============ функционал temperature-table.py ============
API_KEY = "gBH2XZTP4OGeotKD"   # твой API-ключ
LAT, LON, ASL = 44.8528, 65.5092, 128
API_URL = (
    f"https://my.meteoblue.com/packages/basic-1h_basic-day"
    f"?apikey={API_KEY}&lat={LAT}&lon={LON}&asl={ASL}&format=json"
)

def fetch_weather():
    resp = requests.get(API_URL, timeout=15)
    resp.raise_for_status()
    data = resp.json()
    result = []
    for i, date in enumerate(data["data_day"]["time"]):
        result.append({
            "date": date,
            "t_min": data["data_day"]["temperature_min"][i],
            "t_max": data["data_day"]["temperature_max"][i],
        })
    return result




# 🔹 API для JavaScript или других клиентов
@app.route("/api/weather")
def weather_api():
    data = fetch_weather()
    return jsonify({"data": data})

@app.route("/temperature-table")
def temperature_table():
    html_page = r"""
<!DOCTYPE html>
<html lang="ru">
<head>
  <meta charset="UTF-8">
  <title>Прогноз погоды (meteoblue)</title>
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <link href="https://fonts.googleapis.com/css2?family=Montserrat:wght@400;600&display=swap" rel="stylesheet">
  <style>
    :root {
      --bg: #f0fdf4;
      --card-bg: #fff;
      --accent: #38a169;
      --accent-dark: #2f855a;
      --blue: #3182ce;
      --red: #e53e3e;
      --shadow: rgba(0,0,0,0.1);
    }
    body {
      font-family: 'Montserrat', sans-serif;
      margin: 0;
      padding: 20px;
      background: var(--bg);
      color: #333;
    }
    h1 { text-align: center; color: var(--accent-dark); margin-bottom: 20px; }
    .card {
      background: var(--card-bg);
      border-radius: 16px;
      padding: 20px;
      box-shadow: 0 6px 20px var(--shadow);
      max-width: 1100px;
      margin: 0 auto;
    }
    .flex {
      display: flex; gap: 20px; flex-wrap: wrap;
    }
    .chart-box { flex: 2; }
    .form-box {
      flex: 1;
      background: #f9fafb;
      border-radius: 12px;
      padding: 16px;
      box-shadow: inset 0 0 6px rgba(0,0,0,0.05);
    }
    .form-box h3 { margin-top: 0; }
    input[type=number] {
      width: 100%;
      padding: 8px;
      border: 1px solid #ccc;
      border-radius: 6px;
      margin-bottom: 10px;
    }
    .button {
      padding: 10px 18px;
      border: none;
      border-radius: 8px;
      background: var(--accent);
      color: white;
      font-weight: 600;
      cursor: pointer;
      transition: background 0.2s ease;
      width: 100%;
    }
    .button:hover { background: var(--accent-dark); }
    table {
      width: 100%;
      border-collapse: collapse;
      margin-top: 20px;
    }
    th, td {
      padding: 12px 14px;
      text-align: center;
      border-bottom: 1px solid #eee;
    }
    th {
      background: var(--accent);
      color: white;
      position: sticky;
      top: 0;
    }
    tr:hover { background: #f9fafb; }
    #tempChart { width: 100%; height: 350px; }
    .footer-note { text-align: center; font-size: 12px; color: #666; margin-top: 10px; }
  </style>
</head>
<body>
  <h1>Прогноз погоды (meteoblue)</h1>
  <div class="card">
    <div class="flex">
      <div class="chart-box">
        <canvas id="tempChart"></canvas>
      </div>
      <div class="form-box">
        <h3>🎯 Задай желаемую температуру</h3>
        <input id="desiredInput" type="number" placeholder="Например: 22">
        <button class="button" onclick="setDesired()">Сохранить</button>
      </div>
    </div>

    <table id="tempTable">
      <thead>
        <tr>
          <th>Дата</th>
          <th>Мин (°C)</th>
          <th>Макс (°C)</th>
          <th>Желаемая (°C)</th>
        </tr>
      </thead>
      <tbody></tbody>
    </table>

    <div class="footer-note">Источник данных: meteoblue API</div>
  </div>

  <script src="https://cdn.jsdelivr.net/npm/chart.js"></script>
  <script>
    let chart;
    let desiredTemp = null;

    async function fetchData() {
      const res = await fetch('/api/weather');
      const payload = await res.json();
      return payload.data;
    }

    function renderTable(rows) {
      const tbody = document.querySelector('#tempTable tbody');
      tbody.innerHTML = rows.map(r => `
        <tr>
          <td>${r.date}</td>
          <td>${r.t_min}</td>
          <td>${r.t_max}</td>
          <td>${desiredTemp !== null ? desiredTemp : '-'}</td>
        </tr>
      `).join('');
    }

    function renderChart(rows) {
      const labels = rows.map(r => r.date);
      const tMin = rows.map(r => r.t_min);
      const tMax = rows.map(r => r.t_max);
      const desired = desiredTemp !== null ? rows.map(() => desiredTemp) : [];

      const ctx = document.getElementById('tempChart').getContext('2d');
      if (chart) chart.destroy();
      chart = new Chart(ctx, {
        type: 'line',
        data: {
          labels,
          datasets: [
            {
              label: 'Мин (°C)',
              data: tMin,
              borderColor: '#3182ce',
              backgroundColor: 'rgba(49,130,206,0.1)',
              fill: true,
              tension: 0.3
            },
            {
              label: 'Макс (°C)',
              data: tMax,
              borderColor: '#38a169',
              backgroundColor: 'rgba(56,161,105,0.1)',
              fill: true,
              tension: 0.3
            },
            ...(desiredTemp !== null ? [{
              label: 'Желаемая (°C)',
              data: desired,
              borderColor: '#e53e3e',
              borderDash: [5,5],
              pointRadius: 0,
              fill: false,
              tension: 0
            }] : [])
          ]
        },
        options: {
          responsive: true,
          plugins: {
            legend: { position: 'top' },
            title: { display: true, text: 'Прогноз на 7 дней' }
          },
          interaction: { mode: 'index', intersect: false },
          scales: {
            x: { title: { display: true, text: 'Дата' } },
            y: { title: { display: true, text: 'Температура (°C)' } }
          }
        }
      });
    }

    function setDesired() {
      const input = document.getElementById('desiredInput').value;
      if (input) {
        desiredTemp = parseFloat(input);
        refresh();
      }
    }

    async function refresh() {
      const rows = await fetchData();
      renderTable(rows);
      renderChart(rows);
    }

    refresh();
  </script>
</body>
</html>
    """
    return Response(html_page, mimetype="text/html")
# =========================================================


if __name__ == '__main__':
    app.run(debug=True)
