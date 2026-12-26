# syntax=docker/dockerfile:1

FROM golang:1.27.5 AS build

WORKDIR /src

COPY server/go.mod ./
RUN go mod download

COPY server/cmd ./cmd
COPY server/internal ./internal

RUN CGO_ENABLED=0 go build -trimpath -ldflags="-s -w" -o /out/tbxm ./cmd/tbxm

FROM scratch

COPY --from=build /out/tbxm /tbxm
COPY contents/ /var/www/tbxm/

ENV TBXM_HOST=0.0.0.0 \
    TBXM_PORT=7000 \
    TBXM_ROOT=/var/www/tbxm \
    TBXM_ALLOW_DOTFILES=.assets \
    TBXM_COMPRESSION=true \
    TBXM_MAINTENANCE=false

EXPOSE 7000

USER 65532:65532

ENTRYPOINT ["/tbxm"]
