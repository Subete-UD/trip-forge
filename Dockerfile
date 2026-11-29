# Una sola imagen por API: SERVICE elige el binario (rutas-crud o rutas-mid).
#   docker build --build-arg SERVICE=rutas-crud -t trip-forge/rutas-crud .
#   docker build --build-arg SERVICE=rutas-mid  -t trip-forge/rutas-mid  .

# Etapa de compilación: toolchain completo de Go, se descarta al final.
FROM golang:1.27 AS build
ARG SERVICE
RUN test -n "$SERVICE" || (echo "falta --build-arg SERVICE" && exit 1)
WORKDIR /src
# Primero solo los módulos: esta capa queda en caché mientras go.mod y go.sum no cambien.
COPY go.mod go.sum ./
RUN go mod download
COPY cmd ./cmd
COPY internal ./internal
# Binario estático (sin CGO) para correr en una imagen sin libc.
RUN CGO_ENABLED=0 go build -trimpath -ldflags="-s -w" -o /out/app ./cmd/${SERVICE}

# Etapa final: solo el binario, sin shell ni gestor de paquetes, usuario sin privilegios.
FROM gcr.io/distroless/static-debian12:nonroot
COPY --from=build /out/app /app
# Por defecto los procesos escuchan en 127.0.0.1; dentro del contenedor deben escuchar en todas las interfaces.
ENV HTTP_ADDR=:8080
EXPOSE 8080
USER nonroot:nonroot
ENTRYPOINT ["/app"]
