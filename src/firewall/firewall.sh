#!/bin/bash
set -e

sysctl -w net.ipv4.ip_forward=1 || true
/usr/sbin/rsyslogd

iptables -F
iptables -t nat -F

iptables -t nat -A PREROUTING -p tcp --dport 80 -j DNAT --to-destination 172.20.0.10:8080
iptables -t nat -A PREROUTING -p tcp --dport 2222 -j DNAT --to-destination 172.20.0.70:22
iptables -t nat -A POSTROUTING -j MASQUERADE

iptables -A FORWARD -m state --state ESTABLISHED,RELATED -j ACCEPT
iptables -A FORWARD -p tcp -d 172.20.0.10 --dport 8080 -j ACCEPT
iptables -A FORWARD -p tcp -d 172.20.0.70 --dport 22 -j ACCEPT

iptables -A FORWARD -j LOG --log-prefix "FW-FORWARD: " --log-level 4
iptables -A INPUT -j LOG --log-prefix "FW-INPUT: " --log-level 4
iptables -A OUTPUT -j LOG --log-prefix "FW-OUTPUT: " --log-level 4

tail -f /dev/null
