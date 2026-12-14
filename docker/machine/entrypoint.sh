#!/bin/sh
set -e
if [ -z "$SSH_PUBLIC_KEY" ]; then
    echo "Erreur : la variable SSH_PUBLIC_KEY est vide ou absente." >&2
    exit 1
fi

printf '%s\n' "$SSH_PUBLIC_KEY" > /home/minicloud/.ssh/authorized_keys
chmod 600 /home/minicloud/.ssh/authorized_keys
chown minicloud:minicloud /home/minicloud/.ssh/authorized_keys

ssh-keygen -A
mkdir -p /run/sshd

exec /usr/sbin/sshd -D -e
