# Simuliert den Linux-Server eines Kunden (SSH + Python).
FROM debian:bookworm-slim
RUN apt-get update \
 && apt-get install -y --no-install-recommends \
      openssh-server python3 python3-venv python3-apt sudo procps curl \
 && rm -rf /var/lib/apt/lists/* \
 && useradd --create-home --shell /bin/bash deploy \
 && echo 'deploy ALL=(ALL) NOPASSWD:ALL' >/etc/sudoers.d/deploy \
 && install -d -o deploy -g deploy -m 0750 /opt/atis-demo \
 && mkdir -p /run/sshd
COPY entrypoint.sh /entrypoint.sh
EXPOSE 22 8000
CMD ["sh", "/entrypoint.sh"]
