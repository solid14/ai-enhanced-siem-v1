FROM ubuntu:22.04
RUN apt-get update && \
    DEBIAN_FRONTEND=noninteractive apt-get install -y iproute2 iptables rsyslog && \
    rm -rf /var/lib/apt/lists/*
COPY rsyslog.conf /etc/rsyslog.d/50-forward-ai.conf
COPY firewall.sh /firewall.sh
RUN chmod +x /firewall.sh
CMD ["/firewall.sh"]
