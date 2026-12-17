# Build JaCaMo, CArtAgO and Apache Jena dependencies inside Docker.
FROM gradle:8.14-jdk21 AS bob-build
WORKDIR /workspace
COPY --chown=gradle:gradle build.gradle settings.gradle ./
COPY --chown=gradle:gradle src/ ./src/
COPY --chown=gradle:gradle main.jcm ./
# Maven Central or upstream dependency mirrors may intermittently reset TLS connections.
# Retry transient resolution failures without changing TLS security settings.
RUN set -eu; \
    attempt=1; \
    until gradle --no-daemon classes copyRuntimeDeps; do \
      if [ "$attempt" -ge 3 ]; then \
        echo "Gradle build failed after 3 attempts." >&2; \
        exit 1; \
      fi; \
      echo "Gradle build failed (attempt $attempt/3); retrying dependency resolution..." >&2; \
      attempt=$((attempt + 1)); \
      sleep 10; \
    done

# Runtime doesn't need Gradle or the Java compiler.
FROM eclipse-temurin:21-jre
WORKDIR /app
COPY --from=bob-build /workspace/build/classes/java/main/ ./classes/
COPY --from=bob-build /workspace/build/resources/main/ ./classes/
COPY --from=bob-build /workspace/build/runtime-libs/ ./libs/
COPY --from=bob-build /workspace/main.jcm ./main.jcm
COPY --from=bob-build /workspace/src/agt/ ./src/agt/
COPY docker/bob-logging.properties /app/logging.properties
CMD ["java", "-Djava.awt.headless=true", "-Djava.util.logging.config.file=/app/logging.properties", "-cp", "/app/classes:/app/libs/*", "jacamo.infra.JaCaMoLauncher", "main.jcm"]
