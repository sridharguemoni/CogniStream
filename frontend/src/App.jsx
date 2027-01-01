
import { useEffect, useMemo, useState } from "react";

import {
  Activity,
  Bell,
  GitBranch,
  MessageSquare,
  Users,
  RefreshCw,
  Search,
  Zap,
  GitCommit,
  GitPullRequest,
  CircleDot,
  AlertTriangle,
} from "lucide-react";

import {
  ResponsiveContainer,
  BarChart,
  Bar,
  XAxis,
  YAxis,
  CartesianGrid,
  Tooltip,
  Legend,
  LineChart,
  Line,
  AreaChart,
  Area,
} from "recharts";

import "./App.css";

const API = "http://127.0.0.1:8000";

function getArray(data) {
  if (Array.isArray(data)) return data;
  if (Array.isArray(data?.value)) return data.value;
  return [];
}

function App() {
  const [overview, setOverview] = useState(null);
  const [developers, setDevelopers] = useState([]);
  const [interruptions, setInterruptions] = useState([]);
  const [activities, setActivities] = useState([]);
  const [dailyAnalytics, setDailyAnalytics] = useState([]);
  const [hourlyAnalytics, setHourlyAnalytics] = useState([]);
  const [bursts, setBursts] = useState([]);

  const [loading, setLoading] = useState(true);
  const [error, setError] = useState("");
  const [filter, setFilter] = useState("all");
  const [search, setSearch] = useState("");
  const [lastUpdated, setLastUpdated] = useState(null);

  async function fetchDashboard() {
    setLoading(true);
    setError("");

    try {
      const [
        overviewRes,
        developersRes,
        interruptionsRes,
        activityRes,
        dailyRes,
        hourlyRes,
        burstsRes,
      ] = await Promise.all([
        fetch(`${API}/api/overview`),
        fetch(`${API}/api/developers`),
        fetch(`${API}/api/interruptions`),
        fetch(`${API}/api/activity?limit=300`),
        fetch(`${API}/api/analytics/daily?days=30`),
        fetch(`${API}/api/analytics/hourly`),
        fetch(`${API}/api/analytics/bursts?window_minutes=30&minimum_events=3`),
      ]);

      if (
        !overviewRes.ok ||
        !developersRes.ok ||
        !interruptionsRes.ok ||
        !activityRes.ok
      ) {
        throw new Error("One or more API endpoints returned an error.");
      }

      const [
        overviewData,
        developersData,
        interruptionsData,
        activityData,
        dailyData,
        hourlyData,
        burstsData,
      ] = await Promise.all([
        overviewRes.json(),
        developersRes.json(),
        interruptionsRes.json(),
        activityRes.json(),
        dailyRes.json(),
        hourlyRes.json(),
        burstsRes.json(),
      ]);

      setOverview(overviewData);
      setDevelopers(getArray(developersData));
      setInterruptions(getArray(interruptionsData));
      setActivities(getArray(activityData));
      setDailyAnalytics(getArray(dailyData));
      setHourlyAnalytics(getArray(hourlyData));
      setBursts(getArray(burstsData));

      setLastUpdated(new Date());
    } catch (err) {
      console.error("Dashboard API error:", err);

      setError(
        "Unable to load dashboard data. Check ClickHouse and FastAPI."
      );
    } finally {
      setLoading(false);
    }
  }

  useEffect(() => {
    fetchDashboard();

    const interval = setInterval(fetchDashboard, 30000);

    return () => clearInterval(interval);
  }, []);

  // Activity search and source filtering
  const filteredActivities = useMemo(() => {
    return activities.filter((event) => {
      const source = event.source?.toLowerCase();

      const matchesSource =
        filter === "all" || source === filter;

      const query = search.toLowerCase();

      const matchesSearch =
        !query ||
        [
          event.event_id,
          event.developer_id,
          event.event_type,
          event.description,
          event.source,
        ]
          .filter(Boolean)
          .some((value) =>
            String(value).toLowerCase().includes(query)
          );

      return matchesSource && matchesSearch;
    });
  }, [activities, filter, search]);

  // Total potential interruption signals
  const totalSignals = interruptions.reduce(
    (sum, item) =>
      sum + Number(item.interruption_signals || 0),
    0
  );

  // Developer chart data
  const chartData = developers.map((developer) => ({
    name: developer.developer_id,
    GitHub: Number(developer.github_events || 0),
    Slack: Number(developer.slack_events || 0),
  }));

  // Dashboard KPI cards
  const kpis = [
    {
      label: "Total Events",
      value: overview?.total_events ?? "—",
      icon: Activity,
      detail: "All recorded activity",
      color: "purple",
    },
    {
      label: "GitHub Events",
      value: overview?.github_events ?? "—",
      icon: GitBranch,
      detail: "Development activity",
      color: "blue",
    },
    {
      label: "Slack Events",
      value: overview?.slack_events ?? "—",
      icon: MessageSquare,
      detail: "Team communication",
      color: "green",
    },
    {
      label: "Developers",
      value: overview?.total_developers ?? "—",
      icon: Users,
      detail: "Active developer IDs",
      color: "orange",
    },
  ];

  // Icons for activity types
  function eventIcon(type) {
    switch (type?.toLowerCase()) {
      case "commit":
        return <GitCommit size={16} />;

      case "pull_request":
        return <GitPullRequest size={16} />;

      case "issue":
        return <CircleDot size={16} />;

      case "mention":
      case "notification":
        return <Bell size={16} />;

      default:
        return <MessageSquare size={16} />;
    }
  }

  // Format activity timestamps
  function formatDate(timestamp) {
    if (!timestamp) return "Unknown time";

    const date = new Date(
      String(timestamp).replace(" ", "T")
    );

    if (Number.isNaN(date.getTime())) {
      return timestamp;
    }

    return date.toLocaleString();
  }

  return (
    <div className="app-shell">

      {/* SIDEBAR */}
      <aside className="sidebar">

        <div className="brand">
          <div className="brand-icon">
            <Activity size={23} />
          </div>

          <div>
            <h2>CogniStream</h2>
            <span>Developer Intelligence</span>
          </div>
        </div>

        <div className="nav-label">WORKSPACE</div>

        <div className="nav-item active">
          <Activity size={18} />
          <span>Overview</span>
        </div>

        <div className="nav-item">
          <Users size={18} />
          <span>Developer Analytics</span>
        </div>

        <div className="nav-item">
          <Zap size={18} />
          <span>Interruption Signals</span>
        </div>

        <div className="nav-item">
          <MessageSquare size={18} />
          <span>Activity Stream</span>
        </div>

        <div className="sidebar-bottom">

          <div className="system-card">
            <div className="system-heading">
              <span className="status-dot" />
              System status
            </div>

            <p>Dashboard connected to API</p>

            <span>CogniStream · Development</span>
          </div>

          <div className="sidebar-footer">
            COGNISTREAM © 2026
          </div>

        </div>
      </aside>

      {/* MAIN CONTENT */}
      <main className="main-content">

        {/* HEADER */}
        <header className="topbar">

          <div>
            <div className="breadcrumb">
              Workspace / Overview
            </div>

            <h1>Developer Activity Overview</h1>

            <p className="page-subtitle">
              Understand team activity and potential communication
              interruptions.
            </p>
          </div>

          <div className="topbar-actions">

            <div className="live-indicator">
              <span className="status-dot" />
              Live data
            </div>

            <button
              className="refresh-button"
              onClick={fetchDashboard}
              disabled={loading}
            >
              <RefreshCw
                size={16}
                className={loading ? "spin" : ""}
              />
              Refresh
            </button>

          </div>
        </header>

        {/* ERROR MESSAGE */}
        {error && (
          <div className="error-banner">
            <AlertTriangle size={18} />
            {error}
          </div>
        )}

        {/* KPI SECTION */}
        <section className="section-block">

          <div className="section-heading">

            <div>
              <h2>Activity snapshot</h2>
              <p>
                Key metrics from your developer activity data.
              </p>
            </div>

            <span className="updated-text">
              {lastUpdated
                ? `Updated ${lastUpdated.toLocaleTimeString()}`
                : "Waiting for data"}
            </span>

          </div>

          <div className="kpi-grid">

            {kpis.map((item) => {
              const Icon = item.icon;

              return (
                <div className="kpi-card" key={item.label}>

                  <div className="kpi-top">
                    <span>{item.label}</span>

                    <div className={`kpi-icon ${item.color}`}>
                      <Icon size={19} />
                    </div>
                  </div>

                  <div className="kpi-value">
                    {loading ? "..." : item.value}
                  </div>

                  <div className="kpi-detail">
                    {item.detail}
                  </div>

                </div>
              );
            })}

          </div>
        </section>

        {/* ANALYTICS */}
        <section className="analytics-grid">

          {/* DEVELOPER CHART */}
          <div className="panel chart-panel">

            <div className="panel-heading">

              <div>
                <h2>Developer activity</h2>
                <p>
                  GitHub and Slack events by developer.
                </p>
              </div>

              <span className="panel-tag">
                BY DEVELOPER
              </span>

            </div>

            <div className="chart-area">

              {chartData.length > 0 ? (

                <ResponsiveContainer width="100%" height="100%">

                  <BarChart
                    data={chartData}
                    margin={{
                      top: 15,
                      right: 10,
                      left: -18,
                      bottom: 5,
                    }}
                  >

                    <CartesianGrid
                      strokeDasharray="3 3"
                      stroke="#252b3a"
                      vertical={false}
                    />

                    <XAxis
                    dataKey="name"
                    stroke="#8992a8"
                    tickLine={false}
                    axisLine={false}
                    tickMargin={10}
                    interval={0}
                    tickFormatter={(value) => value.replace("DEV", "DEV ")}
                    />
                    <YAxis
                      stroke="#8992a8"
                      tickLine={false}
                      axisLine={false}
                      allowDecimals={false}
                    />

                    <Tooltip
                      contentStyle={{
                        background: "#171d2b",
                        border: "1px solid #30394b",
                        borderRadius: "10px",
                        color: "#fff",
                      }}
                    />

                    <Legend />

                    <Bar
                      dataKey="GitHub"
                      fill="#8b7cff"
                      radius={[5, 5, 0, 0]}
                    />

                    <Bar
                      dataKey="Slack"
                      fill="#35c7a0"
                      radius={[5, 5, 0, 0]}
                    />

                  </BarChart>

                </ResponsiveContainer>

              ) : (

                <div className="empty-state">
                  {loading
                    ? "Loading chart..."
                    : "No developer data available"}
                </div>

              )}

            </div>
          </div>

          {/* INTERRUPTION SIGNALS */}
          <div className="panel signal-panel">

            <div className="panel-heading">

              <div>
                <h2>Interruption signals</h2>
                <p>
                  Potential Slack signals by developer.
                </p>
              </div>

              <div className="signal-icon">
                <Zap size={19} />
              </div>

            </div>

            <div className="signal-total">

              <span>{totalSignals}</span>

              <small>
                Potential signals recorded
              </small>

            </div>

            <div className="signal-list">

              {interruptions.map((item) => {

                const percentage =
                  totalSignals > 0
                    ? (Number(item.interruption_signals) /
                        totalSignals) *
                      100
                    : 0;

                return (
                  <div
                    className="signal-row"
                    key={item.developer_id}
                  >

                    <div className="signal-row-top">

                      <span>{item.developer_id}</span>

                      <strong>
                        {item.interruption_signals}
                      </strong>

                    </div>

                    <div className="progress-track">

                      <div
                        className="progress-fill"
                        style={{
                          width: `${percentage}%`,
                        }}
                      />

                    </div>

                    <small>
                      {item.messages} messages ·{" "}
                      {item.total_slack_events} Slack events
                    </small>

                  </div>
                );
              })}

              {!loading && interruptions.length === 0 && (
                <div className="empty-state">
                  No signal data available.
                </div>
              )}

            </div>

            <div className="signal-note">
              <AlertTriangle size={14} />
              Signals do not confirm actual interruptions or cognitive load.
            </div>

          </div>

        </section>

        {/* ADVANCED INTERRUPTION ANALYTICS */}
        <section className="section-block advanced-section">
          <div className="section-heading">
            <div>
              <h2>Advanced interruption analytics</h2>
              <p>Communication patterns and candidate interruption windows from synthetic activity data.</p>
            </div>
            <span className="panel-tag">LAST 30 DAYS · UTC</span>
          </div>

          <div className="analytics-grid advanced-grid">
            <div className="panel chart-panel">
              <div className="panel-heading"><div><h2>Daily activity trend</h2><p>GitHub and Slack events by day.</p></div></div>
              <div className="chart-area">
                {dailyAnalytics.length ? <ResponsiveContainer width="100%" height="100%">
                  <AreaChart data={dailyAnalytics}>
                    <CartesianGrid strokeDasharray="3 3" stroke="#252b3a" vertical={false} />
                    <XAxis dataKey="date" stroke="#8992a8" tickLine={false} axisLine={false} tick={{fontSize: 10}} />
                    <YAxis stroke="#8992a8" tickLine={false} axisLine={false} allowDecimals={false} />
                    <Tooltip contentStyle={{background:"#171d2b",border:"1px solid #30394b",borderRadius:10,color:"#fff"}} />
                    <Legend />
                    <Area type="monotone" dataKey="github_events" name="GitHub" stroke="#8b7cff" fill="#8b7cff" fillOpacity={0.16} />
                    <Area type="monotone" dataKey="slack_events" name="Slack" stroke="#35c7a0" fill="#35c7a0" fillOpacity={0.13} />
                  </AreaChart>
                </ResponsiveContainer> : <div className="empty-state">No daily analytics available.</div>}
              </div>
            </div>

            <div className="panel chart-panel">
              <div className="panel-heading"><div><h2>Slack activity by hour</h2><p>UTC distribution of messages, mentions and notifications.</p></div></div>
              <div className="chart-area">
                {hourlyAnalytics.length ? <ResponsiveContainer width="100%" height="100%">
                  <BarChart data={hourlyAnalytics}>
                    <CartesianGrid strokeDasharray="3 3" stroke="#252b3a" vertical={false} />
                    <XAxis dataKey="hour" stroke="#8992a8" tickLine={false} axisLine={false} tickFormatter={(v) => `${String(v).padStart(2,"0")}:00`} />
                    <YAxis stroke="#8992a8" tickLine={false} axisLine={false} allowDecimals={false} />
                    <Tooltip contentStyle={{background:"#171d2b",border:"1px solid #30394b",borderRadius:10,color:"#fff"}} />
                    <Legend />
                    <Bar dataKey="messages" stackId="slack" fill="#35c7a0" />
                    <Bar dataKey="mentions" stackId="slack" fill="#8b7cff" />
                    <Bar dataKey="notifications" stackId="slack" fill="#e6a85c" />
                  </BarChart>
                </ResponsiveContainer> : <div className="empty-state">No hourly analytics available.</div>}
              </div>
            </div>
          </div>

          <div className="panel burst-panel">
            <div className="panel-heading"><div><h2>Potential communication bursts</h2><p>Developer windows containing at least three Slack events in 30 minutes.</p></div><span className="panel-tag">{bursts.length} WINDOWS</span></div>
            <div className="table-wrapper">
              <table><thead><tr><th>Developer</th><th>Window start (UTC)</th><th>Slack events</th><th>Messages</th><th>Mentions</th><th>Notifications</th></tr></thead>
                <tbody>{bursts.slice(0,10).map((burst, index) => <tr key={`${burst.developer_id}-${burst.window_start}-${index}`}><td><strong>{burst.developer_id}</strong></td><td>{String(burst.window_start).replace("T"," ").slice(0,19)}</td><td>{burst.slack_events}</td><td>{burst.messages}</td><td>{burst.mentions}</td><td>{burst.notifications}</td></tr>)}</tbody>
              </table>
              {!loading && bursts.length === 0 && <div className="empty-state">No communication bursts match the current threshold.</div>}
            </div>
            <div className="signal-note"><AlertTriangle size={14} />A burst is a candidate interruption window, not evidence that a developer was interrupted or lost focus.</div>
          </div>
        </section>

        {/* DEVELOPER TABLE */}
        <section className="panel developer-panel">

          <div className="panel-heading">

            <div>
              <h2>Developer breakdown</h2>
              <p>
                Individual contribution across connected sources.
              </p>
            </div>

            <span className="panel-tag">
              {developers.length} DEVELOPERS
            </span>

          </div>

          <div className="table-wrapper">

            <table>

              <thead>
                <tr>
                  <th>Developer</th>
                  <th>Total events</th>
                  <th>GitHub</th>
                  <th>Slack</th>
                  <th>Potential signals</th>
                </tr>
              </thead>

              <tbody>

                {developers.map((dev) => (

                  <tr key={dev.developer_id}>

                    <td>
                      <div className="developer-cell">

                        <div className="avatar">
                          {dev.developer_id?.replace("DEV", "")}
                          </div>

                        <strong>{dev.developer_id}</strong>

                      </div>
                    </td>

                    <td>{dev.total_events}</td>

                    <td>
                      <span className="source-pill GitBranch-pill">
                        <GitBranch size={13} />
                        {dev.github_events}
                      </span>
                    </td>

                    <td>
                      <span className="source-pill slack-pill">
                        <MessageSquare size={13} />
                        {dev.slack_events}
                      </span>
                    </td>

                    <td>
                      <span className="signal-count">
                        {dev.interruption_signals}
                      </span>
                    </td>

                  </tr>

                ))}

              </tbody>

            </table>

            {!loading && developers.length === 0 && (
              <div className="empty-state">
                No developer records found.
              </div>
            )}

          </div>
        </section>

        {/* ACTIVITY STREAM */}
        <section className="panel activity-panel">

          <div className="panel-heading activity-heading">

            <div>
              <h2>Recent activity</h2>
              <p>
                Events collected from GitHub and Slack.
              </p>
            </div>

            <span className="panel-tag">
              {filteredActivities.length} EVENTS
            </span>

          </div>

          {/* SEARCH AND FILTER */}
          <div className="activity-controls">

            <div className="search-box">

              <Search size={16} />

              <input
                type="text"
                placeholder="Search events or developers..."
                value={search}
                onChange={(e) =>
                  setSearch(e.target.value)
                }
              />

            </div>

            <div className="filter-buttons">

              {["all", "github", "slack"].map((source) => (

                <button
                  key={source}
                  className={
                    filter === source
                      ? "filter-active"
                      : ""
                  }
                  onClick={() => setFilter(source)}
                >
                  {source === "all"
                    ? "All sources"
                    : source === "github"
                      ? "GitHub"
                      : "Slack"}
                </button>

              ))}

            </div>

          </div>

          {/* ACTIVITY ITEMS */}
          <div className="activity-list">

            {filteredActivities.map((event) => {

              const isGitHub =
                event.source?.toLowerCase() === "github";

              return (
                <div
                  className="activity-item"
                  key={event.event_id}
                >

                  <div
                    className={`activity-icon ${
                      isGitHub
                        ? "activity-GitBranch"
                        : "activity-slack"
                    }`}
                  >
                    {eventIcon(event.event_type)}
                  </div>

                  <div className="activity-description">

                    <div className="activity-title">

                      <strong>
                        {event.description || event.event_type}
                      </strong>

                      <span
                        className={`event-badge ${
                          isGitHub
                            ? "GitBranch-badge"
                            : "slack-badge"
                        }`}
                      >
                        {event.source}
                      </span>

                    </div>

                    <p>
                      {event.developer_id} ·{" "}
                      {event.event_type} ·{" "}
                      {event.context}
                    </p>

                  </div>

                  <div className="activity-time">
                    {formatDate(event.timestamp)}
                  </div>

                </div>
              );
            })}

            {!loading && filteredActivities.length === 0 && (
              <div className="empty-state">
                No events match your search or filter.
              </div>
            )}

          </div>
        </section>

        {/* FOOTER */}
        <footer className="main-footer">

          <span>
            CogniStream · Developer Flow-State Analytics
          </span>

          <span>
            {lastUpdated
              ? `Last synced ${lastUpdated.toLocaleTimeString()}`
              : "Not synced yet"}
          </span>

        </footer>

      </main>
    </div>
  );
}

export default App;
