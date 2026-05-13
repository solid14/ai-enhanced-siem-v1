FROM ubuntu:22.04
RUN apt-get update && \
    DEBIAN_FRONTEND=noninteractive apt-get install -y openssh-server rsyslog sudo && \
    rm -rf /var/lib/apt/lists/* && \
    mkdir -p /var/run/sshd
RUN echo 'root:rootpassword' | chpasswd
RUN useradd -m demo && echo 'demo:demo123' | chpasswd && usermod -aG sudo demo
RUN sed -i 's/#PasswordAuthentication yes/PasswordAuthentication yes/' /etc/ssh/sshd_config && \
    sed -i 's/#PermitRootLogin prohibit-password/PermitRootLogin yes/' /etc/ssh/sshd_config
COPY rsyslog.conf /etc/rsyslog.d/50-forward-ai.conf
COPY sudoers-demo /etc/sudoers.d/demo
RUN chmod 440 /etc/sudoers.d/demo
COPY entrypoint.sh /entrypoint.sh
RUN chmod +x /entrypoint.sh
EXPOSE 22
CMD ["/entrypoint.sh"]
