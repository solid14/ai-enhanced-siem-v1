# Methodology

## System Design

The system follows a 5-layer architecture deployed entirely using Docker containers on a single host.

**Layer 1 - Network Boundary:** An iptables-based firewall container handles NAT routing and packet logging. All forwarded, input, and output traffic is logged with distinct prefixes and sent to the AI engine via rsyslog.

**Layer 2 - Application Security:** OWASP ModSecurity CRS running on Nginx acts as a Web Application Firewall (WAF) in blocking mode, preventing SQLi, XSS, and RCE attacks.

**Layer 3 - Application Services:** A Flask web application with MySQL backend provides login, registration, comments, and file upload functionality. A Linux host with SSH provides OS-level log generation.

**Layer 4 - AI Enrichment Engine:** A custom Python engine intercepts raw syslog messages from all upstream components. Worker threads send each log to an LLM API with a SOC-analyst prompt and receive structured JSON responses.

**Layer 5 - SIEM Stack:** Logstash receives enriched JSON via HTTP, indexes it into Elasticsearch, and Kibana provides the visualization dashboard.

## Data Flow

1. A security event occurs (failed login, SQL injection attempt, sudo command, etc.)
2. The source component sends the raw log via syslog UDP to the AI Engine on port 514
3. The AI Engine constructs a SOC prompt and sends it to the LLM API
4. The API returns structured JSON with summary, severity, source, destination, signature, and recommendation
5. The enriched JSON is forwarded to Logstash via HTTP POST
6. Logstash indexes the data into Elasticsearch
7. The analyst views the enriched event in Kibana

## Attack Simulation

Four attack scenarios were tested:

1. **Brute Force Attack** using Hydra against SSH
2. **SQL Injection** through the WAF using crafted HTTP requests
3. **Sudo Privilege Escalation** on the Linux host
4. **Malicious File Upload** through the Flask web application

All four scenarios were correctly classified and enriched by the AI engine with appropriate severity ratings and actionable recommendations.
