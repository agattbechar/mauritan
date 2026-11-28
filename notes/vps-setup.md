# Nocturne II: VPS setup

Run everything below yourself, as root on the VPS. Never paste the root password or a private key into the chat.

The result: one user, `nocturne`, with no sudo. It owns one folder, `/srv/nocturne/site`, and nothing else. GitHub deploys into that folder with a key that can only run rsync into that folder.

---

## 0. Check first, then send me the output

```bash
head -3 /etc/os-release
ss -tlnp | grep -E ':(80|443)\b'
which caddy nginx apache2 docker rsync
```

If something already listens on 80 or 443 (nginx, Docker, anything else), **stop here and send me the output.** Step 3 would collide with it, and I'll adapt the config to sit beside what you already run.

## 1. Create the project user (no sudo)

```bash
adduser --disabled-password --gecos "" nocturne
mkdir -p /srv/nocturne/site
chown -R nocturne:nocturne /srv/nocturne
chmod 755 /srv/nocturne /srv/nocturne/site
install -d -m 700 -o nocturne -g nocturne /home/nocturne/.ssh
touch /home/nocturne/.ssh/authorized_keys
chown nocturne:nocturne /home/nocturne/.ssh/authorized_keys
chmod 600 /home/nocturne/.ssh/authorized_keys
apt-get update && apt-get install -y rsync
```

Do **not** add `nocturne` to the sudo group.

## 2. Keys

**On your own computer**, not the VPS:

```bash
# the deploy key GitHub will use
ssh-keygen -t ed25519 -f nocturne_deploy -N "" -C "nocturne-ci"
```

**On the VPS**, add two lines to `/home/nocturne/.ssh/authorized_keys`:

```text
ssh-ed25519 AAAA...your-own-public-key... you@laptop
restrict,command="/usr/bin/rrsync -wo /srv/nocturne/site" ssh-ed25519 AAAA...contents-of-nocturne_deploy.pub... nocturne-ci
```

- The first line is your personal key. It lets you log in as `nocturne` and work on the box.
- The second line is the deploy key. It's locked down: no shell, no port forwarding, and it can only write into `/srv/nocturne/site`. If GitHub is ever compromised, that one folder is all an attacker gets.
- Check that `/usr/bin/rrsync` exists (`ls /usr/bin/rrsync`). On older systems it's at `/usr/share/doc/rsync/scripts/rrsync`. If so, copy it to `/usr/bin` and make it executable.

## 3. Web server: Caddy

Do this only if nothing was on ports 80 or 443 in step 0.

```bash
apt-get install -y debian-keyring debian-archive-keyring apt-transport-https curl
curl -1sLf 'https://dl.cloudsmith.io/public/caddy/stable/gpg.key' | gpg --dearmor -o /usr/share/keyrings/caddy-stable-archive-keyring.gpg
curl -1sLf 'https://dl.cloudsmith.io/public/caddy/stable/debian.deb.txt' | tee /etc/apt/sources.list.d/caddy-stable.list
apt-get update && apt-get install -y caddy
```

`/etc/caddy/Caddyfile`, with `YOURDOMAIN` replaced:

```caddyfile
YOURDOMAIN {
	root * /srv/nocturne/site
	file_server
	encode zstd gzip
	header {
		-Server
		Referrer-Policy no-referrer
		X-Content-Type-Options nosniff
		Permissions-Policy interest-cohort=()
	}
	@assets path /fonts/* /grain.svg /matte.css
	header @assets Cache-Control "public, max-age=31536000, immutable"
}
```

```bash
systemctl reload caddy
```

- **Privacy:** there's no `log` directive, so Caddy keeps no access log. Nobody, including us, can see who read the page. Removing the `Server` header hides what's running underneath.
- **HTTPS and HTTP/3** are automatic once DNS points at the box. If you run a firewall, open 80/tcp, 443/tcp and 443/udp.

## 4. DNS

Add an **A record** pointing the domain to the VPS's IP. Caddy fetches the certificate by itself the first time someone visits.

## 5. GitHub repo secrets

In the repo, go to Settings → Secrets and variables → Actions and add:

| Secret | Value |
|---|---|
| `DEPLOY_KEY` | contents of the private file `nocturne_deploy` |
| `DEPLOY_HOST` | the VPS IP or hostname |

Then I'll push the workflow file. On every commit, GitHub renders the Quarto source and rsyncs it to `/srv/nocturne/site`. I only ever touch the repo, never the VPS.
