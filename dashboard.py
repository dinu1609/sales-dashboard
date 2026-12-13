import argparse
import json
import logging
import sqlite3
import webbrowser
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from urllib.parse import urlsplit


DATABASE_PATH = Path(__file__).resolve().with_name("sales.db")

HTML_PAGE = """<!doctype html>
<html lang="en">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <title>Sales Dashboard</title>
  <style>
    :root {
      color-scheme: light;
      font-family: Inter, "Segoe UI", Arial, sans-serif;
      color: #172033;
      background: #f3f6fb;
    }
    * { box-sizing: border-box; }
    body { margin: 0; }
    header {
      display: flex;
      justify-content: space-between;
      align-items: center;
      gap: 20px;
      padding: 28px max(24px, calc((100% - 1180px) / 2));
      background: #fff;
      border-bottom: 1px solid #e5eaf2;
    }
    h1 { margin: 0; font-size: 25px; }
    .subtitle, .updated { color: #65728a; font-size: 13px; }
    .subtitle { margin-top: 6px; }
    button {
      border: 0;
      border-radius: 8px;
      padding: 10px 15px;
      color: #fff;
      background: #315bd6;
      font: inherit;
      font-weight: 600;
      cursor: pointer;
    }
    button:disabled { opacity: .6; cursor: wait; }
    main { max-width: 1180px; margin: 28px auto; padding: 0 24px; }
    .metrics, .panels { display: grid; gap: 16px; }
    .metrics { grid-template-columns: repeat(4, minmax(0, 1fr)); }
    .panels { grid-template-columns: repeat(3, minmax(0, 1fr)); margin-top: 18px; }
    .card {
      min-width: 0;
      padding: 20px;
      background: #fff;
      border: 1px solid #e5eaf2;
      border-radius: 12px;
      box-shadow: 0 3px 12px #24324a0a;
    }
    .metric-label { color: #65728a; font-size: 13px; }
    .metric-value { margin-top: 10px; font-size: 25px; font-weight: 700; }
    h2 { margin: 0 0 18px; font-size: 16px; }
    .bar-row { margin: 14px 0 18px; }
    .bar-heading { display: flex; justify-content: space-between; gap: 10px; font-size: 13px; }
    .bar-value { color: #65728a; white-space: nowrap; }
    .bar-track { height: 8px; margin-top: 8px; overflow: hidden; background: #edf1f7; border-radius: 9px; }
    .bar { height: 100%; background: #5278e5; border-radius: inherit; }
    #status { min-height: 20px; margin: 0 0 12px; color: #65728a; font-size: 13px; }
    #status.error { color: #b42318; }
    @media (max-width: 850px) {
      .metrics { grid-template-columns: repeat(2, minmax(0, 1fr)); }
      .panels { grid-template-columns: 1fr; }
    }
    @media (max-width: 520px) {
      header { align-items: flex-start; padding: 20px; }
      .updated { display: none; }
      main { margin-top: 18px; padding: 0 16px; }
      .metric-value { font-size: 21px; }
      .card { padding: 16px; }
    }
  </style>
</head>
<body>
  <header>
    <div>
      <h1>Sales Dashboard</h1>
      <div class="subtitle">Overview from your local sales database</div>
    </div>
    <div>
      <div id="updated" class="updated"></div>
      <button id="refresh" type="button">Refresh data</button>
    </div>
  </header>
  <main>
    <div id="status" role="status">Loading sales data…</div>
    <section class="metrics" aria-label="Sales summary">
      <article class="card"><div class="metric-label">Total orders</div><div id="orders" class="metric-value">—</div></article>
      <article class="card"><div class="metric-label">Total revenue</div><div id="revenue" class="metric-value">—</div></article>
      <article class="card"><div class="metric-label">Units sold</div><div id="quantity" class="metric-value">—</div></article>
      <article class="card"><div class="metric-label">Average order value</div><div id="average" class="metric-value">—</div></article>
    </section>
    <section class="panels" aria-label="Sales breakdowns">
      <article class="card"><h2>Revenue by product</h2><div id="products"></div></article>
      <article class="card"><h2>Revenue by region</h2><div id="regions"></div></article>
      <article class="card"><h2>Orders by payment method</h2><div id="payments"></div></article>
    </section>
  </main>
  <script>
    const currency = new Intl.NumberFormat("en-IN", {
      style: "currency", currency: "INR", maximumFractionDigits: 0
    });
    const number = new Intl.NumberFormat("en-IN");

    function renderBars(containerId, rows, valueFormatter) {
      const container = document.getElementById(containerId);
      container.replaceChildren();
      const maxValue = Math.max(...rows.map((row) => row.value), 0);
      for (const row of rows) {
        const item = document.createElement("div");
        item.className = "bar-row";
        const heading = document.createElement("div");
        heading.className = "bar-heading";
        const label = document.createElement("span");
        label.textContent = row.name;
        const value = document.createElement("span");
        value.className = "bar-value";
        value.textContent = valueFormatter(row.value);
        heading.append(label, value);
        const track = document.createElement("div");
        track.className = "bar-track";
        const bar = document.createElement("div");
        bar.className = "bar";
        bar.style.width = maxValue ? `${(row.value / maxValue) * 100}%` : "0%";
        track.append(bar);
        item.append(heading, track);
        container.append(item);
      }
    }

    async function loadDashboard() {
      const button = document.getElementById("refresh");
      const status = document.getElementById("status");
      button.disabled = true;
      status.className = "";
      status.textContent = "Loading sales data…";
      try {
        const response = await fetch("/api/dashboard-data", { cache: "no-store" });
        const data = await response.json();
        if (!response.ok) throw new Error(data.error || `Request failed (${response.status})`);
        document.getElementById("orders").textContent = number.format(data.summary.orders);
        document.getElementById("revenue").textContent = currency.format(data.summary.revenue);
        document.getElementById("quantity").textContent = number.format(data.summary.quantity);
        document.getElementById("average").textContent = currency.format(data.summary.average_order);
        renderBars("products", data.products, currency.format);
        renderBars("regions", data.regions, currency.format);
        renderBars("payments", data.payments, number.format);
        document.getElementById("updated").textContent =
          `Updated ${new Date().toLocaleTimeString()}`;
        status.textContent = data.summary.orders
          ? `${number.format(data.summary.orders)} orders in the database`
          : "No sales records found";
      } catch (error) {
        status.className = "error";
        status.textContent = `Unable to load sales data: ${error.message}`;
      } finally {
        button.disabled = false;
      }
    }

    document.getElementById("refresh").addEventListener("click", loadDashboard);
    loadDashboard();
  </script>
</body>
</html>
"""


def read_dashboard_data():
    with sqlite3.connect(DATABASE_PATH) as connection:
        connection.row_factory = sqlite3.Row
        summary = connection.execute(
            """
            SELECT COUNT(*) AS orders,
                   COALESCE(SUM(total_sales), 0) AS revenue,
                   COALESCE(SUM(quantity), 0) AS quantity,
                   COALESCE(AVG(total_sales), 0) AS average_order
            FROM sales
            """
        ).fetchone()

        def breakdown(column, aggregate):
            return [
                {"name": row[column], "value": row["value"]}
                for row in connection.execute(
                    f"""
                    SELECT {column}, {aggregate} AS value
                    FROM sales
                    GROUP BY {column}
                    ORDER BY value DESC
                    """
                )
            ]

        return {
            "summary": dict(summary),
            "products": breakdown("product", "SUM(total_sales)"),
            "regions": breakdown("region", "SUM(total_sales)"),
            "payments": breakdown("payment_method", "COUNT(*)"),
        }


class DashboardHandler(BaseHTTPRequestHandler):
    def send_content(self, content, content_type, status=200):
        body = content.encode("utf-8")
        self.send_response(status)
        self.send_header("Content-Type", content_type)
        self.send_header("Content-Length", str(len(body)))
        self.send_header("Cache-Control", "no-store")
        self.end_headers()
        self.wfile.write(body)

    def do_GET(self):
        path = urlsplit(self.path).path
        if path == "/" or path == "/index.html":
            self.send_content(HTML_PAGE, "text/html; charset=utf-8")
        elif path == "/api/dashboard-data":
            try:
                data = json.dumps(read_dashboard_data())
            except sqlite3.Error as error:
                logging.exception("Could not read sales data from %s", DATABASE_PATH)
                data = json.dumps({"error": f"Could not read sales database: {error}"})
                self.send_content(data, "application/json; charset=utf-8", status=500)
            else:
                self.send_content(data, "application/json; charset=utf-8")
        else:
            self.send_error(404, "Not found")


def main():
    parser = argparse.ArgumentParser(description="Run the local sales dashboard.")
    parser.add_argument("--port", type=int, default=8000, help="Local port (default: 8000)")
    parser.add_argument(
        "--no-browser",
        action="store_true",
        help="Do not open the dashboard in a browser automatically",
    )
    args = parser.parse_args()
    if not 1 <= args.port <= 65535:
        parser.error("--port must be between 1 and 65535")

    address = f"http://127.0.0.1:{args.port}/"
    server = ThreadingHTTPServer(("127.0.0.1", args.port), DashboardHandler)
    print(f"Sales dashboard running at {address}")
    print("Press Ctrl+C to stop.")
    if not args.no_browser:
        webbrowser.open_new_tab(address)

    try:
        server.serve_forever()
    except KeyboardInterrupt:
        print("\nSales dashboard stopped.")
    finally:
        server.server_close()


if __name__ == "__main__":
    main()
