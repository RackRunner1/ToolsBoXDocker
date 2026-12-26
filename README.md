# ToolsBoXDocker

Ready-to-use Docker image to self-host **ToolsBoXMachine**, served by
**ToolsBoXWeb** on port `7000`.

Every day at **00:00 UTC**, the GitHub Actions workflow:

1. clones `ToolsBoXCompany/ToolsBoXWeb` from the `server-edition` branch into `server/`;
2. clones `ToolsBoXCompany/ToolsBoXMachine` from the `main` branch into `contents/`
   and customizes it with `scripts/customize-contents.py`;
3. builds the Docker image with the compiled Go server and the embedded site;
4. pushes the image to `ghcr.io/toolsboxcompany/toolsboxdocker:latest` and
   `ghcr.io/toolsboxcompany/toolsboxdocker:YYYY.MM.DD`;
5. creates a GitHub release tagged and named `YYYY.MM.DD`, with categorized
   release notes combining conventional commits from ToolsBoXDocker, ToolsBoXWeb
   and ToolsBoXMachine since the previous release.

The workflow can also be started manually from the **Actions** tab.

## Usage

```sh
docker run -d --name toolsbox -p 7000:7000 ghcr.io/toolsboxcompany/toolsboxdocker:latest
```

The site is then available at <http://localhost:7000>.

> Docker requires `-p 7000:7000` to publish the container port on the host
> machine. The image itself already listens on `0.0.0.0:7000` and exposes port
> `7000`.

To automatically restart the container with Docker:

```sh
docker run -d --name toolsbox --restart unless-stopped -p 7000:7000 ghcr.io/toolsboxcompany/toolsboxdocker:latest
```

## Docker Compose

Create a `compose.yaml` file:

```yaml
services:
  toolsbox:
    image: ghcr.io/toolsboxcompany/toolsboxdocker:latest
    container_name: toolsbox
    restart: unless-stopped
    ports:
      - "7000:7000"
```

Then start the service:

```sh
docker compose up -d
```

The site is available at <http://localhost:7000>.

## Configuration

The image uses the following default configuration:

| Variable | Default value | Description |
| --- | --- | --- |
| `TBXM_HOST` | `0.0.0.0` | Server listen address |
| `TBXM_PORT` | `7000` | Listen port inside the container |
| `TBXM_ROOT` | `/var/www/tbxm` | Directory containing the ToolsBoXMachine site |
| `TBXM_ALLOW_DOTFILES` | `.assets` | Dotfile names allowed to be served |
| `TBXM_COMPRESSION` | `true` | Gzip compression for text responses |
| `TBXM_MAINTENANCE` | `false` | Maintenance mode (`503`) |

Example to change the internal port or enable maintenance mode:

```sh
docker run -d --name toolsbox \
  -p 7000:8080 \
  -e TBXM_PORT=8080 \
  -e TBXM_MAINTENANCE=true \
  ghcr.io/toolsboxcompany/toolsboxdocker:latest
```

## Local Development

```sh
git clone --depth 1 --single-branch --branch server-edition \
  https://github.com/ToolsBoXCompany/ToolsBoXWeb.git server
git clone --depth 1 --single-branch --branch main \
  https://github.com/ToolsBoXCompany/ToolsBoXMachine.git contents

docker build -t toolsboxdocker:local .
docker run --rm -p 7000:7000 toolsboxdocker:local
```

The `server/` and `contents/` directories are ignored by Git: they are recreated
by the workflow on each build.

## About the GHCR Image

- The published image is `ghcr.io/toolsboxcompany/toolsboxdocker:latest`, with an
  additional dated tag using the UTC build date in `YYYY.MM.DD` format
  (for example `ghcr.io/toolsboxcompany/toolsboxdocker:2026.12.26`).
- For `docker run` to work without authentication, the GHCR package must be
  **public** (Package settings → Change visibility → Public).
