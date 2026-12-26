# Mandi Price Forecast

## Description
Forecasts the weekly wholesale (modal) price of one crop in one market up to 4 weeks ahead, initially Tomato at Kolar APMC, Karnataka. It compares a statistical model and a machine learning model against a simple baseline, serves the best one through a REST API and shows it on a web page. A React Native screen is included but not yet tested.

## Features
- Reads yearly Agmarknet CSV exports from a folder
- Compares last-price baseline, SARIMA and LightGBM using rolling-origin backtesting
- Django REST API, Next.js web page, React Native screen

## Architecture
```mermaid
flowchart LR
    A[Agmarknet CSV files] --> B[forecast.py: clean and weekly median]
    B --> C[Backtest: naive, SARIMA, LightGBM]
    C --> D[forecast.json: best model]
    D --> E[Django REST API]
    E --> F[Next.js web]
    E --> G[React Native app]
```
Forecasting runs offline. The API only reads the saved result, so requests are fast and need no model loading.

## Tools
| Purpose | Tool |
|---|---|
| Programming | Python |
| Data handling | pandas, NumPy |
| Statistical model | statsmodels (SARIMA) |
| Machine learning model | LightGBM, scikit-learn |
| API | Django, Django REST Framework, django-cors-headers |
| Web page | Next.js (needs Node.js) |
| Mobile app | React Native with Expo (needs Node.js, and Expo Go on the phone) |
| Data source | Agmarknet |
| Editor and version control | VS Code, Git, GitHub |

## Project structure
    data/              Agmarknet exports, one file per year
    forecast.py        loading, models, backtest
    server.py          REST API
    .gitignore         files kept out of Git
    web/page.js        web client
    mobile/App.js      mobile client
    requirements.txt

## Method
- **Data:** daily modal prices (Rs per quintal) become weekly medians. Empty weeks take the previous price.
- **SARIMA:** order (2,0,1) on log prices, with sine and cosine terms for yearly seasonality.
- **LightGBM:** price-change lags and calendar terms, one model per horizon.
- **Evaluation:** 12 rolling windows of 4 weeks, each trained only on earlier data. Metric: WAPE (lower is better). The lowest score picks the model, so its score is slightly optimistic.

## How to run
This project has three parts:
- **Server (required):** calculates the forecast and shares it.
- **Web page (optional):** shows the forecast as a table in the browser.
- **Mobile app (optional):** shows the forecast on a phone.

### Part 1: Server
Open a terminal in the `mandi` folder and run these one by one:
Terminal 1:
    python -m venv .venv
    .venv\Scripts\Activate
    pip install -r requirements.txt
    dir data -Name
    python forecast.py data
    python server.py

The browser opens and shows the forecast as text. Keep this terminal open for Parts 2 and 3.

### Part 2: Web page
First install Node.js (LTS) from https://nodejs.org. Then open a **new** terminal in the `mandi` folder.
Terminal 2: cd "$HOME\Downloads\mandi_price_forecast\webapp" and then npm run dev
or
1. Go up one folder: `cd ..`
2. Create an empty web app: `npx create-next-app@latest webapp --js --app --no-src-dir`
3. Copy our page into it: `copy mandi\web\page.js webapp\app\page.js`
4. Enter the folder: `cd webapp`
5. Start it: `npm run dev`
6. Open http://localhost:3000 in the browser.

## Screenshot
![Web page](screenshots/web.png)

Mandi Price Forecasting: Built 4-week tomato price forecasts from 3 years of Agmarknet data, comparing SARIMA and LightGBM; LightGBM cut WAPE to 37.4% from a 40.2% last-price baseline. Served results through a Django REST API to a Next.js web page.

### Part 3: Mobile app
You need the Expo Go app on your phone. Phone and laptop must use the same Wi-Fi.

1. In the server terminal press Ctrl+C, then run `python server.py runserver 0.0.0.0:8000`
2. Open a **new** terminal, run `ipconfig` and note the Wi-Fi IPv4 Address.
3. Go to the folder above `mandi`, for example with `cd ..`
4. Create an empty app: `npx create-expo-app@latest mobileapp --template blank`
5. Copy our screen into it: `copy mandi\mobile\App.js mobileapp\App.js`
6. Open it: `notepad mobileapp\App.js`
7. Replace `192.168.1.10` with your IPv4 Address and save.
8. Run `cd mobileapp` and then `npx expo start`
9. Scan the QR code with Expo Go (Android) or the Camera app (iPhone).

## API
`GET /api/forecast/?weeks=4` (1 to 4). Returns the source, last price, WAPE per model, best model and forecast. Returns 400 for invalid `weeks` and 503 if no forecast exists yet.

## Results
Tomato, Kolar APMC, 2021 to 2023 (157 weeks), varieties Hybrid and Tomato combined, 12 rolling windows of 4 weeks.

| Model | WAPE % |
|---|---|
| Last price | 40.18 |
| SARIMA | 39.56 |
| LightGBM | 37.35 |

LightGBM's error was about 7% lower than the last-price baseline. Errors remain high, so these forecasts are not ready for farming decisions.

Mandi Price Forecasting: Built 4-week tomato price forecasts from 3 years of Agmarknet data, comparing SARIMA and LightGBM; LightGBM cut WAPE to 37.4% from a 40.2% last-price baseline. Served results through a Django REST API.

## Limitations
- Uses price history only: no weather or arrival quantities.
- Sudden price spikes are hard to predict.
- Development settings only, not ready for public hosting.

## Future work
Add arrivals and weather features, prediction ranges, more crops and markets, and deployment.
