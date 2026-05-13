# AI-Enhanced SIEM with LLM Log Enrichment

A containerized Security Information and Event Management (SIEM) system that uses Large Language Models to enrich raw security logs with contextual intelligence in real time.

## Architecture

```
┌──────────────┐  ┌──────────────┐  ┌──────────────┐  ┌──────────────┐
│   Firewall   │  │     WAF      │  │  Flask App   │  │  Linux Host  │
│  (iptables)  │  │ (ModSecurity)│  │   (Python)   │  │   (SSH)      │
└──────┬───────┘  └──────┬───────┘  └──────┬───────┘  └──────┬───────┘
       │                 │                 │                 │
       └────────────┬────┴────────┬────────┘                 │
                    │  syslog UDP 514  │                      │
                    ▼──────────────────▼──────────────────────┘
              ┌─────────────────────────────┐
              │     AI Enrichment Engine     │
              │  (LLM Prompt Engineering)    │
              └──────────────┬──────────────┘
                             │ HTTP POST (JSON)
                             ▼
              ┌─────────────────────────────┐
              │         Logstash            │
              └──────────────┬──────────────┘
                             │
                             ▼
              ┌─────────────────────────────┐
              │       Elasticsearch         │
              └──────────────┬──────────────┘
                             │
                             ▼
              ┌─────────────────────────────┐
              │          Kibana             │
              └─────────────────────────────┘
```

## Results

### Attack Simulation Performance

| Attack Type | Raw Log Context | AI Severity | Correct Classification | Actionable Output |
|---|---|---|---|---|
| Brute Force (SSH) | Minimal syslog entry | 8/10 | Yes | Yes |
| SQL Injection (WAF) | ModSecurity rule IDs only | 9/10 | Yes | Yes |
| Sudo Privilege Escalation | Command denied message | 7/10 | Yes | Yes |
| Malicious File Upload | Filename only | 8/10 | Yes | Yes |

All four attack scenarios were correctly classified with appropriate severity ratings and actionable recommendations generated automatically by the AI engine.

### Comparison with Existing Solutions

| Feature | Traditional SIEM | ML-Based SIEM | Our AI-Enhanced SIEM |
|---|---|---|---|
| Detection Method | Static rules, signatures | Trained classifiers | LLM contextual analysis |
| Enrichment | Basic (GeoIP, DNS) | Feature vectors | Full NL summary + recommendations |
| False Positive Handling | Manual review | Automated scoring | Contextual explanation per alert |
| Deployment Complexity | High (enterprise) | Moderate | Low (Docker Compose) |
| Cost | High ($150K+/year) | Moderate | Low (API costs only) |
| Adaptability | Rule updates needed | Retraining required | Immediate (prompt engineering) |

### SOC Dashboard

![SOC Dashboard](results/figures/soc_dashboard_kibana.png)

### Brute Force Detection (AI Enriched)

![Brute Force AI Result](results/figures/bruteforce_ai_enriched_result.png)

### SQL Injection Detection

![WAF Blocking](results/figures/waf_blocking_sqli.png)

![SQL Injection AI Result](results/figures/sqli_ai_enriched_result.png)

### Privilege Escalation Detection

![Privilege Escalation](results/figures/kibana_privilege_escalation.png)

### System Architecture

![5-Layer Architecture](results/figures/system_architecture_5layers.png)

### Data Flow Pipeline

![Data Flow](results/figures/data_flow_pipeline.png)

### Algorithm Flowchart

![Algorithm](results/figures/algorithm_flowchart.png)

## Reproducibility

To reproduce results:

```bash
git clone https://github.com/yourusername/ai-enhanced-siem.git
cd ai-enhanced-siem
cp .env.example .env
# edit .env and add your OpenAI API key
docker compose up --build
```

Once all containers are running:

| Service | URL / Access |
|---|---|
| Web App (via firewall + WAF) | http://localhost:8080 |
| Kibana (SIEM Dashboard) | http://localhost:5601 |
| Elasticsearch API | http://localhost:9200 |
| Linux Host (SSH) | `ssh demo@localhost -p 2222` (password: `demo123`) |

Generate events by:
1. Attempting failed and successful logins on the web app
2. Submitting SQL injection payloads in login/comment fields
3. SSH into the Linux host and running `sudo ls /root`
4. Uploading files through the web app

Then open Kibana, create an index pattern for `ai-logs-*`, and explore the enriched events.

## Key Contributions

- Designed a 5-layer SIEM architecture with an LLM-based Pre-SIEM enrichment layer
- Achieved correct classification across all tested attack vectors (brute force, SQLi, privilege escalation, malicious upload)
- Provided full natural language contextual intelligence at the point of log ingestion
- Built a fully containerized, reproducible environment using Docker Compose (9 containers)
- Demonstrated significant advantages over traditional SIEM solutions (Splunk, QRadar) in cost, deployment complexity, and contextual enrichment

## Project Structure

```
ai-enhanced-siem/
├── README.md
├── docker-compose.yml
├── .env.example
├── .gitignore
│
├── src/
│   ├── ai/
│   │   ├── Dockerfile
│   │   ├── app.py              (placeholder, source is private)
│   │   └── requirements.txt
│   ├── webapp/
│   │   ├── Dockerfile
│   │   ├── app.py
│   │   ├── requirements.txt
│   │   ├── static/
│   │   │   └── styles.css
│   │   └── templates/
│   │       ├── base.html
│   │       ├── index.html
│   │       ├── login.html
│   │       ├── register.html
│   │       └── dashboard.html
│   ├── firewall/
│   │   ├── Dockerfile
│   │   ├── firewall.sh
│   │   └── rsyslog.conf
│   ├── linuxhost/
│   │   ├── Dockerfile
│   │   ├── entrypoint.sh
│   │   ├── rsyslog.conf
│   │   └── sudoers-demo
│   ├── db/
│   │   └── init.sql
│   └── siem/
│       └── logstash/
│           └── pipeline/
│               └── logstash.conf
│
├── results/
│   ├── figures/
│   │   ├── system_architecture_5layers.png
│   │   ├── algorithm_flowchart.png
│   │   ├── data_flow_pipeline.png
│   │   ├── soc_dashboard_kibana.png
│   │   ├── bruteforce_ai_enriched_result.png
│   │   ├── sqli_ai_enriched_result.png
│   │   ├── waf_blocking_sqli.png
│   │   ├── kibana_privilege_escalation.png
│   │   ├── webapp_login_interface.png
│   │   ├── traditional_siem_architecture.png
│   │   └── siem_log_collection.png
│   └── tables/
│       ├── attack_simulation_results.csv
│       └── comparison_with_related_work.csv
│
└── docs/
    └── methodology.md
```

## Docker Containers

| Container | Image | IP Address | Role |
|---|---|---|---|
| firewall | Ubuntu 22.04 + iptables | 172.20.0.254 | NAT routing, packet logging |
| waf | owasp/modsecurity-crs | 172.20.0.10 | Web Application Firewall |
| webapp | Python 3.11 + Flask | 172.20.0.20 | Vulnerable web application |
| db | MySQL 8.0 | 172.20.0.30 | Application database |
| ai | Python 3.11 + OpenAI | 172.20.0.40 | AI log enrichment engine |
| linuxhost | Ubuntu 22.04 + SSH | 172.20.0.70 | Target host for OS-level attacks |
| elasticsearch | Elastic 8.12.0 | 172.20.0.50 | Log storage and indexing |
| logstash | Elastic 8.12.0 | 172.20.0.55 | Log pipeline |
| kibana | Elastic 8.12.0 | 172.20.0.60 | SIEM dashboard |

## Dataset

- **Source:** Live-generated security events from containerized infrastructure
- **Log Sources:** Firewall (iptables), WAF (ModSecurity), Flask web app, Linux host (SSH/sudo)
- **Format:** Raw syslog (input) transformed to structured JSON (output)
- **Fields:** summary, severity, src, dest, signature, recommendation, raw_log, enriched_at

## Note on AI Engine

The AI enrichment engine source code (`src/ai/app.py`) is not included in this public repository. The placeholder file describes what the engine does. Contact the repository owner for access to the private implementation.

## Author

Mohammed Alenizi (461107525)
Majmaah University, College of Sciences and Humanities in Rumah
Supervisor: Dr. Fayez Alharbi
