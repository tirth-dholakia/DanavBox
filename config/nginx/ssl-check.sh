#!/bin/sh
# Runs when the nginx container starts, after vhost.conf has been filled in.
# Without a certificate nginx would refuse to start, so serve HTTP only.
if [ ! -s /etc/nginx/certs/wildcard.pem ] || [ ! -s /etc/nginx/certs/wildcard-key.pem ]; then
    echo "DanavBox: no certificate yet, serving HTTP only. Run: ./danav ssl"
    sed -i '/# needs-cert$/d' /etc/nginx/conf.d/default.conf
fi
