# Build the actual upstream Yggdrasil from a pinned, reproducible commit.
FROM eclipse-temurin:21-jdk AS yggdrasil-build
RUN apt-get update && apt-get install -y --no-install-recommends git ca-certificates \
    && rm -rf /var/lib/apt/lists/*
ARG YGGDRASIL_REV=9a4acef1d6741b84cf038146f7778d90ce8134f4
WORKDIR /src/yggdrasil
RUN git init . \
    && git remote add origin https://github.com/Interactions-HSG/yggdrasil.git \
    && git fetch --depth 1 origin "${YGGDRASIL_REV}" \
    && git checkout --detach FETCH_HEAD \
    && chmod +x ./gradlew
COPY docker/bodyweb-yggdrasil.patch /tmp/bodyweb-yggdrasil.patch
RUN git apply --check /tmp/bodyweb-yggdrasil.patch \
    && git apply /tmp/bodyweb-yggdrasil.patch
RUN ./gradlew shadowJar --no-daemon

# Generate a container-specific Yggdrasil configuration from the SAME
# checked-in RDF/SHACL files. Do not edit the desktop/host configuration.
FROM python:3.12-alpine AS data-build
WORKDIR /input
COPY yggdrasil/ ./yggdrasil/
COPY docker/prepare_container.py ./prepare_container.py
RUN python3 prepare_container.py

FROM eclipse-temurin:21-jre
RUN apt-get update && apt-get install -y --no-install-recommends curl ca-certificates \
    && rm -rf /var/lib/apt/lists/*
COPY --from=yggdrasil-build /src/yggdrasil/build/libs/*-all.jar /opt/yggdrasil.jar
COPY --from=data-build /out/ /opt/yggdrasil/
WORKDIR /opt/yggdrasil
EXPOSE 8080
CMD ["java", "-jar", "/opt/yggdrasil.jar", "-conf", "/opt/yggdrasil/config.json"]
