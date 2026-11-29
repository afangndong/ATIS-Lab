#!/bin/sh
set -e
install -d -o deploy -g deploy -m 0700 /home/deploy/.ssh
install -o deploy -g deploy -m 0600 /run/lab/deploy_key.pub /home/deploy/.ssh/authorized_keys
ssh-keygen -A
# Nach einem Neustart des Containers die Anwendung wieder starten.
if [ -x /opt/atis-demo/bin/appctl ] && [ -e /opt/atis-demo/current ]; then
    rm -f /opt/atis-demo/shared/app.pid
    su deploy -c '/opt/atis-demo/bin/appctl start'
fi
exec /usr/sbin/sshd -D -e -o PasswordAuthentication=no -o PermitRootLogin=no
