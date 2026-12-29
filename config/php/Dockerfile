# syntax=docker/dockerfile:1
# Builds every DanavBox PHP version: 7.4, 8.2, 8.3 and 8.4.
ARG DANAV_PHP_VERSION=8.4
ARG DANAV_NODE_VERSION=lts

FROM node:${DANAV_NODE_VERSION}-slim AS node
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
RUN install-php-extensions \
        bcmath exif gd intl mbstring mysqli opcache pcntl pdo_mysql pdo_pgsql redis zip

COPY --from=composer /usr/bin/composer /usr/local/bin/composer

COPY --from=node /usr/local/bin/node /usr/local/bin/node
COPY --from=node /usr/local/lib/node_modules /usr/local/lib/node_modules
RUN ln -s ../lib/node_modules/npm/bin/npm-cli.js /usr/local/bin/npm \
    && ln -s ../lib/node_modules/npm/bin/npx-cli.js /usr/local/bin/npx \
    && node --version && npm --version

# Built in but not switched on: `danav xdebug on` does that. Xdebug 3.1 is the
# last series for PHP 7.4.
RUN case "$PHP_VERSION" in \
        7.4.*) xdebug=xdebug-3.1.6 ;; \
        *) xdebug=xdebug ;; \
    esac \
    && IPE_DONT_ENABLE=1 install-php-extensions "$xdebug" \
    && ! php -m | grep -qi xdebug \
    && php -d zend_extension=xdebug -v | grep Xdebug

# Lets running requests finish (for up to 5 seconds) when PHP-FPM reloads.
RUN printf '[global]\nprocess_control_timeout = 5s\n' \
        > /usr/local/etc/php-fpm.d/zz-danav.conf \
    && php-fpm --test

# Same user and group IDs as the host, so new files belong to you, not root.
ARG DANAV_UID=1000
ARG DANAV_GID=1000
RUN groupadd --non-unique --gid "${DANAV_GID}" danav \
    && useradd --non-unique --uid "${DANAV_UID}" --gid "${DANAV_GID}" \
        --create-home --shell /bin/bash danav

WORKDIR /var/www
USER danav
