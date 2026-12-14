# Build JaCaMo, CArtAgO and Apache Jena dependencies inside Docker.
FROM gradle:8.14-jdk21 AS bob-build
WORKDIR /workspace
COPY --chown=gradle:gradle build.gradle settings.gradle ./
COPY --chown=gradle:gradle src/ ./src/
COPY --chown=gradle:gradle main.jcm ./
RUN gradle --no-daemon classes copyRuntimeDeps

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
