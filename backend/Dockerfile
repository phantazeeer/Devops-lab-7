FROM python:3.12
WORKDIR /application

RUN python -m pip install pdm

COPY . .
RUN pdm install --prod
ENTRYPOINT ["pdm", "run", "python", "-m", "user_backend"]