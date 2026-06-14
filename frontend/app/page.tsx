"use client";

import { FormEvent, useEffect, useState } from "react";

type Company = {
  id: number;
  ticker: string;
  name: string;
  cik: string;
  is_active: boolean;
  created_at: string;
};

type Filing = {
  id: number;
  company_id: number;
  form_type: string;
  accession_number: string;
  filing_date: string | null;
  report_date: string | null;
  primary_document: string;
  filing_url: string;
  status: string;
  created_at: string;
};

type Report = {
  id: number;
  filing_id: number;
  title: string;
  summary: string;
  markdown: string;
  created_at: string;
};

type Metric = {
  id: number;
  filing_id: number;
  metric_name: string;
  display_name: string;
  value: string;
  unit: string | null;
  period_start: string | null;
  period_end: string | null;
  source: string;
};

const API_BASE_URL =
  process.env.NEXT_PUBLIC_API_BASE_URL?.replace(/\/$/, "") ?? "http://127.0.0.1:8000";

const formOptions = ["10-Q", "10-K", "8-K"];

async function apiRequest<T>(path: string, init?: RequestInit): Promise<T> {
  const response = await fetch(`${API_BASE_URL}${path}`, {
    ...init,
    headers: {
      "Content-Type": "application/json",
      ...(init?.headers ?? {})
    },
    cache: "no-store"
  });

  if (!response.ok) {
    const message = await response.text();
    throw new Error(message || "Request failed");
  }

  return (await response.json()) as T;
}

export default function HomePage() {
  const [ticker, setTicker] = useState("NVDA");
  const [newTicker, setNewTicker] = useState("");
  const [selectedForms, setSelectedForms] = useState<string[]>(["10-Q", "10-K"]);
  const [companies, setCompanies] = useState<Company[]>([]);
  const [filings, setFilings] = useState<Filing[]>([]);
  const [reports, setReports] = useState<Report[]>([]);
  const [activeReport, setActiveReport] = useState<Report | null>(null);
  const [activeMetrics, setActiveMetrics] = useState<Metric[]>([]);
  const [message, setMessage] = useState<string>("准备好抓取最新财报。");
  const [error, setError] = useState<string>("");
  const [isLoading, setIsLoading] = useState(false);

  useEffect(() => {
    void refreshAll();
  }, []);

  async function refreshAll() {
    try {
      const [companiesData, filingsData, reportsData] = await Promise.all([
        apiRequest<Company[]>("/companies"),
        apiRequest<Filing[]>("/filings"),
        apiRequest<Report[]>("/reports")
      ]);
      setCompanies(companiesData);
      setFilings(filingsData);
      setReports(reportsData);
      setActiveReport((current) => current ?? reportsData[0] ?? null);
      if (companiesData[0]?.ticker) {
        setTicker((current) => current || companiesData[0].ticker);
      }
    } catch (requestError) {
      setError(
        requestError instanceof Error
          ? requestError.message
          : "暂时无法连接后端，请先启动 FastAPI 服务。"
      );
    }
  }

  async function handleAddTicker(event: FormEvent<HTMLFormElement>) {
    event.preventDefault();
    if (!newTicker.trim()) {
      return;
    }

    setIsLoading(true);
    setError("");
    try {
      const company = await apiRequest<Company>("/companies/watchlist", {
        method: "POST",
        body: JSON.stringify({ ticker: newTicker.trim().toUpperCase() })
      });
      setMessage(`已加入 watchlist：${company.ticker} · ${company.name}`);
      setNewTicker("");
      await refreshAll();
    } catch (requestError) {
      setError(requestError instanceof Error ? requestError.message : "添加公司失败");
    } finally {
      setIsLoading(false);
    }
  }

  async function handleFetchFiling() {
    if (!ticker.trim()) {
      return;
    }

    setIsLoading(true);
    setError("");
    try {
      const query = new URLSearchParams({ ticker: ticker.trim().toUpperCase() });
      selectedForms.forEach((item) => query.append("form_types", item));
      const result = await apiRequest<{
        filing: Filing;
        excerpt: string | null;
        matched_form_types: string[];
        metrics: Metric[];
      }>(`/filings/fetch?${query.toString()}`, { method: "POST" });
      setMessage(`已抓取 ${ticker.toUpperCase()} 的最新 ${result.filing.form_type}。`);
      setActiveMetrics(result.metrics);
      await refreshAll();
    } catch (requestError) {
      setError(requestError instanceof Error ? requestError.message : "抓取财报失败");
    } finally {
      setIsLoading(false);
    }
  }

  async function handleAnalyze(filingId: number) {
    setIsLoading(true);
    setError("");
    try {
      const report = await apiRequest<{
        report_id: number;
        title: string;
        summary: string;
        markdown: string;
        metrics: Metric[];
      }>(`/filings/${filingId}/analyze`, { method: "POST" });
      setMessage(`已生成报告：${report.title}`);
      setActiveMetrics(report.metrics);
      await refreshAll();
      const freshReport = await apiRequest<Report>(`/reports/${report.report_id}`);
      setActiveReport(freshReport);
    } catch (requestError) {
      setError(requestError instanceof Error ? requestError.message : "生成报告失败");
    } finally {
      setIsLoading(false);
    }
  }

  function toggleFormType(formType: string) {
    setSelectedForms((current) =>
      current.includes(formType) ? current.filter((item) => item !== formType) : [...current, formType]
    );
  }

  return (
    <main className="page-shell">
      <div className="dashboard">
        <section className="hero">
          <article className="card hero-card">
            <span className="eyebrow">AI Financial Report Agent</span>
            <h1>把 SEC 财报抓下来，再变成一眼能看懂的中文总结。</h1>
            <p>
              这一版已经把 watchlist、财报抓取、财报类型选择和摘要报告串起来了。
              你可以先抓最新的 10-Q / 10-K，后续我们再继续接入 XBRL 指标、AI 深度分析和趋势图表。
            </p>
            <div className="hero-metrics">
              <div className="metric">
                <label>Watchlist</label>
                <strong>{companies.length}</strong>
              </div>
              <div className="metric">
                <label>Filings</label>
                <strong>{filings.length}</strong>
              </div>
              <div className="metric">
                <label>Reports</label>
                <strong>{reports.length}</strong>
              </div>
            </div>
          </article>

          <aside className="card side-card">
            <h2>本轮 MVP 已支持</h2>
            <div className="pill-row">
              <span className="pill">Watchlist 管理</span>
              <span className="pill">财报类型可选</span>
              <span className="pill">财报正文抓取</span>
              <span className="pill">摘要报告生成</span>
            </div>
            <div className="stack">
              <div>
                <div className="tiny muted">建议流程</div>
                <strong>1. 加公司 2. 选财报类型 3. 抓取 4. 生成报告</strong>
              </div>
              <div>
                <div className="tiny muted">后续增强</div>
                <strong>XBRL 指标、图表、对比分析、OpenAI 精读</strong>
              </div>
            </div>
            {message ? <div className="message message-info">{message}</div> : null}
            {error ? <div className="message message-error">{error}</div> : null}
          </aside>
        </section>

        <section className="grid">
          <article className="card section-card">
            <h2>Watchlist</h2>
            <form className="form-stack" onSubmit={handleAddTicker}>
              <label className="field-label">
                添加股票代码
                <input
                  className="input"
                  value={newTicker}
                  onChange={(event) => setNewTicker(event.target.value)}
                  placeholder="例如 AAPL / NVDA / MSFT"
                />
              </label>
              <div className="button-row">
                <button className="button button-primary" type="submit" disabled={isLoading}>
                  添加公司
                </button>
                <button className="button button-secondary" type="button" onClick={() => void refreshAll()}>
                  刷新列表
                </button>
              </div>
            </form>
            <div className="list">
              {companies.length === 0 ? (
                <div className="list-item muted">还没有公司，先加一个 ticker 开始。</div>
              ) : (
                companies.map((company) => (
                  <div className="list-item" key={company.id}>
                    <header>
                      <strong>{company.ticker}</strong>
                      <span className="pill">{company.cik}</span>
                    </header>
                    <div>{company.name}</div>
                  </div>
                ))
              )}
            </div>
          </article>

          <article className="card section-card">
            <h2>抓取财报</h2>
            <div className="stack">
              <label className="field-label">
                股票代码
                <input
                  className="input"
                  value={ticker}
                  onChange={(event) => setTicker(event.target.value)}
                  placeholder="输入 ticker"
                />
              </label>
              <div className="field-label">
                财报类型
                <div className="checkbox-grid">
                  {formOptions.map((option) => (
                    <label className="checkbox-pill" key={option}>
                      <input
                        type="checkbox"
                        checked={selectedForms.includes(option)}
                        onChange={() => toggleFormType(option)}
                      />
                      <span>{option}</span>
                    </label>
                  ))}
                </div>
              </div>
              <button
                className="button button-primary"
                type="button"
                disabled={isLoading || selectedForms.length === 0}
                onClick={() => void handleFetchFiling()}
              >
                抓取最新财报
              </button>
              <div className="tiny muted">会按你勾选的优先顺序匹配最新 filing。</div>
            </div>

            <div className="list">
              {filings.length === 0 ? (
                <div className="list-item muted">抓到的 filing 会显示在这里。</div>
              ) : (
                filings.slice(0, 4).map((filing) => (
                  <div className="list-item" key={filing.id}>
                    <header>
                      <strong>{filing.form_type}</strong>
                      <span className={`status status-${filing.status}`}>{filing.status}</span>
                    </header>
                    <div className="tiny muted">披露日期 {filing.filing_date ?? "未知"}</div>
                    <div className="tiny muted">报告期 {filing.report_date ?? "未知"}</div>
                    <div className="button-row" style={{ marginTop: 12 }}>
                      <button
                        className="button button-secondary"
                        type="button"
                        onClick={() => void handleAnalyze(filing.id)}
                        disabled={isLoading}
                      >
                        生成摘要
                      </button>
                      <a className="button button-secondary" href={filing.filing_url} target="_blank">
                        打开原文
                      </a>
                    </div>
                  </div>
                ))
              )}
            </div>
          </article>

          <article className="card section-card">
            <h2>最近报告</h2>
            <div className="list">
              {reports.length === 0 ? (
                <div className="list-item muted">生成后的报告会显示在这里。</div>
              ) : (
                reports.slice(0, 5).map((report) => (
                  <button
                    className="list-item"
                    key={report.id}
                    type="button"
                    onClick={() => setActiveReport(report)}
                    style={{ textAlign: "left", cursor: "pointer" }}
                  >
                    <header>
                      <strong>{report.title}</strong>
                      <span className="pill">#{report.id}</span>
                    </header>
                    <div className="tiny muted">{report.summary}</div>
                  </button>
                ))
              )}
            </div>
            <div className="stack">
              <div className="tiny muted">免费指标卡片</div>
              <div className="pill-row">
                {activeMetrics.length === 0 ? (
                  <span className="pill">抓取 companyfacts 后会显示</span>
                ) : (
                  activeMetrics.map((metric) => (
                    <span className="pill" key={metric.id}>
                      {metric.display_name} {metric.value}
                    </span>
                  ))
                )}
              </div>
            </div>
            <div className="report-box">{activeReport?.markdown ?? "选择一份报告即可查看内容。"}</div>
          </article>
        </section>
      </div>
    </main>
  );
}
