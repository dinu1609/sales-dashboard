## Sales dashboard

Run the browser dashboard from the project directory:

```powershell
cd C:\sales-dashboard
py -3 .\dashboard.py
```

The dashboard opens at <http://127.0.0.1:8000/> and reads data from `sales.db`.
Keep the terminal open while using it; press `Ctrl+C` to stop the server. If
the database does not contain sales data yet, run the pipeline first:

```powershell
py -3 .\generate_sales.py
py -3 .\import_sales.py
```

If port 8000 is already in use, choose another port:

```powershell
py -3 .\dashboard.py --port 8001
```