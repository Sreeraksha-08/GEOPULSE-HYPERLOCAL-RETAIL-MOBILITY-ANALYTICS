import { useEffect, useState } from "react";
import "./App.css";

const API_URL = "/api/analytics-summary";

function StatCard({ title, value, description }) {
  return (
    <div className="stat-card">
      <p>{title}</p>
      <h2>{Number(value ?? 0).toLocaleString("en-IN")}</h2>
      <span>{description}</span>
    </div>
  );
}

function App() {
  const [data, setData] = useState(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState("");

  async function loadAnalytics() {
    setLoading(true);
    setError("");

    try {
      const response = await fetch(API_URL);

      if (!response.ok) {
        throw new Error(`API returned status ${response.status}`);
      }

      const result = await response.json();
      setData(result);
    } catch (err) {
      setError(err.message);
    } finally {
      setLoading(false);
    }
  }

  useEffect(() => {
    loadAnalytics();
  }, []);

  const activities = data?.activity_counts ?? {};
  const zones = data?.zone_type_summary ?? {};
  const stores = data?.store_type_counts ?? {};

  const activityEntries = Object.entries(activities).sort(
    (a, b) => b[1] - a[1]
  );

  const maxActivity = Math.max(
    ...activityEntries.map((item) => item[1]),
    1
  );

  return (
    <main className="dashboard">
      <header className="topbar">
        <div className="brand">
          <div className="brand-icon">G</div>
          <div>
            <h1>GeoPulse</h1>
            <p>Hyperlocal Retail Mobility Analytics</p>
          </div>
        </div>

        <div className="header-right">
          <span className="live-dot"></span>
          <span>Analytics Dashboard</span>
          <button onClick={loadAnalytics}>↻ Refresh</button>
        </div>
      </header>

      <section className="welcome">
        <div>
          <p className="eyebrow">BENGALURU · SIMULATED MOBILITY DATA</p>
          <h2>Retail Intelligence Overview</h2>
          <p>
            Understand movement patterns, activity distribution and
            hyperlocal retail opportunities.
          </p>
        </div>
        <div className="date-label">GEOPULSE PROJECT</div>
      </section>

      {loading && (
        <div className="message">Loading analytics from FastAPI...</div>
      )}

      {error && (
        <div className="error">
          <strong>API connection unavailable.</strong>
          <p>{error}</p>
          <p>
            Start the FastAPI backend and refresh this dashboard.
          </p>
          <button onClick={loadAnalytics}>Try again</button>
        </div>
      )}

      {data && (
        <>
          <section className="stats-grid">
            <StatCard
              title="Movement Records"
              value={data.total_records}
              description="Simulated movement events"
            />
            <StatCard
              title="Unique Devices"
              value={data.unique_devices}
              description="Simulated device identifiers"
            />
            <StatCard
              title="Active Zones"
              value={data.unique_zones}
              description="Geographic analysis zones"
            />
            <StatCard
              title="Total Stores"
              value={data.total_stores}
              description="Existing and candidate stores"
            />
          </section>

          <section className="content-grid">
            <div className="panel activity-panel">
              <div className="panel-heading">
                <div>
                  <h3>Activity Distribution</h3>
                  <p>Movement records by activity type</p>
                </div>
                <span className="panel-tag">ACTIVITY</span>
              </div>

              {activityEntries.map(([name, count]) => (
                <div className="activity-row" key={name}>
                  <div className="activity-label">
                    <span>{name.replaceAll("_", " ")}</span>
                    <strong>{count.toLocaleString("en-IN")}</strong>
                  </div>
                  <div className="bar-track">
                    <div
                      className="bar-fill"
                      style={{
                        width: `${(count / maxActivity) * 100}%`,
                      }}
                    />
                  </div>
                </div>
              ))}
            </div>

            <div className="panel">
              <div className="panel-heading">
                <div>
                  <h3>Zone Overview</h3>
                  <p>Records grouped by zone type</p>
                </div>
                <span className="panel-tag">ZONES</span>
              </div>

              {Object.entries(zones).map(([name, summary]) => (
                <div className="zone-row" key={name}>
                  <div className="zone-name">
                    <span className={`zone-dot ${name}`}></span>
                    <strong>{name}</strong>
                  </div>
                  <div className="zone-metrics">
                    <strong>
                      {summary.records.toLocaleString("en-IN")}
                    </strong>
                    <span>{summary.zones} zones</span>
                  </div>
                  <p>
                    {summary.unique_devices.toLocaleString("en-IN")}
                    {" "}unique devices
                  </p>
                </div>
              ))}
            </div>
          </section>

          <section className="content-grid bottom-grid">
            <div className="panel">
              <div className="panel-heading">
                <div>
                  <h3>Store Portfolio</h3>
                  <p>Existing versus candidate locations</p>
                </div>
                <span className="panel-tag">RETAIL</span>
              </div>

              <div className="store-summary">
                <div className="store-number">
                  <strong>{stores.existing ?? 0}</strong>
                  <span>Existing stores</span>
                </div>
                <div className="store-number candidate">
                  <strong>{stores.candidate ?? 0}</strong>
                  <span>Candidate stores</span>
                </div>
              </div>
              <div className="store-track">
                <div
                  className="existing-fill"
                  style={{
                    width: `${
                      ((stores.existing ?? 0) /
                        Math.max(data.total_stores, 1)) *
                      100
                    }%`,
                  }}
                />
              </div>
            </div>

            <div className="panel">
              <div className="panel-heading">
                <div>
                  <h3>Data Integrity Context</h3>
                  <p>Understanding the analytics</p>
                </div>
                <span className="panel-tag">INFO</span>
              </div>
              <p className="data-note">{data.data_note}</p>
              <p className="data-note">
                Zone-level summaries are calculated independently
                for each zone type.
              </p>
            </div>
          </section>
        </>
      )}

      <footer>
        <span>GeoPulse · Hyperlocal Retail Mobility Analytics</span>
        <span>Simulated data · No real individual location tracking</span>
      </footer>
    </main>
  );
}

export default App;
