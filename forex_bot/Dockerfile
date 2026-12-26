FROM python:3.12-slim
WORKDIR /app
COPY pyproject.toml ./
COPY forexbot ./forexbot
RUN pip install --no-cache-dir .
VOLUME /app/state
ENTRYPOINT ["forexbot"]
CMD ["run", "--config", "/app/config.yaml"]
