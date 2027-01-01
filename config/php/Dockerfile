# syntax=docker/dockerfile:1
# Builds every DanavBox PHP version: 7.4, 8.1, 8.2, 8.3 and 8.4.
ARG DANAV_PHP_VERSION=8.4
ARG DANAV_NODE_VERSION=lts

FROM node:${DANAV_NODE_VERSION}-slim AS node
# pnpm is one program that does not need Node.js itself, so it works with every version a
# project picks. npm adds four more copies of it under other names, which are left out.
RUN npm install --global pnpm@12 \
    && cd /usr/local/lib/node_modules/pnpm \
    && rm -rf node_modules pn pnx pnpx

FROM composer:2 AS composer
FROM mlocati/php-extension-installer:2 AS installer

FROM php:${DANAV_PHP_VERSION}-fpm

# PHP 7.4 images use Debian 11, whose packages have moved to Debian's archive.
RUN if grep -q bullseye /etc/os-release; then \
        printf 'deb http://archive.debian.org/%s main\n' \
            'debian bullseye' 'debian-security bullseye-security' \
            > /etc/apt/sources.list; \
    fi

RUN apt-get update \
    && apt-get install -y --no-install-recommends git less unzip

# Handles the differences between PHP versions: system libraries, gd's configure
# flags, and the newest redis release that still supports each version.
# mysqli is included because WordPress needs it.
COPY --from=installer /usr/bin/install-php-extensions /usr/local/bin/
# The newest mongodb releases have dropped 7.4 and 8.1, so those two get the last that fits.
RUN case "$PHP_VERSION" in \
        7.4.*) mongodb=mongodb-1.20.1 ;; \
        8.1.*) mongodb=mongodb-2.5.11 ;; \
        *) mongodb=mongodb ;; \
    esac \
    && install-php-extensions \
        bcmath exif gd intl mbstring memcached "$mongodb" mysqli opcache pcntl pdo_mysql pdo_pgsql redis zip

COPY --from=composer /usr/bin/composer /usr/local/bin/composer

# Built in but not switched on: `danav xdebug on` does that. Xdebug 3.1 is the
# last series for PHP 7.4.
RUN case "$PHP_VERSION" in \
        7.4.*) xdebug=xdebug-3.1.6 ;; \
        *) xdebug=xdebug ;; \
    esac \
    && IPE_DONT_ENABLE=1 install-php-extensions "$xdebug" \
    && ! php -m | grep -qi xdebug \
    && php -d zend_extension=xdebug -v | grep Xdebug

# fnm downloads the other Node.js versions that projects ask for.
ARG FNM_VERSION=1.39.0
RUN case "$(uname -m)" in \
        x86_64) file=fnm-linux sum=7807664f39d39fc518da1c35ba0181e4b3267603c4b1dedeb4b5fc6ae440a224 ;; \
        aarch64) file=fnm-arm64 sum=4eaff58b2c5bf30d0934027572dd0b5bbb60d2a1af309230b53662d4b1d45599 ;; \
        *) echo "fnm has no download for $(uname -m)"; exit 1 ;; \
    esac \
    && curl -fsSL --retry 3 -o /tmp/fnm.zip \
        "https://github.com/Schniz/fnm/releases/download/v${FNM_VERSION}/${file}.zip" \
    && echo "$sum  /tmp/fnm.zip" | sha256sum -c - \
    && unzip -q /tmp/fnm.zip -d /usr/local/bin \
    && chmod 755 /usr/local/bin/fnm \
    && rm /tmp/fnm.zip

# The default Node.js version. It is part of the image, and data/fnm only holds the others,
# so a new DANAV_NODE_VERSION is never hidden by files from before.
COPY --from=node /usr/local/bin/node /usr/local/bin/node
COPY --from=node /usr/local/lib/node_modules /usr/local/lib/node_modules
RUN ln -s ../lib/node_modules/npm/bin/npm-cli.js /usr/local/bin/npm \
    && ln -s ../lib/node_modules/npm/bin/npx-cli.js /usr/local/bin/npx \
    && ln -s ../lib/node_modules/pnpm/pnpm /usr/local/bin/pnpm \
    && node --version && npm --version && pnpm --version && fnm --version

# pnpm links packages into projects instead of copying them, which only works when its store
# is on the same mount as the projects.
ENV FNM_DIR=/opt/fnm \
    pnpm_config_store_dir=/var/www/.pnpm-store

# Lets running requests finish (for up to 5 seconds) when PHP-FPM reloads.
RUN printf '[global]\nprocess_control_timeout = 5s\n' \
        > /usr/local/etc/php-fpm.d/zz-danav.conf \
    && php-fpm --test

# Same user and group IDs as the host, so new files belong to you, not root.
ARG DANAV_UID=1000
ARG DANAV_GID=1000
RUN groupadd --non-unique --gid "${DANAV_GID}" danav \
    && useradd --non-unique --uid "${DANAV_UID}" --gid "${DANAV_GID}" \
        --create-home --shell /bin/bash danav \
    && install -d -o "${DANAV_UID}" -g "${DANAV_GID}" "$FNM_DIR"

WORKDIR /var/www
USER danav
