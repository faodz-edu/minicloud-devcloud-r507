FROM debian:trixie-slim

RUN apt-get update && \
    apt-get install -y --no-install-recommends openssh-server procps && \
    rm -rf /var/lib/apt/lists/*

RUN rm -f /etc/ssh/ssh_host_*

RUN useradd -m -s /bin/bash minicloud && \
    usermod -p '*' minicloud

RUN mkdir -p /home/minicloud/.ssh && \
    chmod 700 /home/minicloud/.ssh && \
    chown minicloud:minicloud /home/minicloud/.ssh

COPY sshd_minicloud.conf /etc/ssh/sshd_config.d/10-minicloud.conf
COPY --chmod=755 entrypoint.sh /entrypoint.sh

EXPOSE 22

ENTRYPOINT ["/entrypoint.sh"]
