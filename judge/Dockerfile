# CodeForge judge image: Node.js server + Python 3, g++ (C++17), OpenJDK 17, Node.js
FROM node:22-bookworm-slim

RUN apt-get update \
 && apt-get install -y --no-install-recommends \
      python3 g++ openjdk-17-jdk-headless time procps iptables util-linux \
 && rm -rf /var/lib/apt/lists/*

# One unprivileged user per concurrency slot so concurrent jobs cannot see or signal each other.
RUN for i in 0 1 2 3 4 5 6 7; do \
      uid=$((1500 + i)); groupadd -g $uid runner$i && useradd -M -d /nonexistent -s /usr/sbin/nologin -u $uid -g $uid runner$i; \
    done

WORKDIR /srv
COPY server.mjs entrypoint.sh ./
RUN chmod 0755 entrypoint.sh && chmod 0644 server.mjs

ENV NODE_ENV=production JUDGE_PORT=2358
EXPOSE 2358
ENTRYPOINT ["/srv/entrypoint.sh"]
